# House film kit (tested 2026-12-27)
Copy this folder to the scratchpad and run it there; it writes assets, frames and results next to itself.
```
python3 -m venv bpyenv && bpyenv/bin/pip install bpy          # Blender as a Python module (5.0.1 used)
python3 -m venv post  && post/bin/pip install numpy opencv-python-headless OpenEXR opencolorio scipy pillow
python3 -I get.py "$PWD/assets"                               # Poly Haven models, textures, skies (CC0, ~350 MB)
bpyenv/bin/python car_992.py TURBO.glb car.blend test/c frsn  # base: "Porsche 911 Turbo S 2020" by zh.200.c, CC BY 4.0 (Objaverse on Hugging Face)
bpyenv/bin/python house.py house.blend                        # the whole villa in about 30 s
bpyenv/bin/python tour.py house.blend test inside 18,36 --size 270x480 --spp 10     # small test frames of one shot; shots are listed at the top of tour.py
./run.sh                                                      # long render in two queues, resumable (BPY_PYTHON = python that has bpy)
./zrun.sh                                                     # distance of every pixel, about 2 s a frame: exact in-between frames for still scenes
node overlay.js                                               # Hebrew titles as transparent pictures, into ov/ (mkdir ov first)
python music.py snd.wav                                       # original music; effects from the EditAtlas cache (skill sound-design: sounds.py info ID)
post/bin/python post.py --test 0.5,7,15,25 look.jpg           # look before joining (needs OCIO=.../bpy/5.0/datafiles/colormanagement/config.ocio if bpyenv is elsewhere)
./join.sh                                                     # four parts at once, then film.mp4 with sound at -14 LUFS
```
To make another place: change the numbers in `house.py`, the camera keys in `tour.py` (`SHOTS`) and the lists `CLIPS`, `WIPES`, `TITLES` in `post.py`.
Credits: car base zh.200.c (CC BY 4.0, must be named), Poly Haven (CC0), Heebo (OFL), sounds EditAtlas library.
