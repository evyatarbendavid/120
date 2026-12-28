#!/usr/bin/env bash
# One-time setup of the free Hebrew narration kit (about 8 GB, 5-10 minutes): bash setup.sh WORKDIR
# Everything stays inside WORKDIR. Needs uv, curl, and access to pypi.org and huggingface.co.
set -euo pipefail
W=${1:?usage: setup.sh WORKDIR}; mkdir -p "$W"/{vox,wh,ph,hf}; cd "$W"
H=https://huggingface.co
get() { [ -s "$2" ] || { curl -fsSL --retry 4 -o "$2.part" "$1" && mv "$2.part" "$2"; }; }
(
  [ -x venv/bin/python ] || uv venv -q -p 3.12 venv
  # voxcpm needs torch.jit.script, which the newest torch dropped: keep these three pins together
  uv pip install -q -p venv/bin/python voxcpm==2.0.3 torch==2.8.0 torchaudio==2.8.0 torchcodec==0.7.0 praat-parselmouth \
     soundfile librosa scipy pyloudnorm faster-whisper==1.2.1 speechmos onnxruntime
) &
(for f in config.json tokenizer.json tokenizer_config.json special_tokens_map.json tokenization_voxcpm2.py audiovae.pth model.safetensors; do get $H/openbmb/VoxCPM2/resolve/main/$f vox/$f; done) &
(for f in config.json preprocessor_config.json tokenizer.json vocabulary.json model.bin; do get $H/ivrit-ai/whisper-large-v3-turbo-ct2/resolve/main/$f wh/$f; done) &
(for f in config.json preprocessor_config.json special_tokens_map.json tokenizer_config.json vocab.json pytorch_model.bin; do get $H/facebook/wav2vec2-lv-60-espeak-cv-ft/resolve/main/$f ph/$f; done) &
wait
for f in vox/model.safetensors vox/audiovae.pth wh/model.bin ph/pytorch_model.bin ph/vocab.json; do [ -s $f ] || { echo "missing $f: run setup.sh again"; exit 1; }; done
HF_HOME=$PWD/hf venv/bin/python -c "import voxcpm, faster_whisper, speechmos, librosa, pyloudnorm; print('ready')"
