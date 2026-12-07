# Blog10: How Many Bike Rentals Tomorrow?

A complete applied machine-learning comparison of random forests, histogram gradient boosting and a same-weekday naive forecast. The question is whether either fitted model improves a next-day systemwide rental forecast when only previous-day observations and known calendar information are available. Source code and all numerical inputs/outputs are included; no account or API key is needed.

## Reproduce

Use Python 3.12 and Quarto. From this post directory:

```powershell
python -m venv .venv
.venv/Scripts/python -m pip install -r requirements.txt
.venv/Scripts/python scripts/analyze.py
.venv/Scripts/python scripts/validate.py
.venv/Scripts/python scripts/write_article.py
quarto render index.qmd --to html
```

The cached `data/raw/day.csv` makes analysis offline. To reacquire the official archive if missing, run `python scripts/download.py`. Existing archives are retained; the script records the URL, retrieval time and SHA256 hashes. The download creates no account, scrapes no personal data and makes one archive request. Generating the article is an explicit replication step; `quarto render` displays the saved programmatically generated article rather than silently refitting models.

For a portable single-file preview:

```powershell
quarto render index.qmd --to html --embed-resources --output blog10-standalone.html
quarto render index.qmd --to html
```

Run the normal render last to restore its dependencies if Quarto cleans embedding intermediates. Fonts are local system fonts; no remote assets are required to display the standalone page.

## Source and attribution

- UCI landing page: https://archive.ics.uci.edu/dataset/275/bike-sharing-dataset
- Official archive: https://archive.ics.uci.edu/static/public/275/bike+sharing+dataset.zip
- Credit: Hadi Fanaee-T / Laboratory of Artificial Intelligence and Decision Support, University of Porto. The source describes Capital Bikeshare's Washington, D.C. hourly and daily usage in 2011–2012, with calendar and weather data.
- Citation: Fanaee-T, H. and Gama, J., *Event labeling combining ensemble detectors and background knowledge*, Progress in Artificial Intelligence, DOI: https://doi.org/10.1007/s13748-013-0040-3 .
- UCI currently licenses the dataset under CC BY 4.0. The original `Readme.txt` is preserved, as is the downloaded ZIP. `provenance.json` records the capture and hashes.
- Package-method reference: https://scikit-learn.org/stable/modules/permutation_importance . The article's grouped cyclic-shift diagnostic is explicitly not scikit-learn's independent-row permutation implementation.

The dataset contains completed rentals, not latent unconstrained demand, bike inventory, station shortages or costs. We make no claim of cost savings, optimal staffing or optimal rebalancing. The historical experiment is not a current operational forecast. Each day can contain many trips by the same bicycle.

## Forecast origin and feature construction

Row date t is the target day. Predict `cnt[t]` using inputs known after the close of t−1, assuming the previous day's counts and weather aggregates are finalized. Publication latency is not modeled. No same-day observed weather and no same-day registered/casual counts enter any prediction.

Feature groups:

| Group | Columns and information timing |
|---|---|
| Recent rentals | cnt[t−1], cnt[t−7], means of cnt[t−7:t−1] and cnt[t−28:t−1] |
| Calendar | Target-day weekday one-hot indicators, holiday, working-day, sine/cosine of annual phase; all known in advance |
| Previous-day weather | Temperature, humidity, wind and categorical weather status at t−1; no future forecast or actual weather |
| Time trend | Days since 2011-01-01, known in advance |

Temperature and wind are converted back using the source readme multipliers 41 and 67; humidity remains a fraction. This reverses the stored linear scaling for feature labels, not for a physical interpretation of model coefficients. No fitted full-sample scaling or imputation is used. Weekday/category indicators are based on the documented fixed categories. Missing first-28-day lag features are removed, leaving 703 daily rows. Trees do not need standardization.

The same-weekday baseline is exactly cnt[t−7]. It is a seasonal naive forecast with no estimated parameters, not a mean calculated using the test period. During testing, all forecasts use new actual lagged counts from earlier test days: this is a rolling one-step forecast with frozen fitted models, not a fixed-origin 184-step forecast. The baseline gets the same updates as the fitted models.

## Training, tuning, selection and test isolation

- Training: 2011-01-29 through 2011-12-31, 337 days.
- Validation: 2012-01-01 through 2012-06-30, 182 days.
- Test: 2012-07-01 through 2012-12-31, 184 days.
- Select one setting per algorithm by minimum validation MAE, breaking ties by candidate order.
- Random forest: 300 trees, full feature set available at each split, bootstrap sampling, seed 20261206; tune max depth {4,8,unlimited} × minimum leaf size {3,10}: six fits.
- HistGradientBoostingRegressor: squared-error loss, learning rate .05, 200 rounds, minimum leaf size 15, early stopping disabled to avoid a random internal validation split; tune maximum leaf nodes {7,15} × L2 penalty {0,10}: four fits.
- Refit both chosen configurations using the 519 pre-July observations. Predictions are clipped at zero for the nonnegative count target.
- The deployment/default method is selected among the two validation-tuned models and the baseline using validation MAE before test predictions are generated. That choice is recorded in `selection.json` and is not replaced by the best test score.
- Test data are used to score the fixed forecasts and for post-evaluation interpretation only. No test-dependent feature pruning, hyperparameter changes, refitting or model selection occurs. The final article's recommendation explicitly distinguishes the pre-test choice from the hindsight test winner.

`experiment_plan.json` records the design and seed before training. An existing plan must agree on rerun. It is a local experiment specification, not external preregistration. Both final fits are deterministic given versions and seed; random-forest multithreaded summation can differ at negligible floating precision.

## Metrics

MAE = mean(abs(predicted − observed)): primary tuning/selection metric, in rentals/day. RMSE = sqrt(mean((predicted − observed)^2)): emphasizes large misses. WAPE = total absolute error / total realized rentals, avoiding individual-day percentage errors when counts are close to zero. Bias = mean(predicted − observed). All are computed on identical dates. These are descriptive metrics for one chronological split, not independent-observation hypothesis tests. No significance or universal superiority is claimed.

## Interpretation

The saved grouped feature-importance diagnostic moves all columns of one group together by a nonzero cyclic shift while leaving the target and other groups fixed. It uses shifts 7,14,…,175 days, preserving most weekday alignment, marginal values and within-group cross-feature relationships. There are 25 shifts per group, 4 groups and 2 models, for 200 diagnostic scores. The series has 184 days, so cyclic wraparound is artificial and weekdays are not perfectly preserved across the wrap boundary. The diagnostic is a descriptive sensitivity analysis, not a faithful alternative data-generating process.

We group correlated rental summaries because permuting one summary alone can hide reliance shared with other summaries. Group dependence remains: perturbations can still create implausible combinations across groups. Bars are mean changes in held-out MAE; saved min/max values are the range across shifts, not confidence intervals. Negative bars mean a shifted group improved error on average. They do not establish that the original variable has no causal effect on cycling. A zero time-trend bar means that perturbation did not change test predictions; it does not mean the index was never used during fitting.

Interpretation was extended to both fitted algorithms after evaluation, without altering model choices, training settings or forecasts. The article discusses fitted-model information use and does not turn this post-test diagnostic into an untested revised forecast.

## File organization and verification

- `data/raw/`: unchanged source CSV/readme/archive and provenance hashes.
- `data/processed/model_panel.csv`: target-day panel with all lagged predictors.
- `scripts/download.py`: optional acquisition.
- `scripts/analyze.py`: feature engineering, tuning, refitting, evaluation, grouped interpretation and figures.
- `scripts/validate.py`: independent reconstruction from saved predictions and raw observations; no model imports required.
- `scripts/write_article.py`: generate values in `index.qmd` from saved results.
- `results/tuning.csv`: every candidate and validation score.
- `results/validation_predictions.csv`, `test_predictions.csv`: every predicted and realized count.
- `results/selection.json`, `experiment_plan.json`: model settings and frozen selection rule.
- `results/metrics.csv`, `facts.json`: all article facts and runtime versions.
- `results/grouped_importance_raw.csv`, `grouped_importance.csv`: every shift and summary.
- `results/largest_errors.csv`: largest errors for the best validation-scoring ML candidate; not used to choose settings.
- `results/checks.json`: in-pipeline timing, feature and forecast checks.
- `results/independent_checks.json`: source hashes, dates, reconstructed lags, benchmark, losses, selections and diagnostic aggregation.
- `figures/errors.png`, `importance.png`: two central figures.

The source code and cached data should be committed to the accompanying GitHub repository and the rendered post published before course submission. Creating this local package does not publish it or guarantee an instructor's grade.
