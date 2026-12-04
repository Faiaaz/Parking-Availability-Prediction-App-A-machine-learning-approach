# Observation-quality and spatial-shift calibration: Birmingham pilot

## Evidence status
Real-data exploratory validation; no publication-ready novelty or solution claimed. Uploaded UCI Parking Birmingham archive, 35,717 rows; 385 invalid removed, 216 exact duplicates removed, 35,116 retained, 30 sites. Eligible origins: 31,327 (30 min), 23,916 (60 min), 20,534 (120 min), nearest within five minutes. This is reference observation availability, not true ground truth. Site-level held-out testing with seeds 42/43/44 and three folds each; common chronological 45/15/15/25% timestamp splits, label-boundary purge. 27 level-model fold/horizon runs; nine additional anchored-model fold runs at 60 minutes. All 8 existing integrity tests passed. Additional daytime burst is a sensitivity scenario. Original six degraded scenarios remain the primary subset; aggregate all eight scenarios is supplementary. Different seeds vary source sites and corruption realizations but reuse facilities and dates. All methods use training/calibration source data only, same future reference target per scenario. No test labels used in individual model fitting, but anchor target was chosen after inspecting level-model test results, so results are exploratory.

## Results (equal-site weighting, mean over seeds/conditions; fractions)
| Horizon | Method | Coverage | Width | Interval score |
|---|---|---:|---:|---:|
| 30 | Augmented split | .8025 | .1774 | .4401 |
| 30 | CQR | .8193 | .1785 | .3218 |
| 30 | Site max | .9496 | .3673 | .4487 |
| 60 | Augmented split | .8077 | .2352 | .5563 |
| 60 | Paired residual | .7114 | .1955 | .5963 |
| 60 | CQR | .8145 | .2393 | .4311 |
| 60 | Site max | .9597 | .4956 | .5808 |
| 60 | Anchored CQR | .8617 | .2141 | .3751 |
| 120 | Augmented split | .7762 | .3202 | .7776 |
| 120 | CQR | .7779 | .3377 | .6602 |
| 120 | Site max | .9564 | .6227 | .7281 |

Primary 60-min six original degradation conditions: augmented split .7950 coverage, .2351 width, .5902 score; paired .7059/.2009/.6220; CQR .8088/.2459/.4484; site max .9553/.4958/.5944; anchored CQR .8513/.2227/.4006. No method meets all practical criteria. Site max attains over 90% mean but intervals are very broad and worst site .7219 at 60 min (all conditions); site max is not a guarantee. The paired-scale hypothesis is not supported, even compared with direct residual scale (.7198 coverage at 60 min). CQR improves proper interval score. For augmented split, original row-weighted decomposition averaged across seeds, folds and seven degraded conditions: quality -4.79 pp; location contrast -7.76 pp; interaction -1.70 pp. Location contrast observational, not causal. Daytime burst coverage .827 vs original burst .847 (equal-site means); constant delay .688. Thus different perturbations matter.

## Exploratory predictor change
Instead of predicting level y, fit model to y-last; add last back to point prediction and quantile bounds. For missing entire history last=.5 fallback from original code; this is a limitation. The unchanged CQR adjustment then calibrates the resulting bounds. At 60 minutes across all eight conditions: coverage +4.72 pp, mean width -2.51 pp, score -.0560, site-weighted MAE -.00531. Matched 10,000 site bootstrap sensitivity intervals: coverage +1.56 to +8.46 pp; width -3.20 to -1.84 pp; interval score -.1086 to -.0214. These are descriptive conditional intervals, not independent population-level inference or proof of novelty. Equal-site and pooled metrics differ; pooled fold/condition averaged point MAE changes from .07004 to .06576. NIA North (mean recorded rate .08149; 147 valid records; only 11 final eligible 60-min origins on one day) improved from CQR 10.23% to 49.24% coverage across seeds; not a stable estimate of long-term site performance. This suggests predictor bias can be a mechanism, not proof it explains all transfer failure. Reference-only anchored CQR 90.51%, delay 79.14%, noise10 79.59%; degradation still matters.

## Next validation
Lock anchor and level models before external test on SFpark and suitable Melbourne aggregated occupancy with consistent horizons and capacity definitions; no tuning on external test. Use historical site state only, compare a persistence-centered predictor, clean-only and augmented training, CQR, group/site robust and relevant missingness-aware baselines. Separate entirely held-out corruption mechanisms, test missing-not-at-random and realistic delays, analyze calibration by reference availability, capacity, residual bias, and quality. Use per-site/day block uncertainty, report test-origin counts and site-balanced and row-weighted metrics. Investigate whether source-site residual heterogeneity can be reduced by anchoring with predeclared criteria. No guarantee under exchangeability violation; synthetic degradations and correlated data limit inference; capacity is assumed known metadata. No external data or prior exact M2/M3 reproduction was performed; no new algorithmic novelty established. All outcomes are exploratory and should be described as such in correspondence.
