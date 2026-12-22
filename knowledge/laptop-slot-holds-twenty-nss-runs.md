# A 30-minute laptop slot holds about 20 NSS runs

Date: 2026-12-21
Finding: Run one at a time on the laptop, NSS on the blended three-Gaussian problem took a median 83 s from one result to the next, so a 30-minute limit stopped a planned 30 runs during the 22nd.
Evidence: https://github.com/PyAutoLabs/autofit_inference/pull/25 https://github.com/PyAutoLabs/autofit_inference/blob/d42a780cf3a0274ccd57eabb143bdf383d5495c9/results/release_checks/pyautofit_2026.12.20.1/judged.md

NSS with 200 live points and 50 steps, JAX on the laptop CPU, PyAutoFit 2026.12.20.1. The times below use
each row's `measured_at` and `total_wall_s`:

- the first four runs came about 50 s apart; later ones took 70 to 152 s
- a run itself took 42 to 138 s, against a median of 20.5 s on RAL

Plan about 18 of these runs for a 30-minute slot, and never use laptop times as reference speeds.

**What this does not show.** Why the runs slowed after the fourth. Other work on the laptop is the likely
cause, but nobody measured it.
