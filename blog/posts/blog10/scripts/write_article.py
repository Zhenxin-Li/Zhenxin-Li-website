"""Generate article values from the analysis outputs, not manual transcription."""
from pathlib import Path
import json
R=Path(__file__).resolve().parents[1]
f=json.loads((R/'results/facts.json').read_text())
m={x['model']:x for x in f['metrics']}
importance={(x['model'],x['group']):x for x in f['importance']}
def n(value):return f'{value:,.0f}'
gain=100*(1-m['Random forest']['test_mae']/m['Last week']['test_mae'])
article=f'''---
title: "How Many Bike Rentals Tomorrow?"
subtitle: "Random forests, boosted trees and a same-weekday forecast"
author: "Zhenxin Li"
date: "2026-12-06"
categories: [machine-learning, forecasting]
resources:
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
    toc: false
---

**Can random forests or boosted trees forecast tomorrow's bike rentals more accurately than simply repeating last week's count?** A daily forecast can help a bike-sharing operator anticipate busy days. But the extra work of maintaining a machine-learning model should buy an improvement over a rule that is easy to understand and update. I test that trade-off using Capital Bikeshare's daily completed rentals in Washington, D.C.

## Predict tomorrow using tonight's information

The [UCI Bike Sharing dataset](https://archive.ics.uci.edu/dataset/275/bike-sharing-dataset), contributed by Hadi Fanaee-T, contains **731 days in 2011–2012**. I forecast total systemwide rentals, not station-level availability. This is a historical forecasting experiment, rather than an estimate of today's ridership.

Each prediction uses the previous day's and previous week's rentals, seven- and 28-day averages, the upcoming day's weekday and holiday status, seasonal calendar terms, a time trend, and previous-day weather. I assume the preceding day's totals are available when the forecast is made. Tomorrow's observed weather and the counts of registered and casual riders are excluded: the latter add up to the outcome itself.

The benchmark predicts the count recorded seven days earlier. It automatically updates as new observations arrive and recognizes the weekly cycle without fitting a model.

## Compare models without looking ahead

A **random forest** averages predictions from many trees fitted to different resampled datasets. **Gradient boosting** adds trees sequentially to correct earlier errors. Both can capture nonlinear relationships, but neither is guaranteed to beat the weekly rule.

I train on **2011**, tune on **January–June 2012**, and reserve **July–December 2012** for testing. After the 28-day lookback, these contain {f['train_days']}, {f['validation_days']} and {f['test_days']} observations. I compare six forest settings for depth and minimum leaf size, and four boosting settings for leaf count and regularization. All are ranked by validation mean absolute error, or MAE: the average number of rentals by which a forecast misses.

The selected settings are refitted on all pre-July data. Those fitted models remain fixed during testing; only their inputs update each day. This evaluates repeated one-day-ahead forecasts, not a six-month forecast made in June.

![Validation and test mean absolute errors for two machine-learning models and the same-weekday benchmark. Lower is better.](figures/errors.png)

The weekly rule wins validation: **{n(m['Last week']['validation_mae'])} rentals per day**, against **{n(m['Random forest']['validation_mae'])}** for the forest and **{n(m['Boosted trees']['validation_mae'])}** for boosting. It is therefore the method selected before opening the test results.

The ranking changes in the test period. The forest's MAE is **{n(m['Random forest']['test_mae'])}**, compared with **{n(m['Last week']['test_mae'])}** for the weekly rule, a **{gain:.1f}% reduction**. Boosting scores **{n(m['Boosted trees']['test_mae'])}**. The forest also reduces root mean squared error, which gives large misses extra weight, from **{n(m['Last week']['test_rmse'])} to {n(m['Random forest']['test_rmse'])}**. It is the strongest test-period forecast, but was not the validation winner.

## What did the trees learn?

To examine the fitted models, I shift groups of test inputs away from their correct dates and recompute MAE. Related rental lags move together, preserving their internal relationships. Figure 2 averages results across 25 nonzero shifts in multiples of seven days. Positive bars mean errors increased; negative bars mean they fell. This is a grouped permutation-style diagnostic of model reliance.

![Change in test error when recent-rental, calendar, weather or time-trend inputs are shifted together.](figures/importance.png)

Misaligning recent rentals raises the forest's error by **{n(importance[('Random forest','Recent rentals')]['mean'])} rentals per day** and boosting's by **{n(importance[('Boosted trees','Recent rentals')]['mean'])}**, more than either calendar group. Both models rely most on recent usage. The forest's previous-day weather group changes error by only **{n(importance[('Random forest','Previous-day weather')]['mean'])}**. This measures the usefulness of those lagged inputs to these models, not whether weather affects cycling.

## Takeaway

Random forests modestly beat the weekly rule in the final test, while boosting does not. I would retain the weekly rule as the default under this selection procedure: it won validation, is transparent, and the forest's advantage did not hold across both evaluation periods. The forest is a useful challenger for another future test. For planners, the result argues for demanding repeatable improvements over a simple forecast before replacing it with a more elaborate one.

[Code, cached data and replication instructions](README.md) · [Source repository](https://github.com/zhenxin-li/Zhenxin-Li-website)
'''
(R/'index.qmd').write_text(article,encoding='utf-8')
