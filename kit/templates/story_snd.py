import numpy as np
from scipy.io import wavfile
from scipy.signal import butter, sosfilt, fftconvolve
SR=48000;D=62.2;N=int(SR*D);rng=np.random.default_rng(11)
def lp(x,f): return sosfilt(butter(2,f,'low',fs=SR,output='sos'),x)
def hp(x,f): return sosfilt(butter(2,f,'high',fs=SR,output='sos'),x)
def bp(x,a,b): return sosfilt(butter(2,[a,b],'band',fs=SR,output='sos'),x)
def env(n,a,r): e=np.ones(n);ai=max(1,int(a*SR));ri=max(1,int(r*SR));e[:ai]=np.linspace(0,1,ai);e[-ri:]*=np.linspace(1,0,ri);return e
T=np.arange(N)/SR
def seg(a,b,fa=0.8,fb=0.8):
    m=np.zeros(N);i,j=int(a*SR),int(min(b,D)*SR);m[i:j]=env(j-i,fa,fb);return m
ir=rng.standard_normal(int(2.5*SR))*np.exp(-np.linspace(0,6,int(2.5*SR)));ir=lp(ir,5000)
def rev(x,w=.3): y=fftconvolve(x,ir)[:len(x)];return x+w*y/(np.abs(y).max()+1e-9)*np.abs(x).max()
amb=np.zeros(N)
# rain + thunder 0-5.6
rain=hp(rng.standard_normal(N),1500)*0.5+lp(rng.standard_normal(N),600)*0.6
amb+=rain*seg(0,5.8,0.3,1.0)*0.12
for tt in [1.25,3.6]:
    L=int(2.5*SR);th=lp(rng.standard_normal(L),180)*np.exp(-np.linspace(0,5,L));i=int(tt*SR);amb[i:i+L]+=th/np.abs(th).max()*0.35
# river (5.3-22) soft
river=lp(rng.standard_normal(N),900)*(0.7+0.3*np.sin(2*np.pi*0.2*T))
amb+=river*seg(5.0,11.5,1,1.5)*0.05
# hot wind 11-22
wind=bp(rng.standard_normal(N),300,1200)*(0.6+0.4*np.sin(2*np.pi*0.13*T)**2)
amb+=wind*seg(11,22.3,1,1)*0.05
# birds from 22 onward, more in jungle
def chirp(f0,L=.12):
    t=np.arange(int(L*SR))/SR;f=f0*(1+0.4*np.sin(2*np.pi*18*t));ph=2*np.pi*np.cumsum(f)/SR;return np.sin(ph)*np.sin(np.pi*t/L)**2
birdbuf=np.zeros(N)
for k in range(220):
    t0=rng.uniform(22,62);dens=1.0 if t0>38 else 0.4
    if rng.random()>dens: continue
    f0=rng.uniform(2500,5200);n=rng.integers(2,5)
    for j in range(n):
        c=chirp(f0*rng.uniform(.9,1.1),rng.uniform(.06,.14));i=int((t0+j*0.13)*SR)
        if i+len(c)<N: birdbuf[i:i+len(c)]+=c*rng.uniform(.3,1)
amb+=rev(birdbuf,.4)*0.035
# crickets at finale
cr=np.sin(2*np.pi*4300*T)*(np.sin(2*np.pi*28*T)>0.6)*(np.sin(2*np.pi*0.9*T)>0)
amb+=bp(cr,3500,5000)*seg(54,62.2,2,1)*0.02
# jungle bed 38-62
jb=bp(rng.standard_normal(N),200,2000)*0.5
amb+=jb*seg(38,62.2,2,1.5)*0.03
# water splash elephants
amb+=bp(rng.standard_normal(N),400,3000)*(0.5+0.5*np.sin(2*np.pi*0.7*T))*seg(38.5,47.9,1,1)*0.035
# elephant trumpet at 43.1
L=int(1.1*SR);t=np.arange(L)/SR;f=420+260*np.sin(np.pi*t/1.1)+15*np.sin(2*np.pi*7*t)
tr=np.sign(np.sin(2*np.pi*np.cumsum(f)/SR))*0.5+np.sin(2*np.pi*np.cumsum(f)/SR);tr=lp(tr,2500)*np.sin(np.pi*t/1.1)**0.6
i=int(43.15*SR);amb[i:i+L]+=rev(tr,.5)/np.abs(tr).max()*0.08
# tiger low growl soft 51.6
L=int(1.4*SR);t=np.arange(L)/SR;gr=lp(rng.standard_normal(L),220)*(0.6+0.4*np.sin(2*np.pi*22*t))*np.sin(np.pi*t/1.4);i=int(51.7*SR);amb[i:i+L]+=gr/np.abs(gr).max()*0.08
# whooshes / transitions
def whoosh(L=.6):
    L=int(L*SR);n=rng.standard_normal(L);y=np.zeros(L);fr=np.linspace(.01,.3,L)**1.5
    for i in range(1,L): y[i]=y[i-1]+fr[i]*(n[i]-y[i-1])
    return y/np.abs(y).max()*np.sin(np.linspace(0,np.pi,L))**2
for c in [5.35,11.3,22.25,25.85,38.45,51.35,54.55]:
    w=whoosh();i=int((c-0.4)*SR);amb[i:i+len(w)]+=w*0.035
# morph shimmer 48-51
L=int(3.2*SR);t=np.arange(L)/SR;sh=sum(np.sin(2*np.pi*f*t)*np.exp(-((t-0.4*k)%1.6)*3) for k,f in enumerate([1568,1976,2349,2637,3136,3951,4699]))
i=int(48.0*SR);amb[i:i+L]+=rev(sh,.6)/np.abs(sh).max()*env(L,.3,1)*0.03
# --- music: tanpura drone + bansuri-like flute
mus=np.zeros(N)
hz=lambda m:440*2**((m-69)/12)
def tan(f,L=2.6):
    n=int(SR/f);buf=rng.uniform(-1,1,n);out=np.zeros(int(L*SR))
    for i in range(len(out)):
        out[i]=buf[i%n];buf[i%n]=0.5*(buf[i%n]+buf[(i+1)%n])*0.9993
    # jawari buzz: add harmonics shimmer
    t=np.arange(len(out))/SR;return lp(out,4000)*(1+0.25*np.sin(2*np.pi*0.7*t))
Sa=hz(50)  # D3
seq=[Sa*1.5/2*2,Sa*2,Sa*2,Sa]  # Pa Sa' Sa' Sa
cache=[tan(f) for f in seq];t=0.0;k=0
while t<D:
    x=cache[k%4];i=int(t*SR);L=min(len(x),N-i);mus[i:i+L]+=x[:L]*0.22;t+=0.95;k+=1
def flute(m,dur,t0,amp=.18):
    L=int(dur*SR);t=np.arange(L)/SR;f=hz(m)*(1+0.006*np.sin(2*np.pi*5.2*t)*np.clip(t/0.4,0,1))
    ph=2*np.pi*np.cumsum(f)/SR;s=np.sin(ph)+0.25*np.sin(2*ph)+0.08*np.sin(3*ph)
    br=bp(rng.standard_normal(L),hz(m)*1.5,hz(m)*4)*0.18
    e=env(L,0.12,min(0.5,dur*0.4));i=int(t0*SR);
    if i+L<N: mus[i:i+L]+=(s+br)*e*amp
# raga-ish phrase (D major pentatonic-ish: D E F# A B)
P=[(74,1.2),(76,.6),(78,1.6),(76,.6),(74,1.0),(71,1.8),(None,1.4),(69,.8),(71,.8),(74,2.2),(None,2.0)]
for start in [6.0,22.5,40.0]:
    t=start
    for m,d in P:
        if m: flute(m+12,d*1.05,t,.11 if start<20 else .13)
        t+=d
# finale soft phrase
t=55.0
for m,d in [(78,1.2),(76,.8),(74,2.4),(71,1.0),(74,3.0)]:
    flute(m+12,d,t,.12);t+=d
mus=rev(mus,.35)
mus*=np.clip(T/3,0,1)*np.clip((D-T)/2.5,0,1)*(0.55+0.45*np.clip((T-20)/10,0,1))
w=lambda p,x: wavfile.write(p,SR,(np.clip(x,-1,1)*32767).astype(np.int16))
w('amb.wav',amb);w('mus.wav',mus/np.abs(mus).max()*0.5)
