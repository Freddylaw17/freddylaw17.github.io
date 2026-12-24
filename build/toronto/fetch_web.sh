#!/bin/bash
# fetch homepage and common about pages for each church website (untrusted content, stored as text only)
id="$1"; url="$2"; d=/tmp/tor/web/pages; mkdir -p $d
base=$(echo "$url" | sed -E 's#^(https?://[^/]+).*#\1#')
for p in "" "/about" "/about-us" "/who-we-are" "/beliefs" "/what-we-believe"; do
  curl -sL -m 12 -A "Mozilla/5.0 (compatible; churchmaps-research)" "$base$p" 2>/dev/null | head -c 400000
done > $d/$id.html
