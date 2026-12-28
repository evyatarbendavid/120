"""Side characters in native Hebrew voices with BlueV3 (code MIT, voices CC BY 4.0: credit "Voices: LibriTTS-R (CC BY 4.0)" in the post).

Set up once per session, from the WORKDIR (about 2 GB, 2 minutes, no key):
  python3 -m venv blue && blue/bin/pip install -q blue-onnx==3.1.0 soundfile huggingface_hub && blue/bin/python character.py --get
Then:  blue/bin/python character.py "היי, אפשר הצעת מחיר?" --voices yael,noa,maya --out chars [--speed 1.0]
Women: noa maya shira tamar yael lily emma sara.  Men: adam daniel david jonathan ethan michael ariel (adam and daniel are the lowest).
Three takes of a line differ a little: measure them with judge.py --files and listen. Put a take in sync's spec.json by its .wav path."""
import argparse, os
p = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter); p.add_argument('text', nargs='?'); p.add_argument('--voices', default='yael'); p.add_argument('--out', default='chars'); p.add_argument('--takes', type=int, default=2); p.add_argument('--speed', type=float, default=1.0); p.add_argument('--get', action='store_true'); a = p.parse_args()
if a.get:
    from huggingface_hub import snapshot_download
    print(snapshot_download('notmax123/BlueV3-onnx', revision='e9fbcd90b01e0f265c176ce00533bb14fc329944', allow_patterns=['onnx/*', 'voices/*', 'frontend/renikud/*', 'LICENSES.md'], local_dir='bluev3')); raise SystemExit
import numpy as np, soundfile as sf
from blue_onnx import BlueTTS
os.makedirs(a.out, exist_ok=True)
for v in a.voices.split(','):
    m = BlueTTS(onnx_dir='bluev3/onnx', style_json=f'bluev3/voices/{v}.json')
    for i in range(a.takes):
        y, sr = m.synthesize(a.text, lang='he', speed=a.speed); y = np.asarray(y).squeeze(); f = f'{a.out}/{v}{i}.wav'; sf.write(f, y / np.abs(y).max() * .9, sr); print(f, round(len(y) / sr, 2), 's')
