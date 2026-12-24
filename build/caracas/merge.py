# Clean, classify and merge the candidate records into one list of congregations.
import pickle,re,sys,collections,json
sys.path.insert(0,'/tmp/ca/build')
from churches import *
W='/tmp/ca/work/'
C=pickle.load(open(W+'cands.pkl','rb'))
STOP={'PARROQUIA','PARROQ','IGLESIA','TEMPLO','CAPILLA','DE','LA','EL','LOS','LAS','DEL','Y','EN','CARACAS','VENEZUELA','VZLA','CCS','SEDE','CRISTIANA','CRISTIANO','COMUNIDAD','MINISTERIO','CENTRO','A','AL','SAN','SANTA','SANTO','NUESTRA','SENORA','IGL','PARRIOQUIA','PARROQUIAL'}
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
        CW=r'IGLESIA|PARROQUIA|TEMPLO|CAPILLA|MINISTERIO|COMUNIDAD CRISTIANA|CENTRO CRISTIANO|CASA DE ORACION|CONGREGACION|ASAMBLEA|\bIASD\b|ADVENTISTA|ALIANZA CRISTIANA|CUADRANGULAR|CASA APOSTOLICA|CENTRO APOSTOLICO|TABERNACULO|SANTUARIO|BAUTISTA|PENTECOSTAL|EVANGELIC|ORTODOX'
        ok=(c['cat']=='christian_place_of_worship' and (c['conf']>=0.5 or (c['conf']>=0.2 and re.search(CW,s)))) or (c['conf']>=0.4 and re.search(CW,s))
        if not ok: log['V low confidence']+=1; return None
    if not n:
        if c['src']=='O' and t.get('amenity')=='place_of_worship' and t.get('denomination') in('catholic','roman_catholic'):
            c['name']=n='Capilla católica (sin nombre en OpenStreetMap)'; s=norm(n)
        else: log['unnamed']+=1; return None
    if re.search(r'MINISTERIO (DE )?(CABALLEROS|JUVENIL|JOVENES|MUJERES|DAMAS|ALABANZA|DANZA|MUSICAL|INFANTIL|NINOS)|ZONA PASTORAL|VICARIA EPISCOPAL|^EMIRATES$',s): log['not a congregation']+=1; return None
    if NOTC.search(s) and not re.search(r'^(PARROQUIA|IGLESIA|TEMPLO|CAPILLA)\b',s): log['not a congregation']+=1; return None
    if not CHR.search(s) and not t.get('denomination') and c['src'] not in('G','W'):
        log['not church-like name']+=1; return None
    f,d=family(n,extra)
    if c['src']=='G': f,d='C',''
    if c['src']=='W' and f=='I' and t.get('denomination')=='catholic': f='C'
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
PRI={'G':0,'W':1,'O':2,'V':3}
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
        if c.get('addr') and not o.get('addr') and c['src']=='G': o['addr']=c['addr']
        continue
    out.append(dict(c,srcs=[c['src']],names=[c['name']]))
unplaced=[o for o in out if o['la'] is None and not o.get('drop')]
out=[o for o in out if o['la'] is not None and not o.get('drop')]
print('congregations',len(out),collections.Counter(o['f'] for o in out)); print(collections.Counter(tuple(sorted(set(o['srcs']))) for o in out).most_common(12))
pickle.dump(dict(cong=out,unplaced=unplaced,excl=excl),open(W+'merged.pkl','wb'))
