"""Original bed for the night-site reel: 100 BPM so bars fall on 7.2 / 16.8 / 24.0 / 28.8 / 36.0 s. Real felt piano, strings and plucks (VSCO 2 CE, CC0).
   python music.py pitch.json OUT.wav   (writes OUT.wav and stems next to it)"""
import json, sys, numpy as np, soundfile as sf
from scipy.signal import butter, sosfilt, fftconvolve, resample_poly
from fractions import Fraction
SR=48000; T=40.4; B=.6; BAR=4*B; N=int(SR*T); P=json.load(open(sys.argv[1])); R=np.random.default_rng(12); TAIL=SR*5
for k,bad in (('piano',('C7','G7')),('cpizz',('F4','D4'))): P[k]=[d for d in P[k] if d['name'] not in bad]
C={}
def flt(x,f,kind='low',o=2): return sosfilt(butter(o,f,kind,fs=SR,output='sos'),x,axis=0)
def note(k,m):                                                       # nearest recorded note, shifted to exact pitch
    d=min(P[k],key=lambda d:(abs(d['midi']-m),R.random())); key=(d['p'],m)
    if key not in C:
        y,sr=sf.read(d['p'],dtype='float32'); y=y if y.ndim==2 else np.stack([y,y],1); y=y[max(0,d['on']-int(.004*sr)):]
        r=2**((m-d['midi']-d['cents']/100)/12)*sr/SR; pos=np.arange(0,len(y)-2,r); i=pos.astype(int); f=(pos-i)[:,None]; y=y[i]*(1-f)+y[i+1]*f
        C[key]=(y/d['pk']).astype(np.float32)
    return C[key]
bus={k:np.zeros((N+TAIL,2),np.float32) for k in ('piano','strings','pluck','low','air')}
def put(b,x,at,g,pan=0.):
    i=int(at*SR); 
    if i<0: x=x[-i:]; i=0
    n=min(len(x),len(bus[b])-i); L=np.array([np.sqrt((1-pan)/2),np.sqrt((1+pan)/2)])*1.414; bus[b][i:i+n]+=x[:n]*g*L
def env(x,d,a,r):
    n=min(len(x),int((d+r)*SR)); k=np.arange(n)/SR; return x[:n]*(np.minimum(k/a,1)*np.clip((d+r-k)/r,0,1)**1.5)[:,None]
def piano(m,at,d,v,pan=0.):
    x=env(note('piano',m),d,.003,.9); x=flt(x,1500+5200*v); put('piano',x,at+R.normal(0,.007),v,pan)
def strings(ms,at,d,g,a=.9,r=1.2,lay=('cello','viola','violin')):
    for j,m in enumerate(ms): k=lay[0] if m<57 else lay[1] if m<67 else lay[2]; put('strings',env(note(k,m),d,a,r),at-.12,g*(1 if j else 1.1),(-.35,.3,-.15,.4,0)[j%5])
def pluck(m,at,g,pan): k='cpizz' if m<58 else 'pizz'; put('pluck',env(note(k,m),.5,.001,.35),at+R.normal(0,.004),g,pan)
def sub(m,at,d,g):
    k=np.arange(int((d+.25)*SR))/SR; f=440*2**((m-69)/12); y=(np.sin(2*np.pi*f*k)+.22*np.sin(4*np.pi*f*k)+.06*np.sin(6*np.pi*f*k))*np.minimum(k/.02,1)*np.clip((d+.25-k)/.25,0,1); put('low',np.stack([y,y],1),at,g)
def thump(at,g):
    k=np.arange(int(.32*SR))/SR; y=np.sin(2*np.pi*(46*k+2.4*(1-np.exp(-k*30))))*np.exp(-k*11)*np.minimum(k/.003,1); put('low',np.stack([y,y],1),at,g)
def tick(at,g,pan):
    k=np.arange(int(.05*SR))/SR; y=flt(R.normal(size=len(k)),[5200,11000],'band')*np.exp(-k*95); put('air',np.stack([y,y],1),at,g,pan)
# chords: bass, strings (low..high), arpeggio notes
CH={'Bm':(35,(47,54,62,69),(59,62,66,69,73)),'G':(31,(43,55,62,66),(59,62,66,69,74)),'D':(38,(50,57,62,66),(57,62,66,69,74)),'DF':(42,(54,57,62,69),(57,62,66,69,74)),'Em':(40,(52,55,62,66),(59,64,66,67,71)),
    'A':(33,(45,57,62,64),(57,62,64,69,71)),'AC':(37,(49,57,64,69),(57,61,64,69,71)),'Gs':(31,(43,55,62,69,74),(62,66,69,74,78)),'As':(33,(45,57,64,69,73),(61,64,69,71,76)),'Ds':(38,(50,57,66,69,74),(62,66,69,74,78))}
PR=['Bm','G','Bm','G','D','Em','A','Bm','G','Em','G','A','Ds','AC','Gs','As','Bm']
for b,c in enumerate(PR):
    s=b*BAR; lo,st,ar=CH[c]; night=b<3; sun=12<=b<16; last=b==16; mid=3<=b<12
    strings(st if not night else st[:3],s,BAR,(.10 if night else .115 if mid else .19 if sun else .12),a=1.0 if night else .6,r=1.4)
    if mid or sun:
        for q in (0,1.5,2) if b<9 or sun else (0,1,1.5,2,3): sub(lo+12 if lo<36 else lo,s+q*B,.55*B if q else .9*B,.105 if mid else .115)
    if mid and b!=11 or b in (12,13,14):
        for q in (0,2): thump(s+q*B,.22)
    if 3<=b<12:                                                      # soft clockwork: plucks on eighths
        pat=(0,2,1,3,2,4,1,3)
        for e in range(8):
            if b==11 and e>=4: break
            pluck(ar[pat[e]]+(12 if e in (3,5) and b>=7 else 0),s+e*B/2,.13*(1.25 if e%4==0 else .85+.25*R.random()),(-.45,.45,-.2,.3)[e%4])
    if 7<=b<11 or b in (12,13,14):
        for e in range(8): tick(s+(e+.5)*B/2,.020*(1.4 if e%2 else .8),.35 if e%2 else -.3)
    if night: 
        for q,i,v in (((0,2,.34),(1.5,3,.28),(3,4,.30)),((.5,1,.28),(2,3,.30),(3,2,.26)),((0,2,.32),(1.5,4,.32),(2.5,3,.26)))[b]: piano(ar[i],s+q*B,2.0,v,.12*(i-2))
    if mid:
        for q,i,v in (((0,4,.30),(1.5,2,.22),(2.5,3,.24)),((0,3,.28),(1,4,.24),(3,2,.22)),((.5,2,.22),(1.5,4,.28),(3,3,.24)))[b%3]: piano(ar[i]+(12 if b>=9 and i==4 else 0),s+q*B,1.4,v,.15*(i-2))
piano(35,.0,4.0,.32); piano(31,2.4,4.0,.30); piano(35,4.8,2.4,.30)
for t,m,v in ((27.6,74,.42),(27.6,62,.30),(28.2,76,.34),(28.5,78,.40)): piano(m,t,1.6,v)          # "it all happened by itself"
for t,m,v in ((28.8,81,.52),(28.8,38,.40),(30.0,78,.42),(30.6,76,.40),(31.2,76,.46),(31.2,37,.36),(32.4,73,.40),(33.0,74,.40),(33.6,74,.46),(33.6,43,.36),(34.8,78,.46),(35.4,81,.46),(36.0,76,.44),(36.0,33,.36),(37.2,73,.36),(37.8,71,.34),(38.4,69,.36),(38.4,35,.34),(39.3,73,.26)): piano(m,t,2.2,v,.1)
for b in (12,13,14,15):                                               # warm rolling chords under the sunrise
    for e,i in enumerate((0,1,2,3,2,1,2,3)): piano(CH[PR[b]][2][i],b*BAR+e*B/2,.8,.17+.04*R.random(),(-.3,-.1,.1,.3)[i])
# room
ir=np.stack([R.normal(size=int(SR*2.6))*np.exp(-np.arange(int(SR*2.6))/SR*2.7) for _ in range(2)],1); ir[:int(.012*SR)]=0; ir=flt(flt(ir,4800),240,'high'); ir/=np.sqrt((ir**2).sum(0))
def room(x,w): return x+w*np.stack([fftconvolve(x[:,i],ir[:,i])[:len(x)] for i in range(2)],1)
k=np.arange(N+TAIL)/SR; g=lambda pts: np.interp(k,*zip(*pts))[:,None]
bus['strings']=flt(bus['strings'],5200); bus['pluck']=flt(bus['pluck'],6500)
st={'piano':room(bus['piano'],.34),'strings':room(bus['strings'],.40)*g(((0,.55),(2,1),(27.3,1),(27.6,.5),(28.7,1.05),(36,1),(39.4,.75),(40.4,.45))),'pluck':room(bus['pluck'],.28),'low':bus['low'],'air':bus['air']}
M=sum(st.values()); M=flt(M,28,'high'); out=M[:N]; out*=np.clip((T-k[:N])/.35,0,1)[:,None]**.5*np.minimum(k[:N]/.02,1)[:,None]
pk=np.abs(out).max(); out=out/pk*.8; sf.write(sys.argv[2],out,SR,subtype='PCM_24')
import pyloudnorm as pl
mt=pl.Meter(SR); print('LUFS',round(mt.integrated_loudness(out),1),'peak in',round(float(pk),2),{n:round(20*np.log10(np.sqrt((v[:N]**2).mean())/pk*.8+1e-9),1) for n,v in st.items()})
for a in range(0,40,4): x=out[a*SR:(a+4)*SR]; print(a,round(20*np.log10(np.sqrt((x**2).mean())),1),end=' | ')
