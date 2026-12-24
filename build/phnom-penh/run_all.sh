# Rebuild order (raw downloads in /tmp/pp/raw: COD-AB geojson, WorldPop tifs, osm_pow.json, adm.json, w*.osm, ov.parquet)
set -e
cd /tmp/pp/build
python3 areas.py && python3 cands.py && python3 churches.py >/dev/null && python3 osm_extract.py && python3 access.py && python3 pp_data.py && python3 pp_page.py "$1"
cd "$1" && python3 tools/phone_fix.py phnom-penh/index.html
