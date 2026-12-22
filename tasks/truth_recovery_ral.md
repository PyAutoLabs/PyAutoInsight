```yaml
card:
  kind: experiment
  hypothesis: >-
    Across many simulated datasets with known parameters, the 68% intervals of af.NSS (200
    live points, 50 steps) and Nautilus (100 live points) are the right width to within 10%, on both the
    separated and the blended three-Gaussian problem.
  protocol: >-
    One run per search on each of 200 new gaussian_x3_separated datasets (data seeds
    1001-1200) and 400 new gaussian_x3_blend datasets (data seeds 1001-1400), search seed 0.
    For each search and problem, C is the fraction of truth_delta_sigma values between -1
    and 1 over all parameters and datasets. The widths are right if 0.655 <= C <= 0.710, too
    narrow below and too wide above. Each of the four results is reported on its own; the
    hypothesis holds only if all four are right. A run that errors or is killed is left out
    of C and listed; a result with more than 5% of its runs missing is unclear. Frozen at
    this card's commit, before any of these datasets exists.
  stop: The four fractions are merged and judged, or the human parks it.
  compute: {packets: 1, partition: ral, cpu-hours: 120, gpu-hours: 0}
  runs:
    enough: 1200
    why: >-
      200 separated and 400 blended datasets, each run with two searches. If the widths are
      right, each result falls outside 0.655-0.710 2-3% of the time. A 10% error in width is
      missed 7-8% of the time. The blend needs twice the datasets because its parameters
      are more strongly correlated.
  dataset: gaussian_x3_separated data seeds 1001-1200 and gaussian_x3_blend data seeds 1001-1400
  depends-on:
    - https://github.com/PyAutoLabs/autofit_inference/blob/d42a780cf3a0274ccd57eabb143bdf383d5495c9/catalogue/search_catalogue.json
    - https://github.com/PyAutoLabs/autofit_inference/blob/d42a780cf3a0274ccd57eabb143bdf383d5495c9/scripts/misc/simulators/gaussian_x3.py
  proposer: protocol
  routes: [insight]
```

# Are the error bars right to within 10 %, on the hard problem too? (RAL, deferred)

Type: research
Target: autofit_inference
Campaign: fit-known-answers
Filed: 2026-12-22 (Adaptation phase 8, PyAutoInsight#57)

**Deferred.** This is the full version of `separated_truth_recovery`. It needs a RAL CPU array and the
human's go. Read the small version first: if that finds the widths badly wrong, fix the cause before spending this time.

## Why the small version cannot answer it

The small version sees errors of 30 % or more, on the easy problem only. The blend is where two
components overlap and error bars are most likely to go wrong. Its parameters are correlated up to 0.99, so
each dataset says less.

## Steps

1. Write one RAL packet, CPU only, on `--partition=ral`, following `policy/hpc_ral.md` in PyAutoMind. Use config
   `ral_jax_cpu_fp64` with `--wave 2 --release-check` and a results root outside `results/searches/`.
2. Pull the rows, commit them with the table of fractions, and open the results PR.
3. After the human merges it, apply the card's protocol and propose the verdict.

## How many runs are enough

Simulated in the same way as the small version, with 10,000 sets each:

| Problem | Datasets | Right, but read as wrong | 1.1 times too narrow, missed | 1.1 times too wide, missed |
|---|---:|---:|---:|---:|
| Separated | 200 | 2.4 % | 8 % | 7 % |
| Blended | 200 | 13 % | 17 % | 15 % |
| Blended | 400 | 3 % | 8 % | 7 % |

The blend figures treat its posterior as Gaussian, which is less exact there.

## Compute

From wave-2 median times on RAL:

- NSS: 600 runs at about 20.5 s, 3.4 h
- Nautilus, separated: 200 runs at 324 s, 18.0 h
- Nautilus, blended: 400 runs at 253 s, 28.1 h

That is about 50 h at 2 CPUs each, as wave 2 used: 99 CPU-hours, rounded up to 120.
