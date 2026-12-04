# Parking uncertainty under observation-quality and site shifts

This study evaluates parking occupancy prediction intervals when sensor quality changes or the forecast location was absent from training. The committed Phase 1 and 2 results cover a synthetic experiment with 12 held-out sites. [Phase 2 findings](PHASE2_FINDINGS.md) report site-level coverage, width, interval scores and paired bootstrap comparisons.

The [Birmingham study](birmingham/README.md) extends this experiment to observed parking occupancy and compares level and local-state anchored forecasts.

## Reproduce the analysis

From the repository root:

```sh
python -m pip install -r research/uncertainty_calibration/requirements.txt
python -m unittest discover -s research/uncertainty_calibration -p 'test_*.py' -v
python research/uncertainty_calibration/experiment.py --csv data/raw/dataset.csv --out reports/quality_shift/birmingham --horizons 30 60 120 --folds 3 --seeds 42 43 44 --save-predictions
```

If the dataset is absent, run `python scripts/download_data.py --dataset birmingham` from the original repository first. Alternatively download the UCI dataset from https://archive.ics.uci.edu/dataset/482/parking+birmingham . Keep raw data and outputs separate. The prediction archives may be large; omit `--save-predictions` for a lighter pilot (but preserve them for the paper).

For a quicker, synthetic-only smoke test (not research evidence about parking):

```sh
python research/uncertainty_calibration/experiment.py --demo --out reports/quality_shift/demo --horizons 60 --folds 2
```

Use a separate output directory for each run. The default CSV adapter accepts Birmingham's original columns or a CSV with `site,time,capacity,occupancy`. Occupancy must be a count in [0,capacity]; if only a normalized occupancy fraction is available, use capacity=1 and occupancy=the fraction, clearly documenting the loss of physical capacity metadata. Timestamps should be consistently local, timezone-naive timestamps after any needed time-zone handling. Mixed time zones and sub-second records are not supported by this prototype. Capacity is assumed known at forecast issuance even if a sensor report is missing. The history window is 180 minutes and the quality fraction assumes approximately 30-minute readings; adapt the protocol explicitly before using a different cadence.

### External validation

* SFpark: https://www.sfmta.com/getting-around/drive-park/demand-responsive-pricing/sfpark-evaluation or the sensor-only component of https://doi.org/10.7910/DVN/YLWCSU . For hourly aggregates use only 60/120-minute horizons and a cadence-appropriate history completeness denominator; never synthesize 30-minute truth from hourly data. Verify aggregation-window semantics and use interval-end timestamps so inputs are truly available at origin. Use segment identifiers, observed occupied count and actual valid capacity. Do not mix probe-vehicle simulated data with measured truth.
* Melbourne historical 2019: https://discover.data.vic.gov.au/dataset/on-street-car-parking-sensor-data-2019 . Construct observed occupancy intervals from valid arrival/departure events and group bays by a stable spatial unit, with explicit active-bay denominator and known sensor coverage. Unknown states remain unknown, not vacant. Do not use the live snapshot as historical forecast labels. A bay-level binary occupancy task is distinct from aggregate rate forecasting.
* This version provides a canonical CSV reader, not verified SFpark/Melbourne adapters or cross-city zero-shot transfer implementation. Run within-city held-out-site tests separately after harmonization; city-to-city training/testing requires a separate alignment and split implementation. No external validation has been run here.

## Output files

- `manifest.json`: data fingerprint, cleaning audit, dataset type, dependency versions, seed, site assignments and time boundaries.
- `metrics.csv`: per seed/fold/horizon/method/domain/condition coverage, width, interval score, common predictor MAE, worst-site and site-macro metrics.
- `site_metrics.csv`: individual site metrics for inspection and cluster uncertainty analysis.
- `point_baselines.csv`: calendar-only, persistence and frozen model MAE.
- `shift_effects.csv`: additive quality, location and interaction contrasts for empirical coverage.
- Optional `predictions_*.csv.gz`: raw test predictions and immutable reference target timestamps.

Rates, error, and widths are on a [0,1] occupancy fraction scale. Multiply by 100 for percentage points. The CQR interval has a separate quantile model; its MAE column deliberately refers to the common frozen point forecaster, not the CQR interval midpoint. Compare interval scores rather than MAE to assess interval methods. See `RESEARCH_PROTOCOL.md` for hypotheses, methods, test plan, limitations and novelty check; `DEMO_FINDINGS.md` for actual synthetic output.
