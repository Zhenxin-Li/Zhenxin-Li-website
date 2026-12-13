"""Estimate a Bayesian recursive SVAR, preserving every posterior draw and diagnostic."""
from pathlib import Path
import json,platform,time
import numpy as np
import pandas as pd
from svar import prior,design,sample_chain,impulse_responses,spectral_radius
from diagnostics import summarize
import matplotlib
matplotlib.use('Agg')
import matplotlib.pyplot as plt

R=Path(__file__).resolve().parents[1]
for folder in ['data/processed','results','figures']:(R/folder).mkdir(parents=True,exist_ok=True)
quarterly={}
for name in ['GDPC1','GDPDEF','FEDFUNDS']:
    frame=pd.read_csv(R/f'data/raw/{name}.csv',parse_dates=[0])
    frame.columns=['date',name]
    frame=frame.set_index('date');frame[name]=pd.to_numeric(frame[name],errors='raise')
    group=frame.groupby(frame.index.to_period('Q'))[name]
    assert group.size().eq(3 if name=='FEDFUNDS' else 1).all()
    quarterly[name]=group.mean()
data=pd.DataFrame(quarterly).loc['1984Q1':'2007Q4']
assert len(data)==96 and not data.isna().any().any()
transformed=pd.DataFrame({'output_growth':100*np.log(data.GDPC1).diff(),'price_inflation':100*np.log(data.GDPDEF).diff(),'rate':data.FEDFUNDS}).dropna()
center=transformed.mean().to_numpy();values=transformed.to_numpy()-center
x,y=design(values,2)
mean,var,scale0,df0,scales=prior(values,2,.2,.5)
plan={'sample':'1984Q1–2007Q4','variables':['100*quarterly log real-GDP change','100*quarterly log GDP-deflator change','quarterly mean monthly FEDFUNDS, percent'],'lags':2,'likelihood':'Gaussian homoskedastic VAR conditional on initial two transformed observations','prior':'independent Normal coefficients and inverse-Wishart covariance','own_rate_lag1_prior_mean':.8,'other_coefficient_prior_means':0,'tightness':.2,'cross_factor':.5,'lag_sd_decay':'1/lag','covariance_prior_df':df0,'warmup_per_chain':2000,'draws_per_chain':4000,'chains':4,'seed':20261213,'identification_order':['output_growth','price_inflation','rate'],'shock_percent_points':.25,'horizon_quarters':12,'stable_draw_filter':False}
path=R/'results/experiment_plan.json'
if path.exists():assert json.loads(path.read_text())==plan
else:path.write_text(json.dumps(plan,indent=2))
data.to_csv(R/'data/processed/quarterly_levels.csv',index_label='quarter')
transformed.to_csv(R/'data/processed/model_data.csv',index_label='quarter')
np.savez_compressed(R/'results/model_inputs.npz',x=x,y=y,prior_mean=mean,prior_variance=var,prior_scale=scale0,prior_df=df0,scales=scales,center=center)
bs=[];ss=[]
children=np.random.SeedSequence(plan['seed']).spawn(4)
for chain,seed in enumerate(children):
    started=time.perf_counter()
    b,s=sample_chain(x,y,mean,var,scale0,df0,seed,2000,4000,[.3,1.,3.,7.][chain])
    np.savez_compressed(R/f'results/chain_{chain+1}.npz',beta=b,sigma=s)
    bs.append(b);ss.append(s)
    print(f'Chain {chain+1} complete ({time.perf_counter()-started:.1f}s)',flush=True)
beta=np.array(bs);sigma=np.array(ss)
responses,growth=impulse_responses(beta,sigma,12)
alternative,_=impulse_responses(beta,sigma,12,ordering=(2,0,1))
np.savez_compressed(R/'results/response_draws.npz',main=responses,growth=growth,rate_first=alternative)

labels=['Real GDP','Price level','Policy rate']
rows=[];sens=[]
for h in range(13):
    for j,name in enumerate(labels):
        d=responses[:,:,h,j].ravel();q=np.quantile(d,[.025,.16,.5,.84,.975])
        rows.append(dict(variable=name,horizon=h,lower95=q[0],lower68=q[1],median=q[2],upper68=q[3],upper95=q[4],probability_negative=float((d<0).mean())))
        alt=alternative[:,:,h,j].ravel();qa=np.quantile(alt,[.025,.5,.975])
        sens.append(dict(variable=name,horizon=h,main_median=q[2],rate_first_lower95=qa[0],rate_first_median=qa[1],rate_first_upper95=qa[2]))
summary=pd.DataFrame(rows);summary.to_csv(R/'results/impulse_responses.csv',index=False)
pd.DataFrame(sens).to_csv(R/'results/ordering_sensitivity.csv',index=False)
diagnostics=[];monitors={}
for equation in range(3):
    for regressor in range(7):monitors[f'beta_equation{equation+1}_regressor{regressor}']=beta[:,:,regressor,equation]
for j in range(3):
    for k in range(j,3):monitors[f'sigma_{j+1}_{k+1}']=sigma[:,:,j,k]
for h in [4,8,12]:
    for j,name in enumerate(labels):monitors[f'{name}_response_h{h}']=responses[:,:,h,j]
radius=spectral_radius(beta);monitors['spectral_radius']=radius
residual=y-np.einsum('tm,...mk->...tk',x,beta)
scatter=np.einsum('...ti,...tj->...ij',residual,residual)
inv_sigma=np.linalg.inv(sigma)
prior_quadratic=np.sum((beta-mean)**2/var,axis=(-2,-1))
monitors['log_posterior']=-.5*((len(y)+df0+4)*np.linalg.slogdet(sigma)[1]+np.einsum('...ij,...ji->...',scatter+scale0,inv_sigma)+prior_quadratic)
for name,draws in monitors.items():diagnostics.append({'quantity':name,**summarize(draws)})
diagnostics=pd.DataFrame(diagnostics);diagnostics.to_csv(R/'results/mcmc_diagnostics.csv',index=False)
facts={'raw_quarters':len(data),'transformed_quarters':len(transformed),'estimation_quarters':len(y),'first_estimation_quarter':str(transformed.index[2]),'last_estimation_quarter':str(transformed.index[-1]),'total_retained_draws':int(beta.shape[0]*beta.shape[1]),'max_rhat':float(diagnostics.rhat.max()),'minimum_bulk_ess':float(diagnostics.bulk_ess.min()),'fraction_stable_draws':float((radius<1).mean()),'scales':scales.tolist(),'responses':summary.to_dict('records'),'versions':{'python':platform.python_version(),'numpy':np.__version__,'pandas':pd.__version__,'matplotlib':matplotlib.__version__}}
(R/'results/facts.json').write_text(json.dumps(facts,indent=2))
checks={'complete_quarters':len(data)==96,'monetary_impact_exact':bool(np.allclose(responses[:,:,0,2],.25)),'zero_output_price_impact_imposed':bool(np.allclose(responses[:,:,0,:2],0)),'positive_covariance_draws':bool((np.linalg.eigvalsh(sigma)>0).all()),'finite_response_draws':bool(np.isfinite(responses).all()),'rhat_below_1_01':bool((diagnostics.rhat<1.01).all()),'bulk_ess_above_400':bool((diagnostics.bulk_ess>400).all())}
assert all(checks.values()),checks
(R/'results/checks.json').write_text(json.dumps(checks,indent=2))

plt.rcParams.update({'font.family':'DejaVu Sans','font.size':10,'axes.spines.top':False,'axes.spines.right':False})
fig,axes=plt.subplots(1,3,figsize=(11.5,3.8))
for j,(ax,name) in enumerate(zip(axes,labels)):
    g=summary[summary.variable==name]
    ax.fill_between(g.horizon,g.lower95,g.upper95,color='#1d7b97',alpha=.17,label='95% credible interval')
    ax.plot(g.horizon,g['median'],color='#176c85',lw=2,label='Posterior median')
    ax.axhline(0,color='#555555',lw=.8);ax.set_title(name,fontweight='bold');ax.set_xlabel('Quarters after shock');ax.set_xticks([0,4,8,12]);ax.set_ylabel('Percent deviation' if j<2 else 'Percentage-point deviation')
axes[0].legend(frameon=False,fontsize=8,loc='best')
fig.suptitle('Responses to an unexpected 0.25-percentage-point rate increase',fontsize=13,fontweight='bold')
fig.tight_layout();fig.savefig(R/'figures/responses.png',dpi=190);plt.close(fig)
fig,axes=plt.subplots(3,1,figsize=(10,6),sharex=True)
colors=['#167d9a','#d07b39','#5d5b9a','#348556']
for ax,key,title in zip(axes,['beta_equation3_regressor3','sigma_3_3','Real GDP_response_h8'],['Rate equation: own first lag','Policy-rate residual variance','Real GDP response after eight quarters (%)']):
    for chain in range(4):ax.plot(np.arange(0,4000,5),monitors[key][chain,::5],color=colors[chain],alpha=.65,lw=.55,label=f'Chain {chain+1}')
    ax.set_title(title,loc='left',fontsize=10)
axes[0].legend(ncol=4,frameon=False,fontsize=8);axes[-1].set_xlabel('Retained iteration (every fifth draw shown)')
fig.suptitle('Four independently initialized Gibbs chains',fontsize=13,fontweight='bold')
fig.tight_layout();fig.savefig(R/'figures/chains.png',dpi=180);plt.close(fig)
print(json.dumps({k:v for k,v in facts.items() if k!='responses'},indent=2))
print(summary[summary.horizon.isin([4,8,12])].to_string(index=False))
