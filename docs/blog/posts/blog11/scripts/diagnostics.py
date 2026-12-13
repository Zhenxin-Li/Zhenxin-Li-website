"""Rank-normalized split/folded R-hat and initial-monotone-sequence bulk ESS."""
import numpy as np
from scipy.special import ndtri
from scipy.stats import rankdata

def split(a):
    half=a.shape[1]//2
    return np.concatenate([a[:,:half],a[:,-half:]],axis=0)

def rank_normalize(a):
    ranks=rankdata(a,method='average').reshape(a.shape)
    return ndtri((ranks-.375)/(a.size+.25))

def classic_rhat(a):
    n=a.shape[1]
    within=np.var(a,axis=1,ddof=1).mean()
    between=n*np.var(a.mean(axis=1),ddof=1)
    return np.sqrt(((n-1)*within/n+between/n)/within)

def ess(a):
    m,n=a.shape
    centered=a-a.mean(axis=1,keepdims=True)
    fft=np.fft.rfft(centered,n=2*n,axis=1)
    autocov=np.fft.irfft(fft*np.conj(fft),n=2*n,axis=1)[:,:n]/n
    within=np.var(a,axis=1,ddof=1).mean()
    var_plus=(n-1)*within/n+np.var(a.mean(axis=1),ddof=1)
    rho=1-(within-autocov.mean(axis=0))/var_plus;rho[0]=1.
    pair_sum=0.;previous=np.inf
    for lag in range(0,n-1,2):
        pair=rho[lag]+rho[lag+1]
        if pair<0:break
        pair=min(previous,pair);pair_sum+=pair;previous=pair
    return float(min(m*n,m*n/max(-1+2*pair_sum,1.)))

def summarize(a):
    a=split(np.asarray(a))
    z=rank_normalize(a)
    folded=rank_normalize(abs(a-np.median(a)))
    return {'rhat':float(max(classic_rhat(z),classic_rhat(folded))),'bulk_ess':ess(z)}
