# gaussian_x3 release check: consistent with wave 2, but too few runs to rule out a fall

Campaign: gaussian-x3-release-drift
Proposer: protocol
Evidence: https://github.com/PyAutoLabs/autofit_inference/pull/25 https://github.com/PyAutoLabs/autofit_inference/blob/d42a780cf3a0274ccd57eabb143bdf383d5495c9/results/release_checks/pyautofit_2026.12.20.1/judged.md https://github.com/PyAutoLabs/autofit_inference/tree/d42a780cf3a0274ccd57eabb143bdf383d5495c9/results/release_checks/pyautofit_2026.12.20.1/results/searches/gaussian_x3_blend/data_seed1/nss/n_live_200_mcmc_steps_50/local_jax_cpu_fp64_cache_warm https://github.com/PyAutoLabs/autofit_inference/blob/d42a780cf3a0274ccd57eabb143bdf383d5495c9/catalogue/search_catalogue.json
Verdict: decisions/gaussian-x3-release-drift-nss-blend-release-check-verdict.md

A proposal drafted by Adaptation's campaign step worker, not a decision: it is never indexed in `decisions.yaml`. Merging its PR means the human has read it; only the human's ruling, in their own words, makes it a verdict.

## Card

- task: `nss_blend_release_check` (PyAutoInsight/tasks/nss_blend_release_check.md)
- hypothesis: At PyAutoFit 2026.12.20.1, af.NSS (n_live 200, 50 MCMC steps) on gaussian_x3_blend data_seed1, jax_cpu fp64, is accepted under gaussian_x3@2 at a rate consistent with wave 2 (158/250 at pin df6d218f10cd; Wilson 95% [0.571, 0.689]).
- protocol: Search seeds 0-29, one run each, on the laptop CPU (config local_jax_cpu_fp64, warm compile cache), run with --wave 2 --release-check (autofit_inference#23), with rows written under results/release_checks/pyautofit_2026.12.20.1/ through --results-root, outside results/searches/, so the wave-2 judge, catalogue and exporter never see them. Each row carries the runner's gaussian_x3@2 verdict (_protocol.verdict against the committed jax_cpu data_seed1 reference); a run that errors or is killed counts as rejected. With k accepted of the n judged (n >= 20, else inconclusive), the Wilson 95% interval of k/n decides: regression if its upper bound is below 0.571 (n=30: k <= 11), improvement if its lower bound is above 0.689 (n=30: k >= 26), otherwise consistent (n=30: 12-25). The thresholds and cut-offs are frozen at this card's commit, before any row exists.
- stop: The 30 rows (or at least 20, if the 30-minute cap cut the pilot short) are merged and judged, or the human parks it.
- routes: insight

## Criteria

Judged as the card's frozen protocol, applied as written before the results.

## Reasoning

**Proposed verdict: consistent, by the card's rule. It is weak evidence: this check could easily have missed a real fall.**

Counted again from the committed rows at autofit_inference `d42a780c` (not taken from the PR text):

- 21 rows, search seeds 0-20. Every row records PyAutoFit `6bbd287f` (tag 2026.12.20.1), protocol `gaussian_x3@2` and `release_check: true`.
- 12 rows are accepted and 9 rejected. All 9 fail on ln Z only; every one passes the posterior checks.
- Seed 21 was killed by the 30-minute cap and has no row. The card counts a killed run as rejected.
- Seeds 22-29 never started, so they are not judged runs.

So k = 12 of n = 22 (54.5 %).

### The card's rule, applied as written

| Test | Value | Met? |
|---|---|---|
| At least 20 judged runs | n = 22 | yes |
| Regression: Wilson 95 % upper bound below 0.571 (at n = 22, k of 8 or fewer) | 0.731 | no |
| Improvement: Wilson 95 % lower bound above 0.689 (at n = 22, k of 20 or more) | 0.347 | no |
| Otherwise consistent (at n = 22, k from 9 to 19) | [0.347, 0.731] | **yes** |

Leaving out the killed seed gives 12 of 21, which is also consistent.

### The baseline pools five datasets

The 158 of 250 (63 %) behind the cut-offs covers five datasets. This check ran on data seed 1 only, where
wave 2 accepted 29 of 50 (58 %). So 54.5 % is closer to the like-for-like rate than the comparison with 63 % suggests.
The card fixed its cut-offs from the pooled rate, so the rule and the verdict stand.

### What this result cannot show

"Consistent" here means "not shown to be different". 22 runs could easily miss a real fall.
If the true acceptance rate had fallen from 63 % to 40 %, the chance that this rule would still
say "consistent" is:

| Judged runs | Reads consistent when k is | Chance of missing a fall to 40 % |
|---:|---|---:|
| 22 (this result) | 9 to 19 | 55 % |
| 30 (the plan) | 12 to 25 | 57 % |
| 100 | 48 to 77 | 6 % |

These are exact binomial sums. Finishing the last eight seeds would not have helped: the plan itself was too small.
A fall to 50 % would be missed 86 % of the time at n = 22.

The result does make a collapse unlikely: a true rate of 20 % would give 12 or more accepted runs out of 22
less than 0.1 % of the time.

### What the human is asked

Whether to accept "consistent" with this limit stated, or to rule the question still open.
Either way, the rate alone does not support "the release changed nothing".

One stronger read needs no new runs: wave 2 ran the same search seeds on the same data, so the two sets of ln Z can be
compared seed by seed. That is outside this card's frozen protocol, so it is not used here.
