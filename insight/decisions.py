"""Flat links to human-authored campaign decisions; never infer conclusions.

An entry has exactly ``id``, ``title``, ``date`` and ``url``, or adds ``kind: verdict``
and its ``campaign`` id: the human's ruling on a campaign result. A verdict is indexed
only after the human rules, dated the day they ruled; its record must hold the ruling
in their words and its source. Until then the agent's proposal lives unindexed under
``proposals/`` (see :func:`proposals`). Insight checks shapes only and never drafts or
judges a verdict; it has no ``designation`` kind.
"""

import hashlib
import html
import json
import re
from datetime import date
from pathlib import Path
from urllib.parse import urlsplit

import yaml

from insight import ORGAN_ROOT

REPO = "PyAutoInsight"
BASE_FIELDS = {"id", "title", "date", "url"}
VERDICT_FIELDS = BASE_FIELDS | {"kind", "campaign"}
PROPOSERS = {"profiling-conductor", "samplers-faculty", "protocol"}


_EVIDENCE_PATH = re.compile(r"[A-Za-z0-9_.-]+(?:/[A-Za-z0-9_.@-]+)+(?:#L\d+(?:-L\d+)?)?")
_PROPOSAL_FIELD = re.compile(r"^(Campaign|Proposer|Evidence|Verdict):")


def _evidence_link(item: str) -> bool:
    """An https URL with a host, or a repo path (no scheme, no ``..`` segment)."""
    try:
        url = urlsplit(item)
    except ValueError:
        return False
    if url.scheme:
        return url.scheme == "https" and bool(url.netloc)
    return bool(_EVIDENCE_PATH.fullmatch(item)) and ".." not in item.split("#")[0].split("/")


def _campaign_ids(root: Path) -> set[str]:
    try:
        ledger = yaml.safe_load((Path(root) / "campaigns.yaml").read_text())
        return {c["id"] for c in ledger["campaigns"]}
    except (OSError, yaml.YAMLError, KeyError, TypeError) as exc:
        raise ValueError(f"Campaign ledger unreadable for verdicts: {exc}") from exc


def _section(content: str, heading: str) -> str:
    """The text under one ``## heading`` up to the next ``## `` heading."""
    match = re.search(rf"^## {re.escape(heading)}[ \t]*\n(.*?)(?=^## |\Z)", content, re.M | re.S)
    return match[1].strip() if match else ""


def _verdict_record(key: str, content: str) -> None:
    """A verdict's own page must record the human's ruling and where it was given."""
    source = re.search(r"^Decision source: *(.*)$", content, re.M)
    if "\nKind: verdict\n" not in content or not (source and source[1].strip()):
        raise ValueError(f"Verdict {key}: record needs Kind: verdict and a Decision source line")
    if not _section(content, "Ruling"):
        raise ValueError(f"Verdict {key}: record has no ## Ruling in the human's words")


def load(root: Path = ORGAN_ROOT) -> list[dict]:
    """Validate the index and locally owned records; remote records stay links."""
    try:
        document = yaml.safe_load((root / "decisions.yaml").read_text())
    except (OSError, yaml.YAMLError) as exc:
        raise ValueError(f"Decision history: {exc}") from exc
    if (
        not isinstance(document, dict)
        or set(document) != {"decisions"}
        or not isinstance(document["decisions"], list)
    ):
        raise ValueError("Decision history requires a decisions list")
    seen = set()
    rows = []
    for row in document["decisions"]:
        if not isinstance(row, dict) or set(row) not in (BASE_FIELDS, VERDICT_FIELDS):
            raise ValueError(
                "Decision requires exactly id, title, date and url (plus kind and campaign for a verdict)"
            )
        kind = row.get("kind")
        if kind is not None and kind != "verdict":
            raise ValueError("Decision kind must be verdict")
        if any(
            not isinstance(v, str) or not v.strip() or any(ord(c) < 32 for c in v)
            for v in row.values()
        ):
            raise ValueError("Decision fields must be nonempty single-line strings; quote dates")
        key = row["id"]
        if not re.fullmatch(r"[a-z0-9]+(?:-[a-z0-9]+)*", key) or key in seen:
            raise ValueError(f"Invalid or duplicate decision id: {key}")
        seen.add(key)
        if not re.fullmatch(r"\d{4}-\d{2}-\d{2}", row["date"]):
            raise ValueError("Decision date must be YYYY-MM-DD")
        date.fromisoformat(row["date"])
        url = urlsplit(row["url"])
        match = re.fullmatch(
            r"/PyAutoLabs/(PyAutoPulse|PyAutoInsight)/blob/main/decisions/([a-z0-9-]+)\.md",
            url.path,
        )
        if (
            url.scheme != "https"
            or url.netloc != "github.com"
            or url.query
            or url.fragment
            or not match
            or match[2] != key
        ):
            raise ValueError(
                "Decision URL must link to its canonical GitHub decisions/<id>.md record"
            )
        if kind == "verdict" and match[1] != REPO:
            raise ValueError(
                f"Decision {key}: a kind: verdict entry must link to its {REPO} record; "
                "a cross-link to the other organ's verdict is a plain entry without kind"
            )
        if match[1] == REPO:
            path = root / "decisions" / f"{key}.md"
            if not path.is_file():
                raise ValueError(f"Missing decision record: {path}")
            content = path.read_text()
            if (
                not content.startswith(f"# {row['title']}\n")
                or f"Date: {row['date']}\n" not in content
            ):
                raise ValueError(f"Decision title/date differ from index: {key}")
            if kind == "verdict":
                _verdict_record(key, content)
                if row["campaign"] not in _campaign_ids(root):
                    raise ValueError(f"Verdict {key}: unknown campaign {row['campaign']}")
        if kind == "verdict" and not re.fullmatch(r"[a-z0-9][a-z0-9_-]*", row["campaign"]):
            raise ValueError(f"Verdict {key}: campaign must be a campaign id")
        rows.append(dict(row))
    return sorted(rows, key=lambda row: (row["date"], row["id"]), reverse=True)


def proposals(root: Path = ORGAN_ROOT) -> list[dict]:
    """Shape-check unindexed verdict proposals under ``proposals/``.

    A proposal is an agent's draft, not a decision: it never enters ``decisions.yaml``.
    Each ``proposals/<id>.md`` opens with a ``# title``, names its ``Campaign:``,
    ``Proposer:`` and ``Evidence:`` (https URLs or repo paths) and then gives its reasoning.
    """
    folder = Path(root) / "proposals"
    if not folder.is_dir():
        return []
    campaigns = _campaign_ids(root)
    rows = []
    for path in sorted(folder.glob("*.md")):
        if path.name == "README.md":
            continue
        key = path.stem
        if not re.fullmatch(r"[a-z0-9]+(?:-[a-z0-9]+)*", key):
            raise ValueError(f"Invalid proposal id: {key}")
        content = path.read_text()
        fields = dict(re.findall(r"^(Campaign|Proposer|Evidence): *(.*?) *$", content, re.M))
        if not content.startswith("# ") or not content.split("\n", 1)[0][2:].strip():
            raise ValueError(f"Proposal {key}: must open with a # title")
        if fields.get("Campaign") not in campaigns:
            raise ValueError(f"Proposal {key}: Campaign must name a campaign in campaigns.yaml")
        if fields.get("Proposer") not in PROPOSERS:
            raise ValueError(f"Proposal {key}: Proposer must be one of {sorted(PROPOSERS)}")
        if not fields.get("Evidence"):
            raise ValueError(f"Proposal {key}: Evidence line is empty or missing")
        bad = [e for e in re.split(r"[,\s]+", fields["Evidence"]) if e and not _evidence_link(e)]
        if bad:
            raise ValueError(
                f"Proposal {key}: Evidence must be https URLs or repo paths, not {bad[0]!r}"
            )
        reasoning = [
            line
            for line in content.split("\n")[1:]
            if line.strip() and not _PROPOSAL_FIELD.match(line)
        ]
        if not reasoning:
            raise ValueError(f"Proposal {key}: no reasoning beyond the title and field lines")
        rows.append({"id": key, "campaign": fields["Campaign"], "proposer": fields["Proposer"]})
    return rows


def marker(rows):
    digest = hashlib.sha256(json.dumps(rows, sort_keys=True).encode()).hexdigest()
    return f"<!-- decision-history:{digest} -->"


def render_html(rows=None):
    rows = load() if rows is None else rows
    links = "".join(
        f'<a class="model-choice" href="{html.escape(row["url"], quote=True)}" target="_blank" rel="noopener" title="Opens in a new tab">'
        f"{html.escape(row['title'])}</a>"
        for row in rows
    )
    return (
        marker(rows)
        + '<section id="decision-history"><h2>Decision History</h2>'
        + (links or "<p>No decisions recorded yet.</p>")
        + "</section>"
    )


def markdown(rows=None):
    rows = load() if rows is None else rows
    # HTML anchors also work in GitHub Markdown and safely escape arbitrary titles.
    links = [
        f'- <a href="{html.escape(row["url"], quote=True)}">{html.escape(row["title"])}</a>'
        for row in rows
    ]
    return "\n".join(
        [marker(rows), "## Decision History", "", *(links or ["No decisions recorded yet."]), ""]
    )
