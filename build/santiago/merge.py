# Clean, classify and merge the candidate records into one list of congregations (Gran Santiago).
import pickle,re,sys,collections,json
sys.path.insert(0,'/tmp/sc/build')
from churches import *
from zone_of import zone,comuna
W='/tmp/sc/work/'
C=pickle.load(open(W+'cands.pkl','rb'))
STOP={'PARROQUIA','PARROQ','IGLESIA','TEMPLO','CAPILLA','DE','LA','EL','LOS','LAS','DEL','Y','EN','SANTIAGO','CHILE','SEDE','CRISTIANA','CRISTIANO','COMUNIDAD','MINISTERIO','CENTRO','A','AL','SAN','SANTA','SANTO','NUESTRA','SENORA','IGL','PARROQUIAL','CHURCH','OF','THE','PARISH','OUR','LADY','ST','SAINT','BASILICA','SANTUARIO'}
def toks(n): return {t for t in norm(n).split() if t not in STOP and len(t)>1}
def sim(a,b):
    A,B=toks(a),toks(b)
    if not A or not B: return 0
    return len(A&B)/min(len(A),len(B))
log=collections.Counter(); excl=[]
def keep(c):
    n=c['name']; s=norm(n); t=c.get('tags') or {}
    extra=' '.join(filter(None,[t.get('denomination',''),t.get('operator',''),t.get('official_name',''),t.get('alt_name','')]))
    se=s+' | '+norm(extra)
    if c['src'] in 'AG':
        c['f']='C'; c['d']=c.get('dio') or 'Archdiocese of Santiago'; c['extra']=''; c['webs']=[c['web']] if c.get('web') else []
        if c['src']=='G' and re.search(r'CASTRENSE|MILITARY',se): c['d']='Military Ordinariate of Chile (Obispado Castrense)'
        return c
    if EXCL.search(se) or re.search(r'CHURCHOFJESUSCHRIST|LDS\.ORG|JW\.ORG',(c.get('web') or t.get('website') or '').upper().replace('.','\\.') if 0 else (c.get('web') or t.get('website') or '').upper()) or t.get('denomination') in('jehovahs_witness','mormon','christ_scientist','iglesia_ni_cristo','new_apostolic','unitarian','messianic_jewish','latter_day_saints'):
        excl.append((c['src'],n,extra)); log['excluded non-mainstream']+=1; return None
    if OTHER_TOWN.search(s+' | '+norm(c.get('addr') or '')): log['other municipality']+=1; return None
    if t.get('disused') or t.get('abandoned') or t.get('historic')=='ruins': log['disused']+=1; return None
    if c['src']=='V':
        if (c.get('st') or 'open')!='open': log['V closed']+=1; return None
        ok=(c['cat']=='christian_place_of_worship' and c['conf']>=0.5) or (c['conf']>=0.7 and re.search(r'IGLESIA|PARROQUIA|TEMPLO|CAPILLA|MINISTERIO|COMUNIDAD CRISTIANA|CENTRO CRISTIANO|CASA DE ORACION|CONGREGACION|ASAMBLEA',s))
        if not ok: log['V low confidence']+=1; return None
    if not n:
        if c['src']=='O' and t.get('amenity')=='place_of_worship' and t.get('denomination') in('catholic','roman_catholic'):
            c['name']=n='Capilla católica (sin nombre en OpenStreetMap)'; s=norm(n)
        else: log['unnamed']+=1; return None
    if re.search(r'MINISTERIO (DE )?(CABALLEROS|JUVENIL|JOVENES|MUJERES|DAMAS|ALABANZA|DANZA|MUSICAL|INFANTIL|NINOS)|ZONA PASTORAL|PASTORAL JUVENIL|PASTORAL (DE|UNIVERSITARIA)|VICARIA (ZONA|EPISCOPAL|PARA)|DECANATO',s): log['not a congregation']+=1; return None
    if NOTC.search(s) and not re.search(r'^(PARROQUIA|IGLESIA|TEMPLO|CAPILLA)\b',s): log['not a congregation']+=1; return None
    if not CHR.search(s) and not t.get('denomination') and not (c['src']=='O' and t.get('amenity')=='place_of_worship'):
        log['not church-like name']+=1; return None
    f,d=family(n,extra)
    den=t.get('denomination','')
    if f=='I' and den in('catholic','roman_catholic'): f='C'
    if f=='I' and den=='pentecostal': f='T'
    if f=='I' and den=='baptist': f='B'
    if f=='I' and den in('lutheran',): f,d='P','Lutheran Church'
    if f=='I' and den in('anglican','episcopal'): f,d='E','Anglican Church of Chile'
    if f=='I' and den=='methodist': f,d='E','Methodist Church of Chile'
    if f=='I' and den=='presbyterian': f='P'
    if f=='I' and den in('seventh_day_adventist','adventist'): f,d='A','Seventh-day Adventist Church'
    if f=='I' and den in('orthodox','greek_orthodox','russian_orthodox','antiochian_orthodox'): f='O'
    if f=='I' and re.search(r'APOSTOLIC[AO] Y PROFETIC|PROFETIC|CARISMATIC|VINO NUEVO|NEW WINE|UNCION|FUEGO|AVIVA|SOBRENATURAL|RHEMA|ESPIRITU SANTO',s): f,d='T',''
    w=c.get('web') or t.get('website') or t.get('contact:website') or ''
    c['webs']=[w] if w else []
    c['f']=f; c['d']=d; c['extra']=extra
    return c
K=[x for x in (keep(dict(c)) for c in C) if x]
print(log); print('kept candidates',collections.Counter(c['src'] for c in K))
for c in K:
    if c['la'] is not None: c['zi']=zone(c['la'],c['lo']); c['com']=comuna(c['zi'])
# ---- place Archdiocese parishes: GCatholic point, then a Catholic OSM / listing point, same comuna, by name
A=[c for c in K if c['src']=='A']; rest=[c for c in K if c['src']!='A']
def ncom(x): return norm(x)
used=set(); nplace=collections.Counter()
for a in A:
    best=None
    for pri,src in enumerate(('G','O','V')):
        for o in rest:
            if o['src']!=src or id(o) in used or o['f']!='C' or ncom(o['com'])!=ncom(a['com']): continue
            nm=[o['name']]+o.get('gnames',[])
            ss=max(sim(a['name'].replace(', ',' '),x) for x in nm)
            if ss>=0.67 and (best is None or ss>best[1]): best=(o,ss)
        if best: break
    if best:
        o=best[0]; used.add(id(o)); a['la'],a['lo']=o['la'],o['lo']; a['zi']=o['zi']; a['gq']=o['src']; a['absorb']=o; nplace[o['src']]+=1
    else: nplace['none']+=1
print('archdiocese placed by',nplace)
pickle.dump(A,open(W+'arq_tmp.pkl','wb'))
PRI={'A':0,'G':1,'O':2,'V':3}
out=[]
for a in A:
    if a['la'] is None: continue
    srcs=['A']; names=[a['name']]
    o=a.get('absorb')
    if o: srcs.append(o['src']); names.append(o['name']); a['webs']+=o['webs']
    out.append(dict(a,srcs=srcs,names=names,p='building' if o and o['src']=='O' else 'point' if o and o['src']=='G' else 'listing'))
rest=[o for o in rest if id(o) not in used]
rest.sort(key=lambda c:PRI[c['src']])
def nearby(c,r): return [o for o in out if dist(o['la'],o['lo'],c['la'],c['lo'])<r]
for c in rest:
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
        if c['src']=='O' and o['p']!='building': o['p']='building'; o['la'],o['lo']=c['la'],c['lo']
        if c['src']=='G' and 'G' not in o['srcs'][:-1] and o['src'] in 'OV': o['d']=c['d']
        continue
    out.append(dict(c,srcs=[c['src']],names=[c['name']],p={'G':'point','O':'building','V':'listing'}[c['src']]))
unplaced=[a for a in A if a['la'] is None]
print('congregations',len(out),collections.Counter(o['f'] for o in out)); print(collections.Counter(tuple(sorted(set(o['srcs']))) for o in out).most_common(12))
print('unplaced parishes',len(unplaced),[ (a['name'],a['com']) for a in unplaced][:60])
pickle.dump(dict(cong=out,unplaced=unplaced,excl=excl),open(W+'merged.pkl','wb'))
