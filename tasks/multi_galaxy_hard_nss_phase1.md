```yaml
card:
  hypothesis: >-
    On multi_galaxy_hard N=40 (HST MGE), once the same-redshift source label swap
    (autolens_inference#79) is fixed, at least one af.NSS setting at 250-500 live points
    recovers every source parameter within 3σ of truth and reaches the likelihood at truth,
    in less wall-clock than Nautilus live500.
  protocol: >-
    Re-read the autolens_inference#78 rows with #79 fixed: per-source truth offsets in σ and
    max log-likelihood minus log-likelihood at truth, on the one fixed model and dataset hash;
    re-run the three legs that exited 143. Thresholds above are frozen here.
  stop: >-
    The NSS settings to carry into phase 2 are named from the re-read rows, or the human parks it.
  compute: {packets: 1, partition: gpu, cpu-hours: 0, gpu-hours: 8}
  proposer: samplers-faculty
  routes: [insight, cortex]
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

## Steps

1. Fix the label swap (autolens_inference#79) so each source's truth offset compares like with like.
2. Re-read the #78 rows under the card's frozen protocol; re-run the three legs that exited 143
   (both Nautilus live500 legs and one NSS leg).
3. Name the NSS settings to carry into phase 2, which adds fixed-stage problems so the
   Nautilus-only SLaM setups gain a second sampler on the Inference Results table.

The card's verdict is proposed by the samplers faculty and ruled by the human; this file never
records acceptance.
