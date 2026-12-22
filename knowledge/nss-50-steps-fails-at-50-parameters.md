# On correlated Gaussians, NSS with 50 steps passes at 20 parameters and fails at 50

Date: 2026-10-16
Finding: On correlated Gaussians with exact answers, NSS with 50 steps was accepted in 10 of 10 runs at 20 parameters and 0 of 10 at 50, where its ln Z came out 14 to 18 nat too high.
Evidence: https://github.com/PyAutoLabs/autofit_inference/blob/d42a780cf3a0274ccd57eabb143bdf383d5495c9/README.md https://github.com/PyAutoLabs/autofit_inference/blob/d42a780cf3a0274ccd57eabb143bdf383d5495c9/wiki/project/protocol_correlated_nd.md https://github.com/PyAutoLabs/autofit_inference/tree/d42a780cf3a0274ccd57eabb143bdf383d5495c9/results/searches/corr_gaussian_d50/data_seed1/nss/n_live_200_mcmc_steps_50/ral_jax_cpu_fp64_cache_warm

The `correlated_nd` pilot: 200 live points, 50 steps, 10 search seeds, one dataset per problem, RAL
CPU, PyAutoFit `df6d218f`. The settings were the same on every problem on purpose.

| Problem | Parameters | Accepted | ln Z minus the exact value |
|---|---:|---:|---|
| Correlated Gaussian | 20 | 10 of 10 | -0.1 to 0.9 nat |
| Correlated Gaussian | 50 | 0 of 10 | 14.3 to 17.9 nat |
| Rosenbrock | 20 | 0 of 10 | 4.1 to 26.6 nat |

So the number of parameters is not the whole story: the curved Rosenbrock problem fails at 20. At 100 parameters NSS was
not run, because 200 live points are too few for that problem.

**What this does not show.** The cause, or the cure. No other number of steps or live points was run on
these problems. This was a pilot with 10 runs per row, and its protocol ranks nothing.
