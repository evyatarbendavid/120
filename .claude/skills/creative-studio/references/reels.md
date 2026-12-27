# What the collected reels do, and how to use it

| source | idea | structure |
|---|---|---|
| notslop.exe, 56K likes | "Do not type make it realistic, type these ten words" | box version, one word every 3 s, same race and camera, position counter climbs P6 to P1 |
| creativegonzalo | pirate ship, eight steps | split screen from/to, step cards, storm as the climax, "Which step changed it most?" |
| dodoships.ai | garage, six steps, no AI video | short voice-over story, one lamp switched on, "comment GARAGE" |
| jeremy_juchno | "Day 5 of learning Blender" | viewport first, then the finished shot; the gap is the hook |
| lynam_up | hypercar website, "Client paid $3,650" (their claim) | filmed on a laptop in the dark, price as the hook |
| promptroad | jungle cabin, eleven keywords | the camera flies to a new close-up for every keyword, then one wide shot with everything on; "comment JUNGLE" |
| artem.novitckii | six animation skills | one prompt per effect; installed here as `graph`, `map-route`, `breakdown` and others |

## Template that fits all of them (20-26 s, 9:16)
1. 0-2 s: split screen, before and after, moving line. In Hebrew "before" is on the **right**.
2. One change every 2-3 s with a wipe, a sound hit, a number, a title of one or two words and a progress bar.
3. The biggest change (weather or light) at 65-75% of the film.
4. A slow push-in that lets people look.
5. Last 2 s: a question that can be answered with a number.
Keep the text inside the middle: 210 px from the top, nothing in the lowest 400 px. Loudness -14 LUFS.
Like counts were read on 2026-12-27 and prove attention, not sales.

## The bar: a rich world, not a list of effects
The owner rejected our first browser race (2026-12-27): cone trees, an empty field, one camera. The jungle reel is the target:
1. Every keyword gets **its own close-up** where the change is obvious (deck for shadows, cliff for displacement).
2. The scene has a foreground, a middle and a far layer in every frame, and something moving in each.
3. Nature is scanned or displaced, never cones and flat planes. Use Poly Haven models, or leave nature out.
4. One place people want to be in. Choose the place before the effects.
Its eleven keywords: displacement mapping, fractal trees, alpha masking, procedural textures, soft shadows (PCSS),
ambient occlusion (GTAO), planar reflection, flow map, particle system, volumetric lighting, emissive + bloom.

## Reel DhcMC0TtjZB, "You asked Claude for this, and it gave you this" (27 s)
Opens on the **finished** neon city in rain, cuts back to the grey box version, then six keywords, one wipe each, with a speed counter
running in the corner and one yellow word per caption. Ends on before / after side by side and "Comment DRIVE".
Copy the build: result first, one change per 3-4 s, something moving on screen all the time, the comparison again before the ask.
A rainy neon street hides cheap geometry and shows reflections, bloom and beams at once: the best setting for a first 3D reel.

## Reel DhbcvBfBiVi, "I asked Claude for a racing game. Then I added 11 skills" (59 s)
Crude version first; then one step at a time: a diagonal **line of light** crosses the frame and leaves the improved picture behind it, a dark card
says the step number, its name and one plain line of explanation. Ends on before / after. Its eleven effects: procedural modelling, clear-coat flake
paint, dynamic reflections, parallax occlusion mapping, leaf translucency, cascaded shadows, water ripples, volumetric smoke, heat haze, god rays,
per-object motion blur. The author's download page (augmentclaude.com) is not reachable from the cloud, so the effects were rebuilt here:
`scripts/house_film/` has the wipe, the cards and most of the effects working on a real film.
