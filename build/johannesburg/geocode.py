# Geocode directory churches with OpenStreetMap Nominatim (1 request per second, cached), bounded to the City of Johannesburg box.
import json,os,time,urllib.parse,urllib.request
C='/tmp/jhb/work/geocache.json'
cache=json.load(open(C)) if os.path.exists(C) else {}
BB='27.69,-25.88,28.24,-26.55'
def geo(q):
    if q in cache: return cache[q]
    if not q.strip(', '): return []
    u='https://nominatim.openstreetmap.org/search?'+urllib.parse.urlencode({'q':q,'limit':3,'viewbox':BB,'bounded':1,'format':'jsonv2','countrycodes':'za'})
    r=None
    for k in range(3):
        try:
            r=json.load(urllib.request.urlopen(urllib.request.Request(u,headers={'User-Agent':'churchmaps.org research'}),timeout=30));break
        except Exception as e: time.sleep(3)
    time.sleep(1.1)
    res=[{'la':float(f['lat']),'lo':float(f['lon']),'key':f.get('category'),'val':f.get('type'),'name':f.get('name'),'rank':f.get('place_rank'),'disp':f.get('display_name','')[:140]} for f in (r or [])]
    cache[q]=res;json.dump(cache,open(C,'w'));return res
