# Phase 5 findings

The Birmingham improvement in coverage did not replicate. At 60 minutes, local-state anchored CQR reduced mean interval score and width in both external cities, but coverage dropped below the 90% target. The frozen criterion required lower score, higher coverage and no increase in width. Neither city met all three conditions. Persistence had the lowest point MAE in both cities.

## Primary comparison

| City | Calibration | Predictor | Coverage | Mean width | Interval score | MAE | Worst-site coverage | Sites ≥90% |
|---|---|---|---|---|---|---|---|---|
| SFpark | cqr | anchor | 87.72% | 52.86% | 0.7800 | 0.1508 | 77.75% | 11/30 |
| SFpark | cqr | level | 96.20% | 82.58% | 0.8839 | 0.1526 | 86.18% | 26/30 |
| SFpark | cqr | persistence | 90.57% | 56.84% | 1.0260 | 0.1340 | 58.55% | 20/30 |
| SFpark | site_max | anchor | 98.95% | 95.74% | 0.9857 | 0.1508 | 78.24% | 29/30 |
| SFpark | site_max | level | 99.00% | 95.69% | 0.9865 | 0.1526 | 78.96% | 29/30 |
| SFpark | site_max | persistence | 100.00% | 100.00% | 1.0000 | 0.1340 | 100.00% | 30/30 |
| SFpark | split | anchor | 87.14% | 54.83% | 0.9588 | 0.1508 | 43.30% | 16/30 |
| SFpark | split | level | 86.98% | 54.84% | 0.9603 | 0.1526 | 41.67% | 15/30 |
| SFpark | split | persistence | 90.13% | 56.02% | 1.0322 | 0.1340 | 58.55% | 18/30 |
| Melbourne | cqr | anchor | 88.75% | 69.69% | 0.9367 | 0.2089 | 81.49% | 10/30 |
| Melbourne | cqr | level | 94.25% | 85.51% | 1.0007 | 0.2090 | 89.00% | 28/30 |
| Melbourne | cqr | persistence | 91.39% | 67.03% | 1.2742 | 0.1797 | 70.41% | 21/30 |
| Melbourne | site_max | anchor | 97.98% | 96.12% | 0.9999 | 0.2089 | 84.99% | 28/30 |
| Melbourne | site_max | level | 98.07% | 96.38% | 0.9984 | 0.2090 | 86.25% | 28/30 |
| Melbourne | site_max | persistence | 100.00% | 100.00% | 1.0000 | 0.1797 | 100.00% | 30/30 |
| Melbourne | split | anchor | 87.87% | 70.90% | 1.1732 | 0.2089 | 57.83% | 18/30 |
| Melbourne | split | level | 88.06% | 70.84% | 1.1687 | 0.2090 | 57.70% | 18/30 |
| Melbourne | split | persistence | 91.36% | 66.78% | 1.2743 | 0.1797 | 70.41% | 21/30 |

Width, interval score and MAE use the occupancy-fraction scale, with width displayed as a percentage. The site-maximum method uses the maximum source-site absolute-error quantile. The persistence CQR comparator calibrates pooled training innovation quantiles around the most recent reading. Point MAE is common to the three calibrators for each predictor.

## Paired changes and sensor degradation

| City | Condition | Δ coverage [95% range] | Δ width | Δ interval score | Δ MAE |
|---|---|---|---|---|---|
| SFpark | all | -0.0848 [-0.1046, -0.0658] | -0.2972 [-0.3304, -0.2640] | -0.1039 [-0.2029, +0.0124] | -0.0018 [-0.0029, -0.0008] |
| SFpark | reference | -0.0750 [-0.0923, -0.0582] | -0.3070 [-0.3405, -0.2735] | -0.1322 [-0.2256, -0.0228] | -0.0029 [-0.0041, -0.0017] |
| SFpark | delay60 | -0.0898 [-0.1124, -0.0678] | -0.2676 [-0.3021, -0.2347] | -0.0168 [-0.1403, +0.1334] | -0.0009 [-0.0017, -0.0001] |
| SFpark | noise10 | -0.1112 [-0.1368, -0.0875] | -0.2923 [-0.3248, -0.2597] | -0.0883 [-0.1812, +0.0201] | +0.0010 [-0.0002, +0.0024] |
| Melbourne | all | -0.0550 [-0.0659, -0.0443] | -0.1582 [-0.1861, -0.1309] | -0.0640 [-0.1059, -0.0218] | -0.0002 [-0.0015, +0.0012] |
| Melbourne | reference | -0.0436 [-0.0542, -0.0330] | -0.1620 [-0.1904, -0.1341] | -0.0810 [-0.1260, -0.0357] | -0.0012 [-0.0027, +0.0005] |
| Melbourne | delay60 | -0.0629 [-0.0789, -0.0471] | -0.1500 [-0.1776, -0.1236] | -0.0001 [-0.0550, +0.0568] | +0.0010 [-0.0003, +0.0023] |
| Melbourne | noise10 | -0.0770 [-0.0892, -0.0650] | -0.1539 [-0.1814, -0.1272] | -0.0652 [-0.1061, -0.0234] | +0.0021 [+0.0007, +0.0035] |

Changes are anchor minus level, on the fraction scale. The paired site-bootstrap range for the primary score includes zero in SFpark and excludes zero in Melbourne. Under 60-minute delay, both score ranges include zero. Severe noise increases anchored point MAE relative to level in both cities. These intervals resample sites conditional on the fitted models and observed dates. Nearby locations, repeated seeds, and temporally dependent observations limit population-level inference.

## Secondary horizons

| City | Minutes | Predictor | Coverage | Width | Score | MAE |
|---|---|---|---|---|---|---|
| SFpark | 30 | anchor | 87.83% | 45.89% | 0.6689 | 0.1252 |
| SFpark | 30 | level | 95.82% | 77.94% | 0.8452 | 0.1263 |
| SFpark | 30 | persistence | 90.24% | 49.61% | 0.9129 | 0.1062 |
| SFpark | 120 | anchor | 86.34% | 61.29% | 0.9196 | 0.1811 |
| SFpark | 120 | level | 95.66% | 86.87% | 0.9325 | 0.1822 |
| SFpark | 120 | persistence | 89.70% | 68.63% | 1.1800 | 0.1740 |
| Melbourne | 30 | anchor | 89.03% | 62.40% | 0.8657 | 0.1757 |
| Melbourne | 30 | level | 94.78% | 80.71% | 0.9709 | 0.1770 |
| Melbourne | 30 | persistence | 91.59% | 62.44% | 1.1539 | 0.1457 |
| Melbourne | 120 | anchor | 88.56% | 78.76% | 1.0205 | 0.2467 |
| Melbourne | 120 | level | 93.78% | 88.58% | 1.0216 | 0.2471 |
| Melbourne | 120 | persistence | 91.13% | 80.14% | 1.3796 | 0.2236 |

## Root cause and repair-stage evidence

The archived severe-noise case at SFpark segment 501012, July 20 at 16:58, had a last reading of 0.913637. The estimated 5th and 95th residual quantiles were +0.086810 and +0.128866. Adding the last reading gave [1.000447, 1.042503]. The conformal adjustment was zero. The quantiles were ordered on this record and across all 41,408 calibration rows in the replay. The implementation floors calibration excess at zero, excluding negative adjustments by construction. Its one-sided endpoint clipping produced [1.000447, 1.000000] and negative width. The common monotone projection maps this case to [1, 1]. The three predictors share this construction across all calibration methods.

## Melbourne reconstruction and site exclusions

| Prior block | Mapped bays | Phase 4 origins | Phase 4 days | Train completeness | Dev completeness | Phase 5 test observed/grid | Grid instants with a missing bay | With overlap |
|---|---|---|---|---|---|---|---|---|
| 894/1171/627 | 18 | 0 | 0 | 2.65% | 9.60% | 2/504 | 502 | 0 |
| 1433/5/856 | 10 | 0 | 0 | 1.87% | 0.00% | 0/504 | 504 | 0 |
| 1278/656/828 | 3 | 105 | 3 | 3.64% | 44.70% | 111/504 | 393 | 0 |
| 907/1285/839 | 5 | 110 | 4 | 0.00% | 0.00% | 118/504 | 386 | 0 |
| 123/1171/1428 | 1 | 0 | 0 | 47.85% | 0.00% | 0/504 | 504 | 0 |
| 1285/894/907 | 2 | 0 | 0 | 52.81% | 0.00% | 0/504 | 504 | 0 |
| 1428/5/856 | 16 | 0 | 0 | 0.00% | 0.00% | 1/504 | 503 | 0 |

The table compares archived Phase 4 counts to the independently reconstructed fixed calendar partitions in Phase 5. A complete grid instant can still lack an observed target 60 minutes later. Gaps and overlapping event intervals are measured from the event records; the records do not identify the operational cause of a sensor gap. These seven blocks belong to the prior panel and are excluded from the spatial replication regardless of later coverage.

## Sample scope and checks

**SFpark**. Of 420 candidate sites, 417 met both early coverage thresholds. After prior-site exclusions, 381 were eligible. The deterministic spatial panel uses 30 sites. Each supplied 256–502 verified 60-minute test origins across 11 days. Independent raw replay matched 324,358 occupancy observations across 30 audited sites.

**Melbourne**. Of 335 candidate sites, 99 met both early coverage thresholds. After prior-site exclusions, 79 were eligible. The deterministic spatial panel uses 30 sites. Each supplied 104–502 verified 60-minute test origins across 5–11 days. Independent raw replay matched 50,499 occupancy observations across 37 audited sites.

The eligibility rule favors continuously observed locations. Final targets use the original measured occupancy and never fill unknown states. The full-year Melbourne geographic mapping and offline vehicle events limit real-time interpretation. Both panels use previously examined cities and date windows, with geographically reserved sites. The models are trained within each city. The results do not establish cross-city transfer of fitted weights, causal sensor effects, or novelty.

Full condition-level estimates, paired comparisons, exclusion reasons and per-site metrics are under [SFpark](results/sfpark/) and [Melbourne](results/melbourne/). See the [frozen protocol](PROTOCOL.md) and [reproduction commands](README.md).
