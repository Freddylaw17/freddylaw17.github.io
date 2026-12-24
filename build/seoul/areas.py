import csv,json,re,collections,numpy as np
from shapely.geometry import shape,Point
R='/tmp/seoul/raw/'
GU=['종로구','중구','용산구','성동구','광진구','동대문구','중랑구','성북구','강북구','도봉구','노원구','은평구','서대문구','마포구','양천구','강서구','구로구','금천구','영등포구','동작구','관악구','서초구','강남구','송파구','강동구']
GUC={110:'종로구',140:'중구',170:'용산구',200:'성동구',215:'광진구',230:'동대문구',260:'중랑구',290:'성북구',305:'강북구',320:'도봉구',350:'노원구',380:'은평구',410:'서대문구',440:'마포구',470:'양천구',500:'강서구',530:'구로구',545:'금천구',560:'영등포구',590:'동작구',620:'관악구',650:'서초구',680:'강남구',710:'송파구',740:'강동구'}
def nz(s): return re.sub(r'[·\.ㆍ,\s]','',s).replace('제','')
def walk(f,key=lambda r:True,val=-1):
    """yield (gu,dong,row) with gu tracking; dong None for gu/total rows"""
    R_=list(csv.reader(open(R+f)));gu=None
    for r in R_[2:]:
        if len(r)<4: continue
        n=r[0]
        if n in ('합계','서울시','서울특별시','소계'): g,d=None,None
        elif n in GU: gu=n;g,d=gu,None
        else: g,d=gu,n
        yield g,d,r
def num(x):
    x=(x or '').replace(',','').strip()
    try: return float(x)
    except ValueError: return None
F=json.load(open(R+'dongs_osm.geojson'))['features']
key={}
for i,f in enumerate(F):
    p=f['properties'];n=p['n'];g=p['gu']
    if n=='행정4동': n='잠실4동';p['n']=n
    key[(g,nz(n))]=i
# merges: stat dong -> osm area
MERGE={('강남구','일원2동'):('강남구','개포3동'),('동대문구','신설동'):('동대문구','용신동'),('동대문구','용두동'):('동대문구','용신동'),('구로구','항동'):('구로구','오류2동')}
pt=Point(127.1745,37.5653)
for i,f in enumerate(F):
    if shape(f['geometry']).contains(pt): MERGE[('강동구','강일동')]=(f['properties']['gu'],f['properties']['n']);print('강일동 ->',f['properties']['n'])
def area_of(g,d):
    g2,d2=MERGE.get((g,d),(g,d))
    return key.get((g2,nz(d2)))
A=collections.defaultdict(lambda:collections.defaultdict(float))
miss=collections.Counter()
def add(f,fn):
    for g,d,r in walk(f):
        if d is None: continue
        i=area_of(g,d)
        if i is None: miss[(f,g,d)]+=1;continue
        fn(A[i],r)
# population by single year of age, 2026Q3 and 2021Q3
def age(s):
    m=re.match(r'(\d+)',s);return int(m.group(1)) if m else None
def popf(tag):
    def fn(a,r):
        v=num(r[-1]);
        if v is None: return
        if r[1]=='합계': a['kor'+tag]+=v;return
        k=age(r[1])
        if k is None: return
        if tag=='':
            a['u15']+=v*(k<15);a['o65']+=v*(k>=65);a['a15']+=v*(k>=15)
            for b,(lo,hi) in enumerate([(15,30),(30,45),(45,60),(60,75),(75,200)]):
                if lo<=k<hi: a['b%d'%b]+=v
    return fn
add('pop_age_dong.csv',popf(''));add('pop_age_dong_2021.csv',popf('21'))
def fg(a,r):
    if r[1]=='계' and r[2]=='계':
        v=num(r[-1]) if num(r[-1]) is not None else num(r[-2])
        if v: a['fgn']+=v
add('DT_201004_A020002.csv',fg)
def sg(a,r):
    if r[1]=='인원' and not a.get('_sg_'+r[0]): a['basicN']+=num(r[-1]) or 0;a['_sg_'+r[0]]=1
add('DT_201004_O110034_2020.csv',sg)
def al(a,r):
    if r[1]=='합계' and r[2]=='계': a['aloneN']+=num(r[-1]) or 0
add('DT_201004_F030011.csv',al)
def hh(a,r):
    if r[1]=='일반가구': a['hh']+=num(r[-1]) or 0
    if r[1]=='1인 가구': a['hh1']+=num(r[-1]) or 0
add('DT_201004_B010004.csv',hh)
def ho(a,r):
    v=num(r[-1]) or 0
    if r[1]=='종류별 주택수': a['hous']+=v
    elif r[1]=='아파트': a['aptN']+=v
    elif r[1] in ('연립주택','다세대주택'): a['villaN']+=v
    elif r[1]=='단독주택': a['detN']+=v
add('DT_201004_K010006.csv',ho)
print('unmatched stat rows',len(miss),list(miss)[:12])
# ---- religion: Seoul Survey 2024+2025, persons 15+
S=list(csv.DictReader(open(R+'survey_religion.csv')))
bands=[(15,30),(30,45),(45,60),(60,75),(75,200)]
REL={'2':'prot','3':'cath','1':'bud','11':'norel'}
T=collections.defaultdict(lambda:np.zeros((5,5)))  # gu -> band x rel(prot,cath,bud,norel,other)
for s in S:
    try: gu=GUC[int(float(s['gu']))];age_=int(s['year'])-int(float(s['birth']));w=float(s['wt'])
    except Exception: continue
    b=next((k for k,(lo,hi) in enumerate(bands) if lo<=age_<hi),None)
    if b is None: continue
    rel=REL.get(str(int(float(s['rel']))) if s['rel'] not in ('',None) else '', 'oth')
    j=['prot','cath','bud','norel','oth'].index(rel);T[gu][b,j]+=w
city=sum(T.values())+0.5
fit={};guraw={}
for g,t in T.items():
    rm=t.sum(0)+1e-6;cm=t.sum(1)+1e-6;x=city.copy()
    for it in range(200):
        x*= (cm/x.sum(1))[:,None];x*= (rm/x.sum(0))[None,:]
    fit[g]=x/x.sum(1)[:,None];guraw[g]=rm/rm.sum()*100
nS=collections.Counter(GUC.get(int(float(s['gu'])) if s['gu'] else 0) for s in S)
print('survey persons',len(S),'min per gu',min(nS[g] for g in GU))
out=[]
for i,f in enumerate(F):
    p=f['properties'];a=A[i];g=p['gu']
    pop=a['kor']+a['fgn'];r={}
    r['pop']=pop;r['kor']=a['kor']
    r['u15']=100*a['u15']/a['kor'] if a['kor'] else None
    r['o65']=100*a['o65']/a['kor'] if a['kor'] else None
    r['fgn']=100*a['fgn']/pop if pop else None
    r['basic']=100*a['basicN']/a['kor'] if a['kor'] else None
    r['alone']=100*a['aloneN']/a['o65'] if a['o65'] and a['aloneN'] else None
    r['one']=100*a['hh1']/a['hh'] if a['hh'] else None
    r['apt']=100*a['aptN']/a['hous'] if a['hous'] else None
    r['villa']=100*a['villaN']/a['hous'] if a['hous'] else None
    r['det']=100*a['detN']/a['hous'] if a['hous'] else None
    r['chg']=100*(a['kor']/a['kor21']-1) if a['kor21']>=1000 else None
    bw=np.array([a['b%d'%k] for k in range(5)])
    if bw.sum()>0:
        est=(bw/bw.sum())@fit[g]*100
        r['prot'],r['cath'],r['bud'],r['norel']=[float(x) for x in est[:4]];r['chr']=r['prot']+r['cath']
    r['guprot']=float(guraw[g][0]);r['gucath']=float(guraw[g][1])
    out.append(dict(i=i,n=p['n'],gu=g,osm=p['osm'],m=r,b=bw.tolist()))
json.dump(out,open('/tmp/seoul/areas.json','w'),ensure_ascii=False)
tp=sum(o['m']['pop'] for o in out);print('areas',len(out),'pop',tp,'kor',sum(o['m']['kor'] for o in out))
# checks: re-aggregate dong estimates to gu vs survey gu (15+)
for g in GU[:25]:
    w=[(o['m'].get('chr'),sum(o['b'])) for o in out if o['gu']==g and o['m'].get('chr') is not None]
    e=sum(c*x for c,x in w)/sum(x for c,x in w);print(g,round(e,1),round(guraw[g][0]+guraw[g][1],1),nS[g])
