#!/bin/bash
# ovp.sh query out
for i in 1 2 3 4 5; do for s in https://maps.mail.ru/osm/tools/overpass/api/interpreter https://overpass.kumi.systems/api/interpreter; do
curl -s -m 600 -o "$2" --data-urlencode "data=$1" $s
if head -c 30 "$2" | grep -q '{'; then if tail -c 200 "$2" | grep -q 'remark'; then echo "remark $s"; tail -c 300 "$2"; else echo ok $s; ls -la "$2"; exit 0; fi; fi; sleep 15; done; done; echo FAIL; head -c 300 "$2"
