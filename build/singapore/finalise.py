# privacy + field mapping for the public church list
import json,re
from shapely.geometry import shape
W='/tmp/sg/'
CH=json.load(open(W+'churches_all.json'))
FN={f[0]:f[1] for f in CH['fam']}
sz={f['properties']['SUBZONE_C']:shape(f['geometry']).representative_point() for f in json.load(open(W+'raw/sz_bnd.geojson'))['features']}
prof={}
HDB=set(json.load(open(W+'hdb_postals.json')));EXTRA=[]
SZF=[(shape(f['geometry']),f['properties']['SUBZONE_C'],f['properties']['SUBZONE_N'].title(),f['properties']['PLN_AREA_N'].title()) for f in json.load(open(W+'raw/sz_bnd.geojson'))['features']]
NOMI=json.load(open(W+'nomi_unplaced.json'))
out=[]
# Freddy 22 Dec: leave out non-mainstream groups (beyond the non-Trinitarian bodies already left out upstream)
NONMAIN=re.compile(r"^local church \(singapore\)$|^the church in singapore$|true jesus|united pentecostal|christadelph|unitarian|iglesia ni cristo|shincheonji|world mission society|church of god,? the mother|living stream ministry",re.I)
DROPPED=[]
for c in CH['cong']:
    if NONMAIN.search(c['n']): DROPPED.append(c['n']); continue
    if not c.get('flat'):
        a0=c.get('a') or ''
        mu=re.search(r'#\s*(\d+)\s*-\s*(\d+)',a0)
        parts=[x.strip() for x in a0.split(',')]
        named=any(not re.match(r'^\d{6}$',x) and not x.startswith('#') for x in parts[1:])
        if mu and int(mu.group(1))>=2 and 100<=int(mu.group(2))<=9999 and ((c.get('z') in HDB) or not named):
            c['flat']=True; EXTRA.append(c['n']+' | '+a0)
    if c.get('flat'):
        # residential unit: never shown at the address; placed at the centre of its subzone if the subzone is known
        c['a']='';c['z']=''
        if c.get('szid'):
            pt=sz[c['szid']]; c['la'],c['lo']=round(pt.y,5),round(pt.x,5); c['p']='area'
        else: c['la']=c['lo']=None; c['p']=None
    if c.get('office'): c['p']=None
    nm=NOMI.get(c['id'])
    if c['la'] is None and nm and nm[2]=='residential' and not c.get('flat') and not c.get('office'):
        c['la'],c['lo']=nm[0],nm[1]; c['p']='street'
        from shapely.geometry import Point
        P=Point(c['lo'],c['la'])
        for f in SZF:
            if f[0].contains(P): c['szid'],c['nt'],c['b']=f[1],f[2],f[3]; break
    g=c['g']
    t='Catholic' if g=='C' else 'Orthodox and Eastern' if g=='O' else 'Protestant and other'
    legal=(c.get('legal') or '').strip()
    dn=('Registered charity '+c['uen']+(' ('+legal.title()+')' if legal and legal.lower()!=c['n'].lower() else '')) if c['ti']=='d' else ''
    a=c.get('a') or ''
    a=re.sub(r'\s+',' ',a).strip(' ,')
    if a.isupper(): a=a.title()
    w=c.get('w') or ''
    if w and not w.startswith('http'): w='http://'+w
    if re.search(r'gmail|hotmail|yahoo|outlook|facebook\.com/(profile|people)',w,re.I): w=''
    out.append(dict(id=c['id'],n=c['n'],g=g,fm=FN[g],dn=dn,a=a,z=c.get('z') or '',b=c.get('b',''),nt=c.get('nt',''),szid=c.get('szid',''),
      la=c['la'],lo=c['lo'],p=c['p'] or 'none',w=w,t=t,tb='name',ti=c['ti'],ev=c.get('ev',''),lt=c.get('lt') or [],office=bool(c.get('office')),
      reg=c.get('reg',''),status=c.get('status',''),osm=c.get('osm','')))
# denomination / network evidence (build/denom.py, 22 Dec 2026)
import os
if os.path.exists(W+'denom_overrides.json'):
    DO=json.load(open(W+'denom_overrides.json'))
    out=[c for c in out if c['n'] not in DO['drop'] and c['id'] not in DO['dup']]
    for c in out:
        o=DO['ov'].get(c['id'])
        if not o: c['dm']='';c['ds']='';continue
        c['g']=o['g'];c['fm']=FN[o['g']];c['dm']=o['dm'];c['ds']=o['src']
        c['t']='Catholic' if c['g']=='C' else 'Orthodox and Eastern' if c['g']=='O' else 'Protestant and other'
        c['tb']={'NCCS member list':'directory','church website':'church website','name':'name only','OpenStreetMap tag':'OpenStreetMap tag'}[o['src']]
        if c['tb']=='name only': c['tb']='name'
    print('denomination overrides applied',sum(1 for c in out if c['dm']),'dropped',list(DO['drop']),list(DO['dup']))
# NCCS member congregations missing from register/OSM (build/nccs_add.py, 22 Dec 2026)
if os.path.exists(W+'nccs_add.json'):
    from shapely.geometry import Point
    have={c['id'] for c in out}
    out=[c for c in out if c['id']!='On395054494']  # OSM node 'The Salvation Army' = Changi Corps, now from the directory
    for x in json.load(open(W+'nccs_add.json')):
        c=dict(id=x['id'],n=x['n'],g=x['g'],fm=FN[x['g']],dn='',a=x['a'],z=x['z'],b='',nt='',szid='',la=x['la'],lo=x['lo'],p=x['p'],w=('http://'+x['w']) if x['w'] and not x['w'].startswith('http') else x['w'],
               t='Catholic' if x['g']=='C' else 'Orthodox and Eastern' if x['g']=='O' else 'Protestant and other',tb='directory',ti='n',ev='',lt=[],office=False,reg='',status='',osm='',dm=x['dm'],ds='NCCS member list')
        if c['la'] is not None:
            P=Point(c['lo'],c['la'])
            for f in SZF:
                if f[0].contains(P): c['szid'],c['nt'],c['b']=f[1],f[2],f[3]; break
        # privacy: HDB block address (likely a flat) -> subzone centre, address withheld
        if c['z'] in HDB and c['szid']:
            pt=sz[c['szid']]; c['la'],c['lo']=round(pt.y,5),round(pt.x,5); c['p']='area'; c['a']=''; c['z']=''
        out.append(c)
    print('NCCS additions',sum(1 for c in out if c['ti']=='n'),'withheld',[c['n'] for c in out if c['ti']=='n' and c['p']=='area'])
json.dump({'fam':CH['fam'],'cong':out},open(W+'churches_final.json','w'))
import collections
print(len(out),collections.Counter(x['p'] for x in out))

print('extra withheld',len(EXTRA));print('\n'.join(EXTRA))

print('non-mainstream left out',DROPPED)
