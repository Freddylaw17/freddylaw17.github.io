import json,re,collections,sys,math,unicodedata
sys.path.insert(0,'/tmp/ba/build');from classify import norm
R=json.load(open('/tmp/ba/raw/canc_all.json'))
D={'Buenos Aires','Quilmes','San Isidro','Lomas de Zamora','Morón','Avellaneda Lanús','San Justo','San Martín','Merlo Moreno','San Miguel','Gregorio de Laferrere','Eparquía Ucrania','Eparquía Maronita','Exarcado Melquita','Eparquía Armenia','Zárate Campana','Mercedes - Luján','La Plata'}
R=[r for r in R if r[0] in D]
PRE=r'^(AVENIDA|AV|AVDA|CALLE|GRAL|GENERAL|DR|DOCTOR|PRES|PRESIDENTE|PTE|CNEL|CORONEL|ING|INGENIERO|TTE|TENIENTE|CAP|CAPITAN|COMODORO|ALMIRANTE|ALTE|PJE|PASAJE|BLVD|BOULEVARD|DIAG|DIAGONAL|MONS|MONSENOR|PBRO|FRAY|SAN|SANTA|INTENDENTE|INT|COMANDANTE|CMTE|MAYOR|MARISCAL|SARGENTO|SGTO|ALMTE)\b\.? *'
def ns(s):
    s=norm(s).replace('.',' ');s=re.sub(r'\s+',' ',s).strip()
    for _ in range(3): s=re.sub(PRE,'',s).strip()
    return s
IX=collections.defaultdict(list)
for pc,st,nu,la,lo in json.load(open('/tmp/ba/osm_addr.json')):
    m=re.match(r'\d+',nu or '')
    if not st or not m: continue
    IX[ns(st)].append((int(m.group()),la,lo,(pc or '')[:4]))
K=math.cos(math.radians(-34.65))
def dist(a,b): return math.hypot((a[0]-b[0])*111132,(a[1]-b[1])*111320*K)
out=[];nog=0
for r in R:
    dio,tit,nom,dire,cp,loc,prov,_=r
    m=re.match(r'^(.*?)[\s,]+(\d{1,5})\b',dire or '')
    g=None
    if m:
        st,nu=ns(m.group(1)),int(m.group(2));pc=re.sub(r'\D','',cp or '')[:4]
        c=[x for x in IX.get(st,[]) if abs(x[0]-nu)<=150]
        cpc=[x for x in c if pc and x[3]==pc]
        pool=cpc or c
        if pool:
            best=min(pool,key=lambda x:abs(x[0]-nu))
            if cpc or all(dist((best[1],best[2]),(x[1],x[2]))<3000 for x in pool):
                g=(best[1],best[2],abs(best[0]-nu))
    if not g: nog+=1
    out.append(dict(dio=dio,tit=tit,n=nom,dir=dire,cp=cp,loc=loc,la=g and g[0],lo=g and g[1],dn=g and g[2]))
print(len(R),'geocoded',len(R)-nog)
print(collections.Counter(o['tit'] for o in out))
json.dump(out,open('/tmp/ba/rc_geo.json','w'),ensure_ascii=False)
