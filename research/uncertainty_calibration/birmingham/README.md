# Birmingham phase 3: real-data experimental results

This study evaluates forecast intervals on 30 UCI Parking Birmingham sites. Run the commands below from `research/uncertainty_calibration/birmingham/` using the repository dataset at `../../../data/raw/dataset.csv`.

## Reproduction

Python 3.13, pandas 2.2.3 and scikit-learn 1.8.0 were used. See each run's manifest for exact versions, seed, SHA256 and time boundaries.

```bash
python -m pip install -r requirements.txt
python -m unittest discover -v
python experiment.py --csv ../../../data/raw/dataset.csv --out reproduced_level --horizons 30 60 120 --folds 3 --seeds 42 43 44
python experiment_anchored.py --csv ../../../data/raw/dataset.csv --out reproduced_anchor --horizons 60 --folds 3 --seeds 42 43 44
python analyze_sites.py --metrics reproduced_level/site_metrics.csv --out reproduced_level/analysis
python analyze_sites.py --metrics reproduced_anchor/site_metrics.csv --out reproduced_anchor/analysis
python compare_anchor.py --level reproduced_level/site_metrics.csv --anchor reproduced_anchor/site_metrics.csv --out anchor_vs_level.csv
```

Use `OMP_NUM_THREADS=2 OPENBLAS_NUM_THREADS=2` on Unix if excessive parallelism slows the run. Original run outputs are `results` (seed 42), `results_repeat` (43/44), `results_anchored` (42), and `results_anchored_repeat` (43/44). Combined folders contain concatenated CSVs and site-level analysis. Predictions were not saved in this run; use `--save-predictions` for individual predictions. The input build has been vectorized, and a new daytime outage scenario (uniform start 08:00–14:30, duration 120 minutes) added. The previous 24-hour burst and all other scenarios are retained; old random seeds are preserved for original scenarios. All 8 previous tests passed, and the vectorized build matched the old build on 2,611 sampled real-data scenario/origin rows (tolerance 1e-6). The anchor implementation changes the target of the point and quantile models to y-last; all splits and calibration routines are otherwise shared. This is an exploratory post-hoc alternative, not independently confirmed.

## Result interpretation

See PHASE3_FINDINGS.md for numerical results, limitations and recommended external validation. The older protocol is retained as PREVIOUS_PROTOCOL.md for provenance, not as a claim of strict prospective preregistration.
