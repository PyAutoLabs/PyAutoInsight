# PyAutoInsight — agent instructions

Insight owns inference campaign intent, pending domain tasks, the instance registry,
the inference-summary read contract, ingest receipts and this evidence dashboard.
Read CHECKIN.md for single-chat operation, REFERENCE.md for contracts, campaigns.yaml
and tasks/ for intent. Mind owns bounded implementation issues/PRs and repository
claims. Cortex owns authoritative science runs, observations and human conclusions.
Projects own exporters, raw results, samples and execution drivers. Do not create
an inference conductor, select defaults or turn process completion into scientific
acceptance. Refreshing the board neither checks in nor changes task status.

Before edits fetch and read current instructions. Before PR run ruff check .,
ruff format --check ., python -m pytest tests -q and bin/pyauto-insight check --offline.
No scientific libraries are imported by this reader. No automatic compute submission.

## Campaign cards and parked statuses

A campaign task file in `tasks/` may open with a fenced ```` ```yaml ```` `card:`
block (before its first heading) that briefs Adaptation, the experiment
orchestrator: `hypothesis`, `protocol` (frozen before results), `stop`,
`compute` (`packets`, `partition` `ral`|`gpu`|`none`, `cpu-hours`, `gpu-hours`),
`proposer` (`profiling-conductor`, `samplers-faculty` or `protocol`) and
`routes` (from `pulse`, `insight`, `memory`; never the Cortex, which records science). `pyauto-insight check` validates
the card's shape only and never judges it; a task without a card is listed, not
refused. Two campaign statuses park a campaign until a named human act resumes
it: `awaiting-compute-go` (the human's `/go` on its RAL packet) and
`awaiting-ruling` (the human's ruling on a proposed verdict; see
`decisions/README.md`). Adaptation never resumes a campaign itself.

A card may also carry these fields; `insight/card.py`'s docstring shows them in place:

- `kind`: `experiment` (the default) or `review`, which reads existing results and
  runs nothing.
- `limits`: what a run on the laptop may use. `wall-minutes`, `memory-gb` and
  `threads` are required in it; `evaluations` and `compile-minutes` (at most
  `wall-minutes`) are optional.
- `runs`: `enough`, how many runs settle the question, and `why`.
- `dataset`: what it runs on.
- `small-version-of`: `task`, the larger experiment's task id, and `differs`, how
  this one is smaller. It never settles the larger experiment.
- `depends-on`: evidence it relies on, as https URLs or repo paths. It never holds a
  card back.

`partition: none` means no remote compute: packets and both hours must be 0. An
experiment with `partition: none` must have `limits` and `runs`. A review must have
`partition: none` and `depends-on`, and must not have `runs` or `small-version-of`.
A card with `partition: ral` or `gpu` needs none of the new fields. Adaptation holds a
card with packets when the shift's brief does not offer the `ral` lane, and an
experiment without packets whose `wall-minutes` is above its 30-minute cap.

`pulse/card.py` and `insight/card.py` are byte-identical, and
`PyAutoBrain/agents/physiology/process_adaptation.py` mirrors them: change all three
together. PyAutoBrain's `tests/test_adaptation_cards.py` runs one table of cards
through all three.

<!-- repos_sync:map:begin -->
**You are one peer organ of the PyAuto organism** (human-led, natural-language software development), not a part of another. Boundaries: `PyAutoBrain/ORGANISM.md`; every repo: `PyAutoMind/repos.yaml`.

| Organ | Repo | Role |
|-------|------|------|
| **Brain** | PyAutoBrain | Reasoning and orchestration: decomposes and routes work through its conductors and faculties. |
| **Broca** | PyAutoBroca | Assistant evaluation history, upkeep evidence and its dashboard. |
| **Mind** | PyAutoMind | Intent, priorities and workflow state; every task starts as a prompt here. |
| **Cortex** | PyAutoCortex | What is true in the science: the project body map and one ledger per project. |
| **Memory** | PyAutoMemory | Long-term scientific, software and project knowledge. |
| **Eyes** | PyAutoEyes | Cross-project figure dashboard over the `<lib>_visualization` repos. |
| **Ears** | PyAutoEars | Read-only community listening: conversation snapshots and coverage. |
| **Heart** | PyAutoHeart | Health/readiness — the authoritative release verdict. |
| **Hands** | PyAutoHands | Packaging, tagging, notebooks and PyPI release execution. |
| **Pulse** | PyAutoPulse | Cross-project profiling dashboard over the `<lib>_profiling` repos. |
| **Insight** | PyAutoInsight | Inference campaign intent, instance registry and evidence dashboard. |
| **DNA** | PyAutoDNA | Software-stack specifications, environment inventories and upgrade campaigns. |
| **Nerves** | PyAutoNerves | Configuration/serialization layer (`autonerves`): layered config, version handshake, test_mode. |
| **Gut** | PyAutoGut | Condemned branches, stashes and dead code, held as recoverable refs until swept. |

Call chain: **Brain → Heart (gate) → Build (execute)**. Conductors decide *and* act; faculties judge read-only and stop. New capability grows as a faculty, not an organ, unless it owns state or effects no organ can.

Generated from `PyAutoMind/repos.yaml` + `PyAutoBrain/ORGANISM.md`; edit there, then run `python3 PyAutoMind/scripts/repos_sync.py --write`.
<!-- repos_sync:map:end -->
<!-- repos_sync:history:begin -->
## Never rewrite history

Never rewrite pushed history on any repo with a remote — no `git init` over a
tracked repo, no force-push to `main`, no fresh-start "Initial commit", no
`filter-repo` / `filter-branch` / `rebase -i` on pushed branches. To get a
clean tree: `git fetch origin && git reset --hard origin/main && git clean -fd`.
<!-- repos_sync:history:end -->
<!-- repos_sync:deliverable:begin -->
## Sessions end at their deliverable

A session ends when it reports its deliverable — never arm anything that
outlives the turn to wait for CI, a review or a merge: no `send_later`, no
`subscribe_pr_activity`, `CronCreate`, `ScheduleWakeup`, `/loop`, `RemoteTrigger`
create/update/run, or `Monitor` or background loop on GitHub. Judge once, report,
stop; the human re-runs `/prm` (or the batch review) when it is green. The one
exception, the shift cockpit's stream: PyAutoMind `policy/shift_cockpit_watch.md`.
Measured: five batch members armed hourly check-ins on 2026-08-31, and a mobile
`/prm` re-armed a 60-minute `send_later` all night on 2026-09-03, draining usage.
<!-- repos_sync:deliverable:end -->
<!-- repos_sync:filing:begin -->
## Where to file

Questions, help with code or an analysis, ideas, bug reports and results from a
user or collaborator — or an agent acting for one — go to
<https://github.com/orgs/PyAutoLabs/discussions> in the matching category
(Help & Questions, Ideas & Proposals, Bugs & Errors, Show and tell;
Announcements is maintainers-only), never to this repo's Issues. An agent never
runs `gh issue create` for such a report: it drafts the title, category and
body and hands them to the human (sessions cannot create Discussions). Only the
development flow — Mind prompt → `/start_dev` → `/create_issue` → one issue per
task → PR — opens issues here. Why: `PyAutoMind/policy/community_surface.md`.
<!-- repos_sync:filing:end -->

<!-- repos_sync:standards:begin -->
## Shared standards

Before changing a shared interface, consult the applicable
[organism standard](https://github.com/PyAutoLabs/PyAutoBrain/blob/main/docs/standards.md)
on demand, identify affected consumers, and validate their adoption. Change
generated guidance at its canonical source and regenerate.

For board changes, follow the applicable sizing, navigation and orchestration
standards and reuse Brain’s shared components. Keep domain data, prompt meaning
and approval boundaries with the board’s owner.
<!-- repos_sync:standards:end -->
