"""Find the exact pitch of every recorded note of VSCO 2 Community Edition (CC0, https://github.com/sgossner/VSCO-2-CE):  tune_samples.py VSCO_DIR pitch.json"""
import glob, json, os, sys, numpy as np, soundfile as sf, librosa, re
from concurrent.futures import ProcessPoolExecutor
R=sys.argv[1]
G={'piano':'Keys/Upright Nr1/*_pp_RR1.wav','piano2':'Keys/Upright Nr1/*_mf_RR1.wav','cello':'Strings/Cello Section/susvib/*_v1_1.wav','viola':'Strings/Viola Section/susvib/*_v1_1.wav','violin':'Strings/Violin Section/susVib/*_v1.wav','pizz':'Strings/Violin Section/Pizz/*_v1_rr*.wav','cpizz':'Strings/Cello Section/pizzT/*_v1_RR*.wav'}
N='C C# D D# E F F# G G# A A# B'.split()
def one(a):
    k,p=a; y,sr=sf.read(p,dtype='float32'); m=y.mean(1) if y.ndim>1 else y; n=re.search(r'_([A-G]#?)(\d)_',os.path.basename(p)); st=N.index(n[1])
    pk=np.abs(m); th=pk.max()*.05; on=int(np.argmax(pk>th)); seg=m[on+int(.05*sr):on+int(1.2*sr)]; best=None
    for o in range(1,8):
        md=12*(o+1)+st; f=440*2**((md-69)/12)
        if f*2>sr/2: continue
        z=np.fft.rfft(seg*np.hanning(len(seg)),1<<18); fr=np.fft.rfftfreq(1<<18,1/sr); A=np.abs(z)
        for c in np.arange(-60,61,4):
            g=f*2**(c/1200); s=sum(A[int(round(g*h*(1<<18)/sr))]/h**.3 for h in (1,2,3,4,5) if g*h<sr/2)-sum(A[int(round(g*(h-.5)*(1<<18)/sr))]/h**.3 for h in (1,2,3))
            if best is None or s>best[0]: best=(s,md,int(c))
    return k,dict(p=p,name=n[1]+n[2],midi=best[1],cents=best[2],on=on,len=round(len(m)/sr,1),pk=float(pk.max()),sr=sr)
if __name__=='__main__':
    jobs=[(k,p) for k,g in G.items() for p in sorted(glob.glob(os.path.join(R,g)))]
    with ProcessPoolExecutor(2) as ex: r=list(ex.map(one,jobs,chunksize=4))
    out={}
    for k,d in r: out.setdefault(k,[]).append(d)
    json.dump(out,open(sys.argv[2],'w'))
    for k,v in out.items(): print(k,' '.join(f"{d['name']}={d['midi']}{d['cents']:+d}({d['len']})" for d in sorted(v,key=lambda d:d['midi'])))
