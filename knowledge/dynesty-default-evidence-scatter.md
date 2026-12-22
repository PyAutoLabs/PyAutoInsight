# DynestyStatic evidences scatter too much at default settings

Date: 2026-10-15
Finding: On three Gaussians, long DynestyStatic runs found the right posterior but their ln Z spread by 2.3 to 5.6 nat between seeds, and 14 % of the short runs were accepted on the blend.
Evidence: https://github.com/PyAutoLabs/autofit_inference/blob/d42a780cf3a0274ccd57eabb143bdf383d5495c9/wiki/project/protocol_gaussian_x3.md https://github.com/PyAutoLabs/autofit_inference/blob/d42a780cf3a0274ccd57eabb143bdf383d5495c9/catalogue/search_catalogue.json

- **Long runs** (1000 live points, default `rwalk` with 5 walks, 3 seeds, blended problem): medians within
  0.06 σ, but ln Z spread by 2.3 nat with numpy and 5.6 nat with JAX.
- **Short runs** (200 live points, wave 2): 36 of 250 accepted on the blend and 103 of 250 on the
  separated problem. They fail mostly because ln Z is more than 1 nat from the reference.

Do not compare models with these evidences at these settings.

**What this does not show.** Whether more walks or another sampling method fixes it. Neither was run.
