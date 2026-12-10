"""Real Chromium interaction/viewport check, run separately from hermetic pytest."""

import json
import sys
import tempfile
from copy import deepcopy
from pathlib import Path
from unittest.mock import patch

ROOT = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(ROOT))

from insight import board, ingest, registry  # noqa: E402


def main():
    from playwright.sync_api import sync_playwright

    doc = json.loads((ROOT / "tests/fixtures/lens_summary_v2.json").read_text())
    base = doc["records"][0]
    for rid, sampler, seed, total, offset in (
        ("n0", "nautilus", 0, 100.0, 0.5),
        ("n1", "nautilus", 1, 120.0, 0.7),
        ("s0", "smc", 0, 20.0, 0.4),
        ("z0", "zeus", 0, 5.0, 9.0),
    ):
        r = deepcopy(base)
        r.update(id=rid, sampler=sampler, seed=seed, stage=None, pipeline="search")
        r["timings"]["total_s"] = total
        r["diagnostics"]["values"]["truth_delta_sigma"] = {"a": offset}
        doc["records"].append(r)
        if sampler != "zeus":
            other = deepcopy(r)
            other.update(id=rid + "-euclid", setup_id="imaging/delaunay/euclid")
            other["dataset"] = dict(r["dataset"], instrument="euclid", id="sim-euclid")
            doc["records"].append(other)
    euclid = deepcopy(doc["setups"][0])
    euclid.update(id="imaging/delaunay/euclid", instrument="euclid", label="Euclid Delaunay")
    doc["setups"].append(euclid)
    instance = registry.Instance(
        "lens",
        "autolens_inference",
        "dashboard/catalogue.json",
        "inference-summary@2",
        "https://example.invalid/",
        github="PyAutoLabs/autolens_inference",
    )
    snapshot = ingest.Snapshot(
        instance, "ok", "remote", doc=doc, commit="a" * 40, fetched_at="2026-10-08T00:00:00Z"
    )
    with tempfile.TemporaryDirectory(dir=ROOT) as tmp, sync_playwright() as p:
        path = Path(tmp) / "index.html"
        path.write_text(board.render_html([snapshot]))
        browser = p.chromium.launch(headless=True)
        context = browser.new_context(viewport={"width": 1440, "height": 1000})
        context.add_init_script(
            "Object.defineProperty(navigator,'clipboard',{configurable:true,value:{writeText:async(t)=>{window.copiedPrompt=t}}})"
        )
        page = context.new_page()
        errors = []
        page.on("pageerror", lambda error: errors.append(str(error)))
        page.goto(path.as_uri())
        assert page.locator("#inference-home").is_visible()
        assert not page.locator("#inference-pages").is_visible()
        page.locator("h2#evidence").locator("xpath=ancestor::details[1]").evaluate("e=>e.open=true")
        group = page.locator("details.project-group#results-pyautolens")
        assert group.get_attribute("open") is None
        group.locator("> summary").click()
        table = group.locator("[data-results]")
        assert table.locator("tbody[data-problem]:not([hidden])").count() == 2
        assert table.locator('[data-id="tally"]').inner_text() == "2 problems"
        # One problem per instrument: the instrument column is shown, then folds.
        assert table.locator('thead th[data-col="instrument"]').is_visible()
        table.locator('select[data-filter="instrument"]').select_option("euclid")
        assert table.locator('[data-id="tally"]').inner_text() == "1 problem"
        assert not table.locator('thead th[data-col="instrument"]').is_visible()
        assert "euclid instrument" in table.locator('[data-id="constant-caption"]').inner_text()
        table.locator('select[data-filter="instrument"]').select_option("")
        bar = table.locator("td.wall .wall-bar").first
        assert bar.is_visible() and 0 < bar.bounding_box()["width"] <= 60
        assert bar.get_attribute("data-level") in ("ok", "warn", "bad")
        assert bar.evaluate("e=>getComputedStyle(e).backgroundColor") != "rgba(0, 0, 0, 0)"
        assert table.locator("td.wall .wall-track").first.get_attribute("aria-hidden") == "true"
        best = table.locator('tbody[data-problem="imaging/delaunay/hst"] tr[data-class="optimal"]')
        assert best.count() == 1 and "smc" in best.inner_text()
        assert "zeus" not in table.inner_text()
        table.locator('tbody[data-problem="imaging/delaunay/hst"] a.row-open').first.click()
        assert "view=problem" in page.url
        assert not page.locator("#inference-home").is_visible()
        active = page.locator("article.detail-page:not([hidden])")
        assert active.locator("h1").inner_text() == "PyAutoLens / HST Delaunay"
        assert "zeus" in active.inner_text()
        assert page.title() == "PyAutoLens / HST Delaunay · PyAutoInsight"
        page.go_back()
        assert page.locator("#inference-home").is_visible()
        page.go_forward()
        page.locator("#inference-home details.project-group").evaluate("e=>e.open=false")
        active.locator("a.back-link").click()
        assert page.locator("#inference-home").is_visible()
        assert page.url.endswith("#results-pyautolens")
        page.wait_for_selector("details.project-group#results-pyautolens[open]")
        page.goto(path.as_uri() + "?view=problem&instance=lens&problem=missing")
        assert page.locator("#inference-home").is_visible()
        assert "not in the captured evidence" in page.locator("#setup-route-status").inner_text()
        page.goto(path.as_uri() + "?view=problem&instance=lens&problem=imaging%2Fdelaunay%2Feuclid")
        detail = page.locator("article.detail-page:not([hidden])")
        assert detail.locator("h1").inner_text() == "PyAutoLens / Euclid Delaunay"
        page.set_viewport_size({"width": 390, "height": 844})
        assert page.evaluate("document.documentElement.scrollWidth <= innerWidth")
        page.set_viewport_size({"width": 1440, "height": 1000})
        page.goto(path.as_uri())
        page.locator("#sampler-candidates").locator("xpath=ancestor::details[1]").evaluate(
            "e=>e.open=true"
        )
        page.locator("summary", has_text="dynesty").click()
        panel = page.locator("[data-candidate]").first
        panel.locator("details").evaluate("e=>e.open=true")
        panel.locator("textarea").fill("Edited investigation prompt")
        panel.locator("button").click()
        assert page.evaluate("window.copiedPrompt") == "Edited investigation prompt"
        page.evaluate(
            "Object.defineProperty(navigator,'clipboard',{value:undefined,configurable:true})"
        )
        panel.locator("button").click()
        assert "Select and copy" in panel.locator('[role="status"]').inner_text()
        nojs = browser.new_context(java_script_enabled=False)
        fallback = nojs.new_page()
        fallback.goto(path.as_uri())
        assert not fallback.locator("#inference-pages").is_visible()
        assert fallback.locator("[data-results] table").count() == 1
        assert fallback.locator("details.project-group").count() == 1
        with patch(
            "insight.decisions.load",
            return_value=[
                {
                    "id": "solver",
                    "title": "NNLS Solver Setup",
                    "date": "2026-10-08",
                    "url": "https://github.com/PyAutoLabs/PyAutoPulse/blob/main/decisions/solver.md",
                }
            ],
        ):
            history_path = Path(tmp) / "history.html"
            history_path.write_text(board.render_html([snapshot]))
        page.goto(history_path.as_uri())
        history = page.locator("#decision-history")
        disclosure = history.locator("xpath=ancestor-or-self::details[1]")
        assert disclosure.get_attribute("open") is None
        disclosure.locator("summary").first.click()
        link = history.get_by_role("link", name="NNLS Solver Setup", exact=True)
        assert link.is_visible()
        assert link.get_attribute("target") == "_blank"
        assert (
            link.get_attribute("href")
            == "https://github.com/PyAutoLabs/PyAutoPulse/blob/main/decisions/solver.md"
        )
        page.set_viewport_size({"width": 390, "height": 844})
        assert page.evaluate("document.documentElement.scrollWidth <= innerWidth")
        assert not errors, errors
        browser.close()
    print(
        "Chromium: filters, folding, problem routes, history, editable copy/fallback, no-JS and mobile viewport passed"
    )


if __name__ == "__main__":
    main()
