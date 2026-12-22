# Findings

Short notes on what PyAutoLabs inference runs have shown, each linked to its evidence.
They appear in the Findings section of the Insight page.

## What goes where

| Where | What it holds |
|---|---|
| `knowledge/` (here) | A finding about a search or a check, on named problems, that helps choose or design the next run. |
| PyAutoMemory | What the literature says, and lessons that hold beyond inference campaigns. |
| The project repository | Raw rows, protocols, catalogues and the code that made them. |
| PyAutoCortex | Science runs, observations and the human's conclusions. |
| `decisions/` and `proposals/` (here) | The human's rulings, and proposals waiting for one. |

If a finding turns out to hold more widely, write the general lesson in PyAutoMemory and link it from the note.

## Rules for a note

- It states only what committed evidence already shows. It is not a ruling.
- A proposed verdict is not a finding. Wait for the human's ruling, then link the decision.
- It says which problem, settings and library version it covers, and what it does not show.
- It links evidence at a fixed commit, or a merged pull request.
- If later evidence changes it, add a dated line. Do not rewrite the old result.

## Format

One file per finding, named `<id>.md` in lowercase kebab-case:

```markdown
# <Title>

Date: YYYY-MM-DD
Finding: <one plain sentence, shown on the page>
Evidence: <https links or repo paths, separated by spaces>

<What was run, the numbers, and what they do not show.>
```

`Date:` is the day the evidence was committed. `pyauto-insight check` refuses a note that
does not follow this format, is a link to another file, or has invisible characters in its title or finding. It checks the shape only, never whether the finding is right.
