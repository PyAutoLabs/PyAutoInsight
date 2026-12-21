```yaml
card:
  hypothesis: >-
    At PyAutoFit 2026.12.20.1, af.NSS (n_live 200, 50 MCMC steps) on gaussian_x3_blend
    data_seed1, jax_cpu fp64, is accepted under gaussian_x3@2 at a rate consistent with
    wave 2 (158/250 at pin df6d218f10cd; Wilson 95% [0.571, 0.689]).
  protocol: >-
    Search seeds 0-29, one run each, on the laptop CPU (config local_jax_cpu_fp64,
    warm compile cache), run with --wave 2 --release-check (autofit_inference#23), with
    rows written under results/release_checks/pyautofit_2026.12.20.1/ through
    --results-root, outside results/searches/, so the wave-2 judge, catalogue and
    exporter never see them. Each row carries the runner's gaussian_x3@2 verdict
    (_protocol.verdict against the committed jax_cpu data_seed1 reference); a run that
    errors or is killed counts as rejected. With k accepted of
    the n judged (n >= 20, else inconclusive), the Wilson 95% interval of k/n decides:
    regression if its upper bound is below 0.571 (n=30: k <= 11), improvement if its
    lower bound is above 0.689 (n=30: k >= 26), otherwise consistent (n=30: 12-25).
    The thresholds and cut-offs are frozen at this card's commit, before any row exists.
  stop: >-
    The 30 rows (or at least 20, if the 30-minute cap cut the pilot short) are merged
    and judged, or the human parks it.
  compute: {packets: 0, partition: ral, cpu-hours: 0, gpu-hours: 0}
  proposer: protocol
  routes: [insight]
```

# gaussian_x3 release check: NSS 50-step on the blend at PyAutoFit 2026.12.20.1

Type: research
Target: autofit_inference
Campaign: gaussian-x3-release-drift
Filed: 2026-12-20 (human approval of the card in chat: "Approve the card"; the first live Adaptation campaign)
Blocked-by: PyAutoLabs/autofit_inference#23 (the `--release-check` mode)

## Intent

Wave 2 of the `gaussian_x3` search benchmark ran at PyAutoFit pin `df6d218f10cd`
(autofit_inference#12, `inference-summary@3`). Its evidence leader on the blend, af.NSS
`n_live_200_mcmc_steps_50` on jax_cpu, was accepted in 158 of 250 runs (63.2 %; 29 of 50
on data_seed1), with a median run of 20.5 s. Several PyAutoFit releases have shipped
since, including the move from jax 0.10 to 0.12. This task asks whether that leader still
behaves the same at the current release, on a run small enough for a local pilot.

## Steps

1. In an `autofit_inference` worktree, run the leaf
   `scripts/gaussian_x3_blend/searches/nss/gaussian_x3.py` with
   `--settings n_live_200_mcmc_steps_50 --config-name local_jax_cpu_fp64 --data-seed 1
   --wave 2 --release-check --results-root results/release_checks/pyautofit_2026.12.20.1
   --seed <s>`
   for search seeds 0-29, one at a time, under the worker's 30-minute cap. Check that
   each row records PyAutoFit at or after 2026.12.20.1; say which commit.
2. Read each row's `scientific` block: the runner writes the `gaussian_x3@2` verdict
   (`searches._protocol.verdict` against the committed
   `results/reference/gaussian_x3_blend/jax_cpu` reference, data_seed1, and the committed
   evidence offsets) at write time. Count a run that errored or was killed as rejected.
3. Commit the rows and a short judged table (seed, verdict, reason, wall) under
   `results/release_checks/pyautofit_2026.12.20.1/`, and open the results PR. Nothing
   under `results/searches/`, `catalogue/` or the wave-2 accounting changes.
4. After the human's merge, the frozen protocol in the card proposes the verdict:
   regression, consistent or improvement, or inconclusive if fewer than 20 rows were
   judged.

The verdict is proposed by the card's frozen protocol and ruled by the human; this file
never records acceptance.
