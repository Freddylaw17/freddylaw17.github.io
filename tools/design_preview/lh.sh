#!/bin/bash
# Lighthouse, several runs each for phone and desktop, analytics blocked. Summarise with lhsum.js.
# usage: [OUT_DIR=<dir>] [LIGHTHOUSE_BIN=<path>] [CHROME_PATH=<path>] lh.sh <url> <label> [runs, default 3]
URL="$1"; LABEL="$2"; RUNS="${3:-3}"
OUT="${OUT_DIR:-./lighthouse-out}"; mkdir -p "$OUT"
LH="${LIGHTHOUSE_BIN:-npx --no-install lighthouse}"
export CHROME_PATH="${CHROME_PATH:-/opt/pw-browsers/chromium}"
for mode in mobile desktop; do
  for i in $(seq 1 "$RUNS"); do
    ARGS="--quiet --output=json --output-path=$OUT/$LABEL-$mode-$i.json --only-categories=performance,accessibility,best-practices,seo --blocked-url-patterns=*googletagmanager.com* --blocked-url-patterns=*cloudflareinsights.com*"
    [ "$mode" = desktop ] && ARGS="$ARGS --preset=desktop"
    $LH "$URL" $ARGS --chrome-flags="--headless=new --no-sandbox" 2>>"$OUT/$LABEL.err" || echo "run failed $mode $i" >> "$OUT/$LABEL.err"
  done
done
echo finished > "$OUT/$LABEL.done"
