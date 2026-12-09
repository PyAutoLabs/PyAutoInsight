"""Reproducible inference evidence view, separate from scientific conclusions."""

from __future__ import annotations

import hashlib
import html
import json
import re
from datetime import UTC, datetime
from pathlib import Path

from insight import ORGAN_ROOT, campaigns, candidates, decisions, results, summary
from insight.theme import CSS, JS, theme

PAGES_URL = "https://pyautolabs.github.io/PyAutoInsight/"
REPO_URL = "https://github.com/PyAutoLabs/PyAutoInsight"
MARKER = re.compile(r"<!-- insight:instance name=(\S+) receipt=(\S+) outcome=(\S+) shown=(\S+) -->")


def _now():
    return datetime.now(UTC).strftime("%Y-%m-%dT%H:%M:%SZ")


def records(s):
    return (s.doc or {}).get("records", [])


def comparisons(s):
    return (s.doc or {}).get("comparisons", [])


def integrity(s):
    if s.source == "local":
        return f"local checkout {s.commit or 'unknown'} ({'dirty' if s.dirty else 'clean' if s.dirty is False else 'unknown state'})"
    return f"cached · latest fetch {s.outcome}" if s.cached else s.outcome


def freshness(s, now=None):
    d = s.doc or {}
    ev = d.get("evidence_updated_at")
    vu = d.get("valid_until")
    if vu:
        expired = now is not None and summary.parse_utc(now) > summary.parse_utc(vu)
        return f"{'stale' if expired else 'valid'} · deadline {vu}"
    return f"freshness policy unspecified · evidence {ev or 'time unknown'}"


def qualification(s):
    if not records(s):
        return "no measurements"
    return f"{summary.qualified_records(s.doc)}/{len(records(s))} accepted by producer"


def counts(views):
    return [
        ("Projects", len(views)),
        ("Records", sum(len(records(s)) for s in views)),
        ("Comparisons", sum(len(comparisons(s)) for s in views)),
        ("Cached", sum(s.cached for s in views)),
        ("Failed", sum(s.failed and not s.cached for s in views)),
    ]


def marker(s):
    return f"<!-- insight:instance name={s.instance.instance} receipt={s.attempt_commit or 'none'} outcome={s.outcome} shown={s.commit or 'none'} -->"


def markers(text):
    return {n: {"receipt": r, "outcome": o, "shown": s} for n, r, o, s in MARKER.findall(text)}


def input_marker(views, data):
    body = [
        {
            "instance": vars(s.instance),
            "outcome": s.outcome,
            "source": s.source,
            # A v3 index's sha256 digests pin every shard's records.
            "doc": summary.index_of(s.doc),
            "migrating": s.migrating,
            "commit": s.commit,
            "fetched_at": s.fetched_at,
            "errors": s.errors,
            "cached": s.cached,
            "attempt_commit": s.attempt_commit,
            "attempt_at": s.attempt_at,
            "dirty": s.dirty,
            "source_branch": s.source_branch,
        }
        for s in views
    ]
    return (
        "<!-- insight-inputs:"
        + hashlib.sha256(
            json.dumps([body, data, candidates.load()], sort_keys=True).encode()
        ).hexdigest()
        + " -->"
    )


def e(v):
    return html.escape("unknown" if v is None else str(v), quote=True)


def md(v):
    return e(v).replace("|", "\\|").replace("\n", " ")


def status_html(s, now=None):
    """One instance's capture status: integrity, freshness, qualification and warnings."""
    inst = s.instance
    d = s.doc or {}
    fresh = freshness(s, now)
    fresh = fresh if fresh.startswith("freshness") else "freshness " + fresh
    parts = [
        marker(s),
        f'<p class="instance-status" id="{e(inst.instance)}"><b>{e(results.project_label(s))}</b> '
        f"({e(inst.repo)}): integrity {e(integrity(s))} · {e(fresh)} · "
        f"{e(qualification(s))}"
        + (
            f' · <a href="{e(inst.dashboard_url)}">Project dashboard</a> · '
            f'<a href="{REPO_URL}/blob/main/receipts/{e(inst.instance)}.json">Ingest receipt</a>'
            if d
            else ""
        )
        + "</p>",
    ]
    return "".join(parts) + warnings_html(s, now)


def warnings_html(s, now=None):
    """Actionable qualifications, shown on the board and on every detail page."""
    out = []
    if s.errors:
        out.append(
            "Latest refresh failed"
            + (". Showing cached evidence" if s.cached else "")
            + ": "
            + "; ".join(s.errors)
        )
    if s.cached:
        out.append(
            "Cached evidence: original capture and evidence times retained. This refresh has "
            "not made the evidence newer"
        )
    if s.source == "local":
        out.append(
            f"Local preview, not a published capture. No receipt written. Dirty checkout: {s.dirty}"
        )
    if s.migrating:
        out.append(s.migrating)
    if s.doc and freshness(s, now).startswith("stale"):
        out.append(f"{s.instance.repo} evidence is past its declared freshness deadline")
    if s.doc is not None and not records(s):
        out.append("No measurements. An empty feed does not mean scientific success")
    return "".join('<p class="warn">' + e(message) + ".</p>" for message in out)


def _captured_at(views):
    """Oldest successful observation of displayed inputs; failed or missing inputs stay unknown.

    Capture time is separate from producer evidence and content-only state.updated.
    """
    if not views or any(v.outcome != "ok" or not v.refreshed_at for v in views):
        return None
    times = [summary.parse_utc(v.refreshed_at) for v in views]
    return min(times) if all(times) else None


def render_html(views, now=None, campaign_data=None):
    data = campaign_data if campaign_data is not None else campaigns.load()
    shared = theme()
    browser_css, browser_js = results.assets()
    return shared.section_layout(
        '<!doctype html><html lang="en"><head><meta charset="utf-8"><meta name="viewport" content="width=device-width,initial-scale=1">'
        "<title>PyAutoInsight dashboard</title><style>"
        + shared.css("insight")
        + CSS
        + browser_css
        + "</style></head><body>"
        + shared.hero(
            "insight",
            "Inference dashboard",
            navigation=[
                {"href": "#campaigns", "label": "Active campaigns"},
                {"href": "#evidence", "label": "Inference Results"},
                {"href": "#decision-history", "label": "Decision History"},
                {"href": "#sampler-candidates", "label": "Sampler candidates"},
            ],
        )
        + '<main><p id="setup-route-status" role="status"></p><div id="inference-home">'
        + input_marker(views, data)
        + campaigns.render_html(
            data,
            refreshed_at=_captured_at(views),
            work_links=[
                {"label": "PyAutoInsight", "href": REPO_URL},
                *({"label": v.instance.repo, "href": v.instance.github_url} for v in views),
            ],
        )
        + "".join(status_html(s, now) for s in views)
        + results.table_html(views)
        + decisions.render_html()
        + candidates.render(candidates.load())
        + '</div><div id="inference-pages" hidden>'
        + results.detail_pages(views, lambda s: warnings_html(s, now))
        + "</div>"
        + shared.boards_footer(
            shared.board_links(PAGES_URL.rstrip("/").rsplit("/", 1)[0], "insight"), "insight"
        )
        + "</main><script>"
        + shared.JS
        + JS
        + browser_js
        + "</script></body></html>\n"
    )


def render_markdown(views, now=None, campaign_data=None):
    data = campaign_data if campaign_data is not None else campaigns.load()
    out = [
        "# PyAutoInsight — inference control room",
        "",
        input_marker(views, data),
        "",
        "| Where | Count |",
        "|---|---:|",
    ]
    out += [f"| [{label}](#evidence) | {n} |" for label, n in counts(views)]
    out += ["", campaigns.markdown(data)]
    for s in views:
        out += [
            "",
            marker(s),
            f"### {s.instance.repo}",
            f"Integrity: {integrity(s)}. Freshness: {freshness(s, now)}. Qualification: {qualification(s)}.",
            f"Capture source branch: {s.source_branch}; revision: {s.commit}; fetched {s.fetched_at}; latest attempt {s.attempt_at}.",
            *s.errors,
        ]
        if s.cached:
            out.append("Cached: original evidence and capture times retained.")
        if s.migrating:
            out.append(s.migrating[0].upper() + s.migrating[1:] + ".")
        if s.doc is not None and not records(s):
            out.append("No measurements. An empty feed does not mean scientific success.")
    out += ["", "### Comparison problems", "", *results.markdown(views), ""]
    out += ["", decisions.markdown()]
    out += [
        "## Sampler candidates",
        "",
        f"[Browse candidates and copy investigation prompts]({PAGES_URL}#sampler-candidates)",
        "",
    ]
    for candidate in candidates.load():
        out.append(
            f"- [{md(candidate['name'])}]({candidate['paper_url']}): {md(candidate['integration_status'])}. {md(candidate['benchmark_status'])}."
        )
    return "\n".join(out) + "\n"


def render_state(views, updated=None, now=None):
    items = []
    for s in views:
        severity = (
            "red"
            if s.failed and not s.cached
            else "yellow"
            if s.cached or not records(s) or summary.qualified_records(s.doc) < len(records(s))
            else "info"
        )
        if (
            s.doc
            and s.doc.get("valid_until")
            and summary.parse_utc(now or _now()) > summary.parse_utc(s.doc["valid_until"])
        ):
            severity = "yellow" if severity != "red" else severity
        items.append(
            {
                "id": f"insight:{s.instance.instance}",
                "severity": severity,
                "text": f"{s.instance.instance}: {integrity(s)} · {len(records(s))} records · {qualification(s)} · {freshness(s, now)}",
                "url": PAGES_URL + "#" + s.instance.instance,
                "prompt": None,
            }
        )
    status = (
        "red"
        if any(i["severity"] == "red" for i in items)
        else "yellow"
        if not items or any(i["severity"] == "yellow" for i in items)
        else "green"
    )
    return {
        "schema_version": 1,
        "organ": "insight",
        "repo": "PyAutoInsight",
        "status": status,
        "headline": f"{len(views)} projects · {sum(len(records(s)) for s in views)} records · {sum(s.cached for s in views)} cached",
        "updated": updated or _now(),
        "pages_url": PAGES_URL,
        "items": items,
    }


def render_badge(views, state=None):
    state = state or render_state(views)
    return {
        "schemaVersion": 1,
        "label": "insight",
        "message": state["headline"],
        "color": {"red": "red", "yellow": "yellow", "green": "brightgreen"}[state["status"]],
    }


def write(views, out_dir=ORGAN_ROOT, updated=None, now=None):
    root = Path(out_dir)
    root.mkdir(parents=True, exist_ok=True)
    state = render_state(views, updated, now)
    try:
        prior = json.loads((root / "state.json").read_text())
    except (OSError, ValueError):
        prior = {}
    if updated is None and {k: v for k, v in prior.items() if k != "updated"} == {
        k: v for k, v in state.items() if k != "updated"
    }:
        state["updated"] = prior["updated"]
    files = {
        "dashboard.md": render_markdown(views, now),
        "dashboard.html": render_html(views, now),
        "state.json": json.dumps(state, indent=2) + "\n",
        "badge.json": json.dumps(render_badge(views, state), indent=2) + "\n",
    }
    for name, body in files.items():
        (root / name).write_text(body)
    return [root / name for name in files]
