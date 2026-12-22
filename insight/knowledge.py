"""Findings: short dated notes under ``knowledge/``, each linked to its evidence.

A note opens with a ``# title``, then ``Date:``, ``Finding:`` (one plain sentence, shown on
the page) and ``Evidence:`` (https URLs or repo paths) lines, then its text. This module
checks that shape and links the notes from the board. It never judges a finding; the
human's rulings stay in ``decisions/`` and unruled proposals in ``proposals/``.
"""

import hashlib
import html
import json
import re
import unicodedata
from datetime import date
from pathlib import Path

from insight import ORGAN_ROOT
from insight.decisions import _evidence_link

URL = "https://github.com/PyAutoLabs/PyAutoInsight/blob/main/knowledge/"
FIELDS = ("Date", "Finding", "Evidence")
_FIELD = re.compile(rf"^({'|'.join(FIELDS)}):[ \t]*(.*?)[ \t]*$", re.M)


def _note(path: Path) -> dict:
    key = path.stem
    if not re.fullmatch(r"[a-z0-9]+(?:-[a-z0-9]+)*", key):
        raise ValueError(f"Finding {key}: file name must be lowercase kebab-case")
    if path.is_symlink():
        raise ValueError(f"Finding {key}: must be a real file, not a link")
    try:
        content = path.read_text(encoding="utf-8")
    except (OSError, UnicodeDecodeError) as exc:
        raise ValueError(f"Finding {key}: cannot be read ({exc})") from exc
    head, _, body = content.partition("\n")
    title = head[2:].strip()
    if not head.startswith("# ") or not title:
        raise ValueError(f"Finding {key}: must open with a # title")
    found = _FIELD.findall(body)
    fields = dict(found)
    if len(found) != len(FIELDS) or not all(fields.get(name) for name in FIELDS):
        raise ValueError(f"Finding {key}: needs exactly one nonempty {', '.join(FIELDS)} line each")
    for name, text in (("title", title), ("Finding", fields["Finding"])):
        # Cc and Cf cover control and bidirectional characters, Zl and Zp line breaks.
        if any(unicodedata.category(c) in ("Cc", "Cf", "Zl", "Zp") for c in text):
            raise ValueError(f"Finding {key}: {name} has a control or invisible character")
    if not re.fullmatch(r"\d{4}-\d{2}-\d{2}", fields["Date"]):
        raise ValueError(f"Finding {key}: Date must be YYYY-MM-DD")
    try:
        date.fromisoformat(fields["Date"])
    except ValueError as exc:
        raise ValueError(f"Finding {key}: Date is not a real day") from exc
    bad = [item for item in fields["Evidence"].split() if not _evidence_link(item)]
    if bad:
        raise ValueError(
            f"Finding {key}: Evidence must be https URLs or repo paths, not {bad[0]!r}"
        )
    if not _FIELD.sub("", body).strip():
        raise ValueError(f"Finding {key}: has no text below its field lines")
    return {
        "id": key,
        "title": title,
        "date": fields["Date"],
        "finding": fields["Finding"],
        "url": f"{URL}{path.name}",
    }


def load(root: Path = ORGAN_ROOT) -> list[dict]:
    """Every valid note, newest first; ``README.md`` is not one. Raises ``ValueError``."""
    folder = Path(root) / "knowledge"
    if folder.is_symlink():
        raise ValueError("Findings: knowledge/ must be a real folder, not a link")
    paths = (p for p in folder.glob("*.md") if p.name != "README.md")
    return sorted((_note(p) for p in paths), key=lambda r: (r["date"], r["id"]), reverse=True)


def marker(rows) -> str:
    digest = hashlib.sha256(json.dumps(rows, sort_keys=True).encode()).hexdigest()
    return f"<!-- findings:{digest} -->"


def render_html(rows=None) -> str:
    """The Findings section; the shared layout turns it into a collapsible block."""
    rows = load() if rows is None else rows
    notes = "".join(
        f'<p data-id="finding"><a href="{html.escape(row["url"], quote=True)}" target="_blank" '
        f'rel="noopener" title="Opens in a new tab">{html.escape(row["title"])}</a> '
        f'<span class="muted">{html.escape(row["date"])}</span><br>'
        f"{html.escape(row['finding'])}</p>"
        for row in rows
    )
    return (
        marker(rows)
        + '<section id="findings"><h2>Findings</h2>'
        + (notes or "<p>No findings recorded yet.</p>")
        + "</section>"
    )


def markdown(rows=None) -> str:
    rows = load() if rows is None else rows
    # HTML anchors also work in GitHub Markdown and safely escape arbitrary titles.
    links = [
        f'- <a href="{html.escape(row["url"], quote=True)}">{html.escape(row["title"])}</a> '
        f"({html.escape(row['date'])}): {html.escape(row['finding'])}"
        for row in rows
    ]
    return "\n".join([marker(rows), "## Findings", "", *(links or ["No findings recorded yet."])])
