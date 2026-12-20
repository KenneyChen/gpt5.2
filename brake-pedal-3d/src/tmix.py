from timing import *
import numpy as np
import scipy.signal as sg
from math import pi
R=44100
N=round(T*R)
voice=np.zeros(N)
duck=np.zeros(N)
music=np.zeros((N,2));effects=music.copy()
rng=np.random.default_rng(1842)
def rms(x):return np.sqrt((x*x).mean())
def filt(x,cutoff,mode='low',n=2):
    return sg.sosfilt(sg.butter(n,cutoff,btype=mode,fs=R,output='sos'),x)
for a,b,n,i,s,f in lines:
    x,sr=sf.read(f.replace('wav/', 'tw/'))
    assert sr==R
    x=filt(x,82,'high')
    x+=filt(x,2870,'high')*.075
    x*=.109/rms(x)
    x=.877*np.tanh(x/.877)
    l=round(a*R)
    voice[l:l+len(x)]=x
    duck[l:l+len(x)]=1
duck=sg.fftconvolve(duck,sg.windows.hann(round(R*.53)),mode='same')/(R*.265)
def ts(dur):return np.arange(round(dur*R))/R
def mix(buf,start,v,pan=0):
    i=round(start*R)
    V=(v[:,None]*np.array([1-pan,1+pan])**.5)[:N-i]
    buf[i:i+len(V)]+=V
def freq(m):return 440*2**((m-69)/12)
tau=2*pi
def pad(t,f):
    return (np.sin(t*f*tau)+np.sin(t*f*tau*1.003+.33)*.36+.18*np.sin(t*f*tau*1.998)+.093*np.sin(t*f*tau*3.001))*(1-np.exp(-t*3.3))
def bell(t,f):
    return (np.sin(t*f*tau+.185*np.exp(-8*t)*np.sin(2.001*f*t*tau))+.21*np.sin(t*f*tau*2.003)*np.exp(-4.1*t))*(1-np.exp(-t*71))*np.exp(-t*3.975)
def hit(t):return np.sin(tau*(54*t+1.29*(1-np.exp(-t*85))))*np.exp(-t*15.2)*(1-np.exp(-t*330))
def tick(d=.133,hz=6800):
    t=ts(d);x=filt(rng.normal(0,1,len(t)),[hz*.61,hz*1.27],'bandpass')
    return x*np.exp(-t*63)*(1-np.exp(-t*1000))
beat=60/88
bar=beat*4
progression=[(38,53,57,60,64),(34,53,57,60,62),(41,53,57,60,67),(36,52,55,60,62),
             (38,53,57,60,65),(34,50,53,57,60),(36,52,55,60,64),(36,52,55,59,62)]
for j in range(32):
    a=.042+j*bar
    chord=progression[j%8] if j<31 else progression[2]
    t=ts(bar*1.24)
    for i,n in enumerate(chord[1:]):
        z=pad(t,freq(n))*(1-np.exp(-np.maximum(0,bar*1.24-t)*4))
        mix(music,a,z*.29,(-.55 if i%2==0 else .55))
    t=ts(bar*1.04)
    mix(music,a,pad(t,freq(chord[0]))*.8*np.exp(-.62*t)*(1-np.exp(-np.maximum(0,bar*1.04-t)*4)))
    for k,y in enumerate([0,1.5,2,3.5] if j%2==0 else [0,1,2.5,3]):
        if j in [9,14,21,26,31] and k>1:continue
        note=chord[[2,3,1,3][k] if j%4<2 else [4,2,3,1][k]]+12
        t=ts(1.44);m=bell(t,freq(note))*(.42 if k==0 else .266)
        mix(music,a+beat*y,m,(-.28 if k%2==0 else .337))
        mix(music,a+beat*(y+.77),m*.154,.43)
    if j not in [0,1,9,14,19,26,28,31]:
        for y in [0,2,3.5] if j%4==3 else [0,2]:
            mix(music,a+beat*y,hit(ts(.37))*.61)
        for y in [0.5,1,1.5,2.5,3,3.5]:
            mix(music,a+y*beat,tick(hz=6400)*(.253 if y%1 else .441),(-.35 if y%1 else .18))
        for y in (1,3):
            mix(music,a+y*beat,tick(hz=1800)*.651,.176)
for ch in range(2):
    t=ts(1.16)
    ir=filt(rng.standard_normal(len(t)),4540)*np.exp(-t*5.07)
    music[:,ch]+=.20*sg.fftconvolve(music[:,ch],ir/np.linalg.norm(ir))[:N]
def whoosh(start,duration,vol,freqs=(175,2450),pan=.52):
    t=ts(duration);u=t/duration
    x=filt(rng.standard_normal(len(t)),freqs,'bandpass')
    x*=np.sin(np.pi*u)**2
    for j,mult in enumerate((-1,1)):
        z=x*(1+mult*pan*(u*2-1))
        k=round(R*start)
        effects[k:k+len(t),j]+=z*vol/rms(x)
def clunk(a,v,p=0):
    t=ts(.344)
    x=hit(t)*.353+.426*np.sin(t*tau*228)*np.exp(-t*30)+.14*np.sin(t*tau*896)*np.exp(-t*47)
    mix(effects,a,x*v,p)
    mix(effects,a,tick(hz=2640)*v*1.54,p)
    mix(effects,a+.061,tick(hz=1640)*v*.756,p)
for j,n in enumerate(cuts):
    a=cuts[n]
    if j:whoosh(a-.323,.498,.016,(150,1650),.62)
    if n in ['start','pedal','boost','master','clamp','end']:
        t=ts(.878);f=freq([62,65,69,72,69,65,69,72,77][j])
        mix(effects,a+.054,bell(t,f)*.065,-.19)
clunk(9.06,.146,-.31);clunk(22.016,.111,.26)
whoosh(28.723,1.298,.015,(152,1842))
whoosh(31.329,2.691,.009,(1170,3691),.276)
clunk(38.67,.127,.307)
whoosh(49.823,2.539,.012,(411,1900),.8)
clunk(59.213,.176,0)
whoosh(62.16,2.22,.023,(88,995),.69)
clunk(64.377,.126,.243)
whoosh(64.694,3.14,.012,(211,1317),-.66)
whoosh(68.648,.582,.017,(411,2189))
clunk(74.848,.114,-.303)
whoosh(75.786,1.808,.008,(720,2680),-.24)
for j,fr in enumerate([65,69,72,77]):
    mix(effects,[80.53,81.961,83.311,84.731][j],bell(ts(1.6),freq(fr))*.044,(j-1.5)/3)
music*=.021/rms(music)
music*=(1-.36*duck[:,None])
m=music+effects+voice[:,None]
for buf in [m]:
    l=int(1.16*R)
    buf[-l:]*=(.5+.5*np.cos(np.linspace(0,pi,l)))[:,None]
    buf[:610]*=np.linspace(0,1,610)[:,None]
    print('peak',abs(buf).max(),'RMS',rms(buf),'voice',rms(voice),'music',rms(music),'fx',rms(effects))
    sf.write('taiwan.wav',.923*np.tanh(buf/.923),R,subtype='PCM_24')
