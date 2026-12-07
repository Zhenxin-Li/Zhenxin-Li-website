"""Independent checks using source CSV and saved outputs; no model refit required."""
from pathlib import Path
import json,hashlib
import numpy as np
import pandas as pd
R=Path(__file__).resolve().parents[1]
raw=pd.read_csv(R/'data/raw/day.csv',parse_dates=['dteday']).set_index('dteday')
panel=pd.read_csv(R/'data/processed/model_panel.csv',parse_dates=['date']).set_index('date')
pred=pd.read_csv(R/'results/test_predictions.csv',parse_dates=['date'])
val=pd.read_csv(R/'results/validation_predictions.csv',parse_dates=['date'])
metrics=pd.read_csv(R/'results/metrics.csv').set_index('model')
selection=json.loads((R/'results/selection.json').read_text())
plan=json.loads((R/'results/experiment_plan.json').read_text())
source=json.loads((R/'data/raw/provenance.json').read_text())
checks={}
checks['raw_csv_hash']=hashlib.sha256((R/'data/raw/day.csv').read_bytes()).hexdigest()==source['day_csv_sha256']
checks['archive_hash']=hashlib.sha256((R/'data/raw/bike-sharing.zip').read_bytes()).hexdigest()==source['archive_sha256']
checks['all_daily_dates_present']=len(raw)==731 and raw.index.to_series().diff().dropna().eq(pd.Timedelta(days=1)).all().item()
checks['target_matches_raw']=np.array_equal(panel.target,raw.cnt.reindex(panel.index))
for days in [1,7]:
    checks[f'lag{days}_correct']=bool(np.allclose(panel[f'rentals_lag{days}'],raw.cnt.reindex(panel.index-pd.Timedelta(days=days))))
for n in [7,28]:
    checks[f'mean{n}_excludes_target_day']=bool(np.allclose(panel[f'rentals_mean{n}'],raw.cnt.shift(1).rolling(n).mean().reindex(panel.index)))
checks['previous_day_weather_only']=bool(np.allclose(panel.temperature_lag1,41*raw.temp.reindex(panel.index-pd.Timedelta(days=1))))
checks['same_weekday_benchmark_correct']=bool(np.allclose(pred['Last week'],raw.cnt.reindex(pred.date-pd.Timedelta(days=7))))
checks['test_dates_exact']=pred.date.equals(pd.Series(pd.date_range('2012-07-01','2012-12-31'),name='date'))
checks['validation_before_test']=bool(val.date.max()<pred.date.min())
for name in metrics.index:
    e=pred[name]-pred.target
    checks[f'{name}_mae']=bool(np.isclose(abs(e).mean(),metrics.loc[name,'test_mae']))
    checks[f'{name}_rmse']=bool(np.isclose(np.sqrt(np.mean(e**2)),metrics.loc[name,'test_rmse']))
    checks[f'{name}_wape']=bool(np.isclose(abs(e).sum()/pred.target.sum(),metrics.loc[name,'test_wape']))
    checks[f'{name}_validation_mae']=bool(np.isclose(np.mean(abs(val[name]-val.target)),metrics.loc[name,'validation_mae']))
checks['selected_before_test']=selection['selected_on_validation']==metrics.validation_mae.idxmin()
tuning=pd.read_csv(R/'results/tuning.csv')
for name,spec in selection['chosen'].items():
    best=tuning[tuning.model==name].sort_values(['validation_mae','candidate']).iloc[0]
    checks[f'{name}_hyperparameters']=json.loads(best.parameters)==spec['parameters']
checks['no_target_or_contemporaneous_weather']=not bool(set(plan['features'])&{'cnt','target','casual','registered','temp','atemp','hum','windspeed','weathersit'})
importance=pd.read_csv(R/'results/grouped_importance_raw.csv')
summary=pd.read_csv(R/'results/grouped_importance.csv').set_index(['model','group'])
checks['importance_summary_correct']=all(np.isclose(g.mae_increase.mean(),summary.loc[key,'mean']) for key,g in importance.groupby(['model','group']))
checks['all_importance_shifts_nonzero_week_multiples']=bool((importance.shift_days.gt(0)&importance.shift_days.mod(7).eq(0)).all())
assert all(checks.values()),{k:v for k,v in checks.items() if not v}
(R/'results/independent_checks.json').write_text(json.dumps(checks,indent=2))
print(f'{len(checks)} independent checks passed')
