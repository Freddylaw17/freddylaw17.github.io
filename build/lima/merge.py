# Clean, classify and merge the candidate records into one list of congregations.
import pickle,re,sys,collections,json
sys.path.insert(0,'/tmp/li/build')
from churches import *
W='/tmp/li/work/'
C=pickle.load(open(W+'cands.pkl','rb'))
STOP={'PARROQUIA','PARROQ','IGLESIA','TEMPLO','CAPILLA','DE','LA','EL','LOS','LAS','DEL','Y','EN','LIMA','PERU','CALLAO','SEDE','CRISTIANA','CRISTIANO','COMUNIDAD','MINISTERIO','CENTRO','A','AL','SAN','SANTA','SANTO','NUESTRA','SENORA','IGL','PARRIOQUIA','PARROQUIAL'}
def toks(n): return {t for t in norm(n).split() if t not in STOP and len(t)>1}
def sim(a,b):
    A,B=toks(a),toks(b)
    if not A or not B: return 0
    return len(A&B)/min(len(A),len(B))
log=collections.Counter(); excl=[]
def keep(c):
    n=c['name']; s=norm(n); t=c.get('tags') or {}
    extra=' '.join(filter(None,[c.get('ent') or '',t.get('denomination',''),t.get('operator',''),t.get('official_name',''),t.get('alt_name','')]))
    se=s+' | '+norm(extra)
    if EXCL.search(se) or re.search(r'DE DIOS MINISTERIAL|^IDMJI|IGLESIA MINISTERIAL',se) or t.get('denomination') in('jehovahs_witness','mormon','christ_scientist','iglesia_ni_cristo','new_apostolic','unitarian','messianic_jewish','latter_day_saints'):
        excl.append((c['src'],n,extra)); log['excluded non-mainstream']+=1; return None
    
    if t.get('disused') or t.get('abandoned') or t.get('historic')=='ruins': log['disused']+=1; return None
    if c['src']=='V':
        if (c.get('st') or 'open')!='open': log['V closed']+=1; return None
        ok=(c['cat']=='christian_place_of_worship' and c['conf']>=0.5) or (c['conf']>=0.7 and re.search(r'IGLESIA|PARROQUIA|TEMPLO|CAPILLA|MINISTERIO|COMUNIDAD CRISTIANA|CENTRO CRISTIANO|CASA DE ORACION|CONGREGACION|ASAMBLEA',s)) or (c['conf']>=0.5 and re.search(r'^(IGLESIA|PARROQUIA)\b|\bMMM\b|IACYM|ADVENTISTA|\bIASD\b|ASAMBLEAS? DE DIOS|ALIANZA CRISTIANA|APOSENTO ALTO',s))
        if not ok: log['V low confidence']+=1; return None
    if not n:
        if c['src']=='O' and t.get('amenity')=='place_of_worship' and t.get('denomination') in('catholic','roman_catholic'):
            c['name']=n='Capilla católica (sin nombre en OpenStreetMap)'; s=norm(n)
        else: log['unnamed']+=1; return None
    if re.search(r'MINISTERIO (DE )?(CABALLEROS|JUVENIL|JOVENES|MUJERES|DAMAS|ALABANZA|DANZA|MUSICAL|INFANTIL|NINOS)|ZONA PASTORAL|VICARIA EPISCOPAL|^EMIRATES$',s): log['not a congregation']+=1; return None
    if NOTC.search(s) and not re.search(r'^(PARROQUIA|IGLESIA|TEMPLO|CAPILLA)\b',s): log['not a congregation']+=1; return None
    if not CHR.search(s) and not t.get('denomination') and c['src'] not in('A','L','G'):
        log['not church-like name']+=1; return None
    f,d=family(n,extra)
    if c['src'] in('A','L','G'): f,d='C',''
    if f=='I' and (t.get('denomination') in('catholic','roman_catholic')): f='C'
    if f=='I' and t.get('denomination') in('evangelical','protestant','christian'): f='I'
    if f=='I' and re.search(r'\bAD\b$|ASAMBLEA DE DIOS',s): f,d='T','Assemblies of God of Peru'
    if f=='I' and re.search(r'APOSTOLIC[AO] Y PROFETIC|PROFETIC|CARISMATIC|VINO NUEVO|NEW WINE|UNCION|FUEGO|AVIVA|SOBRENATURAL|RHEMA|ESPIRITU SANTO',s): f,d='T',''
    w=c.get('web') or (c.get('tags') or {}).get('website') or (c.get('tags') or {}).get('contact:website') or ''
    c['webs']=[w] if w else []
    c['f']=f; c['d']=d; c['extra']=extra
    return c
K=[x for x in (keep(dict(c)) for c in C) if x]
print(log); print('kept candidates',collections.Counter(c['src'] for c in K))
PRI={'A':0,'G':1,'L':2,'O':3,'V':4}
K.sort(key=lambda c:(PRI[c['src']],c['la'] is None))
out=[]
import numpy as np
def nearby(c,r):
    return [o for o in out if o['la'] is not None and dist(o['la'],o['lo'],c['la'],c['lo'])<r]
for c in K:
    if c['la'] is None:   # unplaced archdiocese parish: wait for the name pass below
        out.append(dict(c,srcs=[c['src']],names=[c['name']])); continue
    best=None
    for o in nearby(c,150):
        dd=dist(o['la'],o['lo'],c['la'],c['lo']); ss=sim(o['name'],c['name'])
        if (ss>=0.5 and dd<150) or (dd<35 and o['f']==c['f'] and (ss>0 or c['src']=='V' or o['f']=='C')):
            if best is None or ss>best[1]: best=(o,ss)
    if best:
        o=best[0]; o['srcs'].append(c['src']); o['names'].append(c['name'])
        if o['f']=='I' and c['f']!='I': o['f'],o['d']=c['f'],c['d']
        if not o['d'] and c['d'] and c['f']==o['f']: o['d']=c['d']
        o['webs']+=c['webs']
        if c.get('dio') and not o.get('dio'): o['dio']=c['dio']
        if c.get('addr') and not o.get('addr') and c['src'] in('A','L'): o['addr']=c['addr']
        continue
    out.append(dict(c,srcs=[c['src']],names=[c['name']]))
# place unplaced Lurín parishes by a unique strong name match among Catholic points in the district named in the address
from shapely.geometry import Point
A_=pickle.load(open(W+'areas.pkl','rb'))
DIST={norm(d['n']):d for d in A_['dist']}
def dist_of(addr):
    s=norm(addr)
    for k,d in sorted(DIST.items(),key=lambda x:-len(x[0])):
        if re.search(r'\b'+k+r'\b',s): return d
    return None
placed=[o for o in out if o['la'] is not None and o['f']=='C' and not ({'A','L'}&set(o['srcs']))]
n_ok=0
for o in [o for o in out if o['la'] is None]:
    d=dist_of(o.get('addr') or '')
    cand=[p for p in placed if (d is None or d['g'].buffer(0.003).contains(Point(p['lo'],p['la'])))]
    m=[p for p in cand if sim(p['name'],o['name'])>=0.99 and len(toks(o['name']))>=1]
    if len(m)>1: m=[p for p in m if toks(p['name'])==toks(o['name'])]
    if len(m)==1:
        p=m[0]; p['srcs']=[o['src']]+p['srcs']; p['names'].insert(0,o['name']); p['name']=o['name']; p['dio']=o['dio']; p['addr']=o['addr']; p['src']=o['src']; p['gq']='name'; o['drop']=1; n_ok+=1; placed.remove(p)
print('unplaced parishes placed by name',n_ok,'still unplaced',sum(1 for o in out if o['la'] is None and not o.get('drop')))
GEO=json.load(open(W+'lurin_geo.json'))
n_g=0
for o in [o for o in out if o['la'] is None and not o.get('drop')]:
    q,r=GEO.get(o['sid'],(None,None))
    if not r: continue
    d=dist_of(o.get('addr') or '')
    ok=r['type']=='place_of_worship' or (d is not None and norm(d['n']) in norm(r['display_name']) and r.get('class')=='highway')
    if not ok or d is None or not d['g'].buffer(0.002).contains(Point(float(r['lon']),float(r['lat']))): continue
    la,lo=float(r['lat']),float(r['lon'])
    near=[p for p in out if p['la'] is not None and p['f']=='C' and dist(p['la'],p['lo'],la,lo)<(150 if r['type']=='place_of_worship' else 400) and (sim(p['name'],o['name'])>=0.5 or not toks(p['name']) or p['name'].startswith('Capilla católica'))]
    if near:
        p=near[0]; p['srcs']=[o['src']]+p['srcs']; p['names'].insert(0,o['name']); p['name']=o['name']; p['dio']=o['dio']; p['addr']=o['addr']
    else:
        o['la'],o['lo']=la,lo; o['gq']='street' if r['type']!='place_of_worship' else 'poi'
        out.append(dict(o,drop=0))
    o['drop']=1; n_g+=1
print('Lurín parishes placed from their address',n_g)
unplaced=[o for o in out if o['la'] is None and not o.get('drop')]
out=[o for o in out if o['la'] is not None and not o.get('drop')]
print('congregations',len(out),collections.Counter(o['f'] for o in out)); print(collections.Counter(tuple(sorted(set(o['srcs']))) for o in out).most_common(12))
pickle.dump(dict(cong=out,unplaced=unplaced,excl=excl),open(W+'merged.pkl','wb'))
