# External validation of parking forecast intervals

The [evaluation protocol](PROTOCOL.md) fixes the 60-minute horizon, three seeds, three held-out-site folds and eight observation conditions. The level and local-state anchored models are fitted separately in each city. Birmingham motivated the comparison. Its [paired condition summaries](birmingham_diagnostics/paired_summary.csv) are exploratory.

[External results and failure diagnostics](RESULTS.md) document both city runs.

## Reproduction

Use Python 3.13 with pandas 2.2.3, scikit-learn 1.8.0 and NumPy 2.3.5. The archived model scripts expect pandas timestamps with nanosecond precision. Run the following from this directory in the configured environment.

```sh
python -m unittest -v test_phase4
(cd frozen && shasum -a 256 -c SHA256SUMS && python -m unittest discover -v)
DATA=../../data/external/phase4
python prepare_city.py sfpark "$DATA/sf_verified.tab" "$DATA/sfpark.csv"
python prepare_city.py melbourne "$DATA/melbourne_full.zip" "$DATA/melbourne.csv"
python run_external.py --csv "$DATA/sfpark.csv" --begin 2013-06-13 --stop 2013-07-25 --source SFpark --out reproduce/sfpark
python run_external.py --csv "$DATA/melbourne.csv" --begin 2019-01-01 --stop 2019-02-12 --source Melbourne --out reproduce/melbourne
```

## Dataset construction

**San Francisco.** Use the 100-taxi table from Bock and Di Martino. Only the stationary sensor fields `segmentid`, `timestamp`, `capacity` and `occupied` supply observations. The table carries simulated taxi fields alongside them. The adapter restores the deposited CSV's CRLF line endings to verify the publisher's MD5 and excludes the simulated fields. The local civil clock is assumed because the records omit an offset. The window contains no daylight-saving transition. The earlier six-segment pilot used the beginning of this same file during the same dates. [Harvard Dataverse, CC0](https://doi.org/10.7910/DVN/YLWCSU)

**Melbourne.** Use the City of Melbourne's full 2019 archive. A block is a street ID and an unordered pair of bounding cross-street IDs. The mapping uses location metadata across the year before looking at occupancy. A bay mapping to multiple blocks or missing identifiers disqualifies its identified blocks. Retain all events intersecting the fixed window, including events spanning its start. The converter uses explicit true/false states, excludes ambiguous overlaps and gaps, and requires every bay in the fixed block to have a state at a grid instant. Timestamps are local civil time during Australian summer time. The earlier pilot inspected an event prefix, without fitting a Melbourne model. [City of Melbourne, CC BY 4.0](https://data.melbourne.vic.gov.au/explore/dataset/on-street-car-parking-sensor-data-2019/)

The runner records the selected panel before fitting and preserves failure counts if a protocol guard stops the evaluation. Raw sources and derived full observation files stay under the repository's ignored data directory.
