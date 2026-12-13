"""Independent normal / inverse-Wishart Bayesian VAR; exact Gibbs conditionals."""
import numpy as np

def inverse_wishart(rng,scale,df):
    """Sigma=L (A A')^-1 L', using a Bartlett factor for Wishart(I,df)."""
    k=len(scale)
    a=np.tril(rng.normal(size=(k,k)),-1)
    a[np.diag_indices(k)]=np.sqrt(rng.chisquare(df-np.arange(k)))
    factor=np.linalg.solve(a,np.linalg.cholesky(scale).T).T
    return factor@factor.T

def design(values,lags=2):
    return np.column_stack([np.ones(len(values)-lags)]+[values[lags-j:len(values)-j] for j in range(1,lags+1)]),values[lags:]

def prior(values,lags=2,tightness=.2,cross=.5):
    """Minnesota-style independent normal prior; AR residual scales are empirical Bayes."""
    k=values.shape[1];m=1+k*lags
    scales=[]
    for j in range(k):
        x=np.column_stack([np.ones(len(values)-1),values[:-1,j]])
        e=values[1:,j]-x@np.linalg.lstsq(x,values[1:,j],rcond=None)[0]
        scales.append(np.sqrt(e@e/(len(e)-2)))
    scales=np.array(scales)
    mean=np.zeros((m,k));mean[1+2,2]=.8 # persistent rate, zero growth-lag means
    sd=np.empty((m,k));sd[0]=10*scales
    for lag in range(1,lags+1):
        for predictor in range(k):
            for equation in range(k):
                sd[1+(lag-1)*k+predictor,equation]=tightness*(1 if predictor==equation else cross)*scales[equation]/scales[predictor]/lag
    df=k+2
    scale=np.diag(scales**2)*(df-k-1)
    return mean,sd**2,scale,df,scales

def sample_chain(x,y,mean,variance,scale0,df0,seed,warmup=2000,draws=4000,start_scale=1.):
    rng=np.random.default_rng(seed)
    t,k=y.shape;m=x.shape[1]
    xx=x.T@x;xy=x.T@y
    precision0=1/variance.flatten(order='F')
    prior_rhs=precision0*mean.flatten(order='F')
    sigma=start_scale*scale0/(df0-k-1)
    beta_out=np.empty((draws,m,k));sigma_out=np.empty((draws,k,k))
    for iteration in range(warmup+draws):
        inv_sigma=np.linalg.inv(sigma)
        precision=np.kron(inv_sigma,xx)+np.diag(precision0)
        rhs=(xy@inv_sigma).flatten(order='F')+prior_rhs
        chol=np.linalg.cholesky(precision)
        mu=np.linalg.solve(chol.T,np.linalg.solve(chol,rhs))
        b=(mu+np.linalg.solve(chol.T,rng.normal(size=m*k))).reshape((m,k),order='F')
        e=y-x@b
        sigma=inverse_wishart(rng,scale0+e.T@e,df0+t)
        if iteration>=warmup:
            beta_out[iteration-warmup]=b;sigma_out[iteration-warmup]=sigma
    return beta_out,sigma_out

def impulse_responses(beta,sigma,horizons=12,ordering=(0,1,2),shock=.25):
    """Rate shock in percentage points; growth IRFs cumulated to level percentages."""
    beta=np.asarray(beta);sigma=np.asarray(sigma)
    shape=beta.shape[:-2];k=sigma.shape[-1];p=(beta.shape[-2]-1)//k
    idx=list(ordering);position=idx.index(2)
    reordered=sigma[...,idx,:][...,idx]
    lower=np.linalg.cholesky(reordered)
    reordered_impact=lower[..., :,position]
    impact=reordered_impact[...,np.argsort(idx)]
    impact=impact*(shock/impact[...,2])[...,None]
    coefficients=[np.swapaxes(beta[...,1+j*k:1+(j+1)*k,:],-1,-2) for j in range(p)]
    growth=np.zeros(shape+(horizons+1,k));growth[...,0,:]=impact
    for h in range(1,horizons+1):
        for lag in range(1,min(p,h)+1):
            growth[...,h,:]+=np.einsum('...ij,...j->...i',coefficients[lag-1],growth[...,h-lag,:])
    levels=growth.copy()
    levels[...,:2]=100*np.expm1(np.cumsum(growth[...,:2],axis=-2)/100)
    return levels,growth

def spectral_radius(beta):
    k=beta.shape[-1];p=(beta.shape[-2]-1)//k
    comp=np.zeros(beta.shape[:-2]+(p*k,p*k))
    comp[...,:k,:]=np.concatenate([np.swapaxes(beta[...,1+j*k:1+(j+1)*k,:],-1,-2) for j in range(p)],axis=-1)
    comp[...,k:,:-k]=np.eye(k*(p-1))
    return np.max(np.abs(np.linalg.eigvals(comp)),axis=-1)
