#!/bin/bash
# four parts at the same time, then one file with sound
cd "$(dirname "$0")"; P=${POST_PYTHON:-../post/bin/python}; N=786; rm -f part*.mp4
for i in 0 1 2 3; do $P post.py $((N*i/4)) $((N*(i+1)/4)) part$i.mp4 2>>join.log & done; wait
for i in 0 1 2 3; do echo "file part$i.mp4"; done > parts.txt
ffmpeg -v error -y -f concat -i parts.txt -i snd.wav -af "loudnorm=I=-14:TP=-1.5:LRA=11" -c:v libx264 -preset slow -crf 17 -pix_fmt yuv420p -profile:v high -colorspace bt709 -color_primaries bt709 -color_trc bt709 -c:a aac -b:a 256k -ar 48000 -shortest -movflags +faststart film.mp4 && echo JOINED
