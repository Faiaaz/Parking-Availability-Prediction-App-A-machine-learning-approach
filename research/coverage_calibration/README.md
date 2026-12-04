# Coverage-controlled calibration for 60-minute parking forecasts

[Findings](RESULTS.md) · [Frozen protocol and literature](PROTOCOL.md) · [Input and implementation fingerprints](results/manifest.json)

## Reproduction

Use Python 3.13, NumPy 2.3.5, pandas 2.2.3 and scikit-learn 1.8.0. Reconstruct the canonical city inputs following the [Phase 4 instructions](../external_validation/README.md). The Birmingham input is the repository's UCI CSV. Selection uses the committed [Phase 5 eligibility lists](../external_validation_v2/results/). Use a fresh checkout for reproduction and run from this directory.

```sh
python -m unittest discover -v
for city in birmingham sfpark melbourne; do
    python study.py "$city"
    python summarize.py "$city"
done
```

Each city directory contains per-site/condition/seed estimates in `cells.csv`, calibration comparisons in `summary.csv` and paired site-level differences in `paired.csv`. The `all` rows give each site equal weight across its seeds and conditions. Bounds labeled `low` and `high` are conditional site-bootstrap percentile limits. Interval score uses an occupancy-fraction scale and the nominal-level penalty. Its intended comparisons are within a nominal level. Site maximum is the maximum of eligible **source-site** residual quantiles. A held-out site's own calibration labels are unavailable. Point MAE is shared across calibrators for a given predictor.

`decisions.csv` records provisional development scores and selected candidates at every level. `origins.csv` counts reference origins and test days, including unscorable sites. `site_roles.csv` records exclusions and source/confirmation membership in each external city. `diagnostics.csv` reports signed residual quantiles, mean residual, absolute error and sample count by site, condition, observed history, age and realized occupancy for each model/seed/fold. Positive residual means underprediction. The occupancy and injected noise strata support retrospective diagnosis; the calibration model uses only forecast-time features.

Source data and licenses are documented in [Phase 4](../external_validation/README.md). Timestamps use the previously audited civil-time conventions. SFpark uses stationary-sensor occupied counts and capacity. Melbourne uses a fixed denominator and explicit bay states. A missing or conflicting bay reading prevents the block from providing a label. The confirmation panels use new sites during previously studied dates.
