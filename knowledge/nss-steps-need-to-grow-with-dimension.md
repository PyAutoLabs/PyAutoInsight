# NSS with 50 steps passes at 20 parameters and fails at 50

Date: 2026-10-16
Finding: On correlated Gaussians with exact answers, NSS with 50 steps was accepted in 10 of 10 runs at 20 parameters and 0 of 10 at 50 parameters.
Evidence: https://github.com/PyAutoLabs/autofit_inference/blob/d42a780cf3a0274ccd57eabb143bdf383d5495c9/README.md https://github.com/PyAutoLabs/autofit_inference/blob/d42a780cf3a0274ccd57eabb143bdf383d5495c9/wiki/project/protocol_correlated_nd.md

The `correlated_nd` pilot: 200 live points, 50 steps, 10 search seeds, one dataset per size, RAL
CPU, PyAutoFit `df6d218f`. The settings were fixed at every size on purpose. At 100 parameters NSS
was not run, because 200 live points are too few for that problem.

Do not assume that settings which work at 10 or 20 parameters still work at 50.

**What this does not show.** Whether more steps or more live points fixes it. This was a pilot with
10 runs per row, and its protocol ranks nothing.
