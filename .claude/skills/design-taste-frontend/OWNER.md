# Note for the owner
- From https://github.com/Leonxlnx/taste-skill at 033b4aa, MIT. The web design skill from gil.danino's reel.
- It came with a Stop hook that runs `scripts/gate.mjs` after replies. The hook was taken out of the header (no hooks without the
  owner's explicit yes). Run the same check by hand when a page is finished: `node <skill>/scripts/gate.mjs`.
- Before a design that uses photos, run `bash <skill>/get_photos.sh` once (66 MB, kept out of the repo so sessions start fast).
