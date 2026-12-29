# gaussian_x3 release check: consistent with wave 2, but too few runs to rule out a fall

Date: 2026-12-29
Kind: verdict
Decision maker: human
Decision source: chat 2026-12-29

## Campaign

`gaussian-x3-release-drift` (PyAutoInsight), task `nss_blend_release_check`.
Hypothesis: At PyAutoFit 2026.12.20.1, af.NSS (n_live 200, 50 MCMC steps) on gaussian_x3_blend data_seed1, jax_cpu fp64, is accepted under gaussian_x3@2 at a rate consistent with wave 2 (158/250 at pin df6d218f10cd; Wilson 95% [0.571, 0.689]).
Protocol: Search seeds 0-29, one run each, on the laptop CPU (config local_jax_cpu_fp64, warm compile cache), run with --wave 2 --release-check (autofit_inference#23), with rows written under results/release_checks/pyautofit_2026.12.20.1/ through --results-root, outside results/searches/, so the wave-2 judge, catalogue and exporter never see them. Each row carries the runner's gaussian_x3@2 verdict (_protocol.verdict against the committed jax_cpu data_seed1 reference); a run that errors or is killed counts as rejected. With k accepted of the n judged (n >= 20, else inconclusive), the Wilson 95% interval of k/n decides: regression if its upper bound is below 0.571 (n=30: k <= 11), improvement if its lower bound is above 0.689 (n=30: k >= 26), otherwise consistent (n=30: 12-25). The thresholds and cut-offs are frozen at this card's commit, before any row exists.
Stop: The 30 rows (or at least 20, if the 30-minute cap cut the pilot short) are merged and judged, or the human parks it.

## Evidence

- https://github.com/PyAutoLabs/autofit_inference/pull/25
- https://github.com/PyAutoLabs/autofit_inference/blob/d42a780cf3a0274ccd57eabb143bdf383d5495c9/results/release_checks/pyautofit_2026.12.20.1/judged.md
- https://github.com/PyAutoLabs/autofit_inference/tree/d42a780cf3a0274ccd57eabb143bdf383d5495c9/results/release_checks/pyautofit_2026.12.20.1/results/searches/gaussian_x3_blend/data_seed1/nss/n_live_200_mcmc_steps_50/local_jax_cpu_fp64_cache_warm
- https://github.com/PyAutoLabs/autofit_inference/blob/d42a780cf3a0274ccd57eabb143bdf383d5495c9/catalogue/search_catalogue.json

## Proposal

`proposals/gaussian-x3-release-drift-nss-blend-release-check.md` (https://github.com/PyAutoLabs/PyAutoInsight/pull/58): the proposer's reading, not the decision.

## Ruling

"1 ok"

The human's reply, in chat, to this recommendation from the metacognition shift of 2026-12-29:

> 1. **NSS release check (PyAutoInsight#58):** I recommend accepting "consistent". All 21 same-seed pairs agree in ln Z to 3e-12, which is much stronger evidence than the proposal cites. It covers one dataset and that release only.

## Decision

The ruling above, in the human's words, is the decision. Campaign status: complete.
