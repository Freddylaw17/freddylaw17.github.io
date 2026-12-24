#!/bin/bash
# usage: ov.sh outfile query
for i in $(seq 1 25); do
  code=$(curl -s -m 400 https://maps.mail.ru/osm/tools/overpass/api/interpreter --data-urlencode "data=$2" -o "$1" -w "%{http_code}")
  if [ "$code" = 200 ] && ! grep -q '"remark": "runtime error' "$1"; then echo "$1 ok $(stat -c %s $1)"; exit 0; fi
  echo "$1 try $i code $code"; sleep 25
done; exit 1
