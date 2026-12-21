"""Unit tests for the Nuvem Jr. ERP Ontology (Pydantic registry, drift validator, docs generator)."""

from __future__ import annotations

import json
import sys
from pathlib import Path

import pytest
import yaml
from pydantic import ValidationError

REPO_ROOT = Path(__file__).resolve().parent.parent
if str(REPO_ROOT) not in sys.path:
    sys.path.insert(0, str(REPO_ROOT))

from mcp_server.ontology import OntologyRegistry, normalize_term  # noqa: E402
from scripts.generate_ontology_docs import render_ontology_markdown  # noqa: E402
from scripts.validate_ontology import validate_ontology  # noqa: E402

MANIFEST_PATH = REPO_ROOT / "ontology" / "manifest.yaml"
SNAPSHOT_PATH = REPO_ROOT / "ontology" / "snapshots" / "odoo_schema.json"
DOCS_DIR = REPO_ROOT / "docs"
GENERATED_DOC = DOCS_DIR / "arquitetura" / "modelo-dados.md"


def _write_yaml(path: Path, data: dict) -> Path:
    path.parent.mkdir(parents=True, exist_ok=True)
    path.write_text(yaml.safe_dump(data, allow_unicode=True, sort_keys=False), encoding="utf-8")
    return path


def _minimal_fixture(tmp_path: Path, *, entities: dict | None = None, snapshot: dict | None = None):
    docs_dir = tmp_path / "docs"
    docs_dir.mkdir(parents=True, exist_ok=True)
    (docs_dir / "guide.md").write_text("# Guia\n", encoding="utf-8")

    manifest_path = _write_yaml(
        tmp_path / "ontology" / "manifest.yaml",
        {
            "version": "1.0.0",
            "odoo_version": "20.0",
            "name": "Test Ontology",
            "description": "Fixture ontology for unit tests.",
            "subsets": {
                "member_public": {"audience": "Todos", "description": "Público interno."},
                "restricted_finance": {"audience": "Fin", "description": "Restrito."},
            },
            "domains": ["domains/sample.yaml"],
        },
    )

    sample_entities = entities or {
        "Projeto": {
            "odoo_model": "project.project",
            "subset": "member_public",
            "description": "Projetos de teste.",
            "aliases": ["projeto", "projetos"],
            "docs": ["guide.md"],
            "fields": {
                "nome": {
                    "odoo_field": "name",
                    "type": "char",
                    "description": "Nome do projeto.",
                    "default": True,
                    "filterable": True,
                    "groupable": False,
                },
                "status": {
                    "odoo_field": "status",
                    "type": "selection",
                    "description": "Status.",
                    "default": False,
                    "filterable": True,
                    "groupable": True,
                    "enum_values": {"on_track": "No Ritmo"},
                },
                "cliente": {
                    "odoo_field": "partner_id",
                    "type": "many2one",
                    "description": "Cliente.",
                    "default": False,
                    "filterable": True,
                    "groupable": True,
                },
            },
        }
    }

    _write_yaml(
        tmp_path / "ontology" / "domains" / "sample.yaml",
        {
            "domain": "sample",
            "title": "Sample Domain",
            "description": "Sample description.",
            "entities": sample_entities,
        },
    )

    snap_data = snapshot if snapshot is not None else {
        "project.project": {
            "name": {"type": "char", "store": True},
            "status": {"type": "selection", "store": True, "selection": [["on_track", "On Track"]]},
            "partner_id": {"type": "many2one", "store": True, "relation": "res.partner"},
        }
    }
    snap_path = tmp_path / "odoo_schema.json"
    snap_path.write_text(json.dumps(snap_data), encoding="utf-8")

    return manifest_path, snap_path, docs_dir


class TestProductionOntology:
    def test_loads_and_validates_cleanly_against_snapshot(self):
        errors = validate_ontology(
            MANIFEST_PATH,
            SNAPSHOT_PATH,
            DOCS_DIR,
            check_docs=True,
            generated_doc_path=GENERATED_DOC,
        )
        assert errors == [], "\n".join(errors)

    def test_member_public_subset_isolation(self):
        reg = OntologyRegistry.from_manifest(MANIFEST_PATH, allowed_subsets={"member_public"})
        models = {e.odoo_model for e in reg.entities.values()}

        # Must expose safe public models
        assert "project.project" in models
        assert "horizonte.node" in models
        assert "hr.employee.public" in models
        assert "hr.department" in models

        # Must NOT expose effective_member, restricted_finance, or excluded HR models
        for forbidden in (
            "crm.lead",
            "crm.stage",
            "sale.order",
            "survey.survey",
            "contract.contract",
            "sale.subscription",
            "account.move",
            "hr.employee",
            "hr.appraisal",
        ):
            assert forbidden not in models, f"{forbidden} leaked into member_public"

    def test_effective_member_subset_includes_commercial_but_not_finance(self):
        reg = OntologyRegistry.from_manifest(
            MANIFEST_PATH, allowed_subsets={"member_public", "effective_member"}
        )
        models = {e.odoo_model for e in reg.entities.values()}

        assert "crm.lead" in models
        assert "crm.stage" in models
        assert "sale.order" in models
        assert "survey.survey" in models
        assert "account.move" not in models
        assert "sale.subscription" not in models
        assert "contract.contract" not in models

    def test_pt_br_accent_insensitive_alias_resolution(self):
        reg = OntologyRegistry.from_manifest(MANIFEST_PATH)

        assert normalize_term("  Estratégia  ") == "estrategia"
        assert reg.resolve("DIRETORIAS").name == "Diretoria"
        assert reg.resolve("estratégia").name == "ItemEstrategico"
        assert reg.resolve("OKRs").name == "ItemEstrategico"
        assert reg.resolve("projetos").name == "Projeto"
        assert reg.resolve("alocação").name == "MembroProjeto"
        assert reg.resolve("avaliação") is None  # Explicitly excluded from v1

    def test_social_account_excludes_oauth_secrets(self):
        reg = OntologyRegistry.from_manifest(MANIFEST_PATH)
        social_fields = {f.odoo_field for f in reg.entities["ContaSocial"].fields.values()}
        assert not any("token" in f or "secret" in f or "api_key" in f for f in social_fields)

    def test_markdown_doc_generation_is_deterministic_and_has_er_diagram(self):
        reg = OntologyRegistry.from_manifest(MANIFEST_PATH)
        first = render_ontology_markdown(reg)
        second = render_ontology_markdown(reg)
        assert first == second
        assert "```mermaid\nerDiagram\n" in first
        for title, _ in reg.domain_meta.values():
            assert f"## {title}" in first

    def test_mermaid_er_attribute_types_avoid_reserved_key_tokens(self):
        """Mermaid erDiagram lexes pk/fk/uk (case-insensitive) as keys, never valid as types."""
        reg = OntologyRegistry.from_manifest(MANIFEST_PATH)
        content = render_ontology_markdown(reg)
        block = content.split("```mermaid\n", 1)[1].split("```", 1)[0]
        reserved = {"pk", "fk", "uk"}
        for line in block.splitlines():
            parts = line.strip().split()
            # attribute lines look like: <type> <name> [KEY] "comment"
            if len(parts) >= 3 and parts[-1].startswith('"') and not line.strip().endswith("{"):
                if "--" in line:
                    continue
                assert parts[0].lower() not in reserved, f"Reserved type in: {line}"


class TestRegistryValidationErrors:
    def test_rejects_duplicate_aliases_across_entities(self, tmp_path: Path):
        entities = {
            "EntidadeA": {
                "odoo_model": "project.project",
                "subset": "member_public",
                "description": "A",
                "aliases": ["item"],
                "fields": {"nome": {"odoo_field": "name", "type": "char", "description": "n", "default": True}},
            },
            "EntidadeB": {
                "odoo_model": "project.project",
                "subset": "member_public",
                "description": "B",
                "aliases": ["Item"],
                "fields": {"nome": {"odoo_field": "name", "type": "char", "description": "n", "default": True}},
            },
        }
        manifest_path, _, _ = _minimal_fixture(tmp_path, entities=entities)
        with pytest.raises(ValueError, match="Duplicate alias"):
            OntologyRegistry.from_manifest(manifest_path)

    def test_rejects_unknown_subset(self, tmp_path: Path):
        entities = {
            "Projeto": {
                "odoo_model": "project.project",
                "subset": "nonexistent_subset",
                "description": "P",
                "aliases": ["projeto"],
                "fields": {"nome": {"odoo_field": "name", "type": "char", "description": "n", "default": True}},
            }
        }
        manifest_path, _, _ = _minimal_fixture(tmp_path, entities=entities)
        with pytest.raises(ValueError, match="undeclared subset"):
            OntologyRegistry.from_manifest(manifest_path)

    def test_rejects_entity_without_default_field(self, tmp_path: Path):
        entities = {
            "Projeto": {
                "odoo_model": "project.project",
                "subset": "member_public",
                "description": "P",
                "aliases": ["projeto"],
                "fields": {"nome": {"odoo_field": "name", "type": "char", "description": "n", "default": False}},
            }
        }
        manifest_path, _, _ = _minimal_fixture(tmp_path, entities=entities)
        with pytest.raises(ValidationError, match="default=true"):
            OntologyRegistry.from_manifest(manifest_path)

    def test_rejects_extra_unknown_yaml_key(self, tmp_path: Path):
        entities = {
            "Projeto": {
                "odoo_model": "project.project",
                "subset": "member_public",
                "description": "P",
                "aliases": ["projeto"],
                "typo_key": 123,
                "fields": {"nome": {"odoo_field": "name", "type": "char", "description": "n", "default": True}},
            }
        }
        manifest_path, _, _ = _minimal_fixture(tmp_path, entities=entities)
        with pytest.raises(ValidationError):
            OntologyRegistry.from_manifest(manifest_path)


class TestDriftValidator:
    def test_catches_missing_model_and_missing_doc(self, tmp_path: Path):
        entities = {
            "Projeto": {
                "odoo_model": "project.nonexistent",
                "subset": "member_public",
                "description": "P",
                "aliases": ["projeto"],
                "docs": ["missing.md"],
                "fields": {"nome": {"odoo_field": "name", "type": "char", "description": "n", "default": True}},
            }
        }
        manifest_path, snap_path, docs_dir = _minimal_fixture(tmp_path, entities=entities)
        errors = validate_ontology(manifest_path, snap_path, docs_dir)
        assert any("missing from odoo_schema.json" in e for e in errors)
        assert any("missing.md" in e for e in errors)

    def test_catches_missing_field_type_mismatch_enum_drift_and_non_stored_groupable(self, tmp_path: Path):
        entities = {
            "Projeto": {
                "odoo_model": "project.project",
                "subset": "member_public",
                "description": "P",
                "aliases": ["projeto"],
                "docs": ["guide.md"],
                "fields": {
                    "nome": {
                        "odoo_field": "name",
                        "type": "integer",  # wrong type
                        "description": "n",
                        "default": True,
                    },
                    "inexistente": {
                        "odoo_field": "does_not_exist",
                        "type": "char",
                        "description": "x",
                    },
                    "status": {
                        "odoo_field": "status",
                        "type": "selection",
                        "description": "s",
                        "enum_values": {"invalid_key": "Inválido"},
                    },
                    "calculado": {
                        "odoo_field": "computed_field",
                        "type": "char",
                        "description": "c",
                        "filterable": True,
                        "groupable": True,
                    },
                },
            }
        }
        snapshot = {
            "project.project": {
                "name": {"type": "char", "store": True},
                "status": {"type": "selection", "store": True, "selection": [["on_track", "On Track"]]},
                "computed_field": {"type": "char", "store": False},
            }
        }
        manifest_path, snap_path, docs_dir = _minimal_fixture(tmp_path, entities=entities, snapshot=snapshot)
        errors = validate_ontology(manifest_path, snap_path, docs_dir)

        assert any("type mismatch" in e for e in errors)
        assert any("does_not_exist" in e for e in errors)
        assert any("invalid_key" in e for e in errors)
        assert any("groupable=true" in e for e in errors)
        assert any("filterable=true on non-stored" in e for e in errors)

    def test_catches_relation_target_model_mismatch(self, tmp_path: Path):
        entities = {
            "Projeto": {
                "odoo_model": "project.project",
                "subset": "member_public",
                "description": "P",
                "aliases": ["projeto"],
                "fields": {
                    "nome": {"odoo_field": "name", "type": "char", "description": "n", "default": True},
                    "cliente": {
                        "odoo_field": "partner_id",
                        "type": "many2one",
                        "relation": "Outro",
                        "description": "c",
                    },
                },
            },
            "Outro": {
                "odoo_model": "hr.department",  # mismatch with res.partner
                "subset": "member_public",
                "description": "O",
                "aliases": ["outro"],
                "fields": {"nome": {"odoo_field": "name", "type": "char", "description": "n", "default": True}},
            },
        }
        snapshot = {
            "project.project": {
                "name": {"type": "char", "store": True},
                "partner_id": {"type": "many2one", "store": True, "relation": "res.partner"},
            },
            "hr.department": {"name": {"type": "char", "store": True}},
        }
        manifest_path, snap_path, docs_dir = _minimal_fixture(tmp_path, entities=entities, snapshot=snapshot)
        errors = validate_ontology(manifest_path, snap_path, docs_dir)
        assert any("relates to 'res.partner'" in e for e in errors)

    def test_catches_forbidden_member_public_model(self, tmp_path: Path):
        entities = {
            "Avaliacao": {
                "odoo_model": "hr.appraisal",
                "subset": "member_public",
                "description": "Forbidden",
                "aliases": ["avaliacao"],
                "fields": {"nome": {"odoo_field": "name", "type": "char", "description": "n", "default": True}},
            }
        }
        snapshot = {"hr.appraisal": {"name": {"type": "char", "store": True}}}
        manifest_path, snap_path, docs_dir = _minimal_fixture(tmp_path, entities=entities, snapshot=snapshot)
        errors = validate_ontology(manifest_path, snap_path, docs_dir)
        assert any("forbidden in subset 'member_public'" in e for e in errors)
