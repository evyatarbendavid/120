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

## A 3D car (or product) that looks like a real photograph (2026-12-27, tested)
Studio light on a dark floor always looks like 3D. What made the 911 GT3 look real was putting it inside a real photo:
1. **Real place, measured light.** Poly Haven HDRIs with `backplates` (API: `https://api.polyhaven.com/files/<id>`, key `backplates`) come with
   dozens of real photos from the same spot, CC0. Example: `zwartkops_start_morning` (race track). Preview cheaply: fetch the first 128 KB of
   each JPEG and read the embedded thumbnail and focal length.
2. `plate_solve.py PHOTO PANO.hdr FOCAL HORIZON OUT.json` finds which way the photo looks inside the panorama and the camera's response curve.
3. `photo_911.py MODEL SOLVE.json OUT.jpg --dist --side --turn --size` renders the car lit by that HDRI with a shadow catcher;
   `photo_grade.py` joins them in scene light with the photo's own curve. 1920x1280 at 40 samples takes 2-3 minutes on 4 cores.
4. **Compare with photos of the real thing, side by side**, and fix one difference at a time. What gave the car away: glowing lamps in daylight,
   pink tail glass, black holes instead of wire mesh, opaque windows (use Schlick from |cos|; Blender's Fresnel node mirrors on the inner sheet of
   a two-sheet pane), wrong letter width, no number plate, plain tyres and discs, blue shade stronger than in the photo.
5. Use reference photos only to compare. Publish pictures only on CC0 or licensed backgrounds, and credit the model's artist. The track photo shows other brands' signs: blur or crop them for a paid ad.
6. **Pin the exact version before modelling.** "911 GT3" has four looks (991.1, 991.2, 992.1, 992.2). Ask for one photo or a link of the wanted car first; here most of the work went into the wrong generation.
7. **Where models come from.** Objaverse (Hugging Face) downloads without a login but holds models only up to about 2022. Newer ones are on Sketchfab: search is open
   (`api.sketchfab.com/v3/search?type=models&downloadable=true&q=`), the download needs the owner's login: they download the GLB and send it, or save a token in the credential form.
   Compare face counts: the same mesh uploaded by someone else under a freer licence is a re-upload, and the stricter licence of the original counts.
8. **As a film.** `film_911.py MODEL SOLVE OUTDIR SHOT START-END` renders two kinds of shot: `away`, `sunset` (the car drives inside the photo) and close-ups
   `wheel`, `lamp`, `hood`, `tail`, `wing` (moving camera, shallow focus, the same place as a soft background, real asphalt under the tyre).
   `film_build.py SOLVE OUTDIR FRAMES...` grades both with the photo's own curve so they match. Test one 360x640 frame of every shot (about 15 s each)
   and show the owner a storyboard before the full render. A new car needs only `load_X`, `look_X`, `real_X` in `car_911.py`, then `--car X`.

## A house (or any place) built from code, with a tour inside (2026-12-27, tested, `scripts/house_film/`)
The owner said: build it yourself, ask for nothing, come back with a finished film. This is the route that worked, all free, on 4 CPU cores:
1. **House**: `house.py` makes walls with openings, windows, slats, stairs, kitchen, fireplace, sofa and pool from a few functions in metres. Only plants,
   trees, some props, textures and skies come from Poly Haven (CC0, `get.py`). White walls look right as plain plaster with a little bump; a photo texture
   of plaster looks dirty. Modern furniture is quicker to build (`cushion`, `seat`) than to find.
2. **Camera**: a curve through keys (time, position, look-at, lens) at eye height 1.6 m, 18-20 mm on a 36 mm tall frame inside, 27-30 mm for the car.
   Shots that follow each other share the speed at the joint, so the walk from the car through the door to the pool is one move.
3. **Light**: a sky picture whose sun is turned per shot (front lit outside, from the pool side inside, behind the house at dusk). Inside: one soft lamp under
   the ceiling and one that shines up at it, or the ceiling turns orange from the floor. Dusk: exposure -2 and warm lamps in every room.
4. **Build stages of the same shot**: grey boxes, grey model, materials in flat light, sun, plants. Same camera curve, so wipes line up.
5. **Time**: a 648x1152 frame at 10 samples costs about 25 s. Render 10 keys a second (6 for slow shots) with the vector pass and let `post.py` make 30 frames a
   second: it warps both neighbours along the motion, keeps the nearer surface where they disagree, and adds half-frame motion blur. Blender's vector
   pass in picture coordinates: next position = (x - Z, y + W), previous = (x + X, y - Y). Set `pass_alpha_threshold` so glass does not hide what is behind it.
   The vector pass mixes two moves on every outline, which breaks wires, leaves and chair legs. For still scenes render a second pass with one sample and
   the distance only (`tour.py --depth`, about 2 s a frame) and compute the move from distance and the two known cameras (`carry` in `post.py`): thin lines stay whole.
6. **Sound**: `music.py` composes an original track; choose the tempo so the wipes fall on beats (109.09 BPM = 0.55 s), then place real sounds by their loudest point.
7. **Test before the long render**: one small frame of every shot (270x480, 10 samples, seconds each), look at them, fix, then start the resumable queue `run.sh`.

## A car the free models do not have
Take a clean licensed model of the same generation and build the differences: `house_film/car_992.py` turns a CC BY 992 Turbo S into a GT3 with Weissach look
(closed rear intakes, black front mask, bonnet slots and stripe, swan-neck wing, centre exhaust, diffuser, gold wheels, yellow calipers). Look for
parts that are inside out (one lamp was) and replace them with a mirrored copy of the good side. Say in the credits what the base was.
