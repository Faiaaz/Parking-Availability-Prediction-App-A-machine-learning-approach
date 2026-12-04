# Synthetic pilot — executed results

**Not real parking data.** Seeded 12-site, 42-day synthetic time series, 60-minute forecasts, two rotating held-site folds (six sites each), seed 42, 22,492 eligible reference origins before partitioning. Each condition is simulated; held-out sites are never used for training or calibration. Tables average folds and seven conditions equally. Coverage and width are fractions.

| Method | Seen coverage | Unseen coverage | Unseen width | Unseen interval score |
|---|---:|---:|---:|---:|
| age_mondrian | 0.8997 | 0.7681 | 0.2080 | 0.4363 |
| augmented_split | 0.9002 | 0.7683 | 0.2080 | 0.4368 |
| clean_split | 0.8797 | 0.7410 | 0.1945 | 0.4563 |
| context_scale | 0.9126 | 0.7408 | 0.2136 | 0.5061 |
| cqr | 0.9030 | 0.7965 | 0.2102 | 0.3955 |
| direct_scale | 0.9111 | 0.7476 | 0.2089 | 0.4829 |
| paired_scale | 0.9096 | 0.7429 | 0.2104 | 0.4965 |
| site_max_paired | 0.9449 | 0.7860 | 0.2454 | 0.4835 |
| site_max_split | 0.9638 | 0.9227 | 0.2964 | 0.3586 |

## Decomposition (mean over six degradation contrasts and two folds)

| Method | Quality contrast | Location contrast | Interaction |
|---|---:|---:|---:|
| age_mondrian | -0.0137 | -0.1312 | -0.0005 |
| augmented_split | -0.0198 | -0.1287 | -0.0037 |
| clean_split | -0.0232 | -0.1373 | -0.0016 |
| context_scale | -0.0233 | -0.1765 | 0.0055 |
| cqr | -0.0151 | -0.1087 | 0.0026 |
| direct_scale | -0.0101 | -0.1710 | 0.0088 |
| paired_scale | -0.0096 | -0.1724 | 0.0065 |
| site_max_paired | -0.0073 | -0.1653 | 0.0075 |
| site_max_split | -0.0092 | -0.0364 | -0.0056 |

Interpretation: the candidate paired scale underperformed CQR and augmented split on unseen sites. The conservative unscaled source-site maximum reached 92.27% coverage but widened the mean interval to 29.64 percentage points. It also had better mean interval score than CQR in this simulation. Its average worst-site coverage was only 84.27%, so even this conservative approach did not uniformly reach 90%. The paired site maximum did not repair the problem. Site transfer had the larger mean coverage contrast than simulated degradation for clean split. This is a property of the selected synthetic data generating process, not a conclusion about real parking. The site guard was added after the first synthetic run, so this comparison is exploratory. No confidence intervals, real-data validation or novelty claim.

All five unit tests passed (see `test_log.txt`).
