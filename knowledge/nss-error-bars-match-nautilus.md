# NSS error bars match long Nautilus runs on three Gaussians

Date: 2026-10-15
Finding: On the three-Gaussian problems the NSS error bars matched those from long Nautilus runs: the median ratio is 1.00 and the middle 90 % lie between 0.95 and 1.05, but 2 of 500 runs failed completely.
Evidence: https://github.com/PyAutoLabs/autofit_inference/tree/d42a780cf3a0274ccd57eabb143bdf383d5495c9/results/searches/gaussian_x3_separated https://github.com/PyAutoLabs/autofit_inference/tree/d42a780cf3a0274ccd57eabb143bdf383d5495c9/results/searches/gaussian_x3_blend https://github.com/PyAutoLabs/autofit_inference/tree/d42a780cf3a0274ccd57eabb143bdf383d5495c9/results/reference

NSS with 200 live points and 50 steps, 50 search seeds on 5 datasets per problem, RAL CPU, PyAutoFit
`df6d218f`. For each of the 10 parameters, the NSS 1-sigma width was divided by the width from the pooled long
Nautilus runs on the same dataset. The rows date from October; this comparison was made on 2026-12-22.

| Problem | Ratios | Median | Middle 90 % |
|---|---:|---:|---|
| Separated | 2500 | 0.999 | 0.95 to 1.05 |
| Blended | 2500 | 1.001 | 0.95 to 1.05 |

On the separated problem the smallest and largest ratios are 0.91 and 1.11. There the Nautilus widths also agree with
the widths calculated directly from the model at the true parameters, to within 2 %.

Two blended runs failed completely (data seed 2, search seeds 37 and 46), with widths wrong by up to 17 times.

**What this does not show.**

- It covers widths only. Five datasets per problem are too few to test how often the error bars contain the truth.
- Both problems have 10 parameters and are easy for their posterior. It says nothing about harder ones.
- On the blend the direct calculation is no check, because that posterior is not Gaussian.
- The evidence is another matter: see [NSS often misses the evidence](nss-fast-but-misses-evidence.md).
