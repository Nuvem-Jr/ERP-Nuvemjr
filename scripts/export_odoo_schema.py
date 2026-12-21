#!/usr/bin/env python3
"""Export read-only metadata snapshot from Odoo 20.0 into ontology/snapshots/odoo_schema.json.

Exports ONLY model/field metadata (zero business records).

Supported sources:
  - odoo-bin (default): runs a read-only snippet via `odoo-bin shell --no-http`
    and rolls back the transaction before exiting. Uses stdlib only.
  - json2: queries a running Odoo 20.0 instance via POST /json/2/<model>/<method>
    using an ERP-Manager API key (ODOO_URL, ODOO_API_KEY, ODOO_DB).
"""

from __future__ import annotations

import argparse
import json
import os
import platform
import subprocess
import sys
from pathlib import Path
from typing import Any

REPO_ROOT = Path(__file__).resolve().parent.parent

TARGET_PREFIXES = (
    "res.partner",
    "res.users",
    "crm.",
    "sale.",
    "project.",
    "hr.",
    "account.move",
    "account.analytic.",
    "product.",
    "contract.",
    "mis.report",
    "horizonte.",
    "nuvemjr.",
    "social.",
    "event.",
    "survey.",
    "mailing.",
)

FIELD_ATTRIBUTES = [
    "string",
    "type",
    "relation",
    "selection",
    "store",
    "required",
    "readonly",
    "groups",
]


def _default_odoo_python() -> str:
    if platform.system() == "Windows":
        return r"C:\Program Files\Odoo 20.0.20261203\python\python.exe"
    return "/opt/odoo/venv/bin/python3"


def _default_odoo_bin() -> str:
    if platform.system() == "Windows":
        return r"C:\Program Files\Odoo 20.0.20261203\server\odoo-bin"
    return "/opt/odoo/odoo-server/odoo-bin"


def export_via_odoo_bin(
    *,
    odoo_python: str,
    odoo_bin: str,
    conf: Path,
    database: str,
    output: Path,
    lang: str = "pt_BR",
) -> int:
    output.parent.mkdir(parents=True, exist_ok=True)
    shell_code = f"""
import json
from pathlib import Path

TARGET_PREFIXES = {TARGET_PREFIXES!r}
FIELD_ATTRIBUTES = {FIELD_ATTRIBUTES!r}
OUT_PATH = Path({str(output.resolve())!r})
LANG = {lang!r}

models = env["ir.model"].sudo().search([("transient", "=", False)], order="model asc")
selected = [m.model for m in models if m.model.startswith(TARGET_PREFIXES) and m.model in env]

snapshot = {{}}
for model_name in selected:
    fields_meta = env[model_name].with_context(lang=LANG).fields_get(attributes=FIELD_ATTRIBUTES)
    snapshot[model_name] = fields_meta

OUT_PATH.write_text(
    json.dumps(snapshot, indent=2, ensure_ascii=False, sort_keys=True, default=str) + "\\n",
    encoding="utf-8",
)
print(f"EXPORTED_COUNT={{len(snapshot)}}")
env.cr.rollback()
"""
    cmd = [
        odoo_python,
        odoo_bin,
        "shell",
        "-c",
        str(conf),
        "-d",
        database,
        "--no-http",
        "--log-level=error",
    ]
    result = subprocess.run(cmd, input=shell_code, text=True, capture_output=True)
    if result.returncode != 0:
        sys.stderr.write(f"odoo-bin shell failed (exit {result.returncode}).\n")
        if result.stdout:
            sys.stderr.write(f"--- STDOUT ---\n{result.stdout}\n")
        if result.stderr:
            sys.stderr.write(f"--- STDERR ---\n{result.stderr}\n")
        raise RuntimeError(f"Failed to export schema via odoo-bin (exit {result.returncode})")

    if not output.is_file():
        raise RuntimeError(
            f"odoo-bin shell exited 0 but did not produce {output}.\n"
            f"STDOUT:\n{result.stdout}\nSTDERR:\n{result.stderr}"
        )

    data = json.loads(output.read_text(encoding="utf-8"))
    return len(data)


def export_via_json2(
    *,
    base_url: str,
    api_key: str,
    database: str | None,
    output: Path,
    lang: str = "pt_BR",
    timeout_seconds: float = 30.0,
) -> int:
    import httpx  # Lazy import so --source odoo-bin stays stdlib-only

    headers = {
        "Authorization": f"Bearer {api_key}",
        "Content-Type": "application/json",
        "User-Agent": "nuvemjr-schema-exporter/1.0",
    }
    if database:
        headers["X-Odoo-Database"] = database

    url_root = base_url.rstrip("/")

    def post_json2(model: str, method: str, payload: dict[str, Any]) -> Any:
        resp = httpx.post(
            f"{url_root}/json/2/{model}/{method}",
            headers=headers,
            json=payload,
            timeout=timeout_seconds,
        )
        if resp.is_error:
            raise RuntimeError(
                f"Odoo JSON-2 {model}.{method} failed ({resp.status_code}): {resp.text[:300]}"
            )
        return resp.json()

    models = post_json2(
        "ir.model",
        "search_read",
        {
            "domain": [["transient", "=", False]],
            "fields": ["model", "name"],
            "limit": 2000,
            "order": "model asc",
            "context": {"lang": lang},
        },
    )
    selected = [m["model"] for m in models if m["model"].startswith(TARGET_PREFIXES)]

    snapshot: dict[str, dict[str, Any]] = {}
    for model_name in selected:
        fields_meta = post_json2(
            model_name,
            "fields_get",
            {"attributes": FIELD_ATTRIBUTES, "context": {"lang": lang}},
        )
        snapshot[model_name] = fields_meta

    output.parent.mkdir(parents=True, exist_ok=True)
    output.write_text(
        json.dumps(snapshot, indent=2, ensure_ascii=False, sort_keys=True, default=str) + "\n",
        encoding="utf-8",
    )
    return len(snapshot)


def parse_args(argv: list[str] | None = None) -> argparse.Namespace:
    parser = argparse.ArgumentParser(
        description="Export Odoo 20.0 schema metadata snapshot for ontology validation."
    )
    parser.add_argument(
        "--source",
        choices=("odoo-bin", "json2"),
        default="odoo-bin",
        help="Metadata source: local odoo-bin shell (default) or JSON-2 HTTP API.",
    )
    parser.add_argument(
        "-d",
        "--database",
        default=os.getenv("ODOO_DB", "nuvemjr-test"),
        help="Target Odoo database name (default: nuvemjr-test).",
    )
    parser.add_argument(
        "-c",
        "--conf",
        type=Path,
        default=REPO_ROOT / "odoo.conf",
        help="Path to odoo.conf (used when --source=odoo-bin).",
    )
    parser.add_argument(
        "--odoo-python",
        default=_default_odoo_python(),
        help="Path to Odoo's Python interpreter (used when --source=odoo-bin).",
    )
    parser.add_argument(
        "--odoo-bin",
        default=_default_odoo_bin(),
        help="Path to odoo-bin executable (used when --source=odoo-bin).",
    )
    parser.add_argument(
        "--url",
        default=os.getenv("ODOO_URL", ""),
        help="Odoo base URL (used when --source=json2; defaults to ODOO_URL env var).",
    )
    parser.add_argument(
        "--api-key",
        default=os.getenv("ODOO_API_KEY", ""),
        help="Odoo ERP-Manager API key (used when --source=json2; defaults to ODOO_API_KEY env var).",
    )
    parser.add_argument(
        "--lang",
        default="pt_BR",
        help="Language context for field strings and selection labels (default: pt_BR).",
    )
    parser.add_argument(
        "-o",
        "--output",
        type=Path,
        default=REPO_ROOT / "ontology" / "snapshots" / "odoo_schema.json",
        help="Output JSON snapshot path.",
    )
    return parser.parse_args(argv)


def main(argv: list[str] | None = None) -> int:
    args = parse_args(argv)

    if args.source == "odoo-bin":
        if not args.conf.is_file():
            sys.stderr.write(f"ERROR: odoo.conf not found at {args.conf}\n")
            return 1
        count = export_via_odoo_bin(
            odoo_python=args.odoo_python,
            odoo_bin=args.odoo_bin,
            conf=args.conf,
            database=args.database,
            output=args.output,
            lang=args.lang,
        )
    else:
        if not args.url or not args.api_key:
            sys.stderr.write("ERROR: --source json2 requires ODOO_URL (--url) and ODOO_API_KEY (--api-key).\n")
            return 1
        count = export_via_json2(
            base_url=args.url,
            api_key=args.api_key,
            database=args.database,
            output=args.output,
            lang=args.lang,
        )

    print(f"Exported {count} models to {args.output}")
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
