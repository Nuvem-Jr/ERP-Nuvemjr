"""Typed Pydantic v2 loader and registry for the Nuvem Jr. ERP Ontology."""

from __future__ import annotations

import re
import unicodedata
from pathlib import Path
from typing import Any, Literal

import yaml
from pydantic import BaseModel, ConfigDict, Field, model_validator

FieldType = Literal[
    "char",
    "text",
    "html",
    "integer",
    "float",
    "monetary",
    "boolean",
    "date",
    "datetime",
    "selection",
    "many2one",
    "one2many",
    "many2many",
]

RELATIONAL_TYPES: frozenset[str] = frozenset({"many2one", "one2many", "many2many"})
_WHITESPACE_RE = re.compile(r"\s+")


def normalize_term(text: str) -> str:
    """Lowercase, strip accents (Unicode NFKD), and collapse whitespace for PT-BR lookup."""
    decomposed = unicodedata.normalize("NFKD", text.strip().lower())
    without_accents = "".join(ch for ch in decomposed if not unicodedata.combining(ch))
    return _WHITESPACE_RE.sub(" ", without_accents)


class SubsetDef(BaseModel):
    model_config = ConfigDict(extra="forbid")

    description: str
    audience: str


class FieldDef(BaseModel):
    model_config = ConfigDict(extra="forbid")

    odoo_field: str
    type: FieldType
    description: str
    default: bool = False
    filterable: bool = True
    groupable: bool = False
    allow_non_stored_filter: bool = False
    relation: str | None = None
    enum_values: dict[str, str] | None = None

    @model_validator(mode="after")
    def _validate_consistency(self) -> "FieldDef":
        if self.enum_values is not None and self.type != "selection":
            raise ValueError(
                f"Field '{self.odoo_field}': enum_values is only allowed when type='selection' (got '{self.type}')."
            )
        if self.relation is not None and self.type not in RELATIONAL_TYPES:
            raise ValueError(
                f"Field '{self.odoo_field}': relation is only allowed for relational types "
                f"{sorted(RELATIONAL_TYPES)} (got '{self.type}')."
            )
        return self


class EntityDef(BaseModel):
    model_config = ConfigDict(extra="forbid")

    name: str
    domain: str
    odoo_model: str
    subset: str
    description: str
    aliases: list[str] = Field(min_length=1)
    max_limit: int = Field(default=50, ge=1, le=200)
    default_order: str = "id desc"
    default_domain: list[Any] = Field(default_factory=list)
    docs: list[str] = Field(default_factory=list)
    fields: dict[str, FieldDef] = Field(min_length=1)

    @model_validator(mode="after")
    def _validate_has_default_field(self) -> "EntityDef":
        if not any(field.default for field in self.fields.values()):
            raise ValueError(
                f"Entity '{self.name}' must mark at least one field with default=true."
            )
        return self


class DomainFile(BaseModel):
    model_config = ConfigDict(extra="forbid")

    domain: str
    title: str
    description: str
    entities: dict[str, dict[str, Any]] = Field(min_length=1)


class OntologyManifest(BaseModel):
    model_config = ConfigDict(extra="forbid")

    version: str
    odoo_version: str
    name: str
    description: str
    subsets: dict[str, SubsetDef] = Field(min_length=1)
    domains: list[str] = Field(min_length=1)


class OntologyRegistry:
    """Validated in-memory registry of Nuvem Jr. ERP ontology entities and PT-BR aliases."""

    def __init__(
        self,
        manifest: OntologyManifest,
        domain_meta: dict[str, tuple[str, str]],
        all_entities: dict[str, EntityDef],
        allowed_subsets: set[str] | None = None,
    ) -> None:
        self.manifest = manifest
        self.domain_meta = domain_meta  # domain_key -> (title, description)
        self.all_entities = all_entities
        self.allowed_subsets = set(allowed_subsets) if allowed_subsets is not None else None

        if self.allowed_subsets is None:
            self.entities: dict[str, EntityDef] = dict(all_entities)
        else:
            unknown = self.allowed_subsets - set(manifest.subsets.keys())
            if unknown:
                raise ValueError(
                    f"Unknown allowed_subsets requested: {sorted(unknown)}. "
                    f"Declared subsets: {sorted(manifest.subsets.keys())}."
                )
            self.entities = {
                name: entity
                for name, entity in all_entities.items()
                if entity.subset in self.allowed_subsets
            }

        self.alias_index: dict[str, str] = {}
        for name, entity in self.entities.items():
            for raw_term in (name, *entity.aliases):
                key = normalize_term(raw_term)
                if key:
                    self.alias_index[key] = name

    @classmethod
    def from_manifest(
        cls,
        manifest_path: str | Path = "ontology/manifest.yaml",
        allowed_subsets: set[str] | list[str] | tuple[str, ...] | None = None,
    ) -> "OntologyRegistry":
        manifest_file = Path(manifest_path).resolve()
        if not manifest_file.is_file():
            raise FileNotFoundError(f"Ontology manifest not found: {manifest_file}")

        raw_manifest = yaml.safe_load(manifest_file.read_text(encoding="utf-8"))
        manifest = OntologyManifest.model_validate(raw_manifest)

        base_dir = manifest_file.parent
        all_entities: dict[str, EntityDef] = {}
        domain_meta: dict[str, tuple[str, str]] = {}
        global_aliases: dict[str, str] = {}

        for rel_path in manifest.domains:
            domain_file = (base_dir / rel_path).resolve()
            if not domain_file.is_file():
                raise FileNotFoundError(f"Ontology domain file not found: {domain_file}")

            raw_domain = yaml.safe_load(domain_file.read_text(encoding="utf-8"))
            parsed_domain = DomainFile.model_validate(raw_domain)

            if parsed_domain.domain in domain_meta:
                raise ValueError(
                    f"Duplicate domain key '{parsed_domain.domain}' in {domain_file.name}."
                )
            domain_meta[parsed_domain.domain] = (
                parsed_domain.title,
                parsed_domain.description,
            )

            for entity_name, entity_payload in parsed_domain.entities.items():
                if entity_name in all_entities:
                    raise ValueError(
                        f"Duplicate entity name '{entity_name}' across domain files."
                    )
                if not isinstance(entity_payload, dict):
                    raise ValueError(
                        f"Entity '{entity_name}' in {domain_file.name} must be a mapping."
                    )

                entity = EntityDef.model_validate(
                    {
                        **entity_payload,
                        "name": entity_name,
                        "domain": parsed_domain.domain,
                    }
                )
                if entity.subset not in manifest.subsets:
                    raise ValueError(
                        f"Entity '{entity.name}' references undeclared subset '{entity.subset}'. "
                        f"Declared: {sorted(manifest.subsets.keys())}."
                    )

                seen_for_entity: set[str] = set()
                for raw_term in (entity.name, *entity.aliases):
                    norm = normalize_term(raw_term)
                    if not norm:
                        raise ValueError(
                            f"Entity '{entity.name}' contains an empty alias."
                        )
                    if norm in global_aliases and global_aliases[norm] != entity.name:
                        raise ValueError(
                            f"Duplicate alias '{raw_term}' (normalized '{norm}') shared by "
                            f"'{global_aliases[norm]}' and '{entity.name}'."
                        )
                    if norm not in seen_for_entity:
                        global_aliases[norm] = entity.name
                        seen_for_entity.add(norm)

                all_entities[entity_name] = entity

        # Validate all entity relation targets exist in the full ontology
        for entity in all_entities.values():
            for field_name, field_def in entity.fields.items():
                if field_def.relation is not None and field_def.relation not in all_entities:
                    raise ValueError(
                        f"Entity '{entity.name}.{field_name}' references unknown relation "
                        f"target entity '{field_def.relation}'."
                    )

        subsets_arg = set(allowed_subsets) if allowed_subsets is not None else None
        return cls(
            manifest=manifest,
            domain_meta=domain_meta,
            all_entities=all_entities,
            allowed_subsets=subsets_arg,
        )

    def resolve(self, term: str) -> EntityDef | None:
        """Resolve a PT-BR business term or canonical entity name to an exposed EntityDef."""
        key = normalize_term(term)
        if not key:
            return None

        exact = self.alias_index.get(key)
        if exact is not None:
            return self.entities[exact]

        matches = {
            entity_name
            for alias_key, entity_name in self.alias_index.items()
            if key in alias_key
        }
        if len(matches) == 1:
            return self.entities[next(iter(matches))]
        return None

    def search_terms(self, term: str) -> list[EntityDef]:
        """Return all exposed entities whose normalized name or alias matches `term`."""
        key = normalize_term(term)
        if not key:
            return []
        exact = self.alias_index.get(key)
        if exact is not None:
            return [self.entities[exact]]
        matched_names = sorted(
            {
                entity_name
                for alias_key, entity_name in self.alias_index.items()
                if key in alias_key
            }
        )
        return [self.entities[name] for name in matched_names]

    def default_odoo_fields(self, entity_name: str) -> list[str]:
        """Return Odoo field names marked default=True for the given exposed entity."""
        entity = self.entities[entity_name]
        return [field.odoo_field for field in entity.fields.values() if field.default]

    def describe(self, entity_name: str) -> dict[str, Any]:
        """Return a JSON-serializable summary of an exposed entity for MCP/UI consumers."""
        entity = self.entities[entity_name]
        return {
            "entity": entity.name,
            "domain": entity.domain,
            "odoo_model": entity.odoo_model,
            "subset": entity.subset,
            "description": entity.description,
            "aliases": list(entity.aliases),
            "max_limit": entity.max_limit,
            "default_order": entity.default_order,
            "default_domain": list(entity.default_domain),
            "docs": list(entity.docs),
            "fields": {
                fname: field.model_dump(exclude_none=True)
                for fname, field in entity.fields.items()
            },
        }
