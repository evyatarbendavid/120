"""Take the tremble out of a synthetic voice and keep its sound.   steady.py TAKES_DIR OUT_DIR [--lively | --home 150]   |   steady.py report FILE...

1. redraws only the pitch line (Praat overlap-add): no 3-10 Hz wobble, no cycle jitter, the sentence melody stays; --home pulls
   every take to one base pitch (at most 2.5 semitones) so lines recorded apart sound like one reading
2. averages each vocal cycle with its neighbours below 5 kHz and evens out loudness from cycle to cycle, voiced parts only
report prints jitter, shimmer and harmonic-to-noise: compare with a take that sounds clean. Needs: pip install praat-parselmouth"""
import argparse, glob, os, sys, numpy as np, soundfile as sf, parselmouth as pm
from parselmouth.praat import call
from scipy.ndimage import gaussian_filter1d, map_coordinates
from scipy.signal import medfilt, butter, sosfiltfilt
def calm(src,dst,home=None,keep=.88,sig=.055,lo=70,hi=330):
    s=pm.Sound(src); s=s.convert_to_mono(); M=call(s,'To Manipulation',.005,lo,hi); P=s.to_pitch_ac(time_step=.005,pitch_floor=lo,pitch_ceiling=hi,very_accurate=True,octave_jump_cost=.6,voiced_unvoiced_cost=.2); f=P.selected_array['frequency']; t=P.xs(); v=f>0; T=call('Create PitchTier','p',s.xmin,s.xmax); segs=[];i=0
    while i<len(v):
        if v[i]:
            j=i
            while j<len(v) and v[j]: j+=1
            if j-i>=6: segs.append((i,j))
            i=j
        i+=1
    allm=np.median(12*np.log2(f[v])); sh=0 if home is None else np.clip(12*np.log2(home)-allm,-2.5,2.5); ch=[]
    for a,b in segs:
        x=12*np.log2(f[a:b]); k=min(len(x)//2*2-1,41); loc=medfilt(np.pad(x,k,mode='edge'),k)[k:-k]; x=np.where(x-loc>7,x-12,np.where(loc-x>7,x+12,x)); x0=x.copy(); k=5; x=medfilt(np.pad(x,k,mode='edge'),k)[k:-k]; x=gaussian_filter1d(x,sig/.005,mode='nearest'); x=allm+(x-allm)*keep+sh; ch.append(np.abs(x-x0-sh).mean())
        for q in range(a,b,2): call(T,'Add point',float(t[q]),float(2**(x[q-a]/12)))
    call([M,T],'Replace pitch tier'); o=call(M,'Get resynthesis (overlap-add)'); o.save(dst,'WAV'); return float(np.mean(ch))
def report(p):
    s=pm.Sound(p).convert_to_mono(); P=s.to_pitch_ac(time_step=.005,pitch_floor=70,pitch_ceiling=330); pp=call([s,P],'To PointProcess (cc)'); j=call(pp,'Get jitter (local)',0,0,.0001,.02,1.3)*100; h=call([s,pp],'Get shimmer (local)',0,0,.0001,.02,1.3,1.6)*100; H=call(s,'To Harmonicity (cc)',.01,70,.1,1.0); return j,h,call(H,'Get mean',0,0)
def firm(y,sr,amount=.8,passes=2,split=5000,level=.85):
    P=pm.Sound(y,sr).to_pitch_ac(time_step=.005,pitch_floor=70,pitch_ceiling=330,very_accurate=True,octave_jump_cost=.6); f=P.selected_array['frequency']; st=P.selected_array['strength']; t=P.xs(); v=(f>0)
    g=gaussian_filter1d((v&(st>.45)).astype(float),1.6); g=np.clip((g-.5)*2,0,1); fi=np.interp(t,t[v],f[v]); n=np.arange(len(y)); T=sr/np.interp(n/sr,t,fi); a=np.interp(n/sr,t,g)*amount
    lo=sosfiltfilt(butter(4,split,fs=sr,output='sos'),y); hi=y-lo; x=lo
    for _ in range(passes):
        b=map_coordinates(x,[n-T],order=3,mode='nearest'); c=map_coordinates(x,[n+T],order=3,mode='nearest'); m=.5*x+.25*b+.25*c; e=lambda s:np.sqrt(gaussian_filter1d(s*s,sr*.012)+1e-9); m*=np.clip(e(x)/e(m),.7,1.4); x=x+(m-x)*a
    e1=np.sqrt(gaussian_filter1d(x*x,sr*.0042)+1e-9); e2=np.sqrt(gaussian_filter1d(x*x,sr*.024)+1e-9); x=x*np.clip(e2/e1,.72,1.38)**(a*level)      # even out loudness from cycle to cycle
    return x+hi*(1-.25*a)
if __name__ == '__main__':
    if len(sys.argv) > 1 and sys.argv[1] == 'report':
        for p in sys.argv[2:]: j, h, n = report(p); print(f'{os.path.basename(p):24s} jitter {j:.2f}%  shimmer {h:.1f}%  harmonic {n:.1f} dB')
        sys.exit()
    a = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter); a.add_argument('takes'); a.add_argument('out'); a.add_argument('--home', type=float); a.add_argument('--amount', type=float, default=.8); a.add_argument('--lively', action='store_true', help='for lines read in different tones: keep every line at its own pitch and full melody'); a = a.parse_args(); os.makedirs(a.out, exist_ok=True)
    for p in sorted(glob.glob(a.takes + '/*.wav')):
        o = f'{a.out}/{os.path.basename(p)}'; calm(p, o, None, keep=1.0, sig=.035) if a.lively else calm(p, o, a.home); y, sr = sf.read(o); sf.write(o, firm(y, sr, a.amount), sr); print(o, flush=True)
