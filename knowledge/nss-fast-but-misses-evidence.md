# NSS is fast on three Gaussians, but often misses the evidence

Date: 2026-10-15
Finding: On the blended three-Gaussian problem NSS took about 33 s per accepted answer against about 247 s for Nautilus, but only 63 % of its runs were accepted against 100 %.
Evidence: https://github.com/PyAutoLabs/autofit_inference/blob/d42a780cf3a0274ccd57eabb143bdf383d5495c9/catalogue/search_catalogue.json https://github.com/PyAutoLabs/autofit_inference/blob/d42a780cf3a0274ccd57eabb143bdf383d5495c9/wiki/project/state.md

Wave 2 of the `gaussian_x3` benchmark: 250 runs per row (50 search seeds on 5 datasets), RAL CPU,
PyAutoFit `df6d218f`, judged under `gaussian_x3@2`.

| Problem | Search | Accepted | Wall time per accepted answer |
|---|---|---:|---:|
| Blended | NSS, 200 live points, 50 steps | 158 of 250 | 33 s |
| Blended | Nautilus, 100 live points (numpy) | 250 of 250 | 247 s |
| Separated | NSS, 200 live points, 50 steps | 210 of 250 | 24 s |

Almost every NSS rejection is on ln Z, which missed the reference by more than 1 nat: 90 of 92 on
the blend and 40 of 40 on the separated problem. If you need only the posterior, the 63 % understates NSS.

**What this does not show.** The reference ln Z comes from long Nautilus runs, not from an exact
answer. It covers one PyAutoFit revision and a 10-parameter toy problem.
