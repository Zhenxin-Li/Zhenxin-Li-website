"""Build article values from saved posterior and diagnostic summaries."""
from pathlib import Path
import json
import pandas as pd
R=Path(__file__).resolve().parents[1]
f=json.loads((R/'results/facts.json').read_text())
irf=pd.read_csv(R/'results/impulse_responses.csv').set_index(['variable','horizon'])
sens=pd.read_csv(R/'results/ordering_sensitivity.csv').set_index(['variable','horizon'])
g=irf.loc[('Real GDP',8)];p=irf.loc[('Price level',8)];r=irf.loc[('Policy rate',12)]
alt=sens.loc[('Real GDP',8)]
article=f'''---
title: "What Follows an Unexpected Rate Hike?"
subtitle: "Output, prices and uncertainty in a Bayesian structural vector autoregression"
author: "Zhenxin Li"
date: "2026-12-13"
categories: [bayesian-econometrics, macroeconomics]
resources:
  - blog11.pdf
  - README.md
  - requirements.txt
  - scripts/*
  - data/raw/*
  - data/processed/*
  - results/*
  - figures/*
format:
  html:
    theme: [cosmo, local-fonts.scss]
    html-math-method: mathml
    toc: false
---

**How do U.S. output and prices respond to an unexpected quarter-percentage-point increase in the federal funds rate?** Interest rates can rise because policymakers are responding to a strong economy or rising prices. To estimate the effects of monetary tightening, we need to separate that response from a policy surprise. I estimate these responses with a Bayesian structural vector autoregression.

## Separate a policy surprise from a policy response

The data are quarterly [real GDP](https://fred.stlouisfed.org/series/GDPC1), the [GDP price deflator](https://fred.stlouisfed.org/series/GDPDEF), and the [effective federal funds rate](https://fred.stlouisfed.org/series/FEDFUNDS) from **1984–2007**. GDP measures real production; the deflator measures the prices of domestically produced output. I average monthly interest rates within each quarter and model quarterly log growth in GDP and prices alongside the rate in percent.

A vector autoregression with two lags predicts each variable from two quarters of all three variables. Its residuals are surprises relative to those predictions, but they can move together. Their covariance alone cannot reveal which movements arose from monetary policy rather than other shocks.

I identify the shocks recursively, ordering **output, prices, then the interest rate**. The timing assumption is that production and prices adjust more slowly within a quarter than the policy rate. Output does not respond to price or rate shocks within that quarter, prices may respond to output shocks, and the rate may respond to both. The monetary shock is the remaining rate surprise after accounting for contemporaneous output and price surprises. The [Dallas Fed illustrates this recursive identification](https://www.dallasfed.org/~/media/documents/research/er/1994/er9404b.pdf). The zero immediate output and price responses are imposed by this timing assumption.

## Estimate a distribution, not one response

After transformations and lags, **{f['estimation_quarters']} quarters** inform 21 regression coefficients. A Gaussian **likelihood** assesses how well coefficients and residual covariance explain the observations. Normal shrinkage **priors** center lag coefficients at zero, except the rate's own first lag, centered at 0.8 to allow persistence. A separate covariance prior allows correlated residuals. Combining likelihood and prior produces the **posterior**, a distribution over plausible parameter values.

Coefficient uncertainty depends on the covariance, while covariance uncertainty depends on the fitted coefficients. I use **Gibbs sampling**, alternating draws from these two conditional distributions, to explore their joint posterior without integrating over every parameter combination. Four independently initialized chains each discard 2,000 iterations and retain 4,000, giving **{f['total_retained_draws']:,} draws**.

![Four Gibbs chains for a policy-rate coefficient, residual variance and eight-quarter GDP response.](figures/chains.png)

The traces overlap without visible drift. Across coefficients, covariance entries and monitored response quantities, the largest rank-normalized split **R-hat is {f['max_rhat']:.4f}**, and the smallest bulk effective sample size is approximately **{f['minimum_bulk_ess']:,.0f}**. These [diagnostics](https://mc-stan.org/docs/reference-manual/analysis.html) support agreement between chains and limited sampling dependence; they do not validate the economic identification assumptions.

## Follow the shock over three years

For every posterior draw, I construct orthogonal shocks using a Cholesky factorization and scale the monetary innovation to raise the rate by **0.25 percentage points** on impact. Later interest rates respond endogenously. Accumulating the growth responses gives GDP and price-level deviations from the model's no-shock path.

![Posterior median responses of real GDP, the price level and the policy rate, with 95% credible intervals at each horizon.](figures/responses.png)

After eight quarters, the median GDP response is **{g['median']:.3f}%**, with a 95% credible interval from **{g['lower95']:.3f}% to {g['upper95']:.3f}%**. About **{100*g['probability_negative']:.0f}%** of posterior draws put GDP below its no-shock level. The distribution favors a decline, but includes an increase.

The price-level median is **{p['median']:+.3f}%**, with an interval of **{p['lower95']:.3f}% to {p['upper95']:.3f}%**. This model does not give a clear negative price response. The rate remains above baseline: its median deviation after twelve quarters is **{r['median']:.3f} percentage points**. Shading represents 95% posterior intervals separately at each horizon, conditional on the model and priors.

Placing the rate first changes the eight-quarter GDP median to **{alt['rate_first_median']:+.3f}%**, with a 95% credible interval from **{alt['rate_first_lower95']:.3f}% to {alt['rate_first_upper95']:.3f}%**. That ordering defines a different monetary shock by allowing immediate output and price responses.

## Takeaway

Under the main timing assumptions, the median response puts GDP **{abs(g['median']):.3f}% below its no-shock path after two years**, while the price response could be positive or negative. At that horizon, both 95% credible intervals cross zero. Allowing output and prices to respond immediately to the rate shock changes the GDP median to positive, but its interval also crosses zero. The estimated effects therefore remain uncertain, and their interpretation depends on the assumed timing of economic responses.

[Code, data, priors and replication instructions](README.md) · [Source repository](https://github.com/zhenxin-li/Zhenxin-Li-website)
'''
(R/'index.qmd').write_text(article,encoding='utf-8')
