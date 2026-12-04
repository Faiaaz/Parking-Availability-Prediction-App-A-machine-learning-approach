# Phase 2: site-level sensitivity analysis (synthetic evidence only)

Real Birmingham download was blocked; no new real-world results are claimed. Reanalysis of the existing 60-minute synthetic run uses equal weighting over conditions and 12 distinct held-out sites, rather than weighting by numbers of observations. Repeated conditions are not independent samples. Paired conditional bootstrap resamples 12 site-level differences 10,000 times; the intervals are descriptive sensitivity ranges conditional on the simulated sites and fitted models, not independent population confidence intervals, because training folds overlap and the simulations share a generator.

| Method | Mean coverage | Worst site (mean over conditions) | Sites >=90% | Mean width | Interval score |
|---|---:|---:|---:|---:|---:|
| Augmented split | 76.85% | 49.79% | 4/12 | 20.80% | .43655 |
| CQR | 79.67% | 55.63% | 4/12 | 21.03% | .39534 |
| Paired scale | 74.32% | 42.95% | 6/12 | 21.05% | .49614 |
| Site maximum | 92.28% | 80.45% | 8/12 | 29.64% | .35845 |

Site maximum versus augmented split: coverage +15.43 percentage points (conditional 95% bootstrap range +8.76 to +21.98 pp); width +8.83 pp (+6.59 to +11.09 pp); interval score -0.07810 (-0.15378 to -0.01044). The method misses the 90% target at 4/12 sites even when average coverage exceeds 90%. Do not claim unseen-site coverage guarantees, or novelty for max-site calibration. This is a hypothesis-generating comparison.

## Next experiment
Primary comparison site maximum vs augmented split; include CQR and paired scale as comparators. Freeze methods before looking at the Birmingham test partition. Report site macro coverage, worst site, interval width and score per condition and horizon; do not choose an algorithm based on test results and re-report that test as independent evidence. Validate in separate cities. The original prototype simulates burst outages across 24 hours, which can underrepresent Birmingham operating-hour outages: report this limitation and repeat with a predeclared daytime outage schedule as sensitivity analysis before publication. Site-level bootstrap is not a substitute for independent external-city validation.

## Run
`python -m pip install -r requirements.txt`
`python run_birmingham.py --csv /path/to/dataset.csv --out birmingham_pilot`
Or omit --csv to attempt official UCI download on a network-enabled computer. Add --full for 30/60/120-minute runs with three seeds. The downloader was not tested against the live network here; the analysis and all eight unit tests were executed locally. The original experiment and previous synthetic outputs are unchanged.
