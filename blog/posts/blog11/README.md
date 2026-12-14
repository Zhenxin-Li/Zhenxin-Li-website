# Blog11: What Follows an Unexpected Rate Hike?

This package estimates a Bayesian structural VAR with a real Gibbs sampler, documents identifying assumptions, checks the sampler, reports convergence diagnostics, and constructs posterior impulse responses. The economic question is how U.S. output and prices respond to an unexpected 25-basis-point increase in the quarterly effective federal funds rate.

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

Raw series are cached; inference and rendering do not need a network connection. To download missing inputs, run `python scripts/download.py`. It retains existing successful captures and records URLs, UTC retrieval times and SHA256 hashes. Regenerating the article from saved results is an explicit step, not a silent model fit during Quarto rendering.

For the portable preview:

```powershell
quarto render index.qmd --to html --embed-resources --output blog11-standalone.html
quarto render index.qmd --to html
```

Render normally last to restore separate dependencies if Quarto removes embedding intermediates. The standalone preview uses system fonts and embedded figure/script/style resources.

## Data provenance and transformations

| Series | Original source / FRED | Units and treatment |
|---|---|---|
| GDPC1 | U.S. Bureau of Economic Analysis; https://fred.stlouisfed.org/series/GDPC1 | Real GDP, billions of chained 2017 dollars, seasonally adjusted annual rate. Convert to 100 times quarterly log difference, without annualizing the growth rate. |
| GDPDEF | U.S. Bureau of Economic Analysis; https://fred.stlouisfed.org/series/GDPDEF | GDP implicit price deflator, seasonally adjusted, index 2017=100. Convert to 100 times quarterly log difference. |
| FEDFUNDS | Board of Governors, H.15; https://fred.stlouisfed.org/series/FEDFUNDS | Effective federal funds rate, percent, monthly. Use equal-weight average of each quarter's three monthly observations. |

Source period: 1984Q1–2007Q4, 96 quarters. All three months must be present for each rate observation. Differencing leaves 95 quarters; two lags leave 93 likelihood observations, 1984Q4–2007Q4. The sample ends before the financial-crisis period; no current-policy forecast is attempted. This is a current-vintage retrieval of historical data, not a real-time vintage available to policymakers at each date. `data/raw/manifest.json` gives the actual capture date and hash. GDP/deflator and interest data have their original source attribution preserved.

The modeled vector is [output log growth, GDP-deflator log inflation, policy rate]. Each series is demeaned over the transformed sample; the VAR still includes an intercept. All three series are treated as endogenous. No deterministic time trend, exogenous regressors, stochastic volatility or breaks are fitted. Lag order two and prior settings are declared before sampling and are not selected to obtain a particular response sign.

## Reduced form and economic identification

The reduced form is

`Y = X B + U`, with independent rows `u_t ~ N(0, Sigma)`.

There are three equations and seven regressors per equation (intercept plus two lags of three variables): 21 coefficients and six distinct covariance entries. Reduced-form residual covariance alone cannot label structural shocks: many orthogonal rotations produce the same covariance.

For each posterior draw, let `L = chol(Sigma)` be lower triangular and write `u_t = L epsilon_t`, with structural shocks of identity covariance. The order is output growth, price inflation, then the rate. Output cannot respond to within-quarter price/rate shocks; prices can respond to output shocks but not a rate shock; the rate can respond to both. This recursive restriction imposes zero impact effects of the monetary shock on output and prices. It is an identification assumption, not an empirical discovery that real economies never react within a quarter. Nor does observed quarterly GDP necessarily match real-time information available to the central bank: this is a contemporaneous modeling restriction.

Normalize the last shock's impact vector as `d = 0.25 * L[:,2] / L[2,2]`. Every draw therefore has an exactly +0.25-percentage-point rate effect at impact. This is a one-time structural innovation, not a permanent fixed rate path or a specific announced FOMC target-rate decision. Subsequent policy-rate responses are endogenous.

Method background: Dallas Fed, *Understanding the Price Puzzle*, Economic Review, Fourth Quarter 1994, https://www.dallasfed.org/~/media/documents/research/er/1994/er9404b.pdf . The article uses its recursive-identification illustration, not a numerical replication of that paper's model or sample.

## Prior, likelihood and posterior

The likelihood is Gaussian and homoskedastic, conditional on the first two transformed observations. The coefficient prior and covariance prior are **independent**:

- `vec_F(B) ~ Normal(vec_F(B0), D)` where `D` is diagonal.
- `Sigma ~ inverse-Wishart(S0, nu0)`.

All coefficient prior means are zero except the rate equation's own first lag, whose mean is 0.8. This favors weak growth interactions and persistent rates, without imposing a negative output or price response to monetary policy. Intercept prior standard deviation in equation i is `10*s_i`. The lag-l coefficient prior standard deviation for predictor j in equation i is

`0.2 * (1 if i==j else 0.5) * (s_i/s_j) / l`.

Here `s_i` is the residual standard deviation from a separate AR(1) regression with intercept, fitted on the transformed sample. Thus the prior's scale calibration is empirical Bayes rather than entirely external prior information. Tightness 0.2, cross-variable factor 0.5 and inverse lag decay are fixed, not tuned against the IRFs. For covariance, `nu0=5`, `S0=diag(s_i^2)`. With K=3, `E(Sigma)=S0/(nu0-K-1)=diag(s_i^2)`. The prior is proper and allows nonzero covariance away from its diagonal mean.

The posterior is proportional to likelihood times these priors. These settings affect its concentration, so the intervals are conditional on the chosen priors as well as sample, lag structure and identification. No empirical claim that these particular hyperparameters are uniquely optimal is made.

## Gibbs sampler and numerical conventions

Because the coefficient prior is independent of Sigma, this is not the matrix-normal/inverse-Wishart prior whose marginal posterior permits a simple independent-draw shortcut. We use genuine dependent Gibbs updates:

1. Draw `b=vec_F(B)` conditional on Sigma and Y from a multivariate normal with precision
   `H = kron(inv(Sigma), X'X) + inv(D)`
   and mean
   `inv(H) * [vec_F(X'Y inv(Sigma)) + inv(D) vec_F(B0)]`.
2. With `E=Y-XB`, draw
   `Sigma | B,Y ~ inverse-Wishart(S0+E'E, nu0+T)`.

The covariance conditional has **nu0+T**, not nu0+T+7, because B's prior does not depend on Sigma. All coefficient vectors use Fortran/column-major order consistently. Cholesky solves implement the normal draw; Bartlett decomposition implements inverse-Wishart draws. Source in `scripts/svar.py` is short and explicitly exposes these choices.

Four independent SeedSequence streams originate at seed 20261213. Initial covariance multipliers are 0.3, 1, 3 and 7 times the prior mean. Each chain runs 6,000 iterations, discards 2,000 and retains 4,000 without inferential thinning. Thus 16,000 draws remain. The trace figure displays every fifth retained draw only for legibility; inference uses all draws. No posterior draws are filtered for VAR stability. Spectral radius is saved as a diagnostic; six of 16,000 draws are nonstationary, and finite-horizon responses are retained for all draws rather than silently changing the posterior.

## MCMC diagnostics

`results/mcmc_diagnostics.csv` contains diagnostics for all 21 coefficients, all six distinct covariance entries, output/price/rate responses at horizons 4,8,12, spectral radius and log posterior: 38 quantities. Each chain is split; pooled ranks are transformed with the Blom normal-score formula. R-hat is the maximum of rank-normalized split R-hat and its folded version. Bulk ESS uses rank-normalized split chains with FFT autocovariances and Geyer's initial positive/monotone paired sequence, conservatively capped at the retained sample size.

Thresholds checked are R-hat<1.01 and bulk ESS>400. A value slightly below one is possible for finite-sample R-hat. Diagnostics support computational agreement for monitored quantities; they do not validate the economic restrictions, prove model adequacy or eliminate posterior uncertainty. Background: https://mc-stan.org/docs/reference-manual/analysis.html . The analysis uses the custom Gibbs implementation, not Stan/HMC.

## Impulse responses, intervals and ordering sensitivity

VAR coefficient blocks are transposed to the equation-by-predictor matrices A1,A2. The growth/rate response satisfies `r0=d`, `rh=A1*r(h-1)+A2*r(h-2)` with missing negative horizons zero. Output and price log-growth responses are accumulated and converted to exact percentage level deviations using `100*expm1(cumulative_response/100)`. The rate response remains in percentage points. Intercepts and demeaning cancel in the shocked-minus-no-shock comparison.

For each variable/horizon we save the posterior median, 68% and 95% equal-tail intervals, and posterior probability of a negative response. The figure shows the median and **pointwise 95%** intervals, not a simultaneous credible band for the entire path, and not predictive intervals for future realized GDP. No extra random shocks are simulated into the counterfactual responses.

`ordering_sensitivity.csv` instead places the rate first, followed by output and prices. It uses the same reduced-form posterior but a different Cholesky impact mapping. The rate shock now can affect output/prices immediately and cannot react to their contemporaneous structural shocks. Comparing the two changes the definition of the identified shock, not merely its standard errors. The article reports this sensitivity; neither ordering is selected by which gives a preferred sign. Main and alternative draw arrays are both saved.

## Independent verification and files

- `data/raw/`: three untouched FRED CSVs, per-series capture information and combined manifest.
- `data/processed/`: aggregated levels and transformed data with quarter labels.
- `scripts/download.py`: optional public-data acquisition.
- `scripts/svar.py`: model design, prior, Gibbs updates, IRF recursion and stability calculation.
- `scripts/diagnostics.py`: R-hat/ESS calculations.
- `scripts/analyze.py`: complete estimation, saved posterior, diagnostics and two figures.
- `scripts/validate.py`: independent source/transformation checks, companion-matrix IRFs and statistical sampler checks.
- `scripts/write_article.py`: produces the article's numerical statements from saved results.
- `results/experiment_plan.json`: fixed analysis specification, not external preregistration.
- `results/model_inputs.npz`: design, likelihood data and complete prior parameters.
- `results/chain_1.npz` through `chain_4.npz`: coefficient/covariance posterior draws in chain order.
- `results/response_draws.npz`: every main, growth and rate-first response draw.
- `results/impulse_responses.csv`, `ordering_sensitivity.csv`: posterior summaries.
- `results/mcmc_diagnostics.csv`, `facts.json`: diagnostics, article facts and runtime versions.
- `results/checks.json`, `independent_checks.json`: numerical checks.
- `figures/responses.png`, `chains.png`: two central figures.

The independent verifier checks source hashes and quarterly aggregation, log transformations, lag alignment, positive covariance, shock normalization, imposed impact zeros, cumulation, every saved quantile/sign probability, full parameter diagnostics and agreement with a companion-matrix response calculation. It also checks inverse-Wishart draws against known matrix moments, including off-diagonal terms. For the actual Gibbs sampler, a scalar special case is compared against a posterior obtained by analytically integrating its covariance and independently evaluating a one-dimensional numerical integral. These checks go beyond merely rerunning the same formula.

The published blog URL and corresponding GitHub source repository must both be submitted for the course. Local rendering alone does not publish the page or determine its grade; no script automatically commits or pushes.


## PDF edition

`python scripts/export_pdf.py` exports the generated article and the same two figures to `blog11.pdf`. It uses ReportLab with Arial when available and Helvetica otherwise. The PDF uses the complete model name, with no SVAR/VAR abbreviation in its article text. The three pages were rendered and visually inspected.
