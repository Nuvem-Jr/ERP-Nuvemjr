#!/usr/bin/env python3
"""Generate docs/arquitetura/modelo-dados.md (Mermaid ER + PT-BR Data Dictionary)."""

from __future__ import annotations

import argparse
import sys
from pathlib import Path

REPO_ROOT = Path(__file__).resolve().parent.parent
if str(REPO_ROOT) not in sys.path:
    sys.path.insert(0, str(REPO_ROOT))

from mcp_server.ontology import EntityDef, OntologyRegistry  # noqa: E402

AUTO_HEADER = (
    "<!-- Gerado automaticamente por scripts/generate_ontology_docs.py. "
    "Não edite este arquivo manualmente; atualize ontology/*.yaml e regenere. -->"
)

MERMAID_TYPE_MAP = {
    "char": "string",
    "text": "text",
    "html": "html",
    "integer": "int",
    "float": "float",
    "monetary": "decimal",
    "boolean": "bool",
    "date": "date",
    "datetime": "datetime",
    "selection": "enum",
    # NOTE: "fk"/"pk"/"uk" are reserved key tokens in Mermaid erDiagram (case-insensitive)
    # and must not be used as attribute types.
    "many2one": "ref",
    "one2many": "rel",
    "many2many": "rel",
}

SUBSET_LABELS = {
    "member_public": "`member_public`",
    "effective_member": "`effective_member`",
    "restricted_finance": "`restricted_finance`",
}


def _escape_mermaid_label(text: str) -> str:
    return text.replace('"', "'").replace("\n", " ").strip()


def _format_doc_link(rel_path: str) -> str:
    # From docs/arquitetura/modelo-dados.md, sibling docs are reached via ../
    label = Path(rel_path).stem.replace("-", " ").replace("_", " ")
    return f"[{label}](../{rel_path})"


def _build_mermaid_er(registry: OntologyRegistry) -> list[str]:
    lines = ["```mermaid", "erDiagram"]

    # Deterministic entity blocks grouped by domain order
    domain_order = list(registry.domain_meta.keys())
    entities_sorted = sorted(
        registry.all_entities.values(),
        key=lambda e: (domain_order.index(e.domain), e.name),
    )

    for entity in entities_sorted:
        lines.append(f"    {entity.name} {{")
        for fname, fdef in entity.fields.items():
            mtype = MERMAID_TYPE_MAP.get(fdef.type, fdef.type)
            marker = ""
            if fdef.relation and fdef.type == "many2one":
                marker = " FK"
            comment = _escape_mermaid_label(fdef.odoo_field)
            lines.append(f'        {mtype} {fname}{marker} "{comment}"')
        lines.append("    }")

    # Deterministic deduplicated relationships (only for fields declaring relation)
    rels_seen: set[tuple[str, str, str, str]] = set()
    rel_lines: list[str] = []
    for entity in entities_sorted:
        for fname, fdef in entity.fields.items():
            if not fdef.relation or fdef.relation not in registry.all_entities:
                continue
            target = fdef.relation
            if fdef.type == "many2one":
                sig = (entity.name, "}o--||", target, fname)
            elif fdef.type == "many2many":
                sig = (entity.name, "}o--o{", target, fname)
            else:  # one2many
                sig = (entity.name, "||--o{", target, fname)
            if sig not in rels_seen:
                rels_seen.add(sig)
                rel_lines.append(f'    {sig[0]} {sig[1]} {sig[2]} : "{sig[3]}"')

    if rel_lines:
        lines.append("")
        lines.extend(sorted(rel_lines))

    lines.append("```")
    return lines


def _render_entity_section(entity: EntityDef) -> list[str]:
    subset_badge = SUBSET_LABELS.get(entity.subset, f"`{entity.subset}`")
    aliases_str = ", ".join(f"`{a}`" for a in entity.aliases)
    lines = [
        f"### {entity.name} (`{entity.odoo_model}`)",
        "",
        entity.description,
        "",
        f"- **Visibilidade:** {subset_badge}",
        f"- **Aliases (PT-BR):** {aliases_str}",
        f"- **Limite padrão / Ordenação:** até `{entity.max_limit}` registros | `{entity.default_order}`",
    ]
    if entity.default_domain:
        lines.append(f"- **Filtro canônico (`default_domain`):** `{entity.default_domain}`")
    if entity.docs:
        links = ", ".join(_format_doc_link(doc_path) for doc_path in entity.docs)
        lines.append(f"- **Documentação relacionada:** {links}")

    lines.extend(
        [
            "",
            "| Campo | Campo Odoo | Tipo | Padrão | Filtro | Agrupar | Descrição / Valores |",
            "| --- | --- | --- | :---: | :---: | :---: | --- |",
        ]
    )

    for fname, fdef in entity.fields.items():
        default_mark = "✓" if fdef.default else "—"
        filter_mark = "✓" if fdef.filterable else "—"
        group_mark = "✓" if fdef.groupable else "—"
        desc = fdef.description.replace("|", "\\|")
        extras: list[str] = []
        if fdef.relation:
            extras.append(f"Rel.: `{fdef.relation}`")
        if fdef.enum_values:
            pairs = ", ".join(f"`{k}` ({v})" for k, v in fdef.enum_values.items())
            extras.append(f"Opções: {pairs}")
        if extras:
            desc = f"{desc} — {'; '.join(extras)}"
        lines.append(
            f"| `{fname}` | `{fdef.odoo_field}` | `{fdef.type}` | "
            f"{default_mark} | {filter_mark} | {group_mark} | {desc} |"
        )

    lines.append("")
    return lines


def render_ontology_markdown(registry: OntologyRegistry) -> str:
    total_domains = len(registry.domain_meta)
    total_entities = len(registry.all_entities)
    total_fields = sum(len(e.fields) for e in registry.all_entities.values())
    subset_counts = {
        key: sum(1 for e in registry.all_entities.values() if e.subset == key)
        for key in registry.manifest.subsets
    }

    lines: list[str] = [
        AUTO_HEADER,
        "",
        "# Modelo de Dados (Ontologia do ERP)",
        "",
        (
            f"Referência oficial da camada semântica **{registry.manifest.name}** "
            f"(versão `{registry.manifest.version}`, alvo **Odoo {registry.manifest.odoo_version}**). "
            "Este portal é gerado automaticamente a partir dos arquivos YAML em `ontology/` "
            "e validado em CI contra o snapshot `ontology/snapshots/odoo_schema.json`."
        ),
        "",
        "## Resumo",
        "",
        f"- **Domínios:** {total_domains}",
        f"- **Entidades mapeadas:** {total_entities}",
        f"- **Campos catalogados:** {total_fields}",
        "- **Modelos explicitamente fora da v1:** `hr.employee` (dados sensíveis de RH — usa-se `hr.employee.public`) e `hr.appraisal` (isolamento por avaliador/avaliado).",
        "",
        "## Subsets de Visibilidade",
        "",
        "| Subset | Entidades | Público-alvo | Política |",
        "| --- | :---: | --- | --- |",
    ]

    for subset_key, subset_def in registry.manifest.subsets.items():
        count = subset_counts.get(subset_key, 0)
        lines.append(
            f"| `{subset_key}` | {count} | {subset_def.audience} | {subset_def.description} |"
        )

    lines.extend(
        [
            "",
            "## Diagrama Entidade-Relacionamento (ER)",
            "",
            "O diagrama abaixo exibe as entidades catalogadas e os relacionamentos declarados na ontologia:",
            "",
        ]
    )
    lines.extend(_build_mermaid_er(registry))
    lines.append("")

    # Domain-by-domain dictionary
    entities_by_domain: dict[str, list[EntityDef]] = {}
    for entity in registry.all_entities.values():
        entities_by_domain.setdefault(entity.domain, []).append(entity)

    for domain_key, (title, description) in registry.domain_meta.items():
        lines.extend(
            [
                "---",
                "",
                f"## {title}",
                "",
                description,
                "",
            ]
        )
        for entity in sorted(entities_by_domain.get(domain_key, []), key=lambda e: e.name):
            lines.extend(_render_entity_section(entity))

    return "\n".join(lines).rstrip() + "\n"


def parse_args(argv: list[str] | None = None) -> argparse.Namespace:
    parser = argparse.ArgumentParser(
        description="Generate MkDocs ER diagram and PT-BR data dictionary from ontology YAMLs."
    )
    parser.add_argument(
        "--manifest",
        type=Path,
        default=REPO_ROOT / "ontology" / "manifest.yaml",
        help="Path to ontology manifest YAML.",
    )
    parser.add_argument(
        "--output",
        type=Path,
        default=REPO_ROOT / "docs" / "arquitetura" / "modelo-dados.md",
        help="Output Markdown file path.",
    )
    return parser.parse_args(argv)


def main(argv: list[str] | None = None) -> int:
    args = parse_args(argv)
    registry = OntologyRegistry.from_manifest(args.manifest)
    content = render_ontology_markdown(registry)
    args.output.parent.mkdir(parents=True, exist_ok=True)
    with args.output.open("w", encoding="utf-8", newline="\n") as handle:
        handle.write(content)
    print(f"Generated {args.output} ({len(registry.all_entities)} entities)")
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
