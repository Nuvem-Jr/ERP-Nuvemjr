#!/usr/bin/env python3
"""Sincroniza o database Public Roadmap do Notion para docs/roadmap.md."""

from __future__ import annotations

import datetime as dt
import json
import os
import re
import sys
import urllib.error
import urllib.request
from pathlib import Path

DEFAULT_DATABASE_ID = "79c13b772d6483998ceb011335f40af1"
NOTION_PAGE_URL = (
    "https://puffy-nerine-153.notion.site/"
    "Roadmap-Odoo-Community-9b413b772d6483a9b70101e1b974aaf4"
)
NOTION_API_VERSION = "2022-06-28"

STATUS_ORDER = [
    ("Em Teste", "Em Teste"),
    ("Em progesso", "Em Progresso"),
    ("Proxima na Fila", "Próxima na Fila"),
    ("Planejando", "Planejando"),
    ("Considerando", "Considerando"),
    ("Implementado", "Implementado"),
    ("Rejeitado", "Rejeitado"),
]

PRIORITY_RANK = {
    "P1 🔥": 1,
    "P2": 2,
    "P3": 3,
    "P4": 4,
    "P5": 5,
}


def query_database(token: str, database_id: str) -> list[dict]:
    """Consulta todas as páginas do database no Notion com paginação."""
    url = f"https://api.notion.com/v1/databases/{database_id}/query"
    headers = {
        "Authorization": f"Bearer {token}",
        "Notion-Version": NOTION_API_VERSION,
        "Content-Type": "application/json",
    }

    results: list[dict] = []
    start_cursor: str | None = None

    while True:
        payload: dict[str, object] = {"page_size": 100}
        if start_cursor:
            payload["start_cursor"] = start_cursor

        req = urllib.request.Request(
            url,
            data=json.dumps(payload).encode("utf-8"),
            headers=headers,
            method="POST",
        )
        try:
            with urllib.request.urlopen(req, timeout=30) as resp:
                data = json.loads(resp.read().decode("utf-8"))
        except urllib.error.HTTPError as exc:
            body = exc.read().decode("utf-8", errors="replace")
            raise RuntimeError(f"Notion API HTTP {exc.code}: {body}") from exc

        results.extend(data.get("results", []))
        if not data.get("has_more"):
            break
        start_cursor = data.get("next_cursor")

    return results


def _plain_text(items: list[dict] | None) -> str:
    return "".join(part.get("plain_text", "") for part in (items or [])).strip()


def _format_date(date_obj: dict | None) -> tuple[str, str]:
    """Retorna (texto_formatado, chave_ordenacao)."""
    if not date_obj or not date_obj.get("start"):
        return "—", "9999-99-99"

    def fmt(iso_val: str) -> str:
        date_part = iso_val[:10]
        try:
            parsed = dt.date.fromisoformat(date_part)
            return parsed.strftime("%d/%m/%Y")
        except ValueError:
            return date_part

    start = date_obj["start"]
    end = date_obj.get("end")
    if end:
        return f"{fmt(start)} → {fmt(end)}", start[:10]
    return fmt(start), start[:10]


def _cell(value: str) -> str:
    cleaned = re.sub(r"\s+", " ", (value or "").strip())
    return cleaned.replace("|", "\\|") if cleaned else "—"


def parse_row(page: dict) -> dict:
    props = page.get("properties", {})

    title = _plain_text(props.get("Projeto", {}).get("title"))
    details = _plain_text(props.get("Detalhes", {}).get("rich_text"))
    date_display, date_sort = _format_date(props.get("Data alvo", {}).get("date"))

    modules = [
        opt.get("name", "")
        for opt in props.get("Módulo ou Diretoria", {}).get("multi_select", [])
        if opt.get("name")
    ]
    modules_str = ", ".join(modules) if modules else "—"

    priority = (props.get("Prioridade", {}).get("select") or {}).get("name", "") or "—"
    status = (props.get("Status", {}).get("status") or {}).get("name", "") or "Considerando"

    ticket_prop = props.get("Tipo de Ticket ") or props.get("Tipo de Ticket") or {}
    ticket_type = (ticket_prop.get("select") or {}).get("name", "") or "—"

    return {
        "title": title or "(Sem título)",
        "date_display": date_display,
        "date_sort": date_sort,
        "details": details or "—",
        "modules": modules_str,
        "priority": priority,
        "status": status,
        "ticket_type": ticket_type,
    }


def render_markdown(rows: list[dict], sync_date: str) -> str:
    phases = [r for r in rows if r["ticket_type"] == "Fase"]
    items = [r for r in rows if r["ticket_type"] != "Fase"]

    phases.sort(key=lambda r: (r["date_sort"], r["title"]))

    lines: list[str] = [
        "# Roadmap do ERP Nuvem Jr.",
        "",
        f"> Fonte: [Notion: Roadmap Odoo Community]({NOTION_PAGE_URL})  ",
        f"> Última sincronização automática: **{sync_date}**",
        "",
        "Esta página é sincronizada automaticamente a cada hora com o banco `Public Roadmap` no Notion.",
        "Para reportar um bug ou sugerir uma funcionalidade, use os formulários em [Chamados e governança](diretoria/chamados-e-governanca.md).",
        "",
        "---",
        "",
        "## Fases do Projeto",
        "",
        "| Fase | Período | Status |",
        "| --- | --- | --- |",
    ]

    status_label_map = dict(STATUS_ORDER)
    for ph in phases:
        st_label = status_label_map.get(ph["status"], ph["status"])
        lines.append(
            f"| **{_cell(ph['title'])}** | {_cell(ph['date_display'])} | {_cell(st_label)} |"
        )

    grouped: dict[str, list[dict]] = {}
    for item in items:
        grouped.setdefault(item["status"], []).append(item)

    known_keys = [k for k, _ in STATUS_ORDER]
    extra_keys = [k for k in grouped if k not in known_keys]
    sections = list(STATUS_ORDER) + [(k, k) for k in sorted(extra_keys)]

    for raw_status, heading in sections:
        group = grouped.get(raw_status, [])
        if not group:
            continue

        group.sort(
            key=lambda r: (
                PRIORITY_RANK.get(r["priority"], 99),
                r["date_sort"],
                r["title"].lower(),
            )
        )

        lines.extend(["", "---", "", f"## {heading}", ""])
        if raw_status == "Rejeitado":
            lines.extend(
                [
                    "| Item | Data | Módulo / Diretoria | Prioridade | Motivo da Rejeição |",
                    "| --- | --- | --- | --- | --- |",
                ]
            )
            for r in group:
                lines.append(
                    f"| {_cell(r['title'])} | {_cell(r['date_display'])} | "
                    f"{_cell(r['modules'])} | {_cell(r['priority'])} | {_cell(r['details'])} |"
                )
        else:
            lines.extend(
                [
                    "| Item | Data alvo | Módulo / Diretoria | Prioridade | Tipo | Detalhes |",
                    "| --- | --- | --- | --- | --- | --- |",
                ]
            )
            for r in group:
                lines.append(
                    f"| {_cell(r['title'])} | {_cell(r['date_display'])} | "
                    f"{_cell(r['modules'])} | {_cell(r['priority'])} | "
                    f"{_cell(r['ticket_type'])} | {_cell(r['details'])} |"
                )

    lines.append("")
    return "\n".join(lines)


def _strip_sync_line(content: str) -> str:
    return re.sub(
        r"^> Última sincronização.*$", "", content, flags=re.MULTILINE
    ).strip()


def main() -> int:
    token = os.environ.get("NOTION_TOKEN", "").strip()
    if not token:
        print("ERRO: variável de ambiente NOTION_TOKEN não definida.", file=sys.stderr)
        return 1

    database_id = os.environ.get("NOTION_DATABASE_ID", DEFAULT_DATABASE_ID).strip()
    repo_root = Path(__file__).resolve().parent.parent
    output_path = repo_root / "docs" / "roadmap.md"
    output_path.parent.mkdir(parents=True, exist_ok=True)

    pages = query_database(token, database_id)
    rows = [parse_row(p) for p in pages]

    br_tz = dt.timezone(dt.timedelta(hours=-3))
    now_br = dt.datetime.now(br_tz).strftime("%d/%m/%Y %H:%M (BRT)")
    rendered = render_markdown(rows, now_br)

    if output_path.exists():
        existing = output_path.read_text(encoding="utf-8")
        if _strip_sync_line(existing) == _strip_sync_line(rendered):
            print("Nenhuma alteração detectada no Notion; docs/roadmap.md mantido.")
            return 0

    output_path.write_text(rendered, encoding="utf-8", newline="\n")
    print(f"docs/roadmap.md atualizado ({len(rows)} itens sincronizados).")
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
