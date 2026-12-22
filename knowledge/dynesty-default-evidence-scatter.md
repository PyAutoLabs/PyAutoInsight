# DynestyStatic evidences scatter too much at default settings

Date: 2026-10-15
Finding: On the blended three-Gaussian problem, long DynestyStatic runs spread in ln Z by 1.7 to 7.3 nat between seeds, depending on the dataset, and only 14 % of the short runs were accepted.
Evidence: https://github.com/PyAutoLabs/autofit_inference/tree/d42a780cf3a0274ccd57eabb143bdf383d5495c9/results/reference https://github.com/PyAutoLabs/autofit_inference/blob/d42a780cf3a0274ccd57eabb143bdf383d5495c9/wiki/project/protocol_gaussian_x3.md https://github.com/PyAutoLabs/autofit_inference/blob/d42a780cf3a0274ccd57eabb143bdf383d5495c9/catalogue/search_catalogue.json

**Long runs:** 1000 live points, default `rwalk` with 5 walks, 3 seeds on each of 5 datasets. The table gives the
difference between the highest and lowest ln Z of the three seeds, over numpy and JAX runs.

| Problem | Smallest | Largest |
|---|---:|---:|
| Blended (`gaussian_x3_blend`) | 1.7 nat | 7.3 nat |
| Separated (`gaussian_x3_separated`) | 0.3 nat | 2.0 nat |

The posterior was much better. On blend data seed 1, all the reference runs agreed on every median to 0.06 σ with numpy and
0.13 σ with JAX. The worst over all datasets was 0.14 σ.

**Short runs:** 200 live points, wave 2. 36 of 250 were accepted on the blend and 103 of 250 on the separated problem. They
fail mostly because ln Z is more than 1 nat from the reference.

Do not compare models with these evidences at these settings.

**What this does not show.** Whether more walks or another sampling method fixes it. Neither was run.
