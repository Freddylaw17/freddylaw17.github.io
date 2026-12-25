#!/bin/bash
# Builds the home-page design preview: two directions as working pages, from the live home page's own content.
# Everything is written to <out dir>, which must be outside the repository. Nothing here changes the site.
#
# usage: tools/design_preview/run.sh <out dir>
#
#   <out dir>/mock/      a/index.html and b/index.html (the two directions), plates/ (city maps recoloured to the teal scale)
#   <out dir>/preview/   the same two pages inside a review shell with a direction switch and width presets
#
# Photographs for direction B are optional: put them in <out dir>/mock/photos/ with a photos.json
# ({"<slot>": {"file": ..., "w": ..., "h": ..., "credit": ..., "alt": ...}}) and run again; without them B shows labelled placeholders.
# Needs python3 with bs4, numpy and Pillow. The checks beside this file (shot.js, audit.js, states.js, cardh.js,
# shelltest.js, lh.sh, lhsum.js, board.js) need Node with playwright, axe-core and lighthouse; each says how to run it.
# Run them against a local server of <out dir>/mock or <out dir>/preview, never against files in the repository.
set -euo pipefail
HERE="$(cd "$(dirname "$0")" && pwd)"
REPO="$(cd "$HERE/../.." && pwd)"
OUT="${1:?usage: run.sh <out dir outside the repository>}"
mkdir -p "$OUT"
OUT="$(cd "$OUT" && pwd)"
case "$OUT/" in "$REPO"/*) echo "choose an out dir outside the repository: nothing may be written into the site" >&2; exit 1;; esac
mkdir -p "$OUT/mock"
python3 "$HERE/plates.py" "$REPO" "$OUT/mock/plates"
cp "$REPO/favicon.svg" "$REPO/favicon.ico" "$OUT/mock/"
python3 "$HERE/build.py" "$REPO" "$OUT/mock"
python3 "$HERE/make_artifact.py" "$OUT/mock" "$OUT/preview"
echo "Serve it with:  python3 -m http.server -d $OUT/preview 8767   then open http://127.0.0.1:8767/"
