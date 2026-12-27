"""Put the chosen takes on the film and finish the voice like a sound editor.   place.py plan.json TAKES voice.wav --length 40.4

plan.json: [{"f": "01_2", "at": 0.15, "from": 0.62}, {"f": "04_1", "gain": -1, "parts": [[0.62, 2.10, 7.30], [3.02, 4.10, 9.05]]}]
  at     second in the film where the line starts;  from / to  trim the take (judge.py prints where speech starts and ends)
  parts  [from, to, second in the film]: cut only at natural pauses, so words meet the picture without stretching
Then: rumble cut, gentle tone, softer s sounds, even level (about 2.4:1), a very small room. 48 kHz stereo out."""
import argparse, json, numpy as np, soundfile as sf
from scipy.signal import butter, sosfilt, sosfiltfilt, fftconvolve, lfilter
p=argparse.ArgumentParser(description=__doc__,formatter_class=argparse.RawDescriptionHelpFormatter); p.add_argument('plan'); p.add_argument('takes'); p.add_argument('out'); p.add_argument('--length',type=float,required=True,help='film length in seconds'); a_=p.parse_args()
SR=48000; N=int(round(SR*a_.length)); L=json.load(open(a_.plan)); D=a_.takes; dry=np.zeros(N+SR)
def bq(x,f,g,q=.9,kind='peak'):
    A=10**(g/40); w=2*np.pi*f/SR; c,s=np.cos(w),np.sin(w); a=s/(2*q)
    if kind=='peak': b=[1+a*A,-2*c,1-a*A]; d=[1+a/A,-2*c,1-a/A]
    else:
        r=2*np.sqrt(A)*a; k=1 if kind=='high' else -1
        b=[A*((A+1)+k*(A-1)*c+r),-2*k*A*((A-1)+k*(A+1)*c),A*((A+1)+k*(A-1)*c-r)]; d=[(A+1)-k*(A-1)*c+r,2*k*((A-1)-k*(A+1)*c),(A+1)-k*(A-1)*c-r]
    return lfilter(np.array(b)/d[0],np.array(d)/d[0],x)
def level(x):                                                         # speech level: loud part of the 50 ms windows
    w=int(.05*SR); r=np.sqrt(np.convolve(x**2,np.ones(w)/w,'same'))[::w]; return np.percentile(r[r>r.max()*.1],70)
for e in L:
    y,sr=sf.read(f"{D}/{e['f']}.wav"); y=y if y.ndim==1 else y.mean(1)
    if sr!=SR: raise SystemExit(f'{e["f"]}: {sr} Hz, expected {SR}')
    y=y/level(y)*.10*10**(e.get('gain',0)/20)
    for a,b,at in e.get('parts') or [[e.get('from',0),e.get('to',len(y)/SR),e['at']]]:
        p=y[int(a*SR):int(b*SR)].copy(); f=min(int(.012*SR),len(p)//4); p[:f]*=np.linspace(0,1,f); f2=min(int(.05*SR),len(p)//4); p[-f2:]*=np.linspace(1,0,f2)**1.5; i=int(at*SR); p=p[:len(dry)-i]; dry[i:i+len(p)]+=p
x=sosfilt(butter(3,78,'high',fs=SR,output='sos'),dry); x=bq(x,190,1.2,.8); x=bq(x,360,-1.8,1.0); x=bq(x,3300,1.6,.8); x=bq(x,10500,2.0,.7,'high')
def env(v,at,re):                                                     # smoothed level follower
    h=48; m=np.abs(v[:len(v)//h*h]).reshape(-1,h).max(1); o=np.zeros(len(m)); s=0; ka,kr=np.exp(-1/(at*1000)),np.exp(-1/(re*1000))
    for i,q in enumerate(m): s=q+(s-q)*(ka if q>s else kr); o[i]=s
    return np.interp(np.arange(len(v)),np.arange(len(o))*h+h/2,o)
sb=sosfiltfilt(butter(2,[5200,11500],'band',fs=SR,output='sos'),x); es=env(sb,.001,.05); th=np.percentile(es[es>es.max()*.02],82); x=x-sb*(1-np.minimum(1,(th/np.maximum(es,1e-6))**.6))   # de-ess
ev=env(x,.006,.12); t0=.11; g=np.where(ev>t0,(np.maximum(ev,1e-9)/t0)**(1/2.4-1),1.); x=x*g                                     # gentle compression
from scipy.ndimage import minimum_filter1d, uniform_filter1d
ce=level(x)*3.4; w=int(.002*SR)|1; x=x*uniform_filter1d(minimum_filter1d(np.minimum(1,ce/np.maximum(np.abs(x),1e-9)),2*w+1),w)   # round off single peaks, so the film can be loud without crushing
R=np.random.default_rng(3); k=np.arange(int(.32*SR))/SR; ir=np.stack([R.normal(size=len(k))*np.exp(-k*17) for _ in range(2)],1); ir[:int(.006*SR)]=0
for d,a,c in ((.0071,.55,0),(.0113,.45,1),(.0172,.38,0),(.0231,.30,1)): ir[int(d*SR),c]+=a*9
ir=sosfilt(butter(1,[220,5200],'band',fs=SR,output='sos'),ir,axis=0); ir/=np.sqrt((ir**2).sum(0)); wet=np.stack([fftconvolve(x,ir[:,c])[:len(x)] for c in range(2)],1)
o=np.stack([x,x],1)+wet*.075; o=o[:N]; o/=np.abs(o).max()/.8; sf.write(a_.out,o,SR,subtype='PCM_24')
import pyloudnorm as pl; print('voice LUFS',round(pl.Meter(SR).integrated_loudness(o),1))
