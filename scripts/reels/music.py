import numpy as np
SR=48000
def note(m): return 440*2**((m-69)/12)
def pad(freqs,d):
    t=np.arange(int(d*SR))/SR; x=sum(np.sin(2*np.pi*f*k*t+p)/k**1.8*a for f in freqs for k,a in ((1,1),(2,.5),(3,.25)) for f,p in ((f*.998,0),(f*1.002,1)))
    env=np.minimum(1,np.minimum(t/.5,(d-t)/.5)).clip(0); return x*env/len(freqs)/3
def pluck(f,d=.6):
    t=np.arange(int(d*SR))/SR; return (np.sin(2*np.pi*f*t)+.35*np.sin(4*np.pi*f*t)+.12*np.sin(6*np.pi*f*t))*np.exp(-t*7)*np.minimum(1,t/.004)
def kick():
    t=np.arange(int(.28*SR))/SR; return np.sin(2*np.pi*(48*t+9*(1-np.exp(-t*30))))*np.exp(-t*13)
def make(seconds,beat=True,seed=1):
    """An own little tune, no licence needed"""
    rng=np.random.default_rng(seed); b=60/104; bar=4*b; n=int((seconds+bar)*SR)+SR; L=np.zeros(n);R=np.zeros(n)
    chords=[(48,60,64,67,71),(43,59,62,67,74),(45,60,64,69,72),(41,60,65,69,72)]
    def put(x,t,l,r):
        i=int(t*SR); x=x[:n-i]; L[i:i+len(x)]+=x*l; R[i:i+len(x)]+=x*r
    hat=rng.normal(size=int(.05*SR)); hat=np.diff(hat,prepend=0)*np.exp(-np.arange(len(hat))/SR*90)
    for k in range(int(seconds/bar)+1):
        c=chords[k%4]; t0=k*bar; put(pad([note(m) for m in c],bar+.4),t0,.5,.5)
        for s in range(8):
            f=note(c[1+[0,2,1,3,2,1,3,2][s]]+12); p=.3+.4*(s%2); put(pluck(f),t0+s*b/2,.16*(1-p)*2,.16*p*2)
        if beat and k>=1:
            for s in range(4): put(kick(),t0+s*b,.4,.4); put(hat,t0+(s+.5)*b,.05,.05)
    x=np.stack([L,R])[:, :int(seconds*SR)]; x/=np.abs(x).max(); f=int(1.5*SR); x[:,-f:]*=np.linspace(1,0,f)**1.5; x[:,:4000]*=np.linspace(0,1,4000); return x
