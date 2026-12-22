# PyAutoInsight — inference control room

<!-- insight-inputs:ebbdc91a7f7bbc47c6d24e0d6bf6442a1e87ef934efc0c413673f3a7f2deb744 -->

| Where | Count |
|---|---:|
| [Projects](#evidence) | 2 |
| [Records](#evidence) | 13937 |
| [Comparisons](#evidence) | 0 |
| [Cached](#evidence) | 0 |
| [Failed](#evidence) | 0 |

<!-- insight-campaigns:7e50dbb1564e55fa1fcc52ebf023101bafbfd4fb238d7cc54d9f451c76d4219c -->
## Check in on all inference work

Copy this into one chat. Add a campaign focus or idea before or after it, or leave it unchanged.

```text
Use PyAutoInsight as the home for inference work in this ongoing chat. Read PyAutoInsight/AGENTS.md and CHECKIN.md, then the campaign ledger, relevant tasks and registered project evidence. Use the existing Brain samplers faculty when advice on sampler coverage or selection would help, and project-owned drivers for execution.

When I give no particular direction, review every open campaign and task for changes since the last check-in: results, jobs, PRs, releases, blockers and recorded next steps. Give me a concise campaign-by-campaign summary and a proposed priority order. Distinguish verified updates from stale, missing or unavailable evidence.

When I name a campaign, sampler, result or idea, make that the main focus. Help me inspect diagnostics, understand an unsuccessful run, compare inference methods, identify missing evidence, design a benchmark or develop a new campaign. Bring in related work where useful; do not repeat the full campaign review on every follow-up.

Assess comparisons against the campaign’s stated objectives and acceptance criteria. Consider convergence, sampling quality, agreement with reference results, robustness and computational cost where relevant. Make differences in models, priors, datasets, hardware, precision, stopping rules and resource budgets explicit. Do not rank incompatible runs or treat speed alone as success.

Discuss proposed experiments with me, explaining what they would establish and the resources they need. Help turn agreed direction into concrete campaign tasks. Keep inference intent and pending domain work in Insight, execution and raw results in project repositories, scientific observations and my conclusions in Cortex, and bounded implementation work in Mind.

Update the Insight ledger with verified facts and dated source links, regenerate the board and persist changes through the repository workflow. Keep review dates separate from evidence freshness. Distinguish completed execution from scientific acceptance, and proposed interpretations from conclusions I have accepted.

Carry clearly authorized work through the appropriate procedure, retaining decisions and approvals already given in this conversation. Launch compute or change defaults, baselines or campaign direction only when authorized; a general check-in does not authorize those actions.

After taking action, report what changed, what the evidence supports and what remains unresolved. Continue subsequent inference work in this chat and stop at the session deliverable without scheduling background follow-up.
```

Last check-in: 2026-10-18T17:00:00Z.

## Active campaigns

| Campaign | Recent progress | Next steps |
|---|---|---|
| [Point-source sampler admission](https://github.com/PyAutoLabs/autolens_inference/blob/146a84346eaa51eda158634cae520d677f3e6213/wiki/project/state.md) | 2 October project record reports five Nautilus seeds; no gradient-sampler admission measurement. | As of 2026-12-09 the point_source/simple setup carries multi_start_adam and multi_start_adam_n3000 rows (five seeds each, jax_cpu and jax_gpu) beside five Nautilus seeds, shown in the Inference Results table. Assess a bounded gradient-sampler admission proposal with the human; no new job is authorized. |
| [Graphical and EP inference coordination](https://github.com/PyAutoLabs/PyAutoMind/blob/8dd1edc7e04c960daae3663513c61395823eddb0/draft/research/graphical_ep/ep_campaign.md) | 2026-10-23 — PyAutoFit#1711 (zero-SUCCESS factors are converged NO_CHANGE updates; criterion 6 amended, Cortex#75) and | Parked 2026-12-09 (kept, not deleted); resume on a human go. Last next step: Two wave-1 findings shipped (PyAutoFit#1712, #1714; pending release). Human decisions next: the tail-stable TruncatedNormalMessage.log_partition prompt and the loggaussian moments prompt (message maths), then the three human-gated reruns (slope moments, ic50 from N=50 with mean-field widths, ep_toy wave-2 go). |
| [Analytic Gaussian ensemble and control calibration](https://github.com/PyAutoLabs/PyAutoCortex/blob/5fa4eb98d10ba1297dd13d950a6a122bd504a5c7/projects/analytic_gaussian.md) | 2026-10-23 reconciled against Cortex 5fa4eb98: wave 1 (342413, 200 seeds at N=5) accepted as the baseline R-20260910-04 — autofit EP exact on the Gaussian leg, leg B sigma misses as pre-registered (78/200), collapse 0/200. Astra and an independent Opus review favour an under-calibrated mu threshold on criterion 2 and flag the per-site sigma&gt;0 clip (analytic_ep_minimal.py:333) as the one audit target. | Parked 2026-12-09 (kept, not deleted); resume on a human go. Last next step: Run the planned diagnostic (archive/tasks/analytic_gaussian/minimal_ep_legb_mu_threshold.md) on a passing, an edge and the worst mu seed; N=25 stays written but unsubmitted until it lands. |
| [N=50 NUTS versus three EP repeats](https://github.com/PyAutoLabs/PyAutoCortex/blob/5fa4eb98d10ba1297dd13d950a6a122bd504a5c7/projects/ep_toy_gaussian.md) | 2026-10-23 reconciled against Cortex 5fa4eb98: wave 1 (342639 + 342640_[0-2]) failed on infrastructure — EP x3 on EMFILE (fixed by PyAutoFit#1632/#1634, in the RAL mirror 404b3e5f7), NUTS on OOM at 8 GB during XLA compilation. Wave 2 is prepared but not submitted (submit_nuts raised to 64 GB, submit_ep unchanged at 8 GB). The N=50 collapse question is unanswered. | Parked 2026-12-09 (kept, not deleted); resume on a human go. Last next step: Human go; then add the n50_seed42_w2 toy.SAMPLES entry, push, and submit NUTS (64 GB) then EP with SAMPLE=n50_seed42_w2 exported. |
| [Hierarchical slope recovery at scale](https://github.com/PyAutoLabs/PyAutoCortex/blob/5fa4eb98d10ba1297dd13d950a6a122bd504a5c7/projects/slope_hierarchy_scale.md) | 2026-10-23 reconciled against Cortex 5fa4eb98: N=25 graphical baselines in — joint NUTS (342350_0) mean 1.994 [1.976, 2.014], sigma 0.087 [0.074, 0.104] vs truth 2.0/0.1; per-lens naive parent 1.999/0.089. The EP arm returned the prior on the Laplace projection (343299: hierarchical factor 0/50 SUCCESS). The cure PyAutoFit#1656 (projection=moments) is released in 2026.10.7.1. | Parked 2026-12-09 (kept, not deleted); resume on a human go. Last next step: Rerun the N=25 EP arm with projection=moments on a private PyAutoFit checkout on RAL and compare its scatter against the NUTS baseline (human-gated); write the NUTS summary JSON offline from z_vault/sample_n25_seed42 samples.csv. |
| [IC50 EP and graphical scale ladder](https://github.com/PyAutoLabs/PyAutoCortex/blob/5fa4eb98d10ba1297dd13d950a6a122bd504a5c7/projects/ic50_workspace.md) | 2026-10-23 reconciled against Cortex 5fa4eb98: EP passes N=5/10/25 (coef_mean within 3 sigma; 26/50/140 s per sweep) and died at N=50 on a projection assert, now cured by PyAutoFit#1655 (ProjectionException recovery, released 2026.10.7.1). Graphical is cheaper but overconfident beyond N=25; EP hill_coef widths are not yet comparable because util.py reports factor-message widths. | Parked 2026-12-09 (kept, not deleted); resume on a human go. Last next step: Rerun the EP ladder on a private PyAutoFit checkout with output on and a fixed seed, report hill_coef widths from the mean field (human-gated), then give ep_lbfgs_jax a witness as the scale lever. |
| [multi_galaxy_hard N=40 (HST MGE): Nautilus versus af.NSS on one fixed single-search problem](https://github.com/PyAutoLabs/autolens_inference/pull/78) | autolens_inference PR #78 (merged 2026-12-07) landed the N=40 sampler rows: Nautilus live150 and live500 (A100 jax_gpu, numba_cpu) and nine af.NSS settings, all on one model and dataset hash. The Nautilus live150 run ends far below the likelihood at truth; four NSS settings at 250-500 live points reach it. Both live500 Nautilus legs and one NSS leg failed (SystemExit 143). | Fix the label swap of the two same-redshift MGE sources (autolens_inference#79) before reading per-source truth offsets; decide which NSS settings to carry forward; phase 2 adds fixed-stage problems so the Nautilus-only SLaM setups gain a second sampler on the Inference Results table. |
| [gaussian_x3 release check: does the wave-2 evidence leader still hold at the current PyAutoFit release](https://github.com/PyAutoLabs/autofit_inference/blob/abd90371cf0176f1a3c6e6f7a700c1c8a672b299/catalogue/search_catalogue.json) — awaiting-ruling | Card approved by the human in chat 2026-12-20 (&quot;Approve the card&quot;). Needs the autofit_inference --release-check mode (autofit_inference#23) merged before it can run. | One local step (Adaptation, first live campaign): run task nss_blend_release_check (af.NSS n_live_200_mcmc_steps_50 on gaussian_x3_blend data_seed1, 30 seeds at PyAutoFit 2026.12.20.1, --release-check), open the results PR, then the card&#x27;s frozen protocol proposes the verdict. |

## Active tasks

| Task | Campaign | Status | Priority | Next step |
|---|---|---|---|---|
| [multi_galaxy_hard N=40 phase 1: label-swap fix and the NSS settings to carry forward](https://github.com/PyAutoLabs/PyAutoInsight/blob/main/tasks/multi_galaxy_hard_nss_phase1.md) | multi-galaxy-hard-samplers | ready | normal | Fix the same-redshift source label swap (autolens_inference#79), re-read the #78 rows to name candidate NSS settings (descriptive only), then confirm them in fresh GPU runs against Nautilus live500 under the card&#x27;s frozen criteria and name the NSS settings for phase 2. |
| [multi_galaxy_hard N=40: re-run the Nautilus live500 numba_cpu leg](https://github.com/PyAutoLabs/PyAutoInsight/blob/main/tasks/multi_galaxy_hard_nautilus_live500_numba_cpu.md) | multi-galaxy-hard-samplers | ready | normal | Uncarded: add a card with ral compute before it runs (killed at 4 days on 8 cores in #78). |
| [Drop the 1e-3 prior centring for shear / multipole / ell_comps in the benchmark](https://github.com/PyAutoLabs/PyAutoInsight/blob/main/tasks/drop_1e3_prior_centring_after_631.md) | slam-hst-base | ready | normal | Unblocked 2026-12-09: PyAutoGalaxy#634 (finite jax.grad at zero shear / multipole / ell_comps) merged 2026-09-27. Confirm the release that carries it before changing priors; retain the zero-centre gradient witness. |
| [EP campaign — phase map for the 2026 Q3 graphical/EP push](https://github.com/PyAutoLabs/PyAutoInsight/blob/main/tasks/ep_campaign.md) | graphical-ep | parked | high | Parked 2026-12-09 (kept, not deleted); resume on a human go. Last next step: Reconciled 2026-10-23 in tasks/ep_campaign_state_2026-10-23.md (the original map stays byte-preserved); human gates: three EP reruns and PyAutoFit#1711 review. This campaign map is never issued or bulk scheduled. |
| [Expectation Propagation Scale-Up — Scoping](https://github.com/PyAutoLabs/PyAutoInsight/blob/main/tasks/ep_scoping.md) | graphical-ep | parked | high | Parked 2026-12-09 (kept, not deleted); resume on a human go. Last next step: Reconcile completed wrapper work and Pulse profiling ownership before selecting a bounded remaining inference phase. |
| [Graphical Model Scale-Up — Scoping](https://github.com/PyAutoLabs/PyAutoInsight/blob/main/tasks/graphical_scoping.md) | graphical-ep | parked | high | Parked 2026-12-09 (kept, not deleted); resume on a human go. Last next step: Reconcile current Cortex scale results and library dependencies; select one bounded inference phase with a witness. |
| [NUTS/HMC trial on validated likelihoods](https://github.com/PyAutoLabs/PyAutoInsight/blob/main/tasks/gradient_sampler_validated_likelihoods.md) | point-source-admission | parked | normal | Parked 2026-12-09 (kept, not deleted); resume on a human go. Last next step: An unscoped idea, not permission to submit: reconcile point-source admission with imaging and weak-lensing candidate targets. |
| [gaussian_x3 release check: NSS 50-step on the blend at PyAutoFit 2026.12.20.1](https://github.com/PyAutoLabs/PyAutoInsight/blob/main/tasks/nss_blend_release_check.md) | gaussian-x3-release-drift | ready | normal | Run 30 seeds locally with --release-check (after autofit_inference#23 merges), commit rows under results/release_checks/pyautofit_2026.12.20.1/ and open the results PR. |

[Ledger](https://github.com/PyAutoLabs/PyAutoInsight/blob/main/campaigns.yaml)

Parked statuses: awaiting-compute-go waits for the human's /go on its RAL packet. awaiting-ruling waits for the human's ruling on a proposed verdict.

## Inference Results


<!-- insight:instance name=lens receipt=284f8c0e5dae19a37dd3ec1a2a854423c189ab5f outcome=ok shown=284f8c0e5dae19a37dd3ec1a2a854423c189ab5f -->
### autolens_inference
Capture source branch: main; revision: 284f8c0e5dae19a37dd3ec1a2a854423c189ab5f; fetched 2026-12-22T18:29:07Z; latest attempt 2026-12-22T18:29:07Z.

<!-- insight:instance name=fit receipt=d42a780cf3a0274ccd57eabb143bdf383d5495c9 outcome=ok shown=d42a780cf3a0274ccd57eabb143bdf383d5495c9 -->
### autofit_inference
Capture source branch: main; revision: d42a780cf3a0274ccd57eabb143bdf383d5495c9; fetched 2026-12-21T12:48:32Z; latest attempt 2026-12-21T12:48:32Z.

### Comparison problems

| Problem | Sampler | Hardware | Runs | Likelihood evals | Wall time (h) | s/eval | Accuracy | Accepted |
|---|---|---|---:|---:|---:|---:|---|---|
| **PyAutoLens / Simple cluster, image plane** | **nautilus · live100 (baseline)** | **hpc_a100 · jax_gpu** | **3** | **21,300** | **0.27** | **0.0436** | **3.64σ max offset** | **3/3** |
| PyAutoLens / Simple cluster, image plane | nss · live200 | hpc_a100 · jax_gpu | 3 | 91,702 | 0.45 | 0.0183 | 3.59σ max offset | 3/3 |
| PyAutoLens / Simple cluster, source plane | nautilus · live100 (baseline) | hpc_a100 · jax_gpu | 3 | 21,650 | 0.13 | 0.0225 | 6.67σ max offset | 3/3 |
| **PyAutoLens / Simple cluster, source plane** | **nss · live200** | **hpc_a100 · jax_gpu** | **3** | **91,783** | **0.11** | **0.00443** | **3.08σ max offset** | **3/3** |
| **PyAutoLens / Euclid Delaunay group SLaM** | **nautilus · live200 (baseline)** | **hpc_a100 · jax_gpu** | **3** | **41,860** | **0.51** | **0.0439** | **5.38σ max offset** | **3/3** |
| PyAutoLens / Euclid Delaunay group SLaM | nss · live200 | hpc_a100 · jax_gpu | 3 | 167,745 | 7.16 | 0.155 | 5.79σ max offset | 3/3 |
| **PyAutoLens / Euclid MGE group SLaM** | **nautilus · live150 (baseline)** | **hpc_a100 · jax_gpu** | **3** | **47,560** | **0.23** | **0.0175** | **2.00σ max offset** | **3/3** |
| PyAutoLens / Euclid MGE group SLaM | nss · live200 | hpc_a100 · jax_gpu | 3 | 193,994 | 0.31 | 0.00554 | 2.08σ max offset | 3/3 |
| **PyAutoLens / Euclid rectangular group SLaM** | **nautilus · live150 (baseline)** | **hpc_a100 · jax_gpu** | **3** | **23,900** | **0.26** | **0.0399** | **4.25σ max offset** | **3/3** |
| PyAutoLens / Euclid rectangular group SLaM | nss · live200 | hpc_a100 · jax_gpu | 3 | 147,203 | 4.63 | 0.114 | 4.19σ max offset | 3/3 |
| PyAutoLens / HST Delaunay SLaM | nautilus · live150 (baseline) | hpc_a100 · jax_gpu | 3 | 35,560 | 0.44 | 0.0431 | 10.49σ max offset | 0/3 |
| PyAutoLens / HST Delaunay SLaM | no other sampler with an accepted answer |  |  |  |  |  |  |  |
| **PyAutoLens / HST DelaunayNN SLaM** | **nautilus · live150 (baseline)** | **hpc_a100 · jax_gpu** | **3** | **24,300** | **0.43** | **0.0648** | **18.11σ max offset** | **3/3** |
| PyAutoLens / HST DelaunayNN SLaM | nss · live200 | hpc_a100 · jax_gpu | 3 | 172,404 | 9.92 | 0.203 | 16.12σ max offset | 3/3 |
| **PyAutoLens / HST MGE SLaM** | **nautilus · live150 (baseline)** | **hpc_a100 · jax_gpu** | **3** | **45,440** | **0.16** | **0.0137** | **1.24σ max offset** | **3/3** |
| PyAutoLens / HST MGE SLaM | nss · live200 | hpc_a100 · jax_gpu | 3 | 218,990 | 0.24 | 0.0041 | 1.27σ max offset | 3/3 |
| **PyAutoLens / HST rectangular SLaM** | **nautilus · live150 (baseline)** | **hpc_a100 · jax_gpu** | **3** | **24,480** | **0.18** | **0.0262** | **4.50σ max offset** | **3/3** |
| PyAutoLens / HST rectangular SLaM | nss · live200 | hpc_a100 · jax_gpu | 3 | 221,047 | 3.30 | 0.0537 | 2.67σ max offset | 2/3 |
| **PyAutoLens / SMA Delaunay SLaM** | **nautilus · live150 (baseline)** | **hpc_a100 · jax_gpu** | **3** | **57,580** | **1.34** | **0.0837** | **1.57σ max offset** | **3/3** |
| PyAutoLens / SMA Delaunay SLaM | nss · live200 | hpc_a100 · jax_gpu | 3 | 264,155 | 2.78 | 0.0378 | 1.78σ max offset | 3/3 |
| **PyAutoLens / SMA MGE SLaM** | **nautilus · live150 (baseline)** | **hpc_a100 · jax_gpu** | **3** | **4,340** | **0.03** | **0.0279** | **1.90σ max offset** | **3/3** |
| PyAutoLens / SMA MGE SLaM | nss · live200 | hpc_a100 · jax_gpu | 3 | 22,613 | 0.07 | 0.0104 | 1.88σ max offset | 3/3 |
| **PyAutoLens / SMA rectangular SLaM** | **nautilus · live150 (baseline)** | **hpc_a100 · jax_gpu** | **3** | **4,900** | **0.05** | **0.0328** | **1.47σ max offset** | **3/3** |
| PyAutoLens / SMA rectangular SLaM | nss · live200 | hpc_a100 · jax_gpu | 3 | 49,214 | 0.60 | 0.0445 | 1.53σ max offset | 3/3 |
| PyAutoLens / HST Delaunay multi-dataset SLaM | nautilus · live150 (baseline) | hpc_a100 · jax_gpu | 3 | 83,840 | 1.76 | 0.0761 | 24.49σ max offset | 0/3 |
| PyAutoLens / HST Delaunay multi-dataset SLaM | no other sampler with an accepted answer |  |  |  |  |  |  |  |
| **PyAutoLens / HST Delaunay multi-galaxy SLaM** | **nautilus · live250 (baseline)** | **hpc_a100 · jax_gpu** | **3** | **96,900** | **1.06** | **0.0395** | **3.63σ max offset** | **3/3** |
| PyAutoLens / HST Delaunay multi-galaxy SLaM | nss · live200 | hpc_a100 · jax_gpu | 3 | 197,606 | 7.65 | 0.139 | 3.44σ max offset | 3/3 |
| PyAutoLens / HST MGE multi-galaxy SLaM | nautilus · live250 (baseline) | hpc_a100 · jax_gpu | 3 | 137,460 | 0.81 | 0.0211 | 3.70σ max offset | 3/3 |
| **PyAutoLens / HST MGE multi-galaxy SLaM** | **nss · live200** | **hpc_a100 · jax_gpu** | **3** | **342,514** | **0.48** | **0.00504** | **3.38σ max offset** | **3/3** |
| **PyAutoLens / HST rectangular multi-galaxy SLaM** | **nautilus · live250 (baseline)** | **hpc_a100 · jax_gpu** | **3** | **73,940** | **0.63** | **0.0307** | **4.01σ max offset** | **3/3** |
| PyAutoLens / HST rectangular multi-galaxy SLaM | nss · live200 | hpc_a100 · jax_gpu | 3 | 204,527 | 5.35 | 0.0942 | 3.42σ max offset | 3/3 |
| PyAutoLens / HST Delaunay multi-galaxy hard (N=35) search | nautilus · live150 (baseline) | hpc_a100 · jax_gpu | 1 | 453,480 | 6.32 | 0.0502 | ln Z 22,620.28 | unknown |
| PyAutoLens / HST Delaunay multi-galaxy hard (N=35) search | no other sampler with an accepted answer |  |  |  |  |  |  |  |
| PyAutoLens / HST MGE multi-galaxy hard (N=40) search | nautilus · live150 (baseline) | hpc_a100 · jax_gpu | 1 | 293,800 | 0.84 | 0.0103 | ln Z -479,257.63 | unknown |
| PyAutoLens / HST MGE multi-galaxy hard (N=40) search | no other sampler with an accepted answer |  |  |  |  |  |  |  |
| PyAutoLens / HST rectangular multi-galaxy hard (N=37) search | nautilus · live500 (baseline) | hpc_a100 · jax_gpu | 1 | — | 16.00 | — | — | 0/1 |
| PyAutoLens / HST rectangular multi-galaxy hard (N=37) search | no other sampler with an accepted answer |  |  |  |  |  |  |  |
| **PyAutoLens / Simple point source, image plane** | **nautilus · live100 (baseline)** | **hpc_a100 · jax_gpu** | **3** | **5,000** | **0.03** | **0.024** | **0.35σ max offset** | **3/3** |
| PyAutoLens / Simple point source, image plane | nss · live200 | hpc_a100 · jax_gpu | 3 | 66,598 | 0.05 | 0.00264 | 0.42σ max offset | 3/3 |
| **PyAutoLens / Simple point source** | **nautilus (baseline)** | **hpc_a100 · jax_cpu** | **5** | **4,800** | **0.02** | **0.0129** | **0.71σ max offset** | **5/5** |
| PyAutoLens / Simple point source | no other sampler with an accepted answer |  |  |  |  |  |  |  |
| **PyAutoLens / Simple weak lensing, isothermal** | **nautilus · live100 (baseline)** | **hpc_a100 · jax_gpu** | **3** | **2,500** | **0.01** | **0.0115** | **1.03σ max offset** | **3/3** |
| PyAutoLens / Simple weak lensing, isothermal | nss · live200 | hpc_a100 · jax_gpu | 3 | 29,537 | 0.02 | 0.00201 | 1.01σ max offset | 3/3 |
| PyAutoFit / gaussian_x3_blend · jax_cpu (gaussian_x3@2) | nautilus · n_live_100 (baseline) | ral · jax_cpu | 250 | 19,150 | 0.07 | 0.013 | ln Z 127.49 | 250/250 |
| **PyAutoFit / gaussian_x3_blend · jax_cpu (gaussian_x3@2)** | **multi_start_prodigy · starts_48_steps_300** | **ral · jax_cpu** | **250** | **—** | **0.00** | **—** | **—** | **152/250** |
| **PyAutoFit / gaussian_x3_blend · numpy (gaussian_x3@2)** | **nautilus · n_live_100 (baseline)** | **ral · numpy** | **250** | **19,150** | **0.07** | **0.0129** | **ln Z 127.49** | **250/250** |
| PyAutoFit / gaussian_x3_blend · numpy (gaussian_x3@2) | no other sampler with an accepted answer |  |  |  |  |  |  |  |
| PyAutoFit / gaussian_x3_separated · jax_cpu (gaussian_x3@2) | nautilus · n_live_200 (baseline) | ral · jax_cpu | 250 | 29,900 | 0.08 | 0.00984 | ln Z 123.02 | 250/250 |
| **PyAutoFit / gaussian_x3_separated · jax_cpu (gaussian_x3@2)** | **multi_start_prodigy · starts_48_steps_300** | **ral · jax_cpu** | **250** | **—** | **0.00** | **—** | **—** | **250/250** |
| PyAutoFit / gaussian_x3_separated · numpy (gaussian_x3@2) | nautilus · n_live_200 (baseline) | ral · numpy | 250 | 29,900 | 0.08 | 0.00995 | ln Z 123.02 | 250/250 |
| **PyAutoFit / gaussian_x3_separated · numpy (gaussian_x3@2)** | **dynesty_dynamic** | **ral · numpy** | **250** | **201,780** | **0.02** | **0.000413** | **ln Z 123.62** | **145/250** |


<!-- decision-history:ea457cc1e93b234e71ba912e59e2cd8feaef29a9781a0b1e265b4c004f04d0bd -->
## Decision History

- <a href="https://github.com/PyAutoLabs/PyAutoInsight/blob/main/decisions/hst-cleanslate-drop-numba-dense.md">Drop the numba_cpu dense leg from the HST clean-slate campaign</a>

## Sampler candidates

[Browse candidates and copy investigation prompts](https://pyautolabs.github.io/PyAutoInsight/#sampler-candidates)

- [dynesty](https://arxiv.org/abs/1904.02180): integrated: DynestyStatic and DynestyDynamic. not_assessed: this literature review establishes no benchmark result.
- [Nautilus](https://arxiv.org/abs/2306.16923): integrated: Nautilus. not_assessed: this literature review establishes no benchmark result.
- [BlackJAX NUTS](https://arxiv.org/abs/2402.10797): integrated: BlackJAXNUTS. not_assessed: this literature review establishes no benchmark result.
- [UltraNest](https://arxiv.org/abs/2101.09604): prospective: no PyAutoFit search wrapper found. not_assessed: this literature review establishes no benchmark result.
- [pocoMC](https://arxiv.org/abs/2207.05660): prospective: no PyAutoFit search wrapper found. not_assessed: this literature review establishes no benchmark result.
