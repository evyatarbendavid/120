"""ph_get.py OUT asset:kind:res ... — downloads Poly Haven (CC0) assets with md5 checks."""
import sys, os, json, hashlib, subprocess
from concurrent.futures import ThreadPoolExecutor
out=sys.argv[1]; UA='cinematic-layers/1.0'
def curl(url,dst): subprocess.run(['curl','-sSf','-m','600','-A',UA,'-o',dst,url],check=True)
jobs=[]
for spec in sys.argv[2:]:
    a,kind,res=spec.split(':'); d=os.path.join(out,a); os.makedirs(d,exist_ok=True)
    fj=os.path.join(d,'files.json'); curl('https://api.polyhaven.com/files/'+a,fj); f=json.load(open(fj))
    if kind=='hdri': e=f['hdri'][res]['hdr']; jobs.append((e['url'],os.path.join(d,a+'.hdr'),e['md5']))
    else:
        e=list(f[kind][res].values())[0]; jobs.append((e['url'],os.path.join(d,os.path.basename(e['url'])),e['md5']))
        for rel,i in e.get('include',{}).items():
            p=os.path.normpath(os.path.join(d,rel)); assert p.startswith(os.path.normpath(d)+os.sep)
            os.makedirs(os.path.dirname(p),exist_ok=True); jobs.append((i['url'],p,i['md5']))
def one(j):
    u,p,m=j
    ok=lambda: os.path.exists(p) and hashlib.md5(open(p,'rb').read()).hexdigest()==m
    if not ok(): curl(u,p)
    return ok(),p
with ThreadPoolExecutor(6) as ex:
    for ok,p in ex.map(one,jobs): print('OK ' if ok else 'BAD',os.path.relpath(p,out),os.path.getsize(p)//1000,'KB')
