cd /tmp/hcm/raw/tiles
for y in 10.20 10.45 10.70 10.95 11.20; do for x in 106.05 106.30 106.55 106.80 107.05 107.30; do
 f=t_${x}_${y}.osm; [ -s $f ] && grep -q '</osm>' $f && continue
 y2=$(python3 -c "print(round($y+0.25,2))"); x2=$(python3 -c "print(round($x+0.25,2))")
 for try in 1 2 3; do
  curl -s -m 300 --data-urlencode "data=[out:xml][timeout:280];(way[highway]($y,$x,$y2,$x2);way[railway~\"^(rail|light_rail|subway)$\"]($y,$x,$y2,$x2);relation[route~\"^(train|light_rail|subway)$\"]($y,$x,$y2,$x2);node[railway~\"^(station|halt)$\"]($y,$x,$y2,$x2);nwr[amenity~\"^(school|college|university)$\"]($y,$x,$y2,$x2););(._;>;);out body;" https://maps.mail.ru/osm/tools/overpass/api/interpreter > $f
  grep -q '</osm>' $f && break; sleep 30
 done
 echo $f $(stat -c%s $f); sleep 3
done; done
f=t_conDao.osm; curl -s -m 300 --data-urlencode "data=[out:xml][timeout:280];(way[highway](8.55,106.5,8.8,106.75);nwr[amenity~\"^(school|college|university)$\"](8.55,106.5,8.8,106.75););(._;>;);out body;" https://maps.mail.ru/osm/tools/overpass/api/interpreter > $f; echo done
