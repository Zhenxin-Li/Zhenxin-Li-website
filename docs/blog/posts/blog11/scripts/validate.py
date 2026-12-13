"""Independent data, distributional and impulse-recursion checks."""
from pathlib import Path
import json,hashlib
import numpy as np
import pandas as pd
from svar import inverse_wishart,sample_chain
R=Path(__file__).resolve().parents[1]
checks={}
for info in json.loads((R/'data/raw/manifest.json').read_text()):
    checks[f"source_hash_{info['series']}"]=hashlib.sha256((R/f"data/raw/{info['series']}.csv").read_bytes()).hexdigest()==info['sha256']
raw={}
for name in ['GDPC1','GDPDEF','FEDFUNDS']:
    z=pd.read_csv(R/f'data/raw/{name}.csv',parse_dates=[0]).set_index('observation_date')
    raw[name]=z[name].groupby(z.index.to_period('Q')).mean()
levels=pd.read_csv(R/'data/processed/quarterly_levels.csv',index_col=0)
data=pd.read_csv(R/'data/processed/model_data.csv',index_col=0)
for name in raw:checks[f'quarterly_aggregation_{name}']=bool(np.allclose(levels[name],raw[name].to_numpy()))
checks['growth_not_annualized']=bool(np.allclose(data.output_growth,100*np.diff(np.log(levels.GDPC1))))
checks['price_log_transformation']=bool(np.allclose(data.price_inflation,100*np.diff(np.log(levels.GDPDEF))))
inputs=np.load(R/'results/model_inputs.npz')
centered=data.to_numpy()-data.to_numpy().mean(axis=0)
checks['target_rows']=bool(np.allclose(inputs['y'],centered[2:]))
checks['lag1_rows']=bool(np.allclose(inputs['x'][:,1:4],centered[1:-1]))
checks['lag2_rows']=bool(np.allclose(inputs['x'][:,4:7],centered[:-2]))
checks['proper_prior']=bool((inputs['prior_variance']>0).all() and int(inputs['prior_df'])>4)
arrays=[np.load(R/f'results/chain_{j}.npz') for j in range(1,5)]
beta=np.array([z['beta'] for z in arrays]);sigma=np.array([z['sigma'] for z in arrays])
draws=np.load(R/'results/response_draws.npz')
checks['all_draws_retained']=beta.shape==(4,4000,7,3)
checks['covariance_symmetry']=bool(np.allclose(sigma,np.swapaxes(sigma,-1,-2)))
checks['positive_covariances']=bool((np.linalg.eigvalsh(sigma)>0).all())
checks['shock_is_25_basis_points']=bool(np.allclose(draws['growth'][:,:,0,2],.25))
checks['impact_restrictions']=bool(np.allclose(draws['growth'][:,:,0,:2],0))
checks['levels_are_cumulated_growth']=bool(np.allclose(draws['main'][...,:2],100*np.expm1(np.cumsum(draws['growth'][...,:2],axis=-2)/100)))
# Independently use a companion matrix, rather than the sampler's direct recursion.
for number,(chain,iteration) in enumerate([(0,0),(1,999),(2,2000),(3,3999)]):
    b=beta[chain,iteration];s=sigma[chain,iteration]
    companion=np.zeros((6,6));companion[:3,:]=np.column_stack([b[1:4].T,b[4:7].T]);companion[3:,:3]=np.eye(3)
    impact=np.linalg.cholesky(s)[:,2];impact*=.25/impact[2]
    state=np.r_[impact,np.zeros(3)];response=[]
    for h in range(13):
        response.append(state[:3].copy());state=companion@state
    checks[f'companion_recursion_{number}']=bool(np.allclose(response,draws['growth'][chain,iteration]))
# Check posterior summaries against every saved draw.
summary=pd.read_csv(R/'results/impulse_responses.csv')
names=['Real GDP','Price level','Policy rate']
checks['all_quantiles_reconstructed']=all(np.allclose(np.quantile(draws['main'][:,:,int(row.horizon),names.index(row.variable)],[.025,.16,.5,.84,.975]),[row.lower95,row.lower68,row.median,row.upper68,row.upper95]) for row in summary.itertuples())
checks['posterior_sign_probabilities']=all(np.isclose((draws['main'][:,:,int(row.horizon),names.index(row.variable)]<0).mean(),row.probability_negative) for row in summary.itertuples())
diag=pd.read_csv(R/'results/mcmc_diagnostics.csv')
checks['all_coefficients_diagnosed']=int(diag.quantity.str.startswith('beta_').sum())==21
checks['all_covariances_diagnosed']=int(diag.quantity.str.startswith('sigma_').sum())==6
checks['log_posterior_diagnosed']='log_posterior' in diag.quantity.values
checks['rhat_passes']=bool(diag.rhat.lt(1.01).all())
checks['ess_passes']=bool(diag.bulk_ess.gt(400).all())
# Distributional test: inverse-Wishart mean is S/(nu-k-1), including off-diagonal.
rng=np.random.default_rng(721)
scale=np.array([[1.5,.25,.10],[.25,.8,.05],[.10,.05,1.2]])
iw=np.array([inverse_wishart(rng,scale,14) for _ in range(12000)])
mean=scale/(14-3-1);se=iw.std(axis=0,ddof=1)/np.sqrt(len(iw))
checks['inverse_wishart_known_moments']=bool(np.all(abs(iw.mean(axis=0)-mean)<5*se))
# Integrate a scalar model's covariance analytically, then numerically integrate
# its one-dimensional coefficient posterior. This checks the actual joint Gibbs
# sampler against a different calculation, not a replay of its conditional code.
xx=np.array([[1.],[2.],[3.]]);yy=np.array([[1.],[1.5],[2.]])
grid=np.linspace(-3,4,18001)
sse=((yy[:,0,None]-xx[:,0,None]*grid)**2).sum(axis=0)
log_density=-.5*(grid-.3)**2/4-4*np.log(1.5+sse)
density=np.exp(log_density-log_density.max());density/=np.trapezoid(density,grid)
expected_beta=np.trapezoid(grid*density,grid)
expected_sigma=np.trapezoid(((1.5+sse)/6)*density,grid)
toy_b,toy_s=sample_chain(xx,yy,np.array([[.3]]),np.array([[4.]]),np.array([[1.5]]),5,9876,1000,12000)
checks['joint_Gibbs_beta_matches_quadrature']=bool(abs(toy_b.mean()-expected_beta)<.015)
checks['joint_Gibbs_covariance_matches_quadrature']=bool(abs(toy_s.mean()-expected_sigma)<.05*expected_sigma)
assert all(checks.values()),{k:v for k,v in checks.items() if not v}
(R/'results/independent_checks.json').write_text(json.dumps(checks,indent=2))
print(f'{len(checks)} independent checks passed')
