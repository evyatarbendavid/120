#!/bin/bash
# The skill's 66 MB photo library, fetched once when a design needs it (pinned to the reviewed commit).
set -e
D="$(cd "$(dirname "$0")" && pwd)"; [ -d "$D/assets/photos" ] && { echo "photos ready"; exit 0; }
T="$(mktemp -d)"; trap 'rm -rf "$T"' EXIT
git -C "$T" init -q && git -C "$T" remote add origin https://github.com/Leonxlnx/taste-skill
git -C "$T" sparse-checkout set skills/taste-skill/assets/photos
git -C "$T" fetch -q --depth 1 --filter=blob:none origin 033b4aa63209158a6a8dd90c8a20bc2e782efbca
git -C "$T" checkout -q FETCH_HEAD && cp -r "$T/skills/taste-skill/assets/photos" "$D/assets/" && echo "photos ready"
