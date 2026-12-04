# External validation outcomes

Both cities triggered prospectively specified stop conditions. The primary endpoint was equal-site mean interval score on held-out sites at 60 minutes. Neither run yielded a valid complete comparison for this endpoint, coverage, mean width, MAE or their paired changes.

| Dataset | Source audit | Evaluation panel | Outcome |
|---|---|---|---|
| SFpark | 5,080,320 stationary-sensor rows, 494,235 excluded by the count and capacity checks, 4,586,085 retained across 420 segments | 53,472 observations at 30 hash-selected segments | One inverted anchored CQR interval in seed 43, fold 2 halted the run |
| Melbourne | 42,672,743 event rows, 3,522,881 overlapping the window, 4,973 mapped bays in 335 blocks | 198,841 of 675,360 possible block observations had full coverage. Of 166 blocks with observations, the 30 selected blocks supplied 36,106 observations | Five blocks lacked any eligible final 60-minute forecast origin. The run stopped before model fitting |

## SFpark

All 30 selected segments had 232–504 reference test origins across 11 days in each evaluated seed. None of the six previously inspected pilot segments entered the panel, although the source and dates overlap. On segment 501012 at 16:58 local time on July 20, 2013, under the 10-percentage-point noise condition, the anchored CQR interval had a lower bound of 1.000447 and an upper bound of 1.000000. The frozen interval code floors the lower endpoint at zero and caps the upper endpoint at one. A lower endpoint above one therefore produces negative width. Re-executing the failing fold reproduced the record. This identifies a boundary-handling defect and leaves the city-level comparison unresolved. [Failing prediction](results/sfpark/invalid_bounds.csv) · [Panel and source hashes](results/sfpark/panel.json)

## Melbourne

The aggregation required a single explicit occupied or vacant state for every mapped bay on a block at the observation instant. Five of the 30 selected blocks had zero eligible final test origins, while two additional blocks had origins on only three or four days. Those gaps limit what can be learned about the fixed panel. Replacing sites or counting unknown bays as vacant would change the evaluation. The source supplies historical events with local civil timestamps. Event availability to a live forecaster remains unknown. [Per-block counts](results/melbourne/test_origin_counts.csv) · [Panel and source hashes](results/melbourne/panel.json)

## Birmingham context

Recomputing the matched summaries from the Phase 3 metrics reproduced the archived tables. Across 30 facilities and eight conditions, anchored CQR increased coverage from 81.45% to 86.17%, reduced width from 23.93% to 21.41%, reduced interval score from 0.4311 to 0.3751, and reduced point MAE from 0.07479 to 0.06949. Under 60-minute delay, coverage rose 2.32 percentage points (descriptive 95% site-bootstrap range −0.69 to +5.67) while interval score worsened from 0.6412 to 0.6508. Under severe noise, the coverage change was +2.08 points (−0.82 to +5.91). The anchored model was selected after inspecting Birmingham outcomes. The external runs leave independent support for its benefit open. Quality-adaptive weighting remains untested. [Condition-level comparisons](birmingham_diagnostics/paired_summary.csv)

## Reproduction and scope

The package's two model hashes and all 14 supplied tests passed, along with the repository's 12 existing tests. The runner recorded source and normalized-file hashes, site selections, counts and stop logs. The README documents field mappings, licenses, time conventions and reproduction commands. Any boundary correction or alternative missing-data rule needs a new evaluation version with the change disclosed before scoring.
