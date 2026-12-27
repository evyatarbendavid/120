---
name: cinematic-layers
description: 'Make a 3D game, scene, product shot or reel look expensive instead of "boxes": a named-layer checklist (Blender, PBR, normal map, instancing, volumetric clouds, shadow map, GI, SSR, particles, bloom; then base color, textures, lighting, fog, storm, post).'
---

# cinematic-layers: add realism one named layer at a time

"Make it realistic" gives weak results. Name the layer, build it, screenshot, compare, then add the next.
Keep every layer behind a switch: that gives an honest before/after, and the switch-on sequence is itself a reel.

## Game or real-time scene (three.js)
| # | layer | what to do in three.js | watch out |
|---|---|---|---|
| 1 | Blender | model hero objects with `bpy`, export GLB; spinning parts stay separate objects | join the rest, or draw calls explode |
| 2 | PBR | `MeshPhysicalMaterial`: metalness, roughness, clearcoat; an environment map | without an env map metal looks black |
| 3 | Normal map | canvas-generated or CC0 normal map | strength 0.3-0.5; at 1+ asphalt reads as gravel |
| 4 | Instancing | `InstancedMesh`, split into grid chunks | one big mesh is never culled |
| 5 | Volumetric clouds | ray-march fbm noise in the sky shader | 20 steps are enough; dither the start |
| 6 | Shadow map | PCF soft shadows, shadow camera follows the hero | keep the frustum tight |
| 7 | Global illumination | PMREM env from the sky + hemisphere light + `GTAOPass` | an approximation; say so |
| 8 | Screen space reflections | `SSRPass` with `selects: [floor]`; wet = high opacity + roughness puddles | dry road needs ~0.15 opacity |
| 9 | Particle system | rain lines, spray and spark pools | half as many as you think |
| 10 | Bloom | `UnrealBloomPass`, high threshold; emissive lights above 1 | low threshold washes the frame |

## Still or cinematic shot (Blender)
Modeling, then base color (one flat color per piece), textures (dirt and wear), materials (moisture and reflections),
lighting (time of day + one practical lamp), fog and sea (atmosphere), storm (rain, lightning, spray),
post-processing (glow, contrast, grain). Use CC0 assets (for example Poly Haven) and keep the credits.

## Working example
`assets/race/` is a playable race with all ten switches, an auto show and touch controls:
`python tools/make_car.py` (`pip install bpy`, Python 3.11), put three 0.170.0 in `vendor/`
(`vendor/three.module.js`, `vendor/addons/` = `examples/jsm`), serve the folder.
`node tools/shoot.js shots <dir>` takes stills, `node tools/shoot.js video <dir>` renders frames
without a GPU (about 2 s a frame), then ffmpeg makes the mp4.

Ideas credited to the reels of notslop.exe (ten words) and creativegonzalo (eight steps). The code is original.
