```yaml
card:
  hypothesis: >-
    On multi_galaxy_hard N=40 (HST MGE), with the same-redshift source label swap
    (autolens_inference#79) fixed, at least one af.NSS setting at 250-500 live points,
    re-run fresh on the one fixed model and dataset hash, recovers every source parameter
    within 3σ of truth and reaches the likelihood at truth, in less wall-clock than
    Nautilus live500 on the same A100.
  protocol: >-
    Two parts. (1) Retrospective re-read, descriptive only: the autolens_inference#78 rows
    with #79 fixed (per-source truth offsets in σ; max log-likelihood minus log-likelihood
    at truth). These results were seen before this card was written, so the re-read only
    names candidate NSS settings and cannot confirm the hypothesis. (2) Prospective
    confirmation: re-run the candidate NSS settings and the Nautilus live500 jax_gpu leg on
    the same model and dataset hash. The criteria in the hypothesis are frozen at this
    card's commit, before any part-2 result exists; only part-2 rows test it.
  stop: >-
    The part-2 rows are in and the NSS settings to carry into phase 2 are named from them,
    or the human parks it.
  compute: {packets: 2, partition: gpu, cpu-hours: 0, gpu-hours: 72}
  proposer: samplers-faculty
  routes: [insight]
```

# multi_galaxy_hard N=40: label-swap fix and the NSS settings to carry forward (phase 1)

Type: research
Target: autolens_inference
Campaign: multi-galaxy-hard-samplers
Filed: 2026-12-20 (human choice in chat: the campaign's next step carries Adaptation's first Insight card, PyAutoBrain#869)

## Intent

Phase 1 of the `multi-galaxy-hard-samplers` campaign, from its `next:` line. autolens_inference
PR #78 landed the N=40 sampler rows: Nautilus live150 and live500 (A100 jax_gpu, numba_cpu) and
nine af.NSS settings, all on one model and dataset hash. Per-source truth offsets cannot be read
until the label swap of the two same-redshift MGE sources (autolens_inference#79) is fixed.

> **2026-12-22:** autolens_inference#79 is closed (PR #80, merged 2026-12-17), so step 1 is done. Phase 2's
> fixed problems have also merged (PRs #82 and #89). The card above is unchanged.

> **2026-12-24:** the card's `cortex` route was removed, because Adaptation no longer reports to
> the Cortex (human decision). The hypothesis, protocol, stop rule and compute are unchanged.

## Steps

1. Fix the label swap (autolens_inference#79) so each source's truth offset compares like with like.
2. Retrospective re-read (card protocol part 1): read the #78 rows with #79 fixed and name the
   candidate NSS settings. This step is descriptive; it cannot confirm the hypothesis.
3. Prospective confirmation (card protocol part 2), on GPU in two packets: the candidate NSS
   settings (#78's finished candidates took about 3 to 3.6 h each; setting A, 500/100/5, was
   killed at its 12 h limit), and the Nautilus live500 jax_gpu leg alone with a 48 h limit
   (killed at 16 h in #78).
4. Name the NSS settings to carry into phase 2 from the part-2 rows; phase 2 adds fixed-stage
   problems so the Nautilus-only SLaM setups gain a second sampler on the Inference Results table.

The numba_cpu Nautilus live500 leg (killed at 4 days on 8 `ral` cores in #78) is not part of
this card: it is its own task, `tasks/multi_galaxy_hard_nautilus_live500_numba_cpu.md`.

The card's verdict is proposed by the samplers faculty and ruled by the human; this file never
records acceptance.
