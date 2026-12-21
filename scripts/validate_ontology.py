#!/usr/bin/env python3
"""Validate ontology YAML definitions against the Odoo 20.0 schema snapshot and docs/."""

from __future__ import annotations

import argparse
import json
import sys
from pathlib import Path
from typing import Any

REPO_ROOT = Path(__file__).resolve().parent.parent
if str(REPO_ROOT) not in sys.path:
    sys.path.insert(0, str(REPO_ROOT))

from mcp_server.ontology import OntologyRegistry  # noqa: E402
from scripts.generate_ontology_docs import render_ontology_markdown  # noqa: E402

FORBIDDEN_MEMBER_PUBLIC_MODELS: frozenset[str] = frozenset(
    {
        "hr.employee",
        "hr.appraisal",
        "account.move",
        "sale.subscription",
        "contract.contract",
    }
)


def validate_ontology(
    manifest_path: str | Path,
    snapshot_path: str | Path,
    docs_dir: str | Path,
    *,
    check_docs: bool = False,
    generated_doc_path: str | Path | None = None,
) -> list[str]:
    """Validate ontology manifest/domains against snapshot and docs. Returns list of errors."""
    errors: list[str] = []

    try:
        registry = OntologyRegistry.from_manifest(manifest_path)
    except Exception as exc:  # noqa: BLE001 - report schema load failure cleanly
        return [f"Ontology load failed: {exc}"]

    snap_file = Path(snapshot_path)
    if not snap_file.is_file():
        return [f"Schema snapshot not found: {snap_file}"]

    snapshot: dict[str, dict[str, Any]] = json.loads(snap_file.read_text(encoding="utf-8"))
    docs_root = Path(docs_dir).resolve()

    for entity in registry.all_entities.values():
        # Guardrail: sensitive/isolated models must never enter member_public
        if entity.subset == "member_public" and entity.odoo_model in FORBIDDEN_MEMBER_PUBLIC_MODELS:
            errors.append(
                f"{entity.name}: model '{entity.odoo_model}' is forbidden in subset 'member_public'."
            )

        # Validate docs links stay inside docs/ and exist
        for rel_doc in entity.docs:
            target = (docs_root / rel_doc).resolve()
            if not target.is_relative_to(docs_root) or not target.is_file():
                errors.append(f"{entity.name}: doc path '{rel_doc}' not found under {docs_root}.")

        # Validate Odoo model exists in snapshot
        if entity.odoo_model not in snapshot:
            errors.append(
                f"{entity.name}: odoo_model '{entity.odoo_model}' missing from {snap_file.name}."
            )
            continue

        model_fields = snapshot[entity.odoo_model]
        for fname, fdef in entity.fields.items():
            fmeta = model_fields.get(fdef.odoo_field)
            if fmeta is None:
                errors.append(
                    f"{entity.name}.{fname}: odoo_field '{fdef.odoo_field}' missing on '{entity.odoo_model}'."
                )
                continue

            odoo_type = fmeta.get("type")
            if odoo_type != fdef.type:
                errors.append(
                    f"{entity.name}.{fname}: type mismatch on '{entity.odoo_model}.{fdef.odoo_field}' "
                    f"(ontology='{fdef.type}', odoo='{odoo_type}')."
                )

            is_stored = bool(fmeta.get("store", False))
            if fdef.groupable and not is_stored:
                errors.append(
                    f"{entity.name}.{fname}: groupable=true is invalid for non-stored field "
                    f"'{entity.odoo_model}.{fdef.odoo_field}'."
                )
            if fdef.filterable and not is_stored and not fdef.allow_non_stored_filter:
                errors.append(
                    f"{entity.name}.{fname}: filterable=true on non-stored field "
                    f"'{entity.odoo_model}.{fdef.odoo_field}' (set filterable=false or allow_non_stored_filter=true)."
                )

            if fdef.enum_values:
                raw_selection = fmeta.get("selection") or []
                odoo_keys = {item[0] for item in raw_selection if isinstance(item, (list, tuple)) and item}
                for key in fdef.enum_values:
                    if key not in odoo_keys:
                        errors.append(
                            f"{entity.name}.{fname}: enum key '{key}' not in Odoo selection "
                            f"for '{entity.odoo_model}.{fdef.odoo_field}' (valid: {sorted(odoo_keys)})."
                        )

            if fdef.relation is not None:
                target_entity = registry.all_entities[fdef.relation]
                odoo_rel = fmeta.get("relation")
                if odoo_rel != target_entity.odoo_model:
                    errors.append(
                        f"{entity.name}.{fname}: relation '{fdef.relation}' maps to "
                        f"'{target_entity.odoo_model}', but Odoo field '{entity.odoo_model}.{fdef.odoo_field}' "
                        f"relates to '{odoo_rel}'."
                    )

    if check_docs:
        doc_path = Path(generated_doc_path) if generated_doc_path else docs_root / "arquitetura" / "modelo-dados.md"
        expected = render_ontology_markdown(registry).replace("\r\n", "\n")
        if not doc_path.is_file():
            errors.append(
                f"Generated doc missing: {doc_path}. Run scripts/generate_ontology_docs.py."
            )
        else:
            actual = doc_path.read_text(encoding="utf-8").replace("\r\n", "\n")
            if actual != expected:
                errors.append(
                    f"Generated doc is stale: {doc_path}. Run scripts/generate_ontology_docs.py."
                )

    return errors


def parse_args(argv: list[str] | None = None) -> argparse.Namespace:
    parser = argparse.ArgumentParser(
        description="Validate Nuvem Jr. ERP ontology against Odoo 20.0 schema snapshot."
    )
    parser.add_argument(
        "--manifest",
        type=Path,
        default=REPO_ROOT / "ontology" / "manifest.yaml",
        help="Path to ontology manifest YAML.",
    )
    parser.add_argument(
        "--snapshot",
        type=Path,
        default=REPO_ROOT / "ontology" / "snapshots" / "odoo_schema.json",
        help="Path to Odoo schema metadata snapshot JSON.",
    )
    parser.add_argument(
        "--docs-dir",
        type=Path,
        default=REPO_ROOT / "docs",
        help="Path to MkDocs docs/ root directory.",
    )
    parser.add_argument(
        "--check-docs",
        action="store_true",
        help="Fail if docs/arquitetura/modelo-dados.md does not match freshly generated output.",
    )
    parser.add_argument(
        "--generated-doc",
        type=Path,
        default=REPO_ROOT / "docs" / "arquitetura" / "modelo-dados.md",
        help="Path to generated ontology Markdown file (used with --check-docs).",
    )
    return parser.parse_args(argv)


def main(argv: list[str] | None = None) -> int:
    args = parse_args(argv)
    errors = validate_ontology(
        manifest_path=args.manifest,
        snapshot_path=args.snapshot,
        docs_dir=args.docs_dir,
        check_docs=args.check_docs,
        generated_doc_path=args.generated_doc,
    )
    if errors:
        for err in errors:
            print(f"ERROR: {err}", file=sys.stderr)
        print(f"\nValidation failed with {len(errors)} error(s).", file=sys.stderr)
        return 1

    registry = OntologyRegistry.from_manifest(args.manifest)
    total_fields = sum(len(e.fields) for e in registry.all_entities.values())
    print(
        f"Ontology validated cleanly: {len(registry.domain_meta)} domains, "
        f"{len(registry.all_entities)} entities, {total_fields} fields."
    )
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
