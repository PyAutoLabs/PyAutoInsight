"""The Inference Results table: one row group per comparison problem, across instances.

A comparison problem is one model on one dataset under one identity: for a protocol
feed (autofit_inference, inference-summary@3) the current protocol version × dataset
class × backend; for a setup feed (autolens_inference, inference-summary@2) the
setup × model hash × dataset hash, tabled only when at least two samplers ran it.
SLaM stage records and SLaM pipeline parents are never tabled; they stay in the
snapshots. Runs of one sampler variant (sampler, settings, hardware) are aggregated
across seeds by their median.

Within a problem the table shows the Nautilus baseline and the fastest non-Nautilus
variant with an accepted answer, and bolds the faster of the two when it is
accepted. Acceptance is the producer's ruling when it made one; otherwise a run's
largest truth offset below 3 sigma counts as accepted, and a run with neither stays
``unknown`` and is never eligible. A variant is eligible when at least half its runs
are accepted (the autofit_inference catalogue's >= 50 % convention). Every variant,
with its per-seed breakdown, is on the problem's detail page
(``?view=problem&instance=&problem=``). The board embeds no record JSON.
"""

from __future__ import annotations

import hashlib
import html
import math
import re
import statistics
from urllib.parse import quote, urlencode

from insight import ORGAN_ROOT, summary

BASELINE = "nautilus"
TRUTH_SIGMA = 3.0
PER_RUN_LIMIT = 30  # variants with more runs get a per-data-seed summary instead
# Wall-time bars show the slowdown against the fastest comparable value: log scale
# from 1x (a short stub) to RATIO_CAP x (full track); green under 2x, yellow under
# RATIO_CAP x, red at RATIO_CAP x or slower.
BAR_FLOOR = 6.0  # % of the track a 1x (fastest) bar fills
RATIO_CAP = 10.0
RATIO_WARN = 2.0
# Problem attributes: each is a filter and a data-* attribute on the problem's rows.
# The project is not a filter: each project has its own collapsible section.
FILTERS = (
    ("dataset", "Dataset"),
    ("model", "Model"),
    ("instrument", "Instrument"),
)
# Categorical columns hidden while every visible row shares one value.
FOLDABLE = (
    ("dataset", "Dataset", "{} dataset"),
    ("model", "Model", "{} model"),
    ("instrument", "Instrument", "{} instrument"),
    ("hardware", "Hardware", "{} hardware"),
)
UNITS = {"Likelihood evals": "evals", "Wall time": "h", "s/eval": "s / eval", "Runs": "seeds"}
PROJECTS = {"autolens_inference": "PyAutoLens", "autofit_inference": "PyAutoFit"}


def e(value) -> str:
    return html.escape("—" if value is None else str(value), quote=True)


def _num(value) -> bool:
    return isinstance(value, int | float) and not isinstance(value, bool) and value == value


def _median(values):
    values = [v for v in values if _num(v)]
    return statistics.median(values) if values else None


def project_label(snapshot) -> str:
    return PROJECTS.get(snapshot.instance.repo, snapshot.instance.repo)


def project_slug(label: str) -> str:
    """PyAutoPulse's section slug: ``PyAutoLens`` -> ``pyautolens``."""
    return re.sub(r"[^a-z0-9]+", "-", label.lower()).strip("-")


def section_id(label: str) -> str:
    return f"results-{project_slug(label)}"


# ------------------------------------------------------------- record fields ---


def likelihood_evals(r):
    """``work.likelihood_evaluations``, else ``diagnostics.values.likelihood_evals``."""
    value = (r.get("work") or {}).get("likelihood_evaluations")
    if _num(value):
        return value
    value = ((r.get("diagnostics") or {}).get("values") or {}).get("likelihood_evals")
    return value if _num(value) else None


def wall_s(r):
    value = (r.get("timings") or {}).get("total_s")
    return value if _num(value) else None


def truth_offset(r):
    """The largest |truth offset| in sigma the producer recorded, or None."""
    value = ((r.get("diagnostics") or {}).get("values") or {}).get("truth_delta_sigma")
    if isinstance(value, dict):
        values = [abs(v) for v in value.values() if _num(v)]
        return max(values) if values else None
    return abs(value) if _num(value) else None


def log_evidence(r):
    value = ((r.get("diagnostics") or {}).get("values") or {}).get("log_evidence")
    return value if _num(value) else None


def completed(r) -> bool:
    return str((r.get("execution") or {}).get("status")).startswith("complete")


def acceptance(r) -> str:
    """``accepted`` / ``rejected`` / ``failed`` / ``unknown`` for one run."""
    ruling = (r.get("scientific") or {}).get("acceptance")
    if ruling in ("accepted", "rejected"):
        return ruling
    if not completed(r):
        return "failed"
    offset = truth_offset(r)
    if offset is None:
        return "unknown"
    return "accepted" if offset < TRUTH_SIGMA else "rejected"


def staged(r) -> bool:
    """SLaM stage records and SLaM pipeline parents: kept in snapshots, never tabled."""
    return bool(r.get("stage")) or str(r.get("pipeline") or "").startswith("slam")


def protocol(r):
    return (r.get("scientific") or {}).get("protocol_id")


def current_protocols(records) -> set[str]:
    """The newest version of every protocol family the records name."""
    newest: dict[str, tuple[int, str]] = {}
    for r in records:
        pid = protocol(r)
        if not isinstance(pid, str):
            continue
        family, _, version = pid.rpartition("@")
        rank = int(version) if version.isdigit() else -1
        if family not in newest or rank > newest[family][0]:
            newest[family] = (rank, pid)
    return {pid for _, pid in newest.values()}


def settings(r) -> str:
    """The sampler's settings name: the producer's, else the evidence path segment."""
    name = (r.get("configuration") or {}).get("settings_name")
    if isinstance(name, str) and name:
        return name
    sampler = str(r.get("sampler") or "")
    for path in [*(r.get("evidence_paths") or []), r.get("id") or ""]:
        m = re.search(r"/samplers/[^/]+/([^/]+)/", str(path))
        if m:
            seg = m.group(1)
            if seg == sampler:
                return "default"
            return seg.removeprefix(sampler + "_")
    return "default"


def hardware(r) -> str:
    host = r.get("host_class") or (r.get("configuration") or {}).get("where") or "unknown host"
    return f"{host} · {r.get('backend') or 'unknown backend'}"


def sampler_label(sampler, setting) -> str:
    return sampler if setting == "default" else f"{sampler} · {setting}"


# ---------------------------------------------------------------- problems ---


class Variant:
    """One sampler × settings × hardware on one problem, aggregated across seeds."""

    def __init__(self, sampler, setting, hw, runs):
        self.sampler, self.setting, self.hardware, self.runs = sampler, setting, hw, runs
        self.label = sampler_label(sampler, setting)
        self.wall = _median(wall_s(r) for r in runs)
        self.evals = _median(likelihood_evals(r) for r in runs)
        self.per_eval = _median(
            wall_s(r) / likelihood_evals(r)
            for r in runs
            if wall_s(r) is not None and likelihood_evals(r)
        )
        self.offset = _median(truth_offset(r) for r in runs)
        self.log_z = _median(log_evidence(r) for r in runs)
        states = [acceptance(r) for r in runs]
        self.accepted = states.count("accepted")
        self.unknown = states.count("unknown")
        self.eligible = self.accepted > 0 and 2 * self.accepted >= len(runs)
        self.completed = sum(completed(r) for r in runs)

    @property
    def accepted_text(self) -> str:
        if self.unknown == len(self.runs):
            return "unknown"
        return f"{self.accepted}/{len(self.runs)}"

    @property
    def accuracy_text(self) -> str:
        return accuracy(self.offset, self.log_z)

    def speed(self):
        return self.wall if self.wall is not None else float("inf")


def accuracy(offset, log_z) -> str:
    if offset is not None:
        return f"{offset:.2f}σ max offset"
    if log_z is not None:
        return f"ln Z {log_z:,.2f}"
    return "—"


class Problem:
    def __init__(self, snapshot, pid, label, fields, records, setup_id=None):
        self.snapshot, self.id, self.label, self.fields = snapshot, pid, label, fields
        self.setup_id = setup_id
        self.records = records
        groups: dict[tuple, list] = {}
        for r in records:
            key = (str(r.get("sampler") or "unknown"), settings(r), hardware(r))
            groups.setdefault(key, []).append(r)
        self.variants = sorted(
            (Variant(*key, runs) for key, runs in groups.items()),
            key=lambda v: (v.speed(), v.label, v.hardware),
        )
        nautilus = [v for v in self.variants if v.sampler == BASELINE]
        eligible = [v for v in nautilus if v.eligible]
        self.baseline = (
            min(eligible, key=Variant.speed)
            if eligible
            else max(nautilus, key=lambda v: (v.completed, -v.speed()))
            if nautilus
            else None
        )
        others = [v for v in self.variants if v.sampler != BASELINE and v.eligible]
        self.alternative = min(others, key=Variant.speed) if others else None
        shown = [v for v in (self.baseline, self.alternative) if v is not None]
        accepted = [v for v in shown if v.eligible]
        self.best = min(accepted, key=Variant.speed) if accepted else None
        self.shown = sorted(shown, key=lambda v: v is not self.baseline)

    @property
    def instance(self) -> str:
        return self.snapshot.instance.instance

    @property
    def samplers(self) -> set[str]:
        return {v.sampler for v in self.variants}


def _short(value) -> str:
    return hashlib.sha256(str(value).encode()).hexdigest()[:8]


def problems(snapshot):
    """``(problems, coverage notes)`` for one captured feed."""
    doc = snapshot.doc or {}
    records = [r for r in doc.get("records") or [] if isinstance(r, dict)]
    setups = {s.get("id"): s for s in doc.get("setups") or [] if isinstance(s, dict)}
    current = current_protocols(records)
    groups: dict[tuple, list] = {}
    hidden = {"staged": 0, "archived": 0, "protocol": 0}
    setup_samplers: dict[str, set] = {}
    for r in records:
        if r.get("archived"):
            hidden["archived"] += 1
            continue
        if staged(r):
            hidden["staged"] += 1
            if r.get("setup_id"):
                setup_samplers.setdefault(r["setup_id"], set()).add(r.get("sampler"))
            continue
        pid = protocol(r)
        dataset = r.get("dataset") or {}
        if pid:
            if pid not in current:
                hidden["protocol"] += 1
                continue
            key = ("protocol", pid, dataset.get("class"), r.get("backend"))
        else:
            setup = r.get("setup_id") or dataset.get("class") or "unmapped"
            setup_samplers.setdefault(setup, set()).add(r.get("sampler"))
            key = ("setup", setup, r.get("model"), dataset.get("id"))
        groups.setdefault(key, []).append(r)
    out = []
    per_setup: dict[str, int] = {}
    for key in groups:
        if key[0] == "setup":
            per_setup[key[1]] = per_setup.get(key[1], 0) + 1
    project = project_label(snapshot)
    for key, rows in groups.items():
        if len({r.get("sampler") for r in rows}) < 2:
            continue
        if key[0] == "protocol":
            _, pid, dclass, backend = key
            model = next((r.get("model") for r in rows if r.get("model")), None)
            fields = {
                "project": project,
                "dataset": dclass,
                "model": model,
                "instrument": None,
            }
            out.append(
                Problem(
                    snapshot,
                    f"{pid}/{dclass}/{backend}",
                    f"{dclass} · {backend} ({pid})",
                    fields,
                    rows,
                )
            )
        else:
            _, setup_id, model, dataset_id = key
            setup = setups.get(setup_id) or {}
            dataset = rows[0].get("dataset") or {}
            fields = {
                "project": project,
                "dataset": setup.get("dataset_family") or dataset.get("class"),
                "model": setup.get("model_family") or model,
                "instrument": setup.get("instrument") or dataset.get("instrument"),
            }
            pid = setup_id if per_setup[setup_id] == 1 else f"{setup_id}/{_short(key)}"
            out.append(
                Problem(snapshot, pid, setup.get("label") or setup_id, fields, rows, setup_id)
            )
    tabled = {p.setup_id for p in out}
    nautilus_only = sorted(
        s
        for s, samplers in setup_samplers.items()
        if samplers <= {BASELINE, None} and s not in tabled
    )
    notes = {
        "nautilus_only": nautilus_only,
        "staged": hidden["staged"],
        "archived": hidden["archived"],
        "protocol": hidden["protocol"],
        "current_protocols": sorted(current),
    }
    out.sort(key=lambda p: (p.fields["dataset"] or "", p.fields["model"] or "", p.id))
    return out, notes


# ------------------------------------------------------------ presentation ---


def wall_text(value) -> str:
    """Wall time in hours to two decimals (``value`` is in seconds)."""
    return "—" if value is None else f"{value / 3600:,.2f}"


def seconds_text(value) -> str:
    return f"{value:,.1f} s" if value < 1e5 else f"{value:,.0f} s"


def evals_text(value) -> str:
    return "—" if value is None else f"{value:,.0f}"


def per_eval_text(value) -> str:
    return "—" if value is None else f"{value:.3g}"


def head_label(name: str) -> str:
    unit = UNITS.get(name)
    return (
        f'<span class="th-name">{e(name)}</span>'
        f'<span class="th-unit">{"(" + e(unit) + ")" if unit else "&nbsp;"}</span>'
    )


def detail_href(instance: str, problem: str) -> str:
    return "?" + urlencode({"view": "problem", "instance": instance, "problem": problem})


def open_cell(p: Problem) -> str:
    label = f"Open {p.label}: every sampler run on this problem"
    return (
        f'<td class="open"><a class="row-open" data-detail-link '
        f'href="{e(detail_href(p.instance, p.id))}" aria-label="{e(label)}" '
        f'title="{e(label)}">›</a></td>'
    )


def constant_columns(problem_list) -> dict[str, str]:
    """``{key: value}`` for each foldable column one value spans across the shown rows."""
    out = {}
    for key, _, _ in FOLDABLE:
        values = {
            str(v.hardware if key == "hardware" else p.fields[key])
            for p in problem_list
            for v in p.shown
        }
        if len(values) == 1:
            out[key] = values.pop()
    return out


def caption_text(constants) -> str:
    phrases = {k: phrase for k, _, phrase in FOLDABLE}
    return (
        "All rows: " + " · ".join(phrases[k].format(v) for k, v in constants.items())
        if constants
        else ""
    )


def _fold_th(key, title, constants) -> str:
    phrase = next(p for k, _, p in FOLDABLE if k == key)
    hidden = " hidden" if key in constants else ""
    return f'<th data-col="{key}" data-phrase="{e(phrase)}"{hidden}>{head_label(title)}</th>'


def _fold_td(key, value, constants) -> str:
    hidden = " hidden" if key in constants else ""
    return f'<td data-col="{key}" data-value="{e(value)}"{hidden}>{e(value)}</td>'


def _num_td(text, title="") -> str:
    tip = f' title="{e(title)}"' if title else ""
    return f'<td class="num"{tip}>{e(text)}</td>'


def fastest(values):
    """The smallest positive wall time (seconds): the reference a bar is measured against."""
    values = [v for v in values if _num(v) and v > 0]
    return min(values) if values else None


def ratio(value, reference):
    """``value / reference`` when both are positive wall times, else None (no bar)."""
    if not (_num(value) and _num(reference)) or value <= 0 or reference <= 0:
        return None
    return value / reference


def bar_width(r) -> float:
    """Bar width in % of the track: log10 of the ratio, 1x -> BAR_FLOOR, RATIO_CAP x -> 100."""
    t = min(1.0, max(0.0, math.log10(r) / math.log10(RATIO_CAP)))
    return round(BAR_FLOOR + (100.0 - BAR_FLOOR) * t, 1)


def bar_level(r) -> str:
    """``ok`` under 2x, ``warn`` under RATIO_CAP x, ``bad`` at RATIO_CAP x or slower."""
    return "ok" if r < RATIO_WARN else "warn" if r < RATIO_CAP else "bad"


def bar_caption(reference: str) -> str:
    """One muted line explaining a table's bars against ``reference``."""
    return (
        f'<p class="bar-caption muted">Bars: time relative to {reference} (log scale, capped '
        "at 10×). Green under 2×, yellow 2–10×, red 10× or slower.</p>"
    )


def _wall_td(value, note="", reference=None, versus="", text=None, seconds=None) -> str:
    """Hours in the cell (or ``text``) with a slowdown bar against ``reference`` beside it.

    The title gives the seconds (``seconds`` overrides), the ratio and ``note``. The bar is
    decorative (aria-hidden): screen readers get the number.
    """
    r = ratio(value, reference)
    if seconds is None:
        seconds = seconds_text(value) if _num(value) else ""
    times = f"{r:.1f}× the fastest {versus}".rstrip() if r is not None else ""
    title = "; ".join(t for t in (seconds, times, note) if t)
    shown = wall_text(value) if text is None else text
    if r is None:
        return _num_td(shown, title)
    tip = f' title="{e(title)}"' if title else ""
    return (
        f'<td class="num wall"{tip}><span class="wall-track" aria-hidden="true">'
        f'<span class="wall-bar" data-level="{bar_level(r)}" style="width:{bar_width(r)}%">'
        f"</span></span>{e(shown)}</td>"
    )


def variant_cells(p: Problem, v: Variant, constants, fold=True, reference=None) -> str:
    cells = []
    for key in ("dataset", "model", "instrument"):
        if fold:
            cells.append(_fold_td(key, p.fields[key], constants))
    sampler = e(v.label) + (' <span class="role">baseline</span>' if v is p.baseline else "")
    cells.append(f"<td>{sampler}</td>")
    cells.append(
        _fold_td("hardware", v.hardware, constants) if fold else f"<td>{e(v.hardware)}</td>"
    )
    cells.append(_num_td(len(v.runs), f"{v.completed} completed"))
    cells.append(_num_td(evals_text(v.evals), "median likelihood evaluations"))
    cells.append(
        _wall_td(v.wall, "median fit-call wall time (total_s)", reference, "in this problem")
    )
    cells.append(_num_td(per_eval_text(v.per_eval), "median of wall time / likelihood evals"))
    cells.append(f"<td>{e(v.accuracy_text)}</td>")
    cells.append(f'<td title="{v.unknown} with acceptance unknown">{e(v.accepted_text)}</td>')
    return "".join(cells)


TABLE_HEAD = (
    ("Sampler", None),
    ("Hardware", "hardware"),
    ("Runs", None),
    ("Likelihood evals", None),
    ("Wall time", None),
    ("s/eval", None),
    ("Accuracy", None),
    ("Accepted", None),
)


def _head(constants) -> str:
    cells = [_fold_th(k, t, constants) for k, t, _ in FOLDABLE if k != "hardware"]
    for name, fold in TABLE_HEAD:
        if fold:
            cells.append(_fold_th(fold, name, constants))
        else:
            cls = ' class="num"' if name in UNITS else ""
            cells.append(f"<th{cls}>{head_label(name)}</th>")
    cells.append("<th class='open'><span class='sr-only'>Details</span></th>")
    return "<thead><tr>" + "".join(cells) + "</tr></thead>"


def _attrs(p: Problem) -> str:
    return "".join(f' data-{k}="{e(p.fields[k])}"' for k, _ in FILTERS) + (
        f' data-problem="{e(p.id)}" data-instance="{e(p.instance)}"'
    )


def problem_body(p: Problem, constants) -> str:
    ncols = 12
    others = len(p.variants) - len(p.shown)
    head = (
        f'<tr class="problem-head"><th colspan="{ncols - 1}" scope="rowgroup">{e(p.label)}'
        f' <span class="muted">· {len(p.variants)} variants of '
        f"{len(p.samplers)} samplers</span></th>{open_cell(p)}</tr>"
    )
    reference = fastest(v.wall for v in p.shown)
    rows = []
    for v in p.shown:
        cls = ' data-class="optimal"' if v is p.best else ""
        role = "baseline" if v is p.baseline else "alternative"
        rows.append(
            f'<tr data-row data-role="{role}"{cls}>{variant_cells(p, v, constants, reference=reference)}{open_cell(p)}</tr>'
        )
    if p.alternative is None:
        unknown = sum(1 for v in p.variants if v.sampler != BASELINE and v.unknown == len(v.runs))
        rows.append(
            f'<tr class="note-row"><td colspan="{ncols}">No other sampler has an accepted '
            f"answer on this problem ({others} other variant{'' if others == 1 else 's'}"
            + (f"; acceptance unknown for {unknown}" if unknown else "")
            + "). Open the problem to see every run.</td></tr>"
        )
    return f"<tbody{_attrs(p)}>{head}{''.join(rows)}</tbody>"


def selectors(problem_list, prefix="results") -> str:
    fields = []
    for key, title in FILTERS:
        values = sorted({str(p.fields[key]) for p in problem_list if p.fields[key] is not None})
        fields.append(
            f'<label for="{prefix}-{key}">{title}<select id="{prefix}-{key}" data-filter="{key}">'
            '<option value="" selected>All</option>'
            + "".join(f'<option value="{e(v)}">{e(v)}</option>' for v in values)
            + "</select></label>"
        )
    return f'<div class="selectors results-selectors">{"".join(fields)}</div>'


def coverage_html(notes_by_instance) -> str:
    items = []
    for label, notes in notes_by_instance:
        if notes["nautilus_only"]:
            items.append(
                f"<li>{e(label)}: {len(notes['nautilus_only'])} setup"
                f"{'' if len(notes['nautilus_only']) == 1 else 's'} have Nautilus only; "
                "awaiting fixed-stage problems (phase 2): "
                + ", ".join(f"<code>{e(s)}</code>" for s in notes["nautilus_only"])
                + "</li>"
            )
        if notes["staged"]:
            items.append(
                f"<li>{e(label)}: {notes['staged']} SLaM stage and pipeline-parent records are "
                "kept in the snapshot and not tabled.</li>"
            )
        if notes["protocol"]:
            items.append(
                f"<li>{e(label)}: {notes['protocol']} records from earlier protocol versions "
                f"are not tabled (current: {e(', '.join(notes['current_protocols']))}).</li>"
            )
        if notes["archived"]:
            items.append(
                f"<li>{e(label)}: {notes['archived']} archived records are not tabled.</li>"
            )
    total = sum(len(n["nautilus_only"]) for _, n in notes_by_instance)
    summary_text = (
        f"Coverage: {total} setup{'' if total == 1 else 's'} have Nautilus only; "
        "awaiting fixed-stage problems (phase 2)"
    )
    return (
        f'<details class="results-coverage" data-id="coverage"><summary>{e(summary_text)}'
        f"</summary><ul>{''.join(items) or '<li>Every captured problem is tabled.</li>'}</ul></details>"
    )


def by_project(views):
    """``{label: (instances, problems, coverage notes)}`` in view order; feeds without a doc skipped."""
    out: dict[str, tuple[list, list, list]] = {}
    for s in views:
        if not s.doc:
            continue
        found, note = problems(s)
        label = project_label(s)
        instances, found_all, notes = out.setdefault(label, ([], [], []))
        instances.append(s.instance.instance)
        found_all += found
        notes.append((label, note))
    return out


def project_section(label, instances, problem_list, notes) -> str:
    """One project's collapsible results section (PyAutoPulse's ``project-group``).

    Its selectors, tally, caption, table, empty state and coverage note act on this
    project only: the results script scopes everything to its ``[data-results]`` root.
    """
    slug = project_slug(label)
    constants = constant_columns(problem_list)
    caption = caption_text(constants)
    anchors = "".join(f'<span class="anchor" id="{e(i)}"></span>' for i in instances)
    n = len(problem_list)
    body = (
        f'<section class="results-browser" data-results aria-label="{e(label)} inference results">'
        + anchors
        + selectors(problem_list, f"results-{slug}")
        + f'<div class="table-tools"><span class="tally" data-id="tally" title="Comparison problems in this table">'
        f"{n} problem{'' if n == 1 else 's'}</span></div>"
        + f'<p class="constant-caption" data-id="constant-caption"{"" if caption else " hidden"}>{e(caption)}</p>'
        + '<div class="tablewrap"><table class="results-table">'
        + _head(constants)
        + "".join(problem_body(p, constants) for p in problem_list)
        + "</table></div>"
        + bar_caption("the fastest row of the same problem")
        + f'<p class="empty" data-id="no-rows"{" hidden" if problem_list else ""}>'
        "No comparison problem matches this selection.</p>" + coverage_html(notes) + "</section>"
    )
    return (
        f'<details class="project-group" id="{section_id(label)}" data-project="{e(label)}">'
        f'<summary>{e(label)}</summary><div class="project-body">{body}</div></details>'
    )


def table_html(views) -> str:
    """The Inference Results: one collapsible section per project, then the row rule."""
    sections = [project_section(label, *parts) for label, parts in by_project(views).items()]
    return (
        '<div class="results-projects">'
        + ("".join(sections) or '<p class="empty">No inference feed was captured.</p>')
        + '<p class="muted">Rows: the Nautilus baseline and the fastest other sampler with an '
        "accepted answer (at least half its runs accepted), medians across seeds; the faster "
        "accepted row is bold. Acceptance is the producer's ruling, else a largest truth offset "
        "below 3σ; otherwise it is unknown and never eligible. Wall time is in hours; hover a "
        "cell for the exact seconds.</p></div>"
    )


# ------------------------------------------------------------ detail pages ---


def _blob(snapshot, path, label) -> str:
    if not path or not summary.safe_relative_path(path) or not snapshot.commit:
        return ""
    url = snapshot.instance.blob_url(snapshot.commit, quote(path, safe="/"))
    return f'<a href="{e(url)}">{e(label)}</a>'


def shard_paths(snapshot) -> dict[str, str]:
    """Record id → its shard file (relative to the producer repo) for a v3 capture."""
    doc = snapshot.doc or {}
    out, recs, at = {}, doc.get("records") or [], 0
    for entry in doc.get("record_shards") or []:
        where = summary.shard_location(snapshot.instance.summary_path, entry["path"])
        for r in recs[at : at + entry["records"]]:
            out[r.get("id")] = where
        at += entry["records"]
    return out


def total_text(r) -> str:
    """The run's ``total_s`` in hours, naming a warm-start provider's share."""
    total = wall_s(r)
    provider = r.get("provider_wall_s")
    if total is None or not _num(provider):
        return wall_text(total)
    name = (r.get("warm_start") or {}).get("provider") or "unnamed"
    return f"{wall_text(total)} (incl. {name} warm-start provider {wall_text(provider)})"


def total_title(r) -> str:
    """The seconds behind :func:`total_text`, to one decimal."""
    total = wall_s(r)
    if total is None:
        return ""
    provider = r.get("provider_wall_s")
    if not _num(provider):
        return seconds_text(total)
    name = (r.get("warm_start") or {}).get("provider") or "unnamed"
    return f"{seconds_text(total)} (incl. {name} warm-start provider {seconds_text(provider)})"


def _seed(r) -> str:
    data_seed = (r.get("configuration") or {}).get("data_seed")
    return (
        f"data {data_seed} · seed {r.get('seed')}" if data_seed is not None else str(r.get("seed"))
    )


def run_table(p: Problem, v: Variant, shards) -> str:
    head = (
        "<thead><tr><th>Seed</th><th>Execution</th>"
        + "".join(
            f"<th class='num'>{head_label(n)}</th>"
            for n in ("Likelihood evals", "Wall time", "s/eval")
        )
        + "<th>Accuracy</th><th>Acceptance</th><th>Evidence</th></tr></thead>"
    )
    reference = fastest(wall_s(r) for r in v.runs)
    rows = []
    for r in sorted(
        v.runs,
        key=lambda r: (str((r.get("configuration") or {}).get("data_seed")), str(r.get("seed"))),
    ):
        w, n = wall_s(r), likelihood_evals(r)
        path = shards.get(r.get("id")) or next(iter(r.get("evidence_paths") or []), None)
        rows.append(
            f"<tr><td>{e(_seed(r))}</td><td>{e((r.get('execution') or {}).get('status'))}</td>"
            + _num_td(evals_text(n))
            + _wall_td(
                w,
                reference=reference,
                versus="run of this variant",
                text=total_text(r),
                seconds=total_title(r),
            )
            + _num_td(per_eval_text(w / n if w is not None and n else None))
            + f"<td>{e(accuracy(truth_offset(r), log_evidence(r)))}</td>"
            f"<td>{e(acceptance(r))}</td><td>{_blob(p.snapshot, path, 'record')}</td></tr>"
        )
    return (
        f'<div class="tablewrap"><table class="results-table runs">{head}<tbody>{"".join(rows)}'
        f"</tbody></table></div>{bar_caption('the fastest run of this variant')}"
    )


def data_seed_table(p: Problem, v: Variant, shards) -> str:
    by_seed: dict = {}
    for r in v.runs:
        by_seed.setdefault((r.get("configuration") or {}).get("data_seed"), []).append(r)
    walls = {seed: _median(wall_s(r) for r in runs) for seed, runs in by_seed.items()}
    reference = fastest(walls.values())
    rows = []
    for seed, runs in sorted(by_seed.items(), key=lambda kv: str(kv[0])):
        acc = sum(acceptance(r) == "accepted" for r in runs)
        rows.append(
            f"<tr><td>{e(seed)}</td>"
            + _num_td(len(runs))
            + f"<td>{acc}/{len(runs)}</td>"
            + _num_td(evals_text(_median(likelihood_evals(r) for r in runs)))
            + _wall_td(walls[seed], "median wall time", reference, "data seed of this variant")
            + "</tr>"
        )
    files = sorted({shards.get(r.get("id")) for r in v.runs} - {None})
    links = " · ".join(_blob(p.snapshot, f, f.rsplit("/", 1)[-1]) for f in files)
    return (
        f"<p class='muted'>{len(v.runs)} runs, summarised per data seed (medians across search "
        f"seeds). Every run's record: {links or 'not published'}.</p>"
        "<div class='tablewrap'><table class='results-table runs'><thead><tr><th>Data seed</th>"
        + f"<th class='num'>{head_label('Runs')}</th><th>Accepted</th>"
        + f"<th class='num'>{head_label('Likelihood evals')}</th><th class='num'>{head_label('Wall time')}</th>"
        + f"</tr></thead><tbody>{''.join(rows)}</tbody></table></div>"
        + bar_caption("the fastest data seed of this variant (median per seed)")
    )


def figures_html(p: Problem) -> str:
    """Producer fit figures (``figures: [{kind: fit, path}]``) and the setup image, pinned."""
    snap = p.snapshot
    if not snap.commit or snap.source != "remote" or not snap.instance.github:
        return ""
    paths = []
    for r in p.records:
        for fig in r.get("figures") or []:
            if (
                isinstance(fig, dict)
                and fig.get("kind") == "fit"
                and isinstance(fig.get("path"), str)
            ):
                paths.append(fig["path"])
    setup = next(
        (s for s in (snap.doc or {}).get("setups") or [] if s.get("id") == p.setup_id), None
    )
    if setup and isinstance(setup.get("image_path"), str):
        paths.append(setup["image_path"])
    out = []
    for path in dict.fromkeys(paths):
        if not summary.safe_relative_path(path):
            continue
        url = f"https://raw.githubusercontent.com/{snap.instance.github}/{snap.commit}/{quote(path, safe='/')}"
        out.append(
            f'<figure class="fit-figure"><img loading="lazy" src="{e(url)}" alt="{e(f"Figure for {p.label}")}">'
            f"<figcaption><code>{e(path)}</code></figcaption></figure>"
        )
    return (
        '<details class="metric-panel" open><summary>Figures</summary>'
        + "".join(out)
        + "</details>"
        if out
        else ""
    )


def detail_page(p: Problem, status_html: str) -> str:
    shards = shard_paths(p.snapshot)
    title = f"{p.fields['project']} / {p.label}"
    meta = " · ".join(
        f"{k} {p.fields[k]}" for k in ("dataset", "model", "instrument") if p.fields[k] is not None
    )
    reference = fastest(v.wall for v in p.variants)
    every = "".join(
        f"<tr{' data-class=optimal' if v is p.best else ''}>"
        f"{variant_cells(p, v, {}, fold=False, reference=reference)}</tr>"
        for v in p.variants
    )
    head = (
        "<thead><tr>"
        + "".join(
            f"<th{' class=num' if n in UNITS else ''}>{head_label(n)}</th>" for n, _ in TABLE_HEAD
        )
        + "</tr></thead>"
    )
    breakdown = "".join(
        f"<details class='metric-panel'><summary>{e(v.label)} · {e(v.hardware)} · "
        f"{len(v.runs)} run{'' if len(v.runs) == 1 else 's'}</summary>"
        + (
            run_table(p, v, shards)
            if len(v.runs) <= PER_RUN_LIMIT
            else data_seed_table(p, v, shards)
        )
        + "</details>"
        for v in p.variants
    )
    return (
        f'<article class="detail-page" data-view="problem" data-instance="{e(p.instance)}" '
        f'data-problem="{e(p.id)}" data-title="{e(title)}" hidden>'
        f'<a class="back-link" data-detail-link data-back href="#{section_id(p.fields["project"])}">'
        "← Inference Results</a>"
        f"<h1>{e(title)}</h1><p class='muted'>{e(meta)}</p>"
        + status_html
        + '<h3 class="detail-heading">Every sampler on this problem</h3>'
        + f'<div class="tablewrap"><table class="results-table">{head}<tbody>{every}</tbody></table></div>'
        + bar_caption("the fastest sampler variant on this problem")
        + figures_html(p)
        + '<h3 class="detail-heading">Per-seed breakdown</h3>'
        + breakdown
        + "</article>"
    )


def detail_pages(views, status_of) -> str:
    out = []
    for s in views:
        if not s.doc:
            continue
        found, _ = problems(s)
        out += [detail_page(p, status_of(s)) for p in found]
    return "".join(out)


# ---------------------------------------------------------------- markdown ---


def markdown(views) -> list[str]:
    lines = [
        "| Problem | Sampler | Hardware | Runs | Likelihood evals | Wall time (h) | s/eval | Accuracy | Accepted |",
        "|---|---|---|---:|---:|---:|---:|---|---|",
    ]
    notes = []
    for s in views:
        if not s.doc:
            continue
        found, note = problems(s)
        notes.append((project_label(s), note))
        for p in found:
            for v in p.shown:
                cells = [
                    f"{p.fields['project']} / {p.label}",
                    v.label + (" (baseline)" if v is p.baseline else ""),
                    v.hardware,
                    len(v.runs),
                    evals_text(v.evals),
                    wall_text(v.wall),
                    per_eval_text(v.per_eval),
                    v.accuracy_text,
                    v.accepted_text,
                ]
                text = [str(c).replace("|", "\\|") for c in cells]
                if v is p.best:
                    text = [f"**{c}**" for c in text]
                lines.append("| " + " | ".join(text) + " |")
            if p.alternative is None:
                lines.append(
                    f"| {p.fields['project']} / {p.label} | no other sampler with an accepted answer |  |  |  |  |  |  |  |"
                )
    for label, note in notes:
        if note["nautilus_only"]:
            lines.append("")
            lines.append(
                f"{label}: {len(note['nautilus_only'])} setups have Nautilus only; awaiting "
                "fixed-stage problems (phase 2)."
            )
    return lines


def assets():
    return (
        (ORGAN_ROOT / "insight/results.css").read_text(),
        (ORGAN_ROOT / "insight/results.js").read_text(),
    )
