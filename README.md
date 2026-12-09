# PyAutoInsight

One dashboard and one ongoing chat for inference campaigns.

[Dashboard](https://pyautolabs.github.io/PyAutoInsight/) · [Check in](CHECKIN.md) ·
[Contract](REFERENCE.md) · [Campaigns](campaigns.yaml)

Copy the editable prompt at the top of the dashboard unchanged for a full sweep.
Add a campaign focus or idea before or after it; the overall sweep remains.
Tracked campaigns are not evidence of running jobs. The organ owns coordination;
Cortex records scientific observations and human conclusions, and projects retain
raw samples and execution. Mind tracks bounded implementation PRs and claims.

```bash
python3 -m pip install pyyaml
bin/pyauto-insight board
bin/pyauto-insight check --offline
bin/pyauto-insight census
```

Two live producers are registered: autolens_inference (`lens`) and
autofit_inference (`fit`). Test fixtures exercise generic reading only and are
never registered as adopters.

The dashboard's Inference Results section is one table across both producers:
one row group per comparison problem, showing the Nautilus baseline and the
fastest other sampler with an accepted answer. Each problem opens a page with
every sampler and the per-seed breakdown. REFERENCE.md "Inference Results"
defines the grouping and acceptance rules.

### Shared board presentation

Rendering the HTML board requires a current PyAutoBrain checkout beside this
repo, at `_brain/`, or selected with `PYAUTO_BRAIN`. The banner, logo, responsive
layout and section navigation come from its `board/_theme.py`; CI and dashboard
refresh workflows check it out automatically. Counts and section links remain
owned by this board.

<sub><i><a href="https://music.apple.com/us/song/1635570436">turn on the lights</a></i></sub>
