"""Night-site reel, version with a beat: 100 BPM half-time groove, everything made in code (no samples, no licences).
   python beat.py OUT.wav      0-2.6 heartbeat | 2.7-6 night tension | 7.2 drop | 16.8 lift | 21.6 stop | 24 build | 27.6 breath | 28.8 sunrise drop | 38.4 end"""
import sys, numpy as np, soundfile as sf
from scipy.signal import butter, sosfilt, fftconvolve
SR=48000; T=40.4; B=.6; BAR=2.4; N=int(SR*T); R=np.random.default_rng(5); TL=SR*4
bus={k:np.zeros((N+TL,2)) for k in ('kick','drum','bass','pad','key','fx')}
def fl(x,f,k='low',o=2): return sosfilt(butter(o,f,k,fs=SR,output='sos'),x,axis=0)
def put(b,x,at,g=1,pan=0):
    i=int(at*SR); x=np.stack([x*np.sqrt((1-pan)/2),x*np.sqrt((1+pan)/2)],1)*1.414 if x.ndim==1 else x; n=min(len(x),N+TL-i); bus[b][i:i+n]+=x[:n]*g
def tt(d): return np.arange(int(d*SR))/SR
hz=lambda m:440*2**((m-69)/12)
def saw(f,k,h=24): 
    ph=2*np.pi*f*k; return sum(np.sin(n*ph)/n for n in range(1,h) if n*f<16000)*.6
def kick(at,g=1): k=tt(.42); y=np.sin(2*np.pi*(47*k+5.2*(1-np.exp(-k*34))))*np.exp(-k*7.5)+.35*fl(R.normal(size=len(k)),3000,'high')*np.exp(-k*420); put('kick',np.tanh(1.7*y)+.22*fl(R.normal(size=len(k)),[1500,6500],'band')*np.exp(-k*260),at,.50*g)
def heart(at,g=1):
    for d,a in ((0,1),(.26,.7)): k=tt(.3); put('kick',np.sin(2*np.pi*(44*k+1.6*(1-np.exp(-k*26))))*np.exp(-k*13)*np.minimum(k/.004,1),at+d,.6*g*a)
def clap(at,g=1):
    y=np.zeros(int(.4*SR)); 
    for d in (0,.011,.021): k=tt(.4); n=R.normal(size=len(k))*np.exp(-k*(120 if d<.02 else 17)); i=int(d*SR); y[i:]+=n[:len(y)-i]
    y=fl(y,[900,7800],'band'); k=tt(.4); put('drum',y*.5+.25*np.sin(2*np.pi*190*k)*np.exp(-k*32),at,.62*g)
def hat(at,g=1,o=0,pan=.25): k=tt(.28 if o else .07); put('drum',fl(R.normal(size=len(k)),7600,'high')*np.exp(-k*(14 if o else 75)),at,.24*g,pan)
def b808(m,at,d,g=1,to=None):
    k=tt(d+.12); f=np.full(len(k),hz(m)); 
    if to: f=hz(m)*2**(np.clip((k-d*.5)/(d*.4),0,1)*(to-m)/12)
    ph=2*np.pi*np.cumsum(f)/SR; y=np.tanh(1.6*np.sin(ph)*(1+.4*np.exp(-k*9)))*.62+.55*fl(np.tanh(5*np.sin(ph)+1.2*np.sin(2*ph)),[180,1600],'band')*np.exp(-k*2.2); y*=np.minimum(k/.004,1)*np.clip((d+.12-k)/.12,0,1)*np.exp(-k*.7); put('bass',y,at,.27*g)
def pad(ms,at,d,g=1,cut=1500,a=.35,r=.7):
    k=tt(d+r); e=np.minimum(k/a,1)*np.clip((d+r-k)/r,0,1); y=np.zeros((len(k),2))
    for m in ms:
        for c,dt in ((0,.994),(1,1.006),(0,1.003),(1,.998)): y[:,c]+=saw(hz(m)*dt,k+R.random(),14)
    y=fl(y,cut,'low',2)*e[:,None]; put('pad',y,at,.075*g)
def pluck(m,at,g=1,pan=0,cut=3200): 
    k=tt(.7); y=saw(hz(m),k,18)+.5*saw(hz(m)*1.004,k,18); w=np.exp(-k*9)[:]; lo=fl(y,900); y=lo*(1-w)+fl(y,cut)*w; put('key',y*np.exp(-k*6.5)*np.minimum(k/.002,1),at,.26*g,pan)
def bell(m,at,g=1,pan=0): k=tt(1.8); f=hz(m); y=np.sin(2*np.pi*f*k+1.4*np.exp(-k*5)*np.sin(2*np.pi*f*3.01*k))*np.exp(-k*3.2); put('key',y,at,.22*g,pan)
def rise(at,d,g=1): k=tt(d); n=R.normal(size=len(k)); y=fl(n,[500,9000],'band')*(k/d)**2.6; put('fx',y,at,.17*g)
def boom(at,g=1): k=tt(2.2); put('fx',np.tanh(2*np.sin(2*np.pi*(33*k+4*(1-np.exp(-k*9)))))*np.exp(-k*2.2),at,.42*g)
def rev(at,d,g=1): k=tt(d); y=fl(R.normal(size=len(k)),[2500,12000],'band')*np.exp(-(d-k)*5); put('fx',y,at-d,.16*g)
# B minor. (808 note, pad chord, pluck line)
Bm=(35,(59,62,66,71),(71,74,78,74,71,78,74,66)); G=(31,(55,59,62,69),(71,74,79,74,71,79,74,67)); D=(38,(57,62,66,69),(69,74,78,74,69,78,74,66)); A=(33,(57,61,64,69),(69,73,76,73,69,76,73,64)); Em=(40,(55,59,64,71),(71,76,79,76,71,79,76,67))
def buzz(at,d=.36,g=1):                                              # a phone vibrating on the nightstand
    k=tt(d); f=158+6*np.minimum(k/.05,1); ph=2*np.pi*np.cumsum(f)/SR; y=np.tanh(3*np.sin(ph))*.5+.5*fl(np.sign(np.sin(ph))*(.7+.5*R.random(len(k))),[420,2600],'band'); y*=np.minimum(k/.025,1)*np.clip((d-k)/.04,0,1)*(1+.18*np.sin(2*np.pi*27*k)); put('fx',y,at,.30*g,.15)
buzz(.0); buzz(.52,.36,.8)
# opening: heartbeat, then the clock
heart(1.05,1); heart(1.95,1.15); pad((47,54),0,2.4,.8,500,.1,.3); boom(2.7,1); put('key',np.zeros(10),0)
for i in range(5): k=tt(.05); put('drum',fl(R.normal(size=len(k)),[2200,6000],'band')*np.exp(-k*110),2.7+i*.6,.10,(-.3,.3)[i%2])
pad((47,54,61),2.7,3.2,.9,700,.8,.8); bell(78,2.75,.5); bell(73,3.95,.35,.3); rise(5.9,1.3,1.0)
def groove(b,ch,lv):                                                 # lv 1 night groove, 2 full, 3 sunrise
    s=b*BAR; m,pd,pl=ch; kick(s,1); kick(s+1.75*B,.8); 
    if lv>1: kick(s+2.5*B,.85)
    clap(s+2*B,1); 
    if lv>2: clap(s+3.75*B,.35)
    for e in range(8): hat(s+e*B/2+(.018 if e%2 else 0),(1 if e%2==0 else .65),0)
    if lv>1:
        for e in (5,7): hat(s+e*B/2+B/4,.5); 
        hat(s+3.5*B,.8,1,-.2)
    b808(m if m>32 else m+12 if lv<2 else m,s,1.3*B); b808(m if m>32 else m+12 if lv<2 else m,s+1.75*B,.6*B,.85); b808(m+(12 if m<34 else 0),s+2.5*B,1.2*B,.9,to=(m+(12 if m<34 else 0))-(5 if b%2 else 0))
    pad(pd,s,BAR-.1,(.75,.95,1.35)[lv-1],(1100,1600,3400)[lv-1])
    for e in range(8):
        if lv==1 and e in (2,5,6): continue
        pluck(pl[e]-(12 if lv==1 else 0),s+e*B/2,(1.15 if e%4==0 else .8)*(1,1,1.1)[lv-1],(-.4,.4,-.2,.25)[e%4],(2200,3000,5200)[lv-1])
for b,c in zip(range(3,7),(Bm,G,Bm,A)): groove(b,c,1)
rise(15.4,1.4); rev(16.8,.5); 
for b,c in zip((7,8),(G,A)): groove(b,c,2)
rev(21.55,.4,.8)                                                     # 21.6: everything stops, the message lands
pad((47,54),21.6,2.3,.7,600,.3,.4); heart(21.9,.6); heart(23.1,.7)
s=24.0                                                              # build: kick on every beat, plucks climb
for i in range(6): kick(s+i*B,.6+.05*i); 
for i in range(12):
    if i>=4: hat(s+i*B/2,.5+.05*i)
    pluck((59,62,66,71,62,66,71,74,66,71,74,78)[i],s+i*B/2,.75+.03*i,(-.3,.3)[i%2],1500+260*i)
b808(31+12,24.0,2.0*B,.7); b808(33+12,25.2,2.0*B,.7); b808(35,26.4,1.8*B,.8); pad((55,59,62),24,2.4,.7,1100); pad((57,61,64),26.4,1.1,.8,1500); rise(26.2,1.35,.9)
pad((50,57,62,66),27.65,1.1,.7,1200,.2,.3); bell(86,27.65,.45); rev(28.8,.9,1.2); boom(28.8,.9)
for b,c in zip(range(12,16),(D,A,G,A)): groove(b,c,3)
for i,m in enumerate((78,81,86,85,81,78,76,78)): bell(m,28.8+i*2*B,.5,(-.3,.3)[i%2])
kick(38.4,1); boom(38.4,.5); b808(35,38.4,1.6,.9); pad((59,62,66,71),38.4,1.4,1.0,2200,.02,.6); bell(83,38.4,.6)
# pump: everything but the kick breathes with it
kenv=np.abs(bus['kick']).max(1); w=int(.09*SR); e=np.sqrt(np.maximum(fftconvolve(kenv**2,np.exp(-np.arange(w*3)/w)/w)[:len(kenv)],0)); duck=1/(1+3.2*e)
ir=R.normal(size=(int(1.6*SR),2))*np.exp(-np.arange(int(1.6*SR))/SR*3.6)[:,None]; ir=fl(ir,[300,6000],'band',1); ir/=np.sqrt((ir**2).sum(0))
mix=bus['kick']+bus['drum']+bus['bass']*(duck**1.2)[:,None]
wet=bus['pad']+bus['key']+.6*bus['fx']+.16*bus['drum']; rv=np.stack([fftconvolve(wet[:,c],ir[:,c])[:len(wet)] for c in (0,1)],1)
d=int(.45*SR); ec=np.zeros_like(bus['key']); ec[d:]=bus['key'][:-d,::-1]*.32; ec[2*d:]+=bus['key'][:-2*d]*.14
mix+=(bus['pad']+bus['key']+ec)*duck[:,None]+bus['fx']+rv*.22*duck[:,None]
mix=fl(mix,32,'high'); mix=mix-.35*fl(mix,95); mix=np.tanh(mix*1.05); k=np.arange(len(mix))/SR; mix*=np.clip((T-k)/.55,0,1)[:,None]; mix=mix[:N]; mix/=np.abs(mix).max()/.85; sf.write(sys.argv[1],mix,SR,subtype='PCM_24')
import pyloudnorm as pl; M=pl.Meter(SR); print('LUFS',round(M.integrated_loudness(mix),1),{f'{a}-{b}':round(M.integrated_loudness(mix[int(a*SR):int(b*SR)]),1) for a,b in ((0,2.6),(2.7,6),(7.2,16.8),(16.8,21.5),(21.6,24),(24,27.5),(28.8,38.4))})
