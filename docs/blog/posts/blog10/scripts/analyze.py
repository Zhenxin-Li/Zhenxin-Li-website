"""Next-day forecasts: chronological tuning, fixed final fits, honest lagged inputs."""
from pathlib import Path
import json,sys,platform,hashlib,os
import numpy as np
import pandas as pd
from sklearn.ensemble import RandomForestRegressor,HistGradientBoostingRegressor
from sklearn.metrics import mean_absolute_error,mean_squared_error
import sklearn
import matplotlib
matplotlib.use('Agg')
import matplotlib.pyplot as plt

ROOT=Path(__file__).resolve().parents[1]
for name in ['results','figures','data/processed']:(ROOT/name).mkdir(parents=True,exist_ok=True)
SEED=20261206
raw=pd.read_csv(ROOT/'data/raw/day.csv',parse_dates=['dteday']).sort_values('dteday').reset_index(drop=True)
assert len(raw)==731 and raw.dteday.diff().dropna().eq(pd.Timedelta(days=1)).all()
assert (raw.casual+raw.registered).equals(raw.cnt)
f=pd.DataFrame({'date':raw.dteday,'target':raw.cnt.astype(float)})
f['rentals_lag1']=raw.cnt.shift(1)
f['rentals_lag7']=raw.cnt.shift(7)
f['rentals_mean7']=raw.cnt.shift(1).rolling(7).mean()
f['rentals_mean28']=raw.cnt.shift(1).rolling(28).mean()
calendar=[]
for day in range(7):
    name=f'weekday_{day}';f[name]=(raw.weekday==day).astype(float);calendar.append(name)
for name in ['holiday','workingday']:f[name]=raw[name].astype(float);calendar.append(name)
phase=2*np.pi*(raw.dteday.dt.dayofyear-1)/365.25
f['annual_sin']=np.sin(phase);f['annual_cos']=np.cos(phase)
calendar+=['annual_sin','annual_cos']
f['time_index']=(raw.dteday-raw.dteday.min()).dt.days.astype(float)
f['temperature_lag1']=raw.temp.shift(1)*41
f['humidity_lag1']=raw.hum.shift(1)
f['wind_lag1']=raw.windspeed.shift(1)*67
weather=['temperature_lag1','humidity_lag1','wind_lag1']
for category in sorted(raw.weathersit.unique()):
    name=f'weather_lag1_{category}';f[name]=(raw.weathersit.shift(1)==category).astype(float);weather.append(name)
groups={'Recent rentals':['rentals_lag1','rentals_lag7','rentals_mean7','rentals_mean28'],'Calendar':calendar,'Previous-day weather':weather,'Time trend':['time_index']}
features=sum(groups.values(),[])
f=f.dropna().reset_index(drop=True)
train=f[f.date<'2012-01-01']
validation=f[(f.date>='2012-01-01')&(f.date<'2012-07-01')]
test=f[f.date>='2012-07-01']
assert train.date.max()<validation.date.min()<test.date.min()

rf_grid=[{'max_depth':depth,'min_samples_leaf':leaf} for depth in [4,8,None] for leaf in [3,10]]
gb_grid=[{'max_leaf_nodes':leaves,'l2_regularization':penalty} for leaves in [7,15] for penalty in [0.,10.]]
plan={'seed':SEED,'target':'daily completed rentals','forecast_origin':'end of previous day, assuming finalized daily counts/weather available','train_end':'2011-12-31','validation':'2012-01-01 to 2012-06-30','test':'2012-07-01 to 2012-12-31','selection_metric':'validation MAE','rf_grid':rf_grid,'boosting_grid':gb_grid,'benchmark':'same-weekday count seven days earlier','features':features,'groups':groups,'forecast_protocol':'one day ahead using newly observed actual lags; fitted models frozen throughout test'}
plan_path=ROOT/'results/experiment_plan.json'
if plan_path.exists():assert json.loads(plan_path.read_text())==plan,'Design changed; review explicitly before rerunning.'
else:plan_path.write_text(json.dumps(plan,indent=2))

def model(name,params):
    if name=='Random forest':return RandomForestRegressor(n_estimators=300,max_features=1.0,n_jobs=2,random_state=SEED,**params)
    return HistGradientBoostingRegressor(max_iter=200,learning_rate=.05,min_samples_leaf=15,early_stopping=False,random_state=SEED,**params)

tuning=[];chosen={};val_predictions={};val_models={}
for name,grid in [('Random forest',rf_grid),('Boosted trees',gb_grid)]:
    candidates=[]
    for j,params in enumerate(grid):
        m=model(name,params);m.fit(train[features],train.target)
        pred=np.maximum(m.predict(validation[features]),0)
        score=float(mean_absolute_error(validation.target,pred))
        row={'model':name,'candidate':j,'parameters':json.dumps(params,sort_keys=True),'validation_mae':score}
        tuning.append(row);candidates.append((score,j,params,m,pred))
    score,_,params,m,pred=min(candidates,key=lambda x:(x[0],x[1]))
    chosen[name]={'parameters':params,'validation_mae':score}
    val_models[name]=m;val_predictions[name]=pred
benchmark_val=float(mean_absolute_error(validation.target,validation.rentals_lag7))
validation_scores={name:x['validation_mae'] for name,x in chosen.items()}
validation_scores['Last week']=benchmark_val
selected=min(validation_scores,key=validation_scores.get)
# Final estimator choice is determined before any test predictions are produced.
(ROOT/'results/selection.json').write_text(json.dumps({'chosen':chosen,'benchmark_validation_mae':benchmark_val,'selected_on_validation':selected},indent=2))
final_train=f[f.date<'2012-07-01']
predictions=test[['date','target','rentals_lag7']].rename(columns={'rentals_lag7':'Last week'}).copy()
fitted={}
for name,spec in chosen.items():
    m=model(name,spec['parameters']);m.fit(final_train[features],final_train.target)
    fitted[name]=m
    predictions[name]=np.maximum(m.predict(test[features]),0)
metrics=[]
for name in ['Last week','Random forest','Boosted trees']:
    e=predictions[name]-predictions.target
    metrics.append({'model':name,'validation_mae':validation_scores[name],'test_mae':float(abs(e).mean()),'test_rmse':float(np.sqrt(np.mean(e**2))),'test_bias':float(e.mean()),'test_wape':float(abs(e).sum()/predictions.target.sum()),'test_underforecast_days':int((e<0).sum())})
metrics=pd.DataFrame(metrics)

# Post-evaluation interpretation only; never feeds selection or refitting.
# Jointly move correlated lag summaries, using nonzero cyclic shifts in multiples
# of seven days. Within-group alignment is retained. Values are descriptive model
# reliance, not causal effects or formal confidence intervals.
interpreted=selected if selected!='Last week' else min(chosen,key=lambda n:chosen[n]['validation_mae'])
importance=[]
all_shifts=np.arange(7,len(test)-6,7)
for model_name in fitted:
    for group,cols in groups.items():
        for shift in all_shifts:
            perturbed=test[features].copy()
            perturbed.loc[:,cols]=np.roll(perturbed[cols].to_numpy(),int(shift),axis=0)
            pred=np.maximum(fitted[model_name].predict(perturbed),0)
            delta=float(mean_absolute_error(test.target,pred)-metrics.set_index('model').loc[model_name,'test_mae'])
            importance.append({'model':model_name,'group':group,'shift_days':int(shift),'mae_increase':delta})
importance=pd.DataFrame(importance)
imp=importance.groupby(['model','group']).mae_increase.agg(['mean','min','max'])

predictions.to_csv(ROOT/'results/test_predictions.csv',index=False)
metrics.to_csv(ROOT/'results/metrics.csv',index=False)
pd.DataFrame(tuning).to_csv(ROOT/'results/tuning.csv',index=False)
importance.to_csv(ROOT/'results/grouped_importance_raw.csv',index=False)
imp.to_csv(ROOT/'results/grouped_importance.csv')
f.to_csv(ROOT/'data/processed/model_panel.csv',index=False)
v=validation[['date','target','rentals_lag7']].rename(columns={'rentals_lag7':'Last week'}).copy()
for name,pred in val_predictions.items():v[name]=pred
v.to_csv(ROOT/'results/validation_predictions.csv',index=False)
worst=predictions.assign(abs_error=abs(predictions[interpreted]-predictions.target)).sort_values('abs_error',ascending=False).head(5)
worst.to_csv(ROOT/'results/largest_errors.csv',index=False)
facts={'raw_days':len(raw),'model_days':len(f),'train_days':len(train),'validation_days':len(validation),'final_train_days':len(final_train),'test_days':len(test),'test_first':str(test.date.min().date()),'test_last':str(test.date.max().date()),'selected':selected,'interpreted':interpreted,'chosen':chosen,'metrics':metrics.to_dict('records'),'importance':imp.reset_index().to_dict('records'),'worst':worst.iloc[0].to_dict(),'versions':{'python':platform.python_version(),'numpy':np.__version__,'pandas':pd.__version__,'scikit-learn':sklearn.__version__,'matplotlib':matplotlib.__version__}}
facts['worst']['date']=str(facts['worst']['date'].date())
(ROOT/'results/facts.json').write_text(json.dumps(facts,indent=2))
checks={'continuous_daily_source':bool(raw.dteday.diff().dropna().eq(pd.Timedelta(days=1)).all()),'no_missing_features':not f[features].isna().any().any(),'test_excluded_from_fitting':bool(final_train.date.max()<test.date.min()),'test_excluded_from_selection':bool(validation.date.max()<test.date.min()),'target_components_excluded':not any(x in features for x in ['cnt','casual','registered','target']),'current_weather_excluded':not any(x in features for x in ['temp','atemp','hum','windspeed','weathersit']),'all_predictions_finite_nonnegative':bool(np.isfinite(predictions[['Last week','Random forest','Boosted trees']]).all().all() and (predictions[['Last week','Random forest','Boosted trees']]>=0).all().all()),'test_has_184_days':len(test)==184,'lag1_matches_source':bool(np.allclose(f.rentals_lag1,raw.set_index('dteday').cnt.reindex(f.date-pd.Timedelta(days=1)))),'mean7_uses_past_only':bool(np.allclose(f.rentals_mean7,raw.cnt.shift(1).rolling(7).mean().iloc[28:]))}
assert all(checks.values()),checks
(ROOT/'results/checks.json').write_text(json.dumps(checks,indent=2))

plt.rcParams.update({'font.family':'DejaVu Sans','font.size':11,'axes.spines.top':False,'axes.spines.right':False,'axes.titleweight':'bold'})
colors={'Last week':'#8c949c','Random forest':'#167d9a','Boosted trees':'#d07b39'}
fig,axes=plt.subplots(1,2,figsize=(11,4.4))
for ax,col,title in zip(axes,['validation_mae','test_mae'],['Validation: January–June 2012','Test: July–December 2012']):
    ax.barh(metrics.model,metrics[col],color=[colors[x] for x in metrics.model]);ax.set_xlabel('Mean absolute error (rentals/day)');ax.set_title(title,fontsize=12)
    for j,value in enumerate(metrics[col]):ax.text(value+12,j,f'{value:,.0f}',va='center')
    ax.set_xlim(0,metrics[['validation_mae','test_mae']].to_numpy().max()*1.2)
fig.suptitle('Which forecast beats last week?',fontsize=15,fontweight='bold')
fig.tight_layout();fig.savefig(ROOT/'figures/errors.png',dpi=180);plt.close(fig)

fig,axes=plt.subplots(1,2,figsize=(11,4.7),sharex=True)
for ax,model_name in zip(axes,['Random forest','Boosted trees']):
    order=imp.loc[model_name].reindex(['Time trend','Previous-day weather','Calendar','Recent rentals'])
    ax.barh(order.index,order['mean'],color=colors[model_name])
    for j,value in enumerate(order['mean']):ax.text(value+max(imp['mean'].max()*.015,2),j,f'{value:+,.0f}',va='center')
    ax.axvline(0,color='#444444',lw=.8);ax.set_xlim(min(-100,imp['mean'].min()*1.3),imp['mean'].max()*1.25)
    ax.set_xlabel('Change in test MAE (rentals/day)');ax.set_title(model_name,fontsize=12)
fig.suptitle('Which information do the fitted models rely on?',fontsize=14,fontweight='bold')
fig.tight_layout();fig.savefig(ROOT/'figures/importance.png',dpi=180);plt.close(fig)
print(json.dumps(facts,indent=2),flush=True)
