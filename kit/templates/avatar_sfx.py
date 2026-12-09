import numpy as np
from scipy.io import wavfile
from scipy.signal import butter, sosfilt, fftconvolve
SR=48000;D=33.0;N=int(SR*D);rng=np.random.default_rng(5)
def lp(x,f): return sosfilt(butter(2,f,'low',fs=SR,output='sos'),x)
def bp(x,a,b): return sosfilt(butter(2,[a,b],'band',fs=SR,output='sos'),x)
fx=np.zeros(N);mus=np.zeros(N)
def put(buf,x,t,g):
    i=int(t*SR);x=x[:max(0,N-i)];buf[i:i+len(x)]+=x*g
ir=rng.standard_normal(int(1.2*SR))*np.exp(-np.linspace(0,8,int(1.2*SR)));ir=lp(ir,6000)
def rev(x,w=.25): y=fftconvolve(x,ir)[:len(x)];return x+w*y/(np.abs(y).max()+1e-9)*np.abs(x).max()
def whoosh(L=.4):
    L=int(L*SR);n=rng.standard_normal(L);y=np.zeros(L);fr=np.linspace(.02,.45,L)**1.5
    for i in range(1,L): y[i]=y[i-1]+fr[i]*(n[i]-y[i-1])
    return y/np.abs(y).max()*np.sin(np.linspace(0,np.pi,L))**2
def pop(f0=900,L=.09):
    t=np.arange(int(L*SR))/SR;return np.sin(2*np.pi*(f0*t+ (f0*1.5)*t*t/L*0.5))*np.exp(-t*45)
def click(): t=np.arange(int(.03*SR))/SR;return bp(rng.standard_normal(len(t)),2000,8000)*np.exp(-t*300)
def ding(f=1320):
    t=np.arange(int(1.2*SR))/SR;return rev(sum(a*np.sin(2*np.pi*f*r*t)*np.exp(-t*k) for a,r,k in [(1,1,4),(.5,2.0,6),(.3,3.0,9)]),.3)
def thud():
    t=np.arange(int(.25*SR))/SR;return np.sin(2*np.pi*(90*t))*np.exp(-t*18)+lp(rng.standard_normal(len(t)),800)*np.exp(-t*30)*.4
for c in [2.85,9.1,15.0,20.5,24.95,27.4]: put(fx,whoosh(),c-0.25,.09)
for t in [3.0,3.9,4.5,5.3,7.4,12.45,15.2,16.0,16.7,21.4,22.9,23.5,27.6,29.6]: put(fx,pop(rng.uniform(700,1100)),t,.12)
for t in [15.55,16.35,17.05]: put(fx,ding(1760)[:int(.4*SR)],t,.05)
put(fx,thud(),6.6,.35);put(fx,thud(),17.9,.3);put(fx,thud(),26.45,.25)
put(fx,click(),12.15,.4);put(fx,click(),22.4,.5)
put(fx,ding(1320),18.9,.09);put(fx,ding(990),18.98,.06)
# strike scribble
L=int(.3*SR);s=bp(rng.standard_normal(L),1500,5000)*np.hanning(L);put(fx,s,25.9,.12)
# music: soft lofi pluck loop, 100 bpm
bpm=100;b=60/bpm
hz=lambda m:440*2**((m-69)/12)
def pluck(f,L=.9,amp=.3):
    n=int(SR/f);buf=rng.uniform(-1,1,n);out=np.zeros(int(L*SR))
    for i in range(len(out)):
        out[i]=buf[i%n];buf[i%n]=0.5*(buf[i%n]+buf[(i+1)%n])*0.996
    return lp(out,3500)*amp
chords=[[57,60,64,67],[53,57,60,64],[60,64,67,71],[55,59,62,65]]
t=0;k=0
while t<D:
    ch=chords[k%4]
    for j in range(8):
        put(mus,pluck(hz(ch[[0,2,1,3,2,1,3,2][j]]+12),.8,.18),t+j*b/2,1)
    put(mus,pluck(hz(ch[0]-12),1.6,.35),t,1);put(mus,pluck(hz(ch[0]-12),1.6,.25),t+2*b,1)
    for j in range(4):
        kk=np.arange(int(.15*SR))/SR;put(mus,np.sin(2*np.pi*55*kk)*np.exp(-kk*25)*.5,t+j*b,1)
        put(mus,bp(rng.standard_normal(int(.05*SR)),6000,12000)*np.exp(-np.arange(int(.05*SR))/600)*.15,t+j*b+b/2,1)
    t+=4*b;k+=1
mus=rev(mus,.2);mus*=np.minimum(1,np.linspace(0,D,N)/1.0)*np.minimum(1,(D-np.linspace(0,D,N))/1.5)
w=lambda p,x: wavfile.write(p,SR,(np.clip(x,-1,1)*32767).astype(np.int16))
w('fx.wav',fx);w('mus.wav',mus/np.abs(mus).max()*.5)
