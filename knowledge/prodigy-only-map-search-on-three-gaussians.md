# Only Prodigy found the best fit on three Gaussians

Date: 2026-10-15
Finding: Of six maximum-posterior searches on the three-Gaussian problems, only MultiStartProdigy ever reached the best fit, in 152 of 250 runs when blended and 250 of 250 when separated.
Evidence: https://github.com/PyAutoLabs/autofit_inference/blob/d42a780cf3a0274ccd57eabb143bdf383d5495c9/catalogue/search_catalogue.json https://github.com/PyAutoLabs/autofit_inference/blob/d42a780cf3a0274ccd57eabb143bdf383d5495c9/wiki/project/state.md

Wave 2, RAL CPU, PyAutoFit `df6d218f`. A run is accepted when its log posterior is within 1 nat of the
reference best fit. BFGS, LBFGS, MultiStartAdam, MultiStartADABelief and MultiStartLion were
accepted in 0 of 250 runs on each problem. On the blend, most BFGS and LBFGS runs ended in a non-finite value.

**This does not carry over to every problem.** In the later pilot on correlated Gaussians with one
peak (20, 50 and 100 parameters), BFGS and LBFGS were accepted in 10 of 10 runs each.
Three Gaussians have many local peaks; a correlated Gaussian has one.
