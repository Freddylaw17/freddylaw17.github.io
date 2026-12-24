# Collect, filter, classify and merge Havana church records into cong.pkl (one record per church).
import json,pickle,sys,duckdb,collections,re
sys.path.insert(0,'/tmp/hv/build')
from churches import *
from shapely.geometry import Point
from shapely.ops import unary_union
from shapely.prepared import prep
from shapely.strtree import STRtree
R='/tmp/hv/raw/';W='/tmp/hv/work/'
A=pickle.load(open(W+'areas.pkl','rb')); areas=A['areas']
PB=prep(unary_union([d['g'] for d in A['dist']]).buffer(0.0005))
C=[]
def add(src,sid,name,la,lo,**k):
    if la is None or not PB.contains(Point(lo,la)): return
    C.append(dict(src=src,sid=str(sid),name=(name or '').strip(),la=la,lo=lo,**k))
for g in json.load(open(R+'gcatholic.json')):
    if g['typ'][:2] not in('c1','c3','c4'): continue
    add('G',g['url'].split('/')[-1],g['names'][0],g['la'],g['lo'],gurl=g['url'],approx=g['approx'],en=g['names'][-1])
for w in json.load(open(R+'wd_ch.json')):
    if re.match(r'Q\d+$',w['n']) or 'Templete' in w['n']: continue
    add('W',w['q'],w['n'][:1].upper()+w['n'][1:],w['la'],w['lo'],tags={'denomination':{'catolicismo':'catholic','presbiterianismo':'presbyterian'}.get(w['d'],'')})
o=pickle.load(open(W+'osm.pkl','rb'))
for typ,i,la,lo,t in o['pow']:
    if la is None: continue
    add('O',typ+str(i),t.get('name') or t.get('name:es') or t.get('official_name') or '',la,lo,tags={k:v for k,v in t.items() if k in('denomination','religion','amenity','building','name','name:en','operator','website','alt_name','official_name','disused','abandoned','historic')})
c=duckdb.connect()
for r in c.execute("select id,name,cat,confidence,websites,la,lo,operating_status from '"+R+"ov.parquet'").fetchall():
    add('V',r[0],r[1],r[5],r[6],cat=r[2],conf=r[3],web=(r[4] or [None])[0],st=r[7])
print('candidates',collections.Counter(x['src'] for x in C))
log=collections.Counter(); drops=collections.defaultdict(list)
def keep(c):
    n=c['name']; t=c.get('tags') or {}
    extra=' '.join(filter(None,[t.get('denomination',''),t.get('operator',''),t.get('official_name',''),t.get('alt_name',''),t.get('name:en','')]))
    s=norm(n); se=s+' | '+norm(extra)
    if t.get('religion') not in(None,'','christian'): log['other religion']+=1; return None
    if EXCL.search(se) or t.get('denomination') in('jehovahs_witness','mormon','latter_day_saints','spiritist','santeria'): log['non-mainstream or other religion']+=1; drops['excl'].append(n); return None
    if t.get('disused') or t.get('abandoned') or t.get('historic')=='ruins': log['disused or ruin']+=1; drops['ruin'].append(n); return None
    if c['src']=='V' and ((c.get('st') or 'open')!='open' or (c['conf'] or 0)<0.5): log['listing: closed or low confidence']+=1; drops['vlow'].append(n); return None
    if c['src'] in 'G':
        c['f'],c['d']='C',''; return c
    if not n:
        if c['src']=='O' and t.get('denomination') in('catholic','roman_catholic'): c['name']='Catholic church (no name on OpenStreetMap)'; c['f'],c['d']='C',''; return c
        log['unnamed']+=1; return None
    if NOTC.search(s): log['not a congregation (office, school, shop, house church)']+=1; drops['notc'].append(n); return None
    f,d=family(n,extra)
    if f is None and t.get('denomination') in('catholic','roman_catholic'): f='C'
    if f is None and t.get('denomination')=='presbyterian': f,d='P','Presbyterian-Reformed Church in Cuba'
    if f is None and t.get('denomination')=='methodist': f,d='E','Methodist Church in Cuba'
    if f is None and t.get('denomination')=='baptist': f,d='B','Baptist Convention of Western Cuba'
    if f is None and t.get('denomination') in('anglican','episcopal'): f,d='E','Episcopal Church of Cuba (Anglican)'
    if f is None and t.get('denomination') in('russian_orthodox','greek_orthodox','orthodox'): f,d='O',{'russian_orthodox':'Russian Orthodox Church (Our Lady of Kazan Cathedral)','greek_orthodox':'Greek Orthodox Church (Ecumenical Patriarchate)'}.get(t['denomination'],'Orthodox Church')
    if f is None: log['no recognised denomination (not shown)']+=1; drops['nodenom'].append((c['src'],n)); return None
    if f!='C' and c['src']!='O' and not BLD.search(s) and not BLD.search(norm(extra)): log['recognised denomination, not named as a church building']+=1; drops['nobld'].append((c['src'],n)); return None
    if re.search(r'^MINISTERIO|MISION\b|^CASA\b|\bCASA (DE |DEL )?(CULTO|ORACION)',s) and f!='C': log['ministry or mission, not a church building']+=1; drops['min'].append(n); return None
    c['f'],c['d']=f,d; c['web']=c.get('web') or t.get('website','')
    return c
K=[x for x in (keep(dict(c)) for c in C) if x]
print(log); print('kept',collections.Counter(c['src'] for c in K))
STOP={'PARROQUIA','IGLESIA','TEMPLO','CAPILLA','DE','LA','EL','LOS','LAS','DEL','Y','EN','HABANA','CUBA','SAN','SANTA','SANTO','NUESTRA','SENORA','CATEDRAL','CHURCH','OF','THE','OUR','LADY'}
def toks(n): return {t for t in norm(n).split() if t not in STOP and len(t)>1}
def sim(a,b):
    A_,B_=toks(a),toks(b)
    return len(A_&B_)/min(len(A_),len(B_)) if A_ and B_ else 0
PRI={'G':0,'W':1,'O':2,'V':3}; K.sort(key=lambda c:PRI[c['src']])
out=[]
for c in K:
    best=None
    for o in out:
        dd=dist(o['la'],o['lo'],c['la'],c['lo'])
        if dd>250: continue
        ss=max(sim(x,c['name']) for x in o['names']+([o['en']] if o.get('en') else []))
        if o['d'] and c['d'] and o['d']!=c['d']: continue
        if (ss>=0.5 and dd<250) or (dd<40 and o['f']==c['f']):
            if best is None or ss>best[1]: best=(o,ss)
    if best:
        o=best[0]; o['srcs'].append(c['src']); o['names'].append(c['name'])
        if not o['d'] and c['d'] and c['f']==o['f']: o['d']=c['d']
        if c.get('web') and not o.get('web'): o['web']=c['web']
        if c['src']=='O' and o['src']!='O': o['bla'],o['blo']=c['la'],c['lo']
        continue
    out.append(dict(c,srcs=[c['src']],names=[c['name']]))
print('churches',len(out),collections.Counter(o['f'] for o in out),collections.Counter(tuple(sorted(set(o['srcs']))) for o in out).most_common())
pickle.dump(dict(cong=out,drops=dict(drops),log=dict(log)),open(W+'merged.pkl','wb'))
for k,v in drops.items(): print(k,len(v),v[:60])
