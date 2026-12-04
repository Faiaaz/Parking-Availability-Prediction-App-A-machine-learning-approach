# Research protocol | exploratory version 1

## Question and motivation

Can the deterioration of interval coverage due to controlled observation degradation be distinguished from the deterioration due to unseen parking facilities, and can a decomposition of residual scale or source-site robust calibration improve zero-shot transfer? A negative answer is scientifically useful if reproducible. The historical results motivating this are the prior project's gating degradation and held-site undercoverage; they are not independently reproduced here.

### Related work and novelty boundary

- Gibbs & Candès (2021), Adaptive Conformal Inference Under Distribution Shift, https://arxiv.org/abs/2106.00170 : online adaptation when outcomes arrive.
- Zaffran et al. (2023), Conformal Prediction with Missing Values, https://proceedings.mlr.press/v202/zaffran23a.html : missing-data augmentation and mask-conditional validity.
- Fan et al. (2026), Mask-Conditional Conformal Prediction: Valid Uncertainty For All Missing Data Mechanisms, https://proceedings.mlr.press/v300/fan26a.html .
- Chen, Zhou & Cheng (2026), Post-Training Adaptive Conformal Prediction for Incomplete Time Series, https://openreview.net/forum?id=KMBU4wx79B : missingness-aware time-series calibration.
- Romano, Patterson & Candès (2019), Conformalized Quantile Regression, https://arxiv.org/abs/1905.03222 .

Missingness-aware or adaptive conformal prediction is not a new idea. The possible contribution is a transport-specific paired stress-test benchmark, residual mechanism diagnosis across sites, and a rigorously tested calibration method if it improves the coverage-width tradeoff. The paired estimator and site-maximum comparator are simple experimental candidates, not claims of algorithmic novelty or new coverage theorems. A full literature review, including local/weighted conformal, group conditional and domain generalization methods, is required before novelty claims.

## Design

1. Normalize valid observed occupancy by physical capacity. Drop exact duplicate rows; discard all conflicting same-site same-timestamp rows; no clipping of invalid labels. Use observed target within +/-5 minutes of t+h (closest, ties earlier); do not interpolate labels. Feature timestamps must precede or equal origin, accounting for simulated delay. All scenarios share the same reference target and origin. Reference means unperturbed observed stream, not guaranteed error-free ground truth. The evaluation is conditional on reference origin and target availability, not continuous system coverage.
2. Forecast horizons: 30, 60, 120 min where resolution permits. At each horizon, assign entire sites to rotating held-out folds using seeded site permutation. Use common global temporal cutoffs: 45% train, 15% scale-development, 15% calibration, 25% test of unique eligible origin timestamps. Purge rows whose labels cross the next boundary. Never train or calibrate using held-out sites. Earlier histories at those sites are available as input only. Repeated conditions share labels and are not independent observations.
3. Simulate stream-level perturbations on inputs only: independent dropout 10%, 30%; a random two-hour outage per day; constant 60-minute arrival delay; Gaussian noise SD .05 and .10 of occupancy fraction, clipped as sensor observations. Calibration, training and test all have the same scenario families but separate temporal records; this tests transfer to a new location under supported intervention families, not generalization to arbitrary unseen mechanisms. A second, predeclared experiment should hold entire corruption families/severities out of training and calibration. Include occupancy-dependent dropout and mixed perturbations after the base run; these are currently unimplemented. Calibration is not conditioned on the hidden corruption identifier except the reference-only baseline. Noise severity is not known to the deployed model; spread/change are imperfect proxies.
4. Main predictor: one gradient-boosted occupancy regression model per horizon/fold trained on augmented source data. Features: current observable history, previous and mean; age, approximate completeness, spread, change, missing-history flag; calendar and log capacity. Omit site ID. Fixed hyperparameters declared in code. Evaluate persistence and calendar-only point baselines. For final work repeat with Random Forest and a quantile/boosting alternative; compare clean-only training vs augmentation and rerun previous M2/M3 from their exact code (not reconstructed here).

## Coverage decomposition

For a method and horizon, let C_sr, C_sd, C_ur, C_ud denote coverage for seen/reference, seen/degraded, unseen/reference, unseen/degraded. Report separately for every perturbation:

- Q = C_sd - C_sr (quality effect on seen sites)
- L = C_ur - C_sr (site-transfer contrast under reference)
- I = (C_ud - C_ur) - (C_sd - C_sr) (interaction)
- C_ud - C_sr = Q + L + I.

Q and I use controlled perturbations on fixed origin-target pairs within each domain; L is observational and may reflect capacity, demand, sampling or other differences. This is an algebraic contrast, not causal attribution of the entire site shift. Check analogous contrasts for interval score, width and MAE, and report reference sample selection and actual lead distribution. Current code implements coverage contrasts; remaining contrasts can be computed from metrics.

## Calibration methods

Use alpha=.10, score |y-f(x)|, split-conformal finite-sample order statistic k=ceil((n+1)(1-alpha)), infinity if k>n. Clip intervals to physical range [0,1]. Time dependence, augmentation and new-site distribution shifts violate standard exchangeability; these are empirical interval calibration procedures, not distribution-free guarantees in this setting.

Baselines: reference-only split, augmented split, age-binned Mondrian with pooled fallback, context-normalized residual scale, direct quality-aware residual scale, conformalized quantile regression (nonnegative adjustment), site-maximum split. All use the same train/development/calibration boundaries. The quantile model is separately trained on the same augmented train examples. Stronger missingness methods from the literature and delayed-feedback online ACI should be included before paper submission, with separate zero-shot vs label-adaptive tracks; they are not implemented here.

Candidate paired-scale method:

- On development data, compute e0(i,t)=|y-f(x_ref)| and ed(i,t)=|y-f(x_degraded)| for the same origin.
- Learn baseline scale b(c) from reference residuals with calendar and capacity context c. Fit a standardized ridge regression g(q) to signed paired residual differences ed-e0 using observation-quality proxies q. Keeping signed differences avoids forcing every perturbation to hurt during learning. At inference use s(c,q)=max(.005,b(c)+max(0,g(q))).
- Calibrate normalized residual |y-f(x)|/s on independent augmented source calibration rows, then interval f(x) +/- qhat*s. Compare to direct residual regression and context-only scale to test whether pairing contributes. The scale model uses no held-site labels, oracle clean features or degradation identifiers at test time. The candidate may fail when context predicts a source-specific noise scale or proxies do not transport. Nonnegative predicted excess is a modeling assumption, not a theorem.
- Exploratory site guard added after initial synthetic pilot: replace pooled quantile by maximum of per-source-site quantiles (minimum 50 rows), for both unscaled residuals and paired scales. This can inflate intervals and still fail for an unseen site outside source support. It is not an unseen-site coverage guarantee. Compare against site-max unscaled to isolate incremental value from pairing.

## Evidence and success criteria (freeze before real-data testing)

Primary: 60-min unseen-site results, nominal 90%, each of six degradation scenarios. Compare paired-scale to direct-scale, CQR, and augmented split; paired-site-max to site-max split. Secondary: 30/120, seen sites, reference data, individual degradation scenarios, worst site, lower/upper tail misses, and point forecasting metrics. Report all methods, not just winners.

Illustrative practical target (not guaranteed): average unseen coverage within 3 percentage points of 90%, and interval score better than the strongest appropriate baseline without materially worse worst-site coverage. A method with coverage far above 90% may simply be wasteful; present coverage together with width and proper 90% interval score. Report group sizes and uncertainty. Current outputs include site macro means and worst site, but not confidence intervals; for paper analysis use paired cluster bootstrap over held-out sites, and nested moving-day blocks for temporal dependence where enough days exist. Report sensitivity across seeds, not independent-seed p-values. Repeated conditions and overlapping training folds create dependence; don't bootstrap individual rows as IID or claim strict inferential guarantees from few sites. Predefine a practical effect size, confidence intervals, and multiplicity handling before claiming superiority.

## Follow-up diagnostic experiments

- Reproduce old M2/M3 on exactly the same reference targets and splits. Compare error by age, missing fraction, volatility, hour and horizon; check gate response, clipping, whether gate removes useful recent-state information. Treat this as mechanism investigation rather than presuming gating caused all failures.
- Assess source residual scale transport: compare clean residual quantiles by site, inspect matched calendar/quality strata, and quantify how much source scale predicts target scale. Target labels are for retrospective diagnosis only, never tuning on the final test fold.
- Use new locked site/time partitions or external city data for confirmation after exploratory analysis. With only 30 Birmingham sites, seed and site variation matter.
- Verify robustness against block dropout, missing-not-at-random, unseen perturbations, new city, different time resolution and naturally poor sensor quality (where independently verified truth exists). Do not claim causal identification from naturally missing target data.

## Scientific status

The included synthetic experiment is a software verification and counterexample to any blanket claim that the paired method improves transfer. The final candidate has not passed real-data validation, and no paper-ready scientific problem is claimed solved. The result may motivate testing a simpler source-site uncertainty guard before introducing a complex estimator. Do not tune or rename methods to imply novelty based solely on the synthetic output.
