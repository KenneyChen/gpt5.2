import numpy as np, json
from scipy.signal import butter,sosfilt,resample_poly
from scipy.io import wavfile
from speech import lines
from pathlib import Path
fixed,markers=json.load(open('timing.json'))
SR=48000
FPS=24
rng=np.random.default_rng(3210)
voices=[]
times=[0]
splits=[]
for i,line in enumerate(lines):
    newvoice=Path(f'sp{i}v2.wav')
    if i in (4,5,13):newvoice=Path(f'sp{i}v3.wav')
    if i in (9,10,14,17):newvoice=Path(f'sp{i}v4.wav')
    r,b=wavfile.read(newvoice if newvoice.exists() else f'sp{i}.wav')
    a=resample_poly(b,SR,r)
    a=sosfilt(butter(2,85,'highpass',fs=SR,output='sos'),a)
    a=.77*np.tanh(a*.151/(np.std(a)+.00001))
    y=np.sqrt(np.mean(a[:len(a)//480*480].reshape(-1,480)**2,axis=1))
    tt=np.arange(len(y))*.01
    target=len(a)/SR*len(line.split('|')[0])/len(line.replace('|',''))
    split=tt[np.argmin(np.convolve(y,np.ones(13)/13,mode='same')+.062*(tt-target)**2)]
    delay=.38 if i==0 else .19
    delay=max(.13,min(.39,markers[i]/24-split))
    if 'v3' in newvoice.name or 'v4' in newvoice.name:delay=.15
    voices.append((int((times[-1]/FPS+delay)*SR),a))
    times.append(fixed[i+1])
    splits.append(round((delay+split)*FPS))
    print(i, 'sync delta',splits[i]-markers[i], 'seconds to next shot', round((times[i+1]-times[i])/24-delay-len(a)/SR,3))
n=times[-1]*SR//FPS
track=np.zeros((n,2),'f')
def add(t,a,pan=0):
    start=round(t*SR)
    a=a[:n-start]
    track[start:start+len(a),0]+=a*(1-pan)
    track[start:start+len(a),1]+=a*(1+pan)
def osc(t,hz,d,vol,atk,rel,pan=0,bend=0):
    x=np.arange(int(SR*d))/SR
    add(t,vol*np.sin(2*np.pi*(hz*x+bend*(1-np.exp(-12*x))))*(1-np.exp(-x/atk))*np.exp(-x/rel)*np.minimum(1,(d-x)*10),pan)
def noise(t,d,hz,vol,pan=0,sharp=False):
    x=np.arange(int(SR*d))/SR
    wave=sosfilt(butter(2,[hz,hz*2.3],'bandpass',fs=SR,output='sos'),rng.normal(size=len(x)))
    add(t,wave/np.std(wave)*vol*(np.sin(x*np.pi/d)**2 if not sharp else np.exp(-x*56)),pan)
def note(nn): return 440*2**((nn-69)/12)
chords=[[38,57,60,64,65],[34,53,57,60,62],[41,57,60,64,67],[36,55,58,62,64]]
for k in range(int(n/SR/.75)+1):
    t=k*.75
    chord=chords[k//8%4]
    if not k%8:
        for j,m in enumerate(chord):
            osc(t,note(m),8,.023 if j==0 else .006,.55,3.4,(-1)**j*.4)
            osc(t,note(m)*1.003,7,.005,.64,2.9,(-1)**(j+1)*.5)
    if k%8 in (0,2,3,6):
        freq=note(chord[[2,1,4,3,2,4,1,2][k%8]]+12)
        osc(t,freq,2.5,.013,.008,.55,.3*(-1)**k)
        osc(t+.28,freq,2,.004,.016,.6,-.4*(-1)**k)
    if k%2==0: osc(t,49,.43,.035,.008,.10,bend=5)
    if k%4==3: noise(t,.12,3400,.004,sharp=True)
for i in range(18):
    t=times[i]/FPS
    d=(times[i+1]-times[i])/FPS
    if i: noise(t-.28,.48,500,.012)
    for pos in {5:[.085],6:[.46],7:[.57],8:[.4],10:[.51],12:[.42,.84],14:[.56],17:[.6]}.get(i,[]):
        ty=t+d*pos
        if i in [5,10,12]:
            for delay in [0,.038]:
                noise(ty+delay,.14,1400,.135,sharp=True)
                osc(ty+delay,780,.25,.095,.001,.036,bend=2)
                osc(ty+delay,225,.20,.10,.001,.028)
        else: 
            osc(ty,880,.45,.026,.009,.13)
            osc(ty+.08,1320,.45,.018,.009,.14)
track*=np.minimum(1,np.arange(n)[::-1]/(1.5*SR))[:,None]
for j,a in voices: track[j:j+len(a)]+=a[:,None]
wavfile.write('mix.wav',SR,np.int16(np.clip(track,-.98,.98)*32767))
