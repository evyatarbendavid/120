# 3D film from code (Blender + Cycles, no GPU needed)

`scripts/` is a complete example: a race car goes from boxes to a rainy dusk in eight steps, one camera move.
```
python3.11 -m venv env && env/bin/pip install bpy              # Blender 5.0 as a Python module
python3 -m venv post && post/bin/pip install numpy scipy OpenEXR opencv-python-headless
python3 ph_get.py assets fir_tree_01:blend:1k asphalt_track:blend:2k sparse_grass:blend:2k \
  concrete_road_barrier:blend:1k kloofendal_48d_partly_cloudy_puresky:hdri:2k \
  qwantani_dusk_2_puresky:hdri:2k kloofendal_overcast_puresky:hdri:2k      # Poly Haven, CC0
env/bin/python film.py --assets assets --out film --stage 7 --frames 400 --res 270x480 --samples 8    # test still
post/bin/python film_post.py look.jpg film/s7_0400.exr
```
Then all frames (`--frames 0-50:2`), `film_titles.js` for the Hebrew titles, `film_build.py` for edit, sound and mp4.
Keep the two Python environments apart: OpenCV upgrades numpy and breaks Blender's importers.
Hosts needed: `api.polyhaven.com`, `dl.polyhaven.org`.

## The eight steps
| step | what changes | the detail that sells it |
|---|---|---|
| 1 boxes | flat colors, primitives | true sizes and the final camera |
| 2 shapes | clay material override | bevels, real wing sections, spokes, diffuser |
| 3 materials | paint with clear coat, carbon weave, grooved rubber | different roughness on every part |
| 4 textures | scanned asphalt with normals and roughness | kerbs, lines, sky as the light |
| 5 world | instanced scanned trees, fence, boards | shallow focus, so the hero separates |
| 6 light | dusk sky, floodlights | one practical light in frame (the red rain light) |
| 7 weather | wet road, puddle mask, drops on the paint | the light reflected in the road |
| 8 lens | depth fog, bloom, contrast, grain, push-in | restraint |

## Measured
4 CPU cores, 540x960, 10 samples with denoising: 18-25 s a frame with forest and rain. Rendering every second
frame and interpolating (optical flow) halves it. Rain, spray, fog and grain are added afterwards at full rate from
the depth pass, which hides interpolation errors. About 1h40 for a 24 s film.

## Mistakes already made, do not repeat
- Appending a tree file brings its twigs too. Filter by height, or giant twigs fill the frame. Use LOD1.
- Depth is noisy on leaves: cap it at the far trees and blur it before fog, or edges sparkle.
- A light of a few watts next to a wet road is enough. The first try flooded the frame with red.
- Emissive lamp meshes: turn their light sampling off and let one spot do the lighting.
- Clamp highlights before upscaling, or lamps get black outlines.
- Move the car and camera through a still world. Then road and trees blur correctly by themselves.
- Blender's own compositor is not needed: write linear EXR with depth and finish in numpy.

## Swapping in a real car (2026-12-27)
`film.py --car MODEL.glb --gt3` uses the 2013 911 GT3 by ProDevelo (Sketchfab 21167ac4da0e40fbbb887249f1e8ad98, CC BY 4.0; credit the artist).
`car_911.py` shows what a downloaded model usually needs: wheels lying at the origin, two calipers per disc, plain grey materials,
blank badge squares, doubled panels facing inwards. Colour every material differently first and look: one picture tells which part is which.
Ask which exact version the client means (Carrera, GT3 and GT3 RS are three different cars) and show a still before a long render.
Test one small frame of **every** stage before the full run, and check that the render command really names the new model.
