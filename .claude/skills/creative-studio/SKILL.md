---
name: creative-studio
description: 'Produce premium creatives end to end - Blender 3D films from code, before/after build-up reels, scroll and configurator websites, browser 3D games, and Meta ad campaigns. Triggers: סרטון תלת מימד, ריל, אתר גלילה, משחק, קמפיין, Blender, creatives.'
---

# creative-studio

One entry point for work that must look expensive. It holds a tested pipeline, the lessons of the reels the owner
collected, and pointers to the specialist skills. Read only the reference the task needs.

| The owner asks for | Read | Then use |
|---|---|---|
| A 3D film or product shot | `references/film.md` | `scripts/`, `blender-rendering`, `blender-lighting-lookdev`, `blender-weather-fx` |
| A reel around it (hook, steps, question) | `references/reels.md` | `hook-lab`, `retention-reel`, `video-check`, `platform-pack` |
| A scroll / configurator / 3D website | `references/websites.md` | `gsap-scrolltrigger`, `threejs-aaa-graphics-builder`, `hallmark`, `cro` |
| A 3D browser game | skill `cinematic-layers` | `threejs-game-director`, `threejs-qa-release` |
| Paid campaigns for a business | `references/meta-ads.md` | `ads`, `ad-creative`, `offers`, `ugc-ad-matrix` |
| A keyword from a reel ("volumetric lighting", "flow map") | `references/techniques.md` | the row says if working code exists |
| A house, villa, shop or room with a camera tour | `references/techniques.md`, section on a house from code; `scripts/house_film/` | build it alone, small test frames first, then the resumable render |
| A real car or product that must look like a photo | `references/techniques.md`, last section; `scripts/photo_911.py`, `plate_solve.py`, `photo_grade.py` | ask which exact version first; compare with real photos side by side |
| A tool from a reel that is a connection, not a skill | `references/connections.md` | what works here, what needs the owner's computer, what is paid |
| "What should we buy?" | `references/tools-and-prices.md` | prices change: check the vendor page the same day |

## The method (same for every medium)
1. **Brief in five lines**: who, one goal, one hero object, format and size, deadline. Search `own-first` for a base.
2. **Boxes first.** Block sizes and the camera with primitives. Approve the composition before any detail.
3. **Forms, materials, world, light, weather, lens**, in that order. Glow on a primitive is still a primitive.
4. **Look at it.** Render small stills of every step, view them, fix the weakest surface, repeat.
5. **Measure, then commit.** Time one final-quality frame, multiply, tell the owner, and only then run the full render.
6. **Deliver** the file plus one line on what was not tested.

## Hard rules
- Nothing is published, sent, or paid without the owner's yes for that exact action.
- Only CC0 or licensed assets; keep a credits list. Invented brand names in demos, never real logos.
- Never promise a client results. Never copy a creator's footage, models or text: copy the structure, not the work.
- Label approximations honestly (for example screen-space reflections or simulated global illumination).

## Keeping the owner's quota low
- Rendering, encoding and downloads run on the machine and use **no** model quota. Thinking and re-reading do.
- Start each production in a **fresh session**. Every step re-reads the whole conversation, so the same step in a
  very long session can cost 20 times more.
- Put long renders in one resumable background script that also edits and encodes, and wait for it. Do not poll.
- Test at 270x480 with 8 samples, several steps side by side in one contact sheet. View one image, not ten.
