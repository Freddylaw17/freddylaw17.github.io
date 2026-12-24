# Second pass for directory entries Nominatim did not find: Catholic = church name + place; RCCG = venue name + town, then town only.
import json,re,importlib.util
spec=importlib.util.spec_from_file_location('gc','/mnt/project-files/dublin-church-map/build/geocode.py');gc=importlib.util.module_from_spec(spec);spec.loader.exec_module(gc)
W='/tmp/dub/work/';FB={}
def pw(r): return [x for x in r if x['key']=='amenity' and x['val']=='place_of_worship']
for p in json.load(open(W+'dd_parishes.json')):
    for c in p['churches']:
        if not c['n'] or c['n']=='Map': continue
        k=c['n']+', '+c['a']
        if gc.cache.get(k) or gc.cache.get(c['a']): continue
        if re.search(r'Kildare|Wicklow|Meath|Wexford|Louth',c['a']) or not c['a'].strip(): continue
        n=c['n'].replace('’',"'");a=c['a'].replace('’',"'")
        parts=[x.strip(' .') for x in a.split(',') if x.strip(' .')]
        place=[x for x in parts if not re.match(r'^(Dublin|Co\.? Dublin|[A-Z]\d\d)',x)]
        qs=[n+', Dublin', re.sub(r'^(Church of )?','',n.split(',')[0])+' Church, '+(place[-1] if place else 'Dublin')]
        for q in qs:
            r=pw(gc.photon(q))
            if r: FB[k]=[r[0]['la'],r[0]['lo'],'building',r[0]['disp'],r[0].get('rank') or 30];break
        else:
            for q in [', '.join(parts[-3:]), ', '.join(parts[-2:])]:
                r=gc.photon(q)
                if r: FB[k]=[r[0]['la'],r[0]['lo'],'loc',r[0]['disp'],r[0].get('rank') or 0];break
for c in json.load(open(W+'rccg.json')):
    if gc.cache.get(c['a']): continue
    parts=[x.strip(' .') for x in re.sub(r'\s+',' ',c['a']).split(',') if x.strip(' .')]
    parts=[x for x in parts if not re.match(r'^(Unit|Office|Ireland$)',x,re.I) and not re.match(r'^[A-Z]\d\d\s?\w{4}$',x)]
    for q in [', '.join(parts[-3:]), ', '.join(parts[-2:]), parts[-1]+', County Dublin' if parts else '']:
        r=gc.photon(q)
        if r: FB[c['a']]=[r[0]['la'],r[0]['lo'],'address' if (r[0].get('rank') or 0)>=26 else 'loc',q];break
json.dump(FB,open(W+'fallback.json','w'),indent=0);print(len(FB))
