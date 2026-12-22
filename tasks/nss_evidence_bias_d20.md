```yaml
card:
  kind: experiment
  hypothesis: >-
    On the 20-parameter correlated Gaussian, whose ln Z is known exactly, af.NSS (200 live
    points, 50 steps) returns an ln Z that is too high on average.
  protocol: >-
    18 runs on corr_gaussian_d20 (data seed 1) with new search seeds 10-27, one at a time.
    For each, d = log_evidence minus the exact value -93.0195. Let m be the mean of d. Yes,
    too high, if m >= 0.25 nat. No, if m <= 0.10 nat (a mean below -0.25 is no, and is
    reported as too low). Otherwise unclear. A run that errors or is killed is left out and
    listed. Unclear if fewer than 15 runs complete, or if any run is more than 3 nat from
    the exact value, since the mean then rests on a few failed runs. The pilot's seeds 0-9
    suggested this question and are not used. Frozen at this card's commit, before any of
    these runs exists. Every row must record one and the same PyAutoFit commit; if they do
    not, the result is unclear.
  stop: >-
    The 18 runs (or at least 15, if the time limit cut them short) are merged and judged,
    or the human parks it.
  compute: {packets: 0, partition: none, cpu-hours: 0, gpu-hours: 0}
  limits: {wall-minutes: 30, memory-gb: 8, threads: 12}
  runs:
    enough: 18
    why: >-
      Theory gives one run a scatter of sqrt(53.13 / 200) = 0.515 nat, so the mean of 18
      scatters by 0.121. If there is no bias, this wrongly says too high 2% of the time. If
      the bias is the 0.40 nat the pilot hinted at, it wrongly says no 0.7% of the time and
      is unclear 10% of the time.
  dataset: corr_gaussian_d20, data seed 1 (20 parameters, exact ln Z -93.0195)
  depends-on:
    - https://github.com/PyAutoLabs/autofit_inference/blob/d42a780cf3a0274ccd57eabb143bdf383d5495c9/results/reference/corr_gaussian_d20/jax_cpu/reference.json
    - https://github.com/PyAutoLabs/autofit_inference/tree/d42a780cf3a0274ccd57eabb143bdf383d5495c9/results/searches/corr_gaussian_d20/data_seed1/nss/n_live_200_mcmc_steps_50/ral_jax_cpu_fp64_cache_warm
    - https://github.com/PyAutoLabs/autofit_inference/pull/25
  proposer: protocol
  routes: [insight]
```

# Does NSS overestimate the evidence where the exact answer is known?

Type: research
Target: autofit_inference
Campaign: fit-known-answers
Filed: 2026-12-22 (Adaptation phase 8, PyAutoInsight#57)

## Why it is worth asking

NSS leads the three-Gaussian evidence ranking on time, and nearly all its rejections are on ln Z. There the
reference is another sampler, so a small bias cannot be told from an error in the reference.
Here ln Z is exact.

The 10 pilot runs on this problem were all accepted, because the test allows 1 nat. But their ln Z
averaged 0.40 nat too high, with a scatter of 0.31. That was noticed after the
fact, so it is a reason to test with new seeds, not a result. A bias matters because averaging more runs
does not remove it. At 50 parameters the same settings failed all 10 runs, with
ln Z 14 to 18 nat too high.

- **If yes:** NSS evidences at these settings should not be averaged to gain precision, even on a problem
  where every run is accepted. This would not say why. Finding the cause needs runs with other settings.
- **If no:** ln Z is not too high by an amount that matters here, and averaging a few runs is a cheap way to reduce the scatter.

## Steps

1. In an `autofit_inference` worktree, for each search seed `s` from 10 to 27, one at a time:

   ```bash
   python scripts/corr_gaussian_d20/searches/nss/correlated_nd.py \
     --settings n_live_200_mcmc_steps_50 --config-name local_jax_cpu_fp64 \
     --wave 1 --results-root results/local_checks/nss_evidence_bias_d20 --seed <s>
   ```

   This family has no `--release-check` mode, so the rows are stamped `pilot: true`. They are not pilot
   rows. Keep them outside `results/searches/` so that no catalogue or accounting reads them.
2. Commit the rows and a table of seed and `d`, then open the results PR. Record the PyAutoFit commit,
   and do not update PyAutoFit between runs.
3. After the human merges it, apply the card's protocol and propose the verdict.

## How many runs are enough

The scatter of a nested-sampling ln Z is about sqrt(H / live points). The exact reference gives H = 53.13 nat, so
one run scatters by 0.515 nat and the mean of 18 by 0.515 / sqrt(18) = 0.121 nat.

| True bias | Says too high (m >= 0.25) | Unclear | Says no (m <= 0.10) |
|---:|---:|---:|---:|
| 0 | 2 % | 19 % | 80 % |
| 0.25 | 50 % | 39 % | 11 % |
| 0.40 | 89 % | 10 % | 0.7 % |
| 0.50 | 98 % | 2 % | under 0.1 % |

If the scatter is the pilot's 0.31 nat instead, these chances of a wrong answer are smaller.
The gap between 0.10 and 0.25 is deliberate: a bias that small needs more runs than fit here.

## Time

There is no laptop row for this problem. On RAL it took a median 19.8 s, against 20.5 s for the blend.
On the laptop the blend took a mean 83 s from one result to the next (autofit_inference#25), so 18 runs
should take about 25 minutes.
