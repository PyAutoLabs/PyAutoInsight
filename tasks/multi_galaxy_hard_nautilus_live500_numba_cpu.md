# multi_galaxy_hard N=40: re-run the Nautilus live500 numba_cpu leg

Type: research
Target: autolens_inference
Campaign: multi-galaxy-hard-samplers
Filed: 2026-12-20 (split from `multi_galaxy_hard_nss_phase1` after the 2026-12-20 review; human approval in chat)

## Intent

autolens_inference PR #78's Nautilus n_live 500 numba CPU leg (`ral`, 8 cores, job 419783) was
killed at its 4-day limit (`SystemExit: 143`), so the N=40 comparison has no finished CPU
Nautilus live500 row. Its compute (more than 768 CPU-hours at #78's setting) is too large to
share a card with the GPU confirmation in `multi_galaxy_hard_nss_phase1`.

This task has no campaign card yet: it is listed on the board and never picked by Adaptation.
Before it runs, the human or the samplers faculty adds a card with its own hypothesis, frozen
protocol and `ral` compute (cores, wall limit and CPU-hours chosen from #78's progress at kill).
