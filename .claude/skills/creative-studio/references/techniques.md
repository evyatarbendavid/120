# Every keyword from the reels, and how to do it here

Sources: notslop.exe (10 words), creativegonzalo (8 steps), dodoships.ai (6 steps), promptroad (11 words).
"Done" = working code in this repo. "Recipe" = known method, not built yet by us.

| keyword | what it changes | Blender (Cycles) | browser (three.js) | state |
|---|---|---|---|---|
| Modeling / shapes / boxes first | silhouette | `scripts/make_car.py`: lofts, wing sections, lathes, bevels | export GLB | done |
| Base color | reads the parts | one flat material per part | same | done |
| PBR / materials | metal, rubber, lacquer | Principled BSDF with coat, carbon checker | `MeshPhysicalMaterial` + environment map | done |
| Procedural textures | wood, moss, beads of water | Noise, Wave, Voronoi into color, roughness and bump | canvas noise or shader | done |
| Normal map | rough asphalt | scanned normal, strength 0.35 wet, 0.9 dry | `normalScale` 0.3-0.5 | done |
| Displacement mapping | flat cliff becomes cracked rock | Subdivision + Displace modifier with a rock height map, or material displacement | dense mesh moved by a height map at load; `displacementMap` for small depth | recipe |
| Fractal trees | branching trees | scanned trees are better; else a recursive branch script | L-system merged into one geometry | recipe |
| Alpha masking | leaves, ferns, vines | leaf cards with alpha; limit `transparent_max_bounces` to 6-8 | `alphaTest` 0.5 or `alphaToCoverage`, never blended | done in Blender |
| Instancing | a whole forest | linked mesh data, 300 trees | `InstancedMesh` in grid chunks | done |
| Clutter / world | makes the place believable | fence, boards, stains, one orange cable | same models | done |
| Shadow map / soft shadows (PCSS) | contact and depth | large light size, automatic | `PCFSoftShadowMap`; PCSS needs a custom shader chunk | basic done |
| Ambient occlusion (GTAO) | dark where things meet | automatic | `GTAOPass` | done |
| Global illumination | light bounces | automatic; 1-2 diffuse bounces | sky light + GTAO is an approximation | done |
| Lighting: dusk and one lamp | mood | sky at low power + one practical lamp in frame | HDR sky + one shadow light | done |
| Volumetric clouds | sky with depth | a photographed sky is cheaper and better | ray-marched noise | done |
| Volumetric lighting | light shafts in haze | fog from the depth pass in `film_post.py`; real shafts need a volume box around the lamp only | radial blur from the sun, or shaft cones | fog done, shafts recipe |
| Screen space reflections | wet floor | automatic: low roughness + puddle mask | `SSRPass` on the floor only | done |
| Planar reflection | a pool as a mirror | automatic | `Reflector` or `Water`: the scene drawn again upside down | recipe |
| Flow map | water that moves | animate the mapping of two noise layers | two normal maps moved along a flow texture, cross-faded | recipe |
| Sea / waves | living water | Ocean modifier | `Water` or Gerstner waves | recipe |
| Particles: rain, spray, mist | weather | `film_post.py` puts them in from the depth pass | pools of points and lines | done |
| Storm / lightning | climax | flash a sky light for 2 frames, thunder in `film_build.py` | light flash + bolt mesh | sound done |
| Emissive + bloom | lamps glow | `film_post.py` | `UnrealBloomPass` with a high threshold | done |
| Post: contrast, grain, vignette | film look | `film_post.py` | output pass | done |
| Camera: slow push in | tension | one path in `film.py` | follow camera | done |

Named tools in the reels, all installed: the sixteen `claude-animation-skills`, Agent Reach, EGM, Emil Kowalski's skills,
`taste-copywriting`, Replica, `impeccable`, `design-taste-frontend` (without its Stop hook), `claude-seo`,
`client-site-security`, `claude-md-improver`, Epic's `unreal-*` (needs Unreal on the owner's computer).
Cannot be installed, see `connections.md`: Sternify, Vela, the Meta-ads plugin given by comment, OpenWA, Blender MCP, Search Console.

## Six words instead of "make it realistic" (reel DhcMC0TtjZB)
1 procedural instancing (a whole city from copies), 2 PBR textures (bricks, grime, scratches), 3 planar reflections (wet road
as a mirror), 4 emissive bloom (signs light up), 5 volumetric light (beams in rain), 6 color grading. Ask for them by name, in this order.

## A real product or car: never model it from memory
The owner rejected a code-built sports car ("not accurate at all"). For anything people know by shape: find a licensed model
(Objaverse on Hugging Face, `allenai/objaverse`: search the metadata for name + licence, take CC BY / CC BY-SA / CC0), measure it
against the real dimensions, clean it (hidden twin panels, wrong badges), light it, and credit the artist on the page and in the video text.
`scripts/car_911.py` + `render_911.py` show the whole way. A brand's name and logo in a paid ad needs the brand's permission.
