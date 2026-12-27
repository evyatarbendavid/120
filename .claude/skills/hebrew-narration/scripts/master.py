"""Finish the sound:  master.py premix.wav OUT.wav [--sfx sfx_track.wav] [--lufs -14] [--peak -1.6]
Adds the effects track, brings the film to the target loudness and holds true peaks with a look-ahead limiter."""
import argparse, numpy as np, soundfile as sf, pyloudnorm as pl
from scipy.signal import resample_poly
from scipy.ndimage import minimum_filter1d, uniform_filter1d
p_=argparse.ArgumentParser(description=__doc__,formatter_class=argparse.RawDescriptionHelpFormatter); p_.add_argument('premix'); p_.add_argument('out'); p_.add_argument('--sfx',help='effects-only track, same start'); p_.add_argument('--lufs',type=float,default=-14.); p_.add_argument('--peak',type=float,default=-1.6); q_=p_.parse_args()
a,sr=sf.read(q_.premix,always_2d=True); b=sf.read(q_.sfx,always_2d=True)[0] if q_.sfx else np.zeros((1,2)); n=len(a); b=np.repeat(b,2,1) if b.shape[1]==1 else b; b=np.pad(b,((0,max(0,n-len(b))),(0,0)))[:n]; x=a+b; M=pl.Meter(sr)
g=10**((q_.lufs-M.integrated_loudness(x))/20); ce=10**(q_.peak/20)
for _ in range(3):
    y=x*g; p=np.abs(resample_poly(y,4,1,axis=0)).max(1)[:4*n].reshape(-1,4).max(1); need=np.minimum(1,ce/np.maximum(p,1e-9)); w=int(.0035*sr)|1; r=minimum_filter1d(need,2*w+1); r=uniform_filter1d(r,w)
    rel=np.empty(n); s=1.; k=1-np.exp(-1/(.09*sr))
    rr=r.tolist(); o=[0.]*n
    for i,v in enumerate(rr): s=v if v<s else s+(1-s)*k if s+(1-s)*k<v else v; o[i]=s
    z=y*np.array(o)[:,None]; L=M.integrated_loudness(z); g*=10**((q_.lufs-L)/20)
tp=20*np.log10(np.abs(resample_poly(z,8,1,axis=0)).max()); red=-20*np.log10(min(o)); print(f'{L:.2f} LUFS, true peak {tp:.2f} dBTP, limiter max {red:.1f} dB, working {np.mean(np.array(o)<.97):.1%} of the time, mono {M.integrated_loudness(z.mean(1))-L+3.01:+.1f} LU')
sf.write(q_.out,z,sr,subtype='PCM_24')
