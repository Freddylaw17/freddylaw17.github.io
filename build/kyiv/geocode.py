import json,re,collections
W='/tmp/ky/'
recs=json.load(open(W+'recs0.json'))
import pickle
from shapely.geometry import Point
from shapely.prepared import prep
CITY=prep(pickle.load(open(W+'areas.pkl','rb'))['city'])
A=[a for a in json.load(open(W+'osm_addr.json')) if CITY.contains(Point(a[3],a[2]))]
TYPE=r'\b(вулиця|вул|проспект|просп|пр-т|бульвар|бул|бульв|провулок|пров|площа|пл|шосе|узвіз|набережна|дорога|тупик|проїзд)\b\.?'
def norm_st(s):
    s=s.lower().replace('’',"'").replace('ʼ',"'");s=re.sub(TYPE,' ',s);s=re.sub(r'\b(генерала|академіка|архітектора|маршала|гетьмана|героїв|степана|миколи|івана|лариси|марії|феодори|л|м|і|в|о|с|п)\b\.?',' ',s)
    return ' '.join(sorted(re.findall(r"[а-яіїєґ'-]{3,}",s)))
def norm_hn(h): return re.sub(r'[\s\-]','',h.lower()).replace('a','а')
IDX=collections.defaultdict(dict);ST=collections.defaultdict(list)
for st,hn,la,lo in A:
    k=norm_st(st);IDX[k][norm_hn(hn)]=(la,lo);ST[k].append((la,lo))
ok=0
for r in recs:
    if r['la'] is not None or not r.get('adr'): continue
    m=re.match(r'(.+?),\s*([\d]+[^,\s]*)',r['adr'])
    if not m: continue
    k=norm_st(m.group(1));hn=norm_hn(m.group(2)).split('/')[0] if '/' not in norm_hn(m.group(2)) else norm_hn(m.group(2))
    cand=[kk for kk in IDX if kk==k] or [kk for kk in IDX if k and set(k.split())<=set(kk.split())]
    hit=None
    for kk in cand:
        for h in (norm_hn(m.group(2)),hn,re.match(r'\d+',hn).group(0)):
            if h in IDX[kk]: hit=IDX[kk][h];r['prec']='address' if h!=re.match(r'\d+',hn).group(0) or h==norm_hn(m.group(2)) else 'street';break
        if hit: break
    if not hit and len(cand)==1:
        pts=ST[cand[0]];la=[p[0] for p in pts];lo=[p[1] for p in pts]
        if (max(la)-min(la))*111<2.5 and (max(lo)-min(lo))*71<2.5: hit=(sum(la)/len(la),sum(lo)/len(lo));r['prec']='street'
    if hit: r['la'],r['lo']=hit;ok+=1
    print(r['src'],r['n'][:40],'|',r['adr'],'|',r.get('prec'),hit)
json.dump(recs,open(W+'recs1.json','w'),ensure_ascii=False);print('geocoded',ok)
