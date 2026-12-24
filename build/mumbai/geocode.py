# Nominatim (1 request a second, cached) for Archdiocese parishes in Greater Mumbai: the church itself, else street + locality, else locality.
import json,re,time,urllib.request,urllib.parse,os
W='/tmp/mum/work/';C=W+'nom_cache.json'
cache=json.load(open(C)) if os.path.exists(C) else {}
def q(s):
    if s in cache: return cache[s]
    u='https://nominatim.openstreetmap.org/search?'+urllib.parse.urlencode(dict(q=s,format='json',limit=3,countrycodes='in',viewbox='72.76,19.31,73.02,18.87',bounded=1))
    import subprocess
    r=json.loads(subprocess.run(['curl','-s','--max-time','30','-A','churchmaps-build/1.0',u],capture_output=True,text=True).stdout or '[]');time.sleep(1.1)
    cache[s]=r;json.dump(cache,open(C,'w'));return r
P=json.load(open(W+'parishes.json'));out={}
for p in P:
    if not p['pin'].startswith('400'): continue
    parts=[x.strip() for x in re.sub(r',?\s*Mumbai.*$','',p['a']).split(',') if x.strip()]
    parts=[x for x in parts if not re.search(r'floor|room|block no|bldg|building|^\d|p\.?o\.?|p\.b\.',x,re.I)]
    loc=parts[-1] if parts else ''
    street=parts[-2] if len(parts)>1 else ''
    res=None;how=None
    for s,h in [(f"{p['n']} Church, {loc}",'church'),(f"{p['n']}, {loc}",'church'),(f"{street}, {loc}",'street') if street else (None,None),(f"{loc}, Mumbai",'locality'),(f"{p['pin']}",'pin')]:
        if not s: continue
        r=q(s)
        if h=='church': r=[x for x in r if x.get('type') in ('place_of_worship','church') or x.get('class')=='amenity' and 'church' in x.get('display_name','').lower()]
        if r: res=r[0];how=h;break
    out[p['slug']]=dict(how=how,la=float(res['lat']) if res else None,lo=float(res['lon']) if res else None,loc=loc,dn=res['display_name'][:90] if res else '')
    print(p['n'],'|',loc,'|',how,out[p['slug']]['dn'])
json.dump(out,open(W+'parish_geo.json','w'))
