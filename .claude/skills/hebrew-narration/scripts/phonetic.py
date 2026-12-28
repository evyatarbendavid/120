"""What was really said, as phonetic letters. Run from the setup WORKDIR.   phonetic.py a.wav b.wav
Hebrew spelling hides gender: "עונה" is written the same when it is said ona (she) or one (he). Read this for every line with such a word."""
import sys,json,os,numpy as np,soundfile as sf,librosa,torch
from transformers import Wav2Vec2FeatureExtractor as F, Wav2Vec2ForCTC as C
torch.set_num_threads(3); V={v:k for k,v in json.load(open('ph/vocab.json')).items()}; fe=F.from_pretrained('ph'); m=C.from_pretrained('ph').eval()
for p in sys.argv[1:]:
    y,sr=sf.read(p,dtype='f4'); y=y if y.ndim==1 else y.mean(1); z=librosa.resample(y,orig_sr=sr,target_sr=16000)
    with torch.no_grad(): l=m(fe(z,sampling_rate=16000,return_tensors='pt').input_values).logits[0].argmax(-1).tolist()
    o=[];last=None;gap=0
    for t in l:
        if t!=last and not V[t].startswith('<'): o.append((' ' if gap>12 else '')+V[t]); gap=0
        elif V[t]=='<pad>': gap+=1
        last=t
    print(os.path.basename(p)[:-4],'|',''.join(o),flush=True)
