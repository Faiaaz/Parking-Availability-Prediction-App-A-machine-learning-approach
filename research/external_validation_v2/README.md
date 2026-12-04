# External validation of local-state anchoring

The [protocol](PROTOCOL.md) was committed at `b260201` after replaying the recorded SFpark failure and before scoring the new panels. The parent commit `030a8f0` contains the Phase 4 evidence. [Results and limitations](RESULTS.md)

## Reproduce the evaluation

Use Python 3.13 with pandas 2.2.3, NumPy 2.3.5 and scikit-learn 1.8.0. From the Phase 4 directory, follow its dataset construction instructions. The scripts here expect the same normalized files, raw sources and Melbourne bay mapping in `data/external/phase4/`, and the earlier pilot files in `data/external/v2/`. Reproduce in a fresh checkout to keep the published CSVs available for comparison. From this directory run:

```sh
python trace_failure.py
python -m unittest discover -v
for city in sfpark melbourne; do
    python evaluate.py "$city" 60
    python verify_targets.py "$city"
    python evaluate.py "$city" 30
    python evaluate.py "$city" 120
done
python summarize.py
```

`cells_*.csv` contains site, condition, seed and fold metrics. `origins_*.csv` includes every reserved location for each seed, including any with no scorable targets. `summary.csv` includes equal-site estimates, absolute bootstrap intervals, worst-site coverage and counts reaching 90%. `paired.csv` contains joint site-bootstrap contrasts across predictors for each calibration method. The point forecast is shared across calibrators for a given predictor. CQR uses separate quantile fits for the level and anchored predictors.

## Target and selection audit

San Francisco uses observed occupied spaces and capacity from the stationary sensors. It assumes source timestamps refer to local civil time. Melbourne maps a bay to a fixed block using the street ID and unordered pair of bounding streets. A vehicle-present record describes an occupied interval and an explicit false record describes a vacant interval. Occupancy is reconstructed on half-hour instants inside half-open intervals. Gaps or multiple active states in any bay invalidate the whole block at that instant. Historical records support an offline occupancy reference. The data lack receipt times to establish live availability.

The independent raw replay matches the counts, capacities and timestamps in the Phase 4 normalized inputs. For Melbourne it counts event starts and departures separately at each grid instant for every bay in each audited block. This includes the seven previously sparse blocks. The availability CSV counts missing-state and overlap instants separately; both can occur at the same instant on different bays. All model target rows also undergo an exact lookup against the normalized reference. The site lists and early-period availability measures are in each city's selection CSV.

San Francisco uses the same dates as the earlier pilot. Melbourne's full-year geographic metadata fixes denominators, while occupancy-based site eligibility uses early-period availability only. The prior panels and geographically identifiable pilot sites are excluded by ID. Both external domains already informed the repair. The design tests spatial replication among sufficiently observed sites within each city. It does not establish transfer of Birmingham-trained weights, deployment-time accuracy or performance at sparsely observed locations.
