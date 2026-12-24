# Final church list: denomination + family, languages/communities named, kelurahan, evidence.
import json,re,collections,sys
sys.path.insert(0,'/mnt/project-files/jakarta-church-map/build')
from denoms import classify,by_list_neighbours,by_run,runs,FAM
from merge_util import clean
DL='/tmp/jkt/dl/';W='/tmp/jkt/work/'
C=json.load(open(W+'cong_raw.json'))
A=json.load(open(W+'areas.json'))['features']
# 1. denomination from each congregation's own names (all sources) or OSM denomination tag
for c in C:
    l,f=classify([c['n']]+c['names'],c['dtag'])
    c['t'],c['g'],c['tb']=l,f,('name' if f!='X' or l!='Independent or not stated' else '')
    if c['tb']=='name' and not any(classify([x])[0]==l for x in [c['n']]+c['names']): c['tb']='tag'
# 2. register entries with no synod in the name: the 2023 register was filled in by church bodies in blocks
d23=[r for r in json.load(open(DL+'data-rumah-ibadah-tahun-2023.json')) if (r['jenis_tempat_ibadah'] or '').startswith('GEREJA')]
d23.sort(key=lambda r:int(r['id']))
cid={}
for c in C:
    for x in c['ids']:
        if x.startswith('d23-'): cid[x[4:]]=c
known={r['id']:(cid[r['id']]['t'],cid[r['id']]['g']) for r in d23 if r['id'] in cid and cid[r['id']]['tb']}
rows=[r for r in d23 if r['id'] in cid]
pred=by_run(rows,known)
for k,v in by_list_neighbours(rows,known).items(): pred.setdefault(k,v)
n_list=0
for rid,(l,f,a,k) in pred.items():
    c=cid[rid]
    if not c['tb']: c['t'],c['g'],c['tb']=l,f,'list';c['tbn']=[a,k];n_list+=1
# 2b. second pass: a register entry with only a place name ("TEBET") whose synod is now known joins a mapped church
#     of the same synod in the same kelurahan whose name shares a word with it
from merge_util import toks
byk=collections.defaultdict(list)
for c in C:
    if c['src']!=['d23'] and 'd23' not in c['src'] and isinstance(c['k'],int): byk[c['k']].append(c)
drop=set();n2=0
for c in C:
    if c['src']!=['d23'] or c['t']=='Independent or not stated': continue
    ks=c['k'] if isinstance(c['k'],list) else [c['k']]
    T=set(clean(c['n']).split())-{'GEREJA','JEMAAT'}
    cand=[x for k in ks if k is not None for x in byk.get(k,[]) if x['t']==c['t'] and T&set(' '.join(clean(y) for y in [x['n']]+x['names']).split())]
    if len(cand)==1:
        x=cand[0];x['src']=sorted(set(x['src'])|{'d23'},key=['osm','sv','d25','bm','d23'].index);x['ids']+=c['ids']
        x['a']=x['a'] or c['a'];x['names']=sorted(set(x['names'])|{c['n']})[:6];drop.add(id(c));n2+=1
        byk[x['k']].remove(x)
C=[c for c in C if id(c) not in drop]
print('second-pass matches',n2)
# 3. communities named in the church name
LANG=[(r'HKBP|HURIA KRISTEN BATAK|\bBATAK\b|GKPS|SIMALUNGUN|GKPA|ANGKOLA|PAKPAK|\bHKI\b|HURIA KRISTEN INDONESIA|GKPI|PUNGUAN','Batak'),(r'KARO|GBKP','Karo'),(r'BNKP|NIHA|\bNIAS\b','Nias'),
      (r'GMIM|MINAHASA|KAWANUA|KGPM|TUMOU TOU','Minahasa'),(r'GMIST|SANGIHE|TALAUD','Sangihe and Talaud'),(r'\bGPM\b|PROTESTAN MALUKU|AMBON','Maluku'),(r'TORAJA','Toraja'),
      (r'GMIT|\bTIMOR\b','Timor'),(r'\bGKJ\b|KRISTEN JAWA\b|\bJAWA\b|GKJW|GITJ','Javanese'),(r'\bGKP\b|PASUNDAN|SUNDA','Sundanese'),(r'MANDARIN|TIONGHOA|\bZHEN\b|HUA REN|CHINESE','Chinese (Mandarin)'),
      (r'KOREA|KOREAN|한인','Korean'),(r'INTERNATIONAL|ENGLISH|EXPATRIAT|EXPAT','English-speaking international'),(r'PAPUA','Papuan'),(r'\bGKE\b|DAYAK|KALIMANTAN','Dayak and Kalimantan'),(r'BATAK KARO','Karo')]
FL={f[0]:f[1] for f in FAM}
out=[];cnt=collections.Counter()
from shapely.geometry import shape,Point
from shapely.strtree import STRtree
P=[shape(f['geometry']).buffer(0) for f in A];T=STRtree(P)
for i,c in enumerate(sorted(C,key=lambda c:clean(c['n']))):
    k=None
    if c['la'] is not None:
        pt=Point(c['lo'],c['la'])
        k=next((int(j) for j in T.query(pt) if P[j].contains(pt)),None)
        if k is None:
            j=min(T.query(pt.buffer(0.01)),key=lambda j:P[j].distance(pt),default=None)
            k=int(j) if j is not None else None
    elif isinstance(c['k'],int): k=c['k']
    pr=A[k]['properties'] if k is not None else None
    allnames=' '.join(clean(x) for x in [c['n']]+c['names'])
    L=sorted({l for p,l in LANG if re.search(p,allnames)})
    if 'Karo' in L and 'Batak' in L: L.remove('Batak')
    srcs=c['src']
    dn='; '.join({'d23':'Jakarta houses of worship register 2023','d25':'Jakarta houses of worship register 2024–25','sv':'Jakarta houses of worship survey','bm':'Jakarta 1:1,000 base map','osm':'OpenStreetMap'}[s] for s in srcs)
    ti='d' if any(s in('d23','d25','sv','bm') for s in srcs) else 's'
    w=c['w'] or ''
    out.append(dict(id='j%d'%i,n=re.sub(r'\s+',' ',c['n']).strip(),g=c['g'],fm=FL[c['g']],t=c['t'],tb=c['tb'] or 'none',tbn=c.get('tbn'),dn=dn,a=c['a'],z='',
        b=pr['b'] if pr else '',r=pr['r'] if pr else '',nt=pr['n'] if pr else '',la=None if c['la'] is None else round(c['la'],6),lo=None if c['lo'] is None else round(c['lo'],6),
        p=c['p'],w=w,ti=ti,ev='osm' if 'osm' in srcs else '',src=srcs,lt=L,L=L,lb='Read from the church\u2019s name',sub='',yr=c.get('yr','')))
    cnt[c['tb'] or 'none']+=1
json.dump(out,open(W+'churches.json','w'),ensure_ascii=False)
fam=collections.Counter(c['g'] for c in out)
unk=sum(1 for c in out if c['t']=='Independent or not stated')
print('churches',len(out),'basis',dict(cnt),'from list neighbours',n_list)
print('families',fam.most_common())
print('independent or not stated',unk,round(100*unk/len(out),1),'%')
print('placed',collections.Counter(c['p'] for c in out))
print('langs',collections.Counter(l for c in out for l in c['lt']).most_common())
