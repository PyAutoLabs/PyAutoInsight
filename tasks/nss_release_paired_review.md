```yaml
card:
  kind: review
  hypothesis: >-
    At PyAutoFit 2026.12.20.1, af.NSS gives the same ln Z as wave 2 did, seed by seed, on
    gaussian_x3_blend data seed 1.
  protocol: >-
    Pair the 21 release-check rows (search seeds 0-20) with the wave-2 rows of the same
    seeds, and take the difference in log_evidence. Yes, unchanged, if at least 19 of the 21
    pairs agree within 0.01 nat. Otherwise unclear: the two sets ran on different machines
    (laptop and RAL), so a mismatch may be rounding that grew, not a change in the search. This review
    can never read no. Seed 0 was already known to agree when this card was written; the
    other 20 pairs had not been compared. Also known: wave 2 accepted 12 of these 21 seeds,
    the same total as the release check. Frozen at this card's commit.
  stop: The 21 differences are tabled, merged and judged, or the human parks it.
  compute: {packets: 0, partition: none, cpu-hours: 0, gpu-hours: 0}
  limits: {wall-minutes: 5, memory-gb: 2, threads: 1}
  dataset: gaussian_x3_blend data seed 1, committed rows only
  depends-on:
    - https://github.com/PyAutoLabs/autofit_inference/tree/d42a780cf3a0274ccd57eabb143bdf383d5495c9/results/release_checks/pyautofit_2026.12.20.1
    - https://github.com/PyAutoLabs/autofit_inference/tree/d42a780cf3a0274ccd57eabb143bdf383d5495c9/results/searches/gaussian_x3_blend/data_seed1/nss/n_live_200_mcmc_steps_50/ral_jax_cpu_fp64_cache_warm
    - https://github.com/PyAutoLabs/autofit_inference/pull/25
  proposer: protocol
  routes: [insight]
```

# Did the new release change NSS at all? Compare the same seeds

Type: research
Target: autofit_inference
Campaign: nss-release-pairing
Filed: 2026-12-22 (Adaptation phase 8, PyAutoInsight#57)

## Why it is worth asking

The release check compared acceptance rates, and 22 runs were too few to rule out a large fall. The same
rows can answer a sharper question with no new runs. NSS takes a seed, so if nothing in its
path changed, each seed should give the same ln Z as before. If all of them do, the release did not change
this search on this problem, and more release-check runs would be wasted.

This does not rule on `gaussian-x3-release-drift`. That campaign keeps its own frozen protocol and the human's ruling.

## Steps

1. Read `log_evidence` and `seed` from both sets of rows at autofit_inference `d42a780c`. Run no search.
2. Table seed, both values and the difference. Commit the table under
   `results/local_checks/nss_release_paired_review/` and open the results PR.
3. After the human merges it, apply the card's protocol and propose the verdict.

## What was already known

Wave 2 accepted 12 of search seeds 0-20 on this dataset, and so did the release check. Equal totals fit
"nothing changed", but they do not show that the same seeds passed. Seed 0 was also known to give the same ln Z.

## Could the pairs agree by chance?

No. Wave-2 ln Z on this dataset scatters by about 1.2 nat between seeds, so two unrelated runs differ by about
1.7 nat. The chance that one unrelated pair lands within 0.01 nat is about 0.5 %; for 19 of 21 it is
effectively zero.
