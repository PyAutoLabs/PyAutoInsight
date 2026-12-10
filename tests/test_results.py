"""The Inference Results table: problems, baseline + best rows, no inlined record JSON."""

from copy import deepcopy
from dataclasses import replace
from pathlib import Path

import pytest
from test_board import view

from insight import board, candidates, results


def run(base, rid, sampler, seed=0, total=60.0, evals=20000, offset=None, acceptance=None):
    r = deepcopy(base)
    r.update(id=rid, sampler=sampler, seed=seed, stage=None, pipeline="search", archived=False)
    r["timings"]["total_s"] = total
    r["work"]["likelihood_evaluations"] = evals
    if offset is not None:
        r["diagnostics"]["values"]["truth_delta_sigma"] = {"a": offset, "b": -offset / 2}
    if acceptance:
        r["scientific"]["acceptance"] = acceptance
    r["evidence_paths"] = [f"results/{rid}.json"]
    return r


@pytest.fixture
def lens(registry_file, fake_mind):
    s = view(registry_file, fake_mind, "lens_summary_v2.json")
    base = s.doc["records"][0]
    s.doc["records"] += [
        run(base, "n0", "nautilus", 0, 100.0, offset=0.5),
        run(base, "n1", "nautilus", 1, 120.0, offset=0.7),
        run(base, "f0", "smc", 0, 20.0, offset=0.4),
        run(base, "f1", "smc", 1, 30.0, offset=4.0),
        run(base, "x0", "zeus", 0, 5.0, offset=9.0),
        run(base, "u0", "emcee", 0, 1.0),
    ]
    return s


def test_slam_stage_and_parent_rows_are_not_tabled(registry_file, fake_mind):
    s = view(registry_file, fake_mind, "lens_summary_v2.json")
    s.doc["records"][1].update(stage=None, pipeline="slam")
    found, notes = results.problems(s)
    assert found == [] and notes["staged"] == 5
    assert "5 SLaM stage and pipeline-parent records" in results.table_html([s])


def test_baseline_fastest_accepted_alternative_and_bold_best(lens):
    (p,), _ = results.problems(lens)
    assert p.baseline.sampler == "nautilus" and p.baseline.wall == 110.0
    assert p.alternative.sampler == "smc"  # 1/2 accepted; zeus 0/1, emcee unknown
    assert p.best is p.alternative and p.alternative.accepted_text == "1/2"
    assert [v.sampler for v in p.shown] == ["nautilus", "smc"]
    page = results.table_html([lens])
    assert page.count('data-class="optimal"') == 1
    assert 'data-role="alternative" data-class="optimal"' in page
    assert "zeus" not in page and "emcee" not in page
    detail = results.detail_pages([lens], lambda s: "")
    assert "zeus" in detail and "emcee" in detail and "Per-seed breakdown" in detail
    assert 'data-problem="imaging/delaunay/hst"' in detail


def test_unknown_acceptance_is_never_eligible(lens):
    for r in lens.doc["records"]:
        r["diagnostics"]["values"].pop("truth_delta_sigma", None)
    (p,), _ = results.problems(lens)
    assert p.alternative is None and p.best is None
    assert p.baseline.accepted_text == "unknown"
    assert "No other sampler has an accepted answer" in results.table_html([lens])


def test_failed_runs_count_against_acceptance(lens):
    lens.doc["records"][-3]["execution"]["status"] = "failed: SystemExit: 143"
    assert results.acceptance(lens.doc["records"][-3]) == "failed"


def test_likelihood_evals_fall_back_to_diagnostics():
    r = {"work": None, "diagnostics": {"values": {"likelihood_evals": 4850}}}
    assert results.likelihood_evals(r) == 4850
    r["work"] = {"likelihood_evaluations": 10}
    assert results.likelihood_evals(r) == 10
    assert results.likelihood_evals({"work": {}, "diagnostics": {"values": {}}}) is None


def test_protocol_problems_use_the_current_version_per_dataset_and_backend(lens):
    base = lens.doc["records"][0]
    recs = []
    for pid in ("toy@1", "toy@2"):
        for backend in ("jax_cpu", "numpy"):
            for sampler, acc in (("nautilus", "accepted"), ("bfgs", "rejected")):
                r = run(base, f"{pid}-{backend}-{sampler}", sampler, acceptance=acc)
                r["scientific"]["protocol_id"] = pid
                r["backend"] = backend
                r["dataset"]["class"] = "toy_blend"
                recs.append(r)
    lens.doc["records"] = recs
    found, notes = results.problems(lens)
    assert sorted(p.id for p in found) == ["toy@2/toy_blend/jax_cpu", "toy@2/toy_blend/numpy"]
    assert notes["protocol"] == 4 and notes["current_protocols"] == ["toy@2"]
    assert all(p.alternative is None and p.best is p.baseline for p in found)


def test_nautilus_only_setups_are_disclosed(lens):
    base = lens.doc["records"][0]
    solo = run(base, "solo", "nautilus", offset=0.1)
    solo["setup_id"] = "imaging/mge/hst"
    lens.doc["records"].append(solo)
    _, notes = results.problems(lens)
    assert notes["nautilus_only"] == ["imaging/mge/hst"]
    assert "1 setup have Nautilus only" in results.table_html([lens])


def test_board_embeds_no_record_json_and_escapes_labels(lens):
    lens.doc["setups"][0]["label"] = '<script>alert("x")</script>'
    lens.doc["records"][-1]["diagnostics"]["values"]["posterior"] = {"secret_param": {}}
    page = board.render_html([lens], now="2026-10-04T00:00:00Z")
    assert "<script>alert" not in page and "&lt;script&gt;" in page
    assert "secret_param" not in page and "dependency_revisions" not in page
    assert "max_likelihood_parameters" not in page


def test_detail_pages_keep_failed_refresh_and_local_qualifications(lens):
    lens.cached = True
    lens.errors = ["latest refresh failed <network>"]
    lens.doc["valid_until"] = "2026-01-01T00:00:00Z"
    page = board.render_html([lens], now="2026-10-08T00:00:00Z")
    detail = page.split('id="inference-pages"', 1)[1]
    assert "latest refresh failed &lt;network&gt;" in detail
    assert "past its declared freshness deadline" in detail
    assert "original capture and evidence times retained" in detail
    lens.source, lens.dirty = "local", True
    assert "Dirty checkout: True" in board.render_html([lens])


def test_fit_figures_use_the_pinned_raw_url_only_for_remote_captures(lens):
    lens.doc["records"][-2]["figures"] = [{"kind": "fit", "path": "results/fit plot.png"}]
    (p,), _ = results.problems(lens)
    html = results.figures_html(p)
    assert (
        f"raw.githubusercontent.com/PyAutoLabs/autolens_inference/{'a' * 40}/results/fit%20plot.png"
        in html
    )
    lens.source = "local"
    assert results.figures_html(p) == ""
    p.records[0]["figures"] = []
    lens.source = "remote"
    for r in p.records:
        r.pop("figures", None)
    assert results.figures_html(p) == ""


def test_warm_start_total_names_the_provider_on_the_run_row(lens):
    r = lens.doc["records"][-4]
    r["timings"]["total_s"] = 1150.1580484
    r["warm_start"] = {"provider": "nautilus"}
    r["provider_wall_s"] = 1076.469658
    detail = results.detail_pages([lens], lambda s: "")
    assert "0.32 (incl. nautilus warm-start provider 0.30)" in detail
    assert "1,150.2 s (incl. nautilus warm-start provider 1,076.5 s)" in detail
    assert "1150.158" not in detail and "1076.469" not in detail


def test_wall_time_is_in_hours_with_exact_seconds_on_hover(lens):
    assert results.UNITS["Wall time"] == "h"
    assert [results.wall_text(v) for v in (387, 2900, 28.8, None)] == ["0.11", "0.81", "0.01", "—"]
    page = results.table_html([lens])
    assert '<span class="th-unit">(h)</span>' in page
    assert (
        '<td class="num wall" title="110.0 s; 4.4× the fastest in this problem; '
        'median fit-call wall time (total_s)"><span class="wall-track" aria-hidden="true">'
        '<span class="wall-bar" data-level="warn" style="width:66.5%"></span></span>0.03</td>'
    ) in page
    assert "Wall time (h)" in "\n".join(results.markdown([lens]))


def test_one_collapsible_section_per_project_with_scoped_selectors(lens, registry_file, fake_mind):
    fit = view(registry_file, fake_mind, "lens_summary_v2.json")
    fit.instance = replace(fit.instance, instance="fit", repo="autofit_inference")
    fit.doc = deepcopy(lens.doc)
    page = results.table_html([lens, fit])
    assert page.count('<details class="project-group"') == 2
    assert (
        '<details class="project-group" id="results-pyautolens" data-project="PyAutoLens">' in page
    )
    assert '<details class="project-group" id="results-pyautofit" data-project="PyAutoFit">' in page
    assert page.count("data-results") == 2 and page.count('data-id="tally"') == 2
    assert 'data-filter="project"' not in page
    assert 'id="results-pyautolens-dataset"' in page and 'id="results-pyautofit-dataset"' in page
    lens_part, fit_part = page.split('id="results-pyautofit"')
    assert 'id="lens"' in lens_part and 'id="fit"' in fit_part
    detail = results.detail_pages([lens, fit], lambda s: "")
    assert 'href="#results-pyautolens"' in detail and 'href="#results-pyautofit"' in detail


def test_markdown_table_bolds_the_best_row(lens):
    text = "\n".join(results.markdown([lens]))
    assert "| **PyAutoLens / HST Delaunay** | **smc** |" in text
    assert "nautilus (baseline)" in text


def test_candidate_data_changes_invalidate_board_digest(registry_file, fake_mind, monkeypatch):
    snapshot = view(registry_file, fake_mind)
    before = board.input_marker([snapshot], {})
    data = candidates.load()
    data[0]["reviewed_at"] = "2026-10-09"
    monkeypatch.setattr(candidates, "load", lambda: data)
    assert board.input_marker([snapshot], {}) != before


@pytest.mark.parametrize(
    "key,value",
    [
        ("paper_url", "javascript:alert(1)"),
        ("code_url", "//evil"),
        ("expected_uses", "not a list"),
        ("reviewed_at", "not a date"),
    ],
)
def test_invalid_candidate_feed_fails_closed(tmp_path, key, value):
    import json

    data = candidates.load()
    data[0][key] = value
    path = tmp_path / "candidates.json"
    path.write_text(json.dumps(data))
    with pytest.raises(ValueError):
        candidates.load(path)


def test_assets_route_problems_and_copy_use_live_editable_value():
    css, js = results.assets()
    assert "text.value" in js and "text.select()" in js
    assert "view === 'problem'" in js
    assert '[data-class="optimal"]' in css and "[hidden]" in css
    assert Path(results.ORGAN_ROOT / "sampler_candidates.json").exists()


def test_wall_bar_width_is_the_log_ratio_from_1x_to_a_10x_cap():
    floor = results.BAR_FLOOR
    assert results.bar_width(1.0) == floor
    assert results.bar_width(10**0.5) == floor + (100.0 - floor) / 2  # ~3.16x: halfway
    assert results.bar_width(10.0) == 100.0
    assert results.bar_width(25.0) == 100.0  # capped


def test_wall_bar_colour_thresholds():
    levels = [results.bar_level(r) for r in (1.0, 1.99, 2.0, 9.99, 10.0, 25.0)]
    assert levels == ["ok", "ok", "warn", "warn", "bad", "bad"]


def test_wall_bar_reference_is_the_fastest_comparable_value(lens):
    assert results.fastest([None, 0, 25.0, 110.0]) == 25.0 and results.fastest([None]) is None
    assert results.ratio(110.0, 25.0) == 4.4
    assert results.ratio(None, 25.0) is None and results.ratio(5.0, None) is None
    page = results.table_html([lens])
    # Shown rows: nautilus (median 110 s) and smc (median 25 s), the reference.
    assert "25.0 s; 1.0× the fastest in this problem" in page
    assert 'data-level="ok" style="width:6.0%"' in page
    assert "Bars: time relative to the fastest row of the same problem (log scale" in page
    detail = results.detail_pages([lens], lambda s: "")
    # Every sampler: emcee (1 s) is the fastest variant; zeus (5 s) is 5.0x it.
    assert "1.0 s; 1.0× the fastest in this problem" in detail
    assert "5.0 s; 5.0× the fastest in this problem" in detail
    assert "the fastest sampler variant on this problem" in detail
    # Per-run: nautilus runs 100 s and 120 s -> the 120 s run is 1.2x its variant's fastest.
    assert "120.0 s; 1.2× the fastest run of this variant" in detail


def test_missing_wall_time_has_no_bar(lens):
    lens.doc["records"][-1]["timings"]["total_s"] = None  # emcee: no wall time
    assert 'class="wall-bar"' not in results._wall_td(None, reference=1.0)
    detail = results.detail_pages([lens], lambda s: "")
    emcee = detail.split("<td>emcee</td>", 1)[1].split("</tr>", 1)[0]
    assert "wall-bar" not in emcee and ">—</td>" in emcee
    assert 'aria-hidden="true"' in detail
    assert "Wall time (h)" in "\n".join(results.markdown([lens]))
