#!/bin/bash
# setup_zonos.sh WORK : ZONOS3-Mini (weights Apache-2.0, code MIT) on the CPU. About 10 minutes the first time: run it in
# the background. Then: bash setup_zonos.sh WORK serve   -> http://127.0.0.1:1919
# Needs cargo, cmake, g++ (all present in a cloud session), github.com, crates.io and huggingface.co. About 6 GB of disk with
# the build, 3 GB of memory while it runs, about 2 s of work per second of speech.
# FULL=1 also fetches the full-size sound decoder (2.2 GB more; 1.5-3x slower; ask for it per line with "decoder": "full_mr").
set -e; W=${1:?work folder}; mkdir -p "$W/zonos/gguf"; cd "$W/zonos"
G=src/servers/ggml; BIN=$G/build/zonos3-server
if [ "$2" != serve ]; then
  [ -d src/servers ] || { git init -q src; git -C src fetch -q --depth 1 https://github.com/Zyphra/ZONOS3-Mini 9d9dfaae33f8b8303f22966e7b047fb976f261b2; git -C src checkout -q FETCH_HEAD; }   # the version that was tested
  (cd src && git submodule update -q --init --depth 1 --recursive servers/ggml/ggml third_party/zyphra-textnorm)
  B=https://huggingface.co/Zyphra/ZONOS3-Mini/resolve/main/gguf
  for f in backbone-ptq spk-encoder steer zac-keep2 ${FULL:+zac}; do [ -s gguf/$f.gguf ] || { curl -fsSL -o gguf/$f.part $B/$f.gguf && mv gguf/$f.part gguf/$f.gguf; }; done
  [ -x $BIN ] || { cmake -S $G -B $G/build -DCMAKE_BUILD_TYPE=Release > cmake.log 2>&1; cmake --build $G/build -j4 --target zonos3-server > build.log 2>&1; }
fi
if [ "$2" = serve ]; then
  pkill -f zonos3-server || true; setsid nohup $BIN gguf/backbone-ptq.gguf --spk-encoder gguf/spk-encoder.gguf --port 1919 > server.log 2>&1 &
  for i in $(seq 40); do sleep 1; curl -fs -m 2 http://127.0.0.1:1919/v2/capabilities > /dev/null && { echo ready; exit 0; }; done; tail -n 5 server.log; exit 1
fi
echo "ready: $W/zonos/$BIN"
