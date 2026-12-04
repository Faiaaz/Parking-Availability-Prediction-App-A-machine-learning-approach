# Phase 6 findings

At the prespecified 90% nominal level, quality-conditioned persistence met the mean coverage target and used narrower mean intervals than both comparators in each external panel. The width advantage over pooled calibration was substantial in Melbourne and small in SFpark. The SFpark paired width interval includes zero. Observed coverage was lower than pooled coverage in both cities, so this comparison evaluates efficiency at a common nominal target, not at identical achieved coverage.

## Birmingham development and reserved-site confirmation

Birmingham and earlier external analyses informed the method and baseline. The implementation and decision criteria were frozen at `3c7a837` before the new external sites were scored. Each external city used 30 previously evaluated source sites and 30 geographically distinct confirmation sites. None of the confirmation sites supplied model-fitting, selection or calibration labels. The city, period, public archive and early availability statistics were already known. This is spatial confirmation within those periods.

| City | Persistence calibrator | Coverage | Worst site | Width | Interval score | Point MAE | Sites ≥90% |
|---|---|---|---|---|---|---|---|
| Birmingham | pooled | 91.12% | 63.06% | 40.54% | 0.5860 | 0.0914 | 19/30 |
| Birmingham | quality | 91.36% | 62.02% | 35.90% | 0.4722 | 0.0914 | 22/30 |
| Birmingham | site_max | 98.40% | 81.38% | 66.97% | 0.7007 | 0.0914 | 29/30 |
| SFpark | pooled | 92.32% | 78.26% | 56.15% | 0.7799 | 0.1183 | 21/30 |
| SFpark | quality | 91.47% | 82.13% | 55.65% | 0.7502 | 0.1183 | 18/30 |
| SFpark | site_max | 100.00% | 100.00% | 100.00% | 1.0000 | 0.1183 | 30/30 |
| Melbourne | pooled | 93.88% | 83.75% | 69.72% | 0.9930 | 0.1641 | 24/29 |
| Melbourne | quality | 91.34% | 80.90% | 63.73% | 0.9758 | 0.1641 | 20/29 |
| Melbourne | site_max | 100.00% | 100.00% | 100.00% | 1.0000 | 0.1641 | 29/29 |

## Paired uncertainty

| City | Quality minus comparator | Coverage Δ pp [95%] | Width Δ pp [95%] | Score Δ [95%] |
|---|---|---|---|---|
| Birmingham | pooled | +0.235 [-0.508, +0.953] | -4.645 [-6.447, -2.843] | -0.114 [-0.135, -0.094] |
| Birmingham | site_max | -7.040 [-8.958, -5.218] | -31.069 [-33.642, -28.516] | -0.228 [-0.279, -0.171] |
| SFpark | pooled | -0.849 [-1.974, +0.259] | -0.497 [-1.877, +0.828] | -0.030 [-0.052, -0.010] |
| SFpark | site_max | -8.533 [-10.210, -6.857] | -44.346 [-46.265, -42.510] | -0.250 [-0.306, -0.191] |
| Melbourne | pooled | -2.541 [-3.379, -1.695] | -5.987 [-8.231, -3.795] | -0.017 [-0.062, +0.022] |
| Melbourne | site_max | -8.658 [-10.372, -6.996] | -36.269 [-39.997, -33.288] | -0.024 [-0.135, +0.094] |

Ranges use 10,000 joint site resamples. Coverage and width differences are percentage points. Repeated conditions and seeds share outcomes. The intervals condition on fitted models, observed sites and dates. Site-maximum persistence returned full-range intervals across these external panels, attaining coverage at the expense of usefulness.

## Nominal coverage sweep

![External persistence coverage and interval width at four nominal levels](results/persistence_tradeoffs.png)

| City | Target % | Pooled cov / width | Signed residual | Quality-conditioned | Maximum source site | Dev-selected |
|---|---|---|---|---|---|---|
| Birmingham | 80 | 81.79% / 29.05% | 81.85% / 27.66% | 82.51% / 27.89% | 96.13% / 55.15% | 82.10% / 27.76% |
| Birmingham | 85 | 86.67% / 34.23% | 86.41% / 31.56% | 86.87% / 31.30% | 97.31% / 60.03% | 86.65% / 31.47% |
| Birmingham | 90 | 91.12% / 40.54% | 91.17% / 37.36% | 91.36% / 35.90% | 98.40% / 66.97% | 91.36% / 35.90% |
| Birmingham | 95 | 95.56% / 51.96% | 95.79% / 47.42% | 95.80% / 43.56% | 99.20% / 75.67% | 95.80% / 43.56% |
| SFpark | 80 | 80.73% / 39.19% | 80.76% / 39.28% | 81.70% / 40.09% | 100.00% / 100.00% | 81.70% / 40.09% |
| SFpark | 85 | 86.19% / 48.12% | 86.28% / 48.13% | 86.83% / 47.12% | 100.00% / 100.00% | 86.83% / 47.12% |
| SFpark | 90 | 92.32% / 56.15% | 92.32% / 56.15% | 91.47% / 55.65% | 100.00% / 100.00% | 91.47% / 55.65% |
| SFpark | 95 | 98.31% / 76.21% | 98.31% / 76.21% | 96.50% / 69.06% | 100.00% / 100.00% | 96.50% / 69.06% |
| Melbourne | 80 | 82.43% / 50.74% | 82.75% / 50.74% | 79.44% / 46.05% | 100.00% / 100.00% | 80.65% / 47.72% |
| Melbourne | 85 | 88.94% / 65.09% | 89.70% / 63.59% | 86.24% / 54.28% | 100.00% / 100.00% | 86.24% / 54.28% |
| Melbourne | 90 | 93.88% / 69.72% | 93.88% / 69.72% | 91.34% / 63.73% | 100.00% / 100.00% | 91.34% / 63.73% |
| Melbourne | 95 | 99.45% / 99.96% | 99.25% / 99.07% | 96.35% / 79.33% | 100.00% / 100.00% | 96.35% / 79.33% |

Melbourne quality-conditioned persistence reached 79.4% at the 80% target. Meeting the primary 90% target did not imply calibration at every level or every location. The source-development selector chose the quality rule at 90% for persistence in both external cities. After selection each candidate used the separate source calibration partition for its deployed residual quantiles.

## Predictor comparison

| City | Quality-calibrated predictor | Coverage | Worst site | Width | Score | Point MAE |
|---|---|---|---|---|---|---|
| Birmingham | anchor | 77.64% | 9.85% | 21.76% | 0.4951 | 0.0700 |
| Birmingham | level | 76.36% | 1.89% | 22.56% | 0.5528 | 0.0763 |
| Birmingham | persistence | 91.36% | 62.02% | 35.90% | 0.4722 | 0.0914 |
| SFpark | anchor | 90.19% | 75.14% | 51.96% | 0.6981 | 0.1263 |
| SFpark | level | 89.94% | 73.89% | 51.69% | 0.7016 | 0.1267 |
| SFpark | persistence | 91.47% | 82.13% | 55.65% | 0.7502 | 0.1183 |
| Melbourne | anchor | 89.45% | 78.91% | 63.34% | 0.9004 | 0.1838 |
| Melbourne | level | 89.16% | 75.60% | 63.37% | 0.9066 | 0.1850 |
| Melbourne | persistence | 91.34% | 80.90% | 63.73% | 0.9758 | 0.1641 |

Persistence had the lowest point MAE in the two confirmation panels. Anchored forecasts achieved lower interval scores than persistence but fell short of 90% coverage in Melbourne. The level model fell short in both cities. Birmingham exhibited pronounced site shifts for the learned forecasts. These results support retaining persistence as a comparator. They do not establish that blending point forecasts by observation quality would improve them.

## Failure analysis

The signed residual is observed minus predicted occupancy. In SFpark the persistence median residual was zero under reference, severe noise and delay. Its average seed-specific 5th–95th percentile range widened from [−0.333, 0.308] under reference to [−0.375, 0.367] under delay. Melbourne reference and delay had the same [−0.500, 0.500] percentile endpoints despite higher MAE under delay. Discrete occupancy counts produce ties, which can also make the equal-tail signed and symmetric bands coincide.

Origin-weighted diagnostic MAE rose from 0.113 to 0.209 in SFpark and from 0.159 to 0.255 in Melbourne when comparing age ≤10 minutes with age >90 minutes. With an empty history, MAE reached 0.230 and 0.269 respectively. Under severe noise, equal-site persistence MAE rose from 0.105 to 0.140 in SFpark and from 0.150 to 0.177 in Melbourne versus reference. These are associations across observed conditions. Noise magnitude and future occupancy were available only for retrospective diagnosis.

Origin-weighted mean persistence residuals at realized occupancy ≤25% were −0.078 in SFpark and −0.140 in Melbourne. Above 75% they were +0.091 and +0.133. Conditioning on the realized target contributes to this pattern; it is not a deployable bias correction. Worst-site 90% coverage under the quality rule was 82.1% in SFpark and 80.9% in Melbourne. In Melbourne the quality rule reduced worst-site coverage relative to pooling even as it narrowed average intervals.

## Coverage of the data and limitations

**Birmingham.** 30 of 30 assigned sites supplied 6,100 reference forecast origins, with 11–237 per scorable site. The same reference targets were reused across scenarios and seeds.

**SFpark.** 30 of 30 assigned sites supplied 13,574 reference forecast origins, with 290–502 per scorable site. The same reference targets were reused across scenarios and seeds.

**Melbourne.** 29 of 30 assigned sites supplied 11,203 reference forecast origins, with 127–502 per scorable site. The same reference targets were reused across scenarios and seeds.

Melbourne block 669/1428/839 passed the early eligibility criteria but had zero eligible final origins. Its assignment is retained in the audit, and the estimates apply to the 29 scorable blocks. Early observation-completeness thresholds favor well-monitored locations. Raw historical events establish offline occupancy, and real-time receipt information is unavailable. Neither aggregate target attainment nor the bootstrap limits establish sitewise guarantees, future-season performance or algorithmic novelty.

The [protocol and scientific context](PROTOCOL.md) and [reproduction instructions](README.md) accompany the results. Each city directory contains all methods, levels, conditions, site-level metrics, diagnostics and paired contrasts. [Birmingham](results/birmingham/) · [SFpark](results/sfpark/) · [Melbourne](results/melbourne/)
