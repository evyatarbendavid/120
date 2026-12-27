# Scroll, configurator and 3D websites

The reference: a hypercar tuning site. A studio hero shot, a color and wheel configurator with the car turning, then an
engine that comes apart while you scroll, with labels and live specs.

## Two ways to build it
| | real 3D (three.js + GLB) | pre-rendered frames |
|---|---|---|
| use when | the visitor changes color or rotates | the look must be photographic |
| how | model in Blender, GLB with meshopt or Draco, 1-3 MB | 90-150 WebP frames from `film.py`-style renders, drawn on a canvas by scroll |
| risk | weak phones | download size: load the first frame, then the rest |
Best result: pre-rendered hero, live 3D only in the configurator.

## Page order
Hero with one line and one action; configurator; exploded view pinned with `gsap-scrolltrigger` (`scrub`, one label per
part); three proofs; price or "from"; contact by WhatsApp. One accent color, one display font with a real Hebrew cut.

## Exploded view recipe
Name every part in Blender, store its rest position, give each part a direction and distance, and drive
`t = 0..1` from the scroll. Labels are HTML anchored to projected 3D points, so Hebrew stays sharp and selectable.

## Must pass before a client sees it
Works at 390 px; first picture under 2.5 s on 4G; `prefers-reduced-motion` shows a still; the page makes sense with
JavaScript off; keyboard reaches the configurator; no scroll-jacking; accessibility statement for Israeli businesses;
tested on a real phone. Rights: the client's own photos or CC0 models, no car maker's logo.
