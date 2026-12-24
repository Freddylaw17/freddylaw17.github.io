# Geocode directory churches with OpenStreetMap Nominatim (1 request per second, cached). Query: name + address, then address only.
import json,os,time,urllib.parse,urllib.request
C='/tmp/dub/work/geocache.json'
cache=json.load(open(C)) if os.path.exists(C) else {}
BB='-6.6,53.15,-5.95,53.66'
def photon(q):
    if q in cache: return cache[q]
    if not q.strip(', '): return []
    u='https://nominatim.openstreetmap.org/search?'+urllib.parse.urlencode({'q':q,'limit':3,'viewbox':BB,'bounded':1,'format':'jsonv2','countrycodes':'ie'})
    for k in range(3):
        try:
            r=json.load(urllib.request.urlopen(urllib.request.Request(u,headers={'User-Agent':'churchmaps.org research'}),timeout=30));break
        except Exception as e: r=None;time.sleep(3)
    time.sleep(1.1)
    res=[{'la':float(f['lat']),'lo':float(f['lon']),'key':f.get('category'),'val':f.get('type'),'name':f.get('name'),'rank':f.get('place_rank'),'disp':f.get('display_name','')[:120]} for f in (r or [])]
    cache[q]=res;json.dump(cache,open(C,'w'));return res
if __name__=='__main__':
    import re
    W='/tmp/dub/work/'
    for p in json.load(open(W+'dd_parishes.json')):
        for c in p['churches']:
            if c['n'] and c['n']!='Map':
                r=photon(c['n']+', '+c['a'])
                if not any(x['key']=='amenity' and x['val']=='place_of_worship' for x in r) and c['a']: photon(c['a'])
    for c in json.load(open(W+'rccg.json')):
        if not photon(c['a']): photon(re.sub(r'^(Unit|Office)\s*\w+,?\s*','',c['a']))
    for c in json.load(open(W+'seeds.json')): photon(c['q'])
    print('done',len(cache))
