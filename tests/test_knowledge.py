"""The findings under ``knowledge/`` and their block on the page (PyAutoInsight#57)."""

import pytest

from insight import ORGAN_ROOT, board, campaigns, knowledge

NOTE = """# {title}

Date: {date}
Finding: {finding}
Evidence: {evidence}

What was run.
"""
GOOD = {
    "title": "NSS <fast> & rough",
    "date": "2026-10-15",
    "finding": "It took <b>33 s</b> & missed.",
    "evidence": "https://github.com/PyAutoLabs/autofit_inference/pull/25 tasks/note.md",
}


def write(root, name="nss-fast.md", text=None, **changes):
    (root / "knowledge").mkdir(exist_ok=True)
    (root / "knowledge" / name).write_text(text or NOTE.format(**{**GOOD, **changes}))
    return root


def test_notes_are_newest_first_and_readme_is_not_one(tmp_path):
    write(tmp_path, "old.md", date="2026-09-01")
    write(tmp_path, "new.md")
    write(tmp_path, "README.md", text="# How to\n")
    assert [r["id"] for r in knowledge.load(tmp_path)] == ["new", "old"]


def test_text_is_escaped_on_both_pages(tmp_path):
    rows = knowledge.load(write(tmp_path))
    for text in (knowledge.render_html(rows), knowledge.markdown(rows)):
        assert "NSS &lt;fast&gt; &amp; rough" in text and "&lt;b&gt;33 s&lt;/b&gt;" in text
        assert "<fast>" not in text and "<b>" not in text
        assert knowledge.URL + "nss-fast.md" in text and "2026-10-15" in text


def test_empty_folder_says_so(tmp_path):
    assert knowledge.load(tmp_path) == []
    assert "No findings recorded yet." in knowledge.render_html([])
    assert "No findings recorded yet." in knowledge.markdown([])


@pytest.mark.parametrize(
    "changes",
    [
        {"title": ""},
        {"date": "2026-02-30"},
        {"date": "15 October"},
        {"finding": ""},
        {"evidence": ""},
        {"evidence": "javascript:alert(1)"},
        {"evidence": "http://github.com/x"},
        {"evidence": "../../etc/passwd"},
        {"finding": "One.\nFinding: Two."},
        {"name": "Bad_Name.md"},
        {"title": "NSS \u202efast"},
        {"finding": "It took \u206633 s."},
        {"finding": "It took\x0733 s."},
        {"finding": "Zero\u200bwidth."},
        {"title": "Two\u2028lines"},
        {"text": "Date: 2026-10-15\n"},
        {"text": NOTE.format(**GOOD).replace("What was run.\n", "")},
    ],
)
def test_malformed_note_is_refused(tmp_path, changes):
    with pytest.raises(ValueError, match="Finding "):
        knowledge.load(write(tmp_path, **changes))


def test_links_are_refused(tmp_path):
    (tmp_path / "real").mkdir()
    write(tmp_path / "real")
    (tmp_path / "a/knowledge").mkdir(parents=True)
    (tmp_path / "a/knowledge/nss-fast.md").symlink_to(tmp_path / "real/knowledge/nss-fast.md")
    with pytest.raises(ValueError, match="not a link"):
        knowledge.load(tmp_path / "a")
    (tmp_path / "b").mkdir()
    (tmp_path / "b/knowledge").symlink_to(tmp_path / "real/knowledge")
    with pytest.raises(ValueError, match="not a link"):
        knowledge.load(tmp_path / "b")


def test_changed_note_changes_the_marker(tmp_path):
    before = knowledge.marker(knowledge.load(write(tmp_path)))
    assert before != knowledge.marker(knowledge.load(write(tmp_path, finding="Other.")))


def test_page_shows_findings_as_a_standard_block():
    page = board.render_html([], None)
    assert 'href="#findings"' in page
    block = page[: page.index("<h2>Findings</h2>")].rsplit("<details", 1)[1]
    assert "board-section" in block
    assert "## Findings" in board.render_markdown([], None)


def test_local_cards_wait_for_the_human():
    data = campaigns.load(ORGAN_ROOT)
    status = {c["id"]: c["status"] for c in data["campaigns"]}
    cards = campaigns.cards(data, ORGAN_ROOT)
    tasks = {
        t["id"]: cards[t["id"]]
        for t in data["tasks"]
        if t["campaign"] in ("fit-known-answers", "nss-release-pairing")
    }
    # The human made nss-release-pairing active on 2026-12-25; the other still waits.
    assert status["fit-known-answers"] == "parked"
    assert len(tasks) == 2 and all(tasks.values())
    assert [k for k, c in tasks.items() if c.get("kind") == "review"] == [
        "nss_release_paired_review"
    ]
    assert all(c["compute"]["partition"] == "none" for c in tasks.values())
    assert all(c["limits"]["wall-minutes"] <= 30 for c in tasks.values())
