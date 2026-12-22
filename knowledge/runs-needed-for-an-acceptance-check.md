# Seeing acceptance fall from 63 % to 40 % needs about 100 runs, not 30

Date: 2026-12-22
Finding: When an acceptance rate is tested with a 95 % interval, a fall from 63 % to 40 % is missed more than half the time with 30 runs, and about 6 % of the time with 100.
Evidence: https://github.com/PyAutoLabs/PyAutoInsight/blob/964972b4126fa746305201e44eed32d0727764a7/tasks/nss_blend_release_check.md https://github.com/PyAutoLabs/autofit_inference/blob/d42a780cf3a0274ccd57eabb143bdf383d5495c9/catalogue/search_catalogue.json

This is arithmetic, not a measurement. The baseline is NSS on the blended three-Gaussian problem:
158 of 250 runs accepted, 95 % interval 0.571 to 0.689. The test reports a fall only when the whole
interval of the new runs lies below 0.571. These are exact binomial sums for a true rate of 40 %:

| Runs | Reports a fall when accepted runs are | Chance of missing the fall |
|---:|---|---:|
| 22 | 8 or fewer | 55 % |
| 30 | 11 or fewer | 57 % |
| 50 | 21 or fewer | 33 % |
| 100 | 47 or fewer | 6 % |

A smaller fall needs far more. With 100 runs, a fall to 50 % is still missed 69 % of the time.

Accepted or rejected is a coarse measure. When 100 runs do not fit, test a number each run
produces, such as the error in ln Z, or compare runs that share a seed.
