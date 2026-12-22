```yaml
card:
  kind: experiment
  hypothesis: >-
    On fresh simulated datasets with known parameters (gaussian_x3_separated), the 68%
    intervals from af.NSS (200 live points, 50 steps) contain the true value about 68% of
    the time.
  protocol: >-
    One run on each of 18 new datasets (data seeds 101-118, search seed 0), one at a time.
    For each of the 10 parameters read truth_delta_sigma, the median minus the truth in
    units of the quoted sigma. Let C be the fraction of all these values between -1 and 1
    (180 values if every run completes; 0.683 is expected). Yes, the widths are right, if
    0.61 <= C <= 0.75. No, too narrow, if C < 0.61. No, too wide, if C > 0.75. A run that
    errors or is killed is left out of C and listed. Unclear if fewer than 15 datasets have
    a completed run. The largest absolute value is reported but decides nothing. Frozen at
    this card's commit, before any of these datasets exists.
  stop: >-
    The 18 runs (or at least 15, if the time limit cut them short) are merged and judged,
    or the human parks it.
  compute: {packets: 0, partition: none, cpu-hours: 0, gpu-hours: 0}
  limits: {wall-minutes: 30, memory-gb: 8, threads: 12}
  runs:
    enough: 18
    why: >-
      18 datasets give 180 values, but parameters within a dataset are correlated (up to
      0.68), so C scatters by about 0.042. If the widths are right, C falls outside
      0.61-0.75 8% of the time. If they are 1.3 times too narrow this misses it 12% of the
      time; 1.4 times, 3%; 1.3 times too wide, 7%. A 10% error is missed about 70-75% of the
      time and is left to the larger task.
  dataset: gaussian_x3_separated, new data seeds 101-118 (100 pixels, 10 parameters, known truth)
  small-version-of:
    task: truth_recovery_ral
    differs: 18 datasets of the easy problem and one search, against 600 datasets, both problems and two searches
  depends-on:
    - https://github.com/PyAutoLabs/autofit_inference/blob/d42a780cf3a0274ccd57eabb143bdf383d5495c9/scripts/misc/simulators/gaussian_x3.py
    - https://github.com/PyAutoLabs/autofit_inference/blob/d42a780cf3a0274ccd57eabb143bdf383d5495c9/catalogue/search_catalogue.json
    - https://github.com/PyAutoLabs/autofit_inference/pull/25
  proposer: protocol
  routes: [insight]
```

# Are NSS error bars the right size when the truth is known?

Type: research
Target: autofit_inference
Campaign: fit-known-answers
Filed: 2026-12-22 (Adaptation phase 8, PyAutoInsight#57)

## Why it is worth asking

Wave 2 accepts a posterior whose widths are anywhere from half to twice the reference, and the
reference is itself a sampler run. Error bars 40 % too small would pass. Nobody has checked
them against known true parameters. If they are wrong, every quoted uncertainty from these settings is wrong.

## Steps

1. In an `autofit_inference` worktree, for each data seed `d` from 101 to 118, one at a time:

   ```bash
   python scripts/gaussian_x3_separated/searches/nss/gaussian_x3.py \
     --settings n_live_200_mcmc_steps_50 --config-name local_jax_cpu_fp64 \
     --wave 2 --release-check --results-root results/local_checks/separated_truth_recovery \
     --data-seed <d> --seed 0
   ```

   The runner simulates a missing dataset from its seed. Its own verdict will read `not_assessed`, because
   these datasets have no reference. That is expected: this card compares with the truth.
2. Commit the rows, the new datasets and a table of `truth_delta_sigma`, then open the results PR.
   Record the PyAutoFit commit. Change nothing under `results/searches/` or `catalogue/`.
3. After the human merges it, apply the card's protocol and propose the verdict.

## How many runs are enough

The spread of C comes from the problem itself, not from any sampler run. The matrix of
derivatives of the model at the true parameters, with noise 0.04, gives the correlations between parameters.
40,000 simulated sets of 18 datasets were drawn with those correlations:

| Quoted widths are | Share of values within 1 sigma | Chance this check reads "yes" |
|---|---:|---:|
| right | 0.683 | 92 % |
| 1.1 times too narrow | 0.637 | 75 % |
| 1.3 times too narrow | 0.558 | 12 % |
| 1.4 times too narrow | 0.525 | 3 % |
| 1.5 times too narrow | 0.495 | 0.4 % |
| 1.1 times too wide | 0.729 | 72 % |
| 1.3 times too wide | 0.806 | 7 % |

With only 15 datasets, the first row becomes 88 % and the 1.3-times-too-narrow row 14 %.
This assumes near-Gaussian posteriors, which holds for this well-separated problem.

## Time

There is no laptop row for this problem with NSS. On RAL it took as long as the blend (median 20.2 s and 20.5 s).
On the laptop the blend took a mean 83 s from one result to the next (autofit_inference#25), so
18 runs should take about 25 minutes, or about 15 at the 50 s of its first four runs.
