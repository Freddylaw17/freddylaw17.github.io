# assemble D (Korean and English) for seoul/index.html and seoul/en/index.html, plus downloads
import json,re,math,collections,sys
import numpy as np
from shapely.geometry import shape,mapping,Point
sys.path.insert(0,'/tmp/seoul/build');from rr import en_name,rom,cap
W='/tmp/seoul/'
AR=json.load(open(W+'areas.json'))
AC={k:{int(a):v for a,v in json.load(open(W+'access_%s.json'%k)).items()} for k in ('1200','800','1600')}
F=json.load(open(W+'raw/dongs_osm.geojson'))['features']
GU=json.load(open(W+'raw/gu_osm.geojson'))['features']
ADM=json.load(open(W+'raw/osm_adm.json'))['elements']
EN={e['id']:e['tags'].get('name:en') for e in ADM}
GUEN={e['tags'].get('name'):e['tags'].get('name:en') for e in ADM if e['tags'].get('admin_level')=='6'}
CH=json.load(open(W+'churches_final.json'))
def dong_en(a):
    e=EN.get(a['osm'])
    if e and re.match(r'^[A-Za-z0-9 .\'-]+$',e): return e.replace(' Dong','-dong').replace('-Dong','-dong')
    m=re.match(r'^(.*?)(\d*)동$',a['n'])
    return cap(rom(m.group(1)))+(' '+m.group(2) if m.group(2) else '')+'-dong' if m else cap(rom(a['n']))
def gu_en(g): return (GUEN.get(g) or cap(rom(g[:-1]))+'-gu').replace(' District','')
# ---------- church counts per area
cnt=collections.Counter(c['a'] for c in CH if c['la'] is not None and c['a'] is not None)
def r1(v): return None if v is None else round(float(v),2)
rows={}
for a in AR:
    m=a['m'];pop=m['pop'] or 0;ok=pop>=1000;ac=AC['1200'].get(a['i'],{})
    g=lambda k:[r1(m.get(k)),None,ok and m.get(k) is not None]
    rows[a['i']]=dict(pop=[pop,None,pop>0],u15=g('u15'),o65=g('o65'),fgn=g('fgn'),
      chr=g('chr'),prot=g('prot'),cath=g('cath'),norel=g('norel'),bud=g('bud'),guchr=[r1((m['guprot'] or 0)+(m['gucath'] or 0)),None,True],
      basic=g('basic'),alone=g('alone'),one=g('one'),apt=g('apt'),villa=g('villa'),det=g('det'),chg=g('chg'),
      ch=[r1(1e4*cnt.get(a['i'],0)/pop) if pop else None,None,ok],ppc=[r1(ac.get('ppc')),None,ok],beyond=[r1(ac.get('beyond')),None,ok and ac.get('beyond') is not None])
# ---------- Church Presence Gap Index (London method)
E_=[a['i'] for a in AR if (a['m']['pop'] or 0)>=1000];A={a['i']:a['m'] for a in AR}
def pct(vals):
    v=np.array(vals,float);r=np.empty(len(v));o=v.argsort().argsort()
    for val in set(v.tolist()):
        idx=np.where(v==val)[0];r[idx]=o[idx].mean()
    return 100*r/(len(v)-1)
def comps(acckey='1200',need='basic',growth='pop'):
    ac=AC[acckey];MAXP=max(ac[s]['ppc'] for s in E_ if ac.get(s,{}).get('ppc'))
    pp=[ac[s]['ppc'] if ac.get(s,{}).get('ppc') else MAXP*1.5 for s in E_]
    nc=[100-A[s]['chr'] for s in E_]
    if need=='mix': nd=(pct([A[s]['basic'] or 0 for s in E_])+pct([A[s]['one'] or 0 for s in E_])+pct([A[s]['alone'] or 0 for s in E_]))/3
    else: nd=pct([A[s][need] or 0 for s in E_])
    gr=pct([A[s]['chg'] or 0 for s in E_])
    return np.vstack([pct(nc),nd,pct(pp),gr]).T
C=comps();G=C.mean(1);rank=(-G).argsort().argsort()+1
rng=np.random.default_rng(20261222);Wt=rng.dirichlet([1,1,1,1],1000)
R=np.array([(-(C@w)).argsort().argsort()+1 for w in Wt]);lo,hi=np.percentile(R,5,axis=0).astype(int),np.percentile(R,95,axis=0).astype(int)
def spear(a,b): return float(np.corrcoef(np.argsort(np.argsort(a)),np.argsort(np.argsort(b)))[0,1])
N=len(E_);TOPN=round(N*0.15);top=set(np.argsort(-G)[:TOPN])
SENS=[('w800',dict(acckey='800')),('w1600',dict(acckey='1600')),('need_one',dict(need='one')),('need_alone',dict(need='alone')),('need_mix',dict(need='mix'))]
sens={k:[round(spear(G,comps(**kw).mean(1)),3),len(top&set(np.argsort(-comps(**kw).mean(1))[:TOPN]))] for k,kw in SENS}
drop={}
for i,k in enumerate(['nochr','need','ppc','growth']):
    g2=np.delete(C,i,1).mean(1);drop[k]=[round(spear(G,g2),3),len(top&set(np.argsort(-g2)[:TOPN]))]
top5=N//5
for i,s in enumerate(E_):
    rows[s]['gap']=[round(float(G[i]),1),None,True];rows[s]['_gr']=[int(rank[i]),int(lo[i]),int(hi[i]),[round(float(x)) for x in C[i]]]
    rows[s]['_cc']='l' if hi[i]<=top5 else ''
print('ranked',N,'robust',sum(1 for s in E_ if rows[s]['_cc']),'sens',sens,'drop',drop)
# ---------- religion check: dong estimates rebuilt to gu
chk={}
for g in sorted(set(a['gu'] for a in AR)):
    xs=[a for a in AR if a['gu']==g];p=sum(a['m']['pop'] for a in xs)
    chk[g]=[round(sum(a['m']['chr']*a['m']['pop'] for a in xs)/p,1),round((xs[0]['m']['guprot'] or 0)+(xs[0]['m']['gucath'] or 0),1)]
# ---------- features
def gj(g,tol):
    g=g.simplify(tol,preserve_topology=True);return json.loads(json.dumps(mapping(g)),parse_float=lambda x:round(float(x),5))
def feats(lang):
    out=[]
    for a in AR:
        f=F[a['i']];m=rows[a['i']]
        pr=dict(id='D%03d'%a['i'],n=a['n'] if lang=='ko' else dong_en(a),b=a['gu'] if lang=='ko' else gu_en(a['gu']),res=bool(a['m']['pop']>=100),m={k:v for k,v in m.items() if not k.startswith('_')},cc=m.get('_cc',''))
        if lang=='en': pr['nl']=a['n']
        if '_gr' in m: pr['gr']=m['_gr']
        out.append(dict(type='Feature',properties=pr,geometry=gj(shape(f['geometry']),0.00012)))
    return out
def boro(lang):
    out=[]
    for f in GU:
        g=shape(f['geometry']);c=g.representative_point();n=f['properties']['n']
        out.append(dict(type='Feature',properties=dict(n=n if lang=='ko' else gu_en(n),c=[round(c.y,4),round(c.x,4)]),geometry=gj(g,0.0002)))
    return out
# ---------- churches
FAM=[('C','Catholic','천주교','#b23a3a'),('O','Orthodox','정교회','#8a6d1f'),('E','Anglican','성공회','#7d3c98'),('P','Presbyterian','장로교','#0f7c86'),('M','Methodist','감리교','#2e8b57'),('H','Holiness','성결교','#6b8e23'),('T','Pentecostal (Full Gospel, Assemblies of God)','순복음·오순절','#c2185b'),('B','Baptist','침례교','#d2691e'),('L','Lutheran','루터교','#2f6fb0'),('R','Churches of Christ','그리스도의교회','#8d6e63'),('S','Salvation Army','구세군','#5d7a1f'),('A','Seventh-day Adventist','제칠일안식일예수재림교','#5c6bc0'),('I','Other or not stated','기타·교단 미상','#455a64')]
FK={'Catholic':'C','Orthodox':'O','Anglican':'E','Presbyterian':'P','Methodist':'M','Holiness':'H','Pentecostal':'T','Baptist':'B','Lutheran':'L','Churches of Christ':'R','Salvation Army':'S','Seventh-day Adventist':'A'}
SRC={'cath':('천주교 서울대교구 본당 목록','Catholic Archdiocese of Seoul parish list'),'hap':('대한예수교장로회(합동) 교회 주소록','PCK (Hapdong) church directory'),'kmc':('기독교대한감리회 교회 주소록','Korean Methodist Church directory')}
LANGS=[(r'영어|English|잉글리시','English','영어'),(r'중국|중화|華|Chinese','Chinese','중국어'),(r'일본|Japan','Japanese','일본어'),(r'몽골|Mongol','Mongolian','몽골어'),(r'러시아|Russia','Russian','러시아어'),(r'필리핀|Filipin','Filipino','필리핀'),(r'외국인|국제|International|열방','International','외국인·국제'),(r'농아|수어|Deaf','Korean Sign Language','수어(농인)')]
PERS=re.compile(r'gmail|hotmail|yahoo|naver\.com|daum\.net|hanmail|nate\.com|outlook|kakao|instagram\.com/[^/]+/?$',re.I)
def cong(lang):
    out=[];seen=set()
    for c in CH:
        a=AR_BY.get(c['a']);g=FK.get(c['fam'],'I')
        lt=[(e if lang=='en' else k) for rx,e,k in LANGS if re.search(rx,c['n']+' '+(c.get('ne') or ''),re.I)]
        w=(c.get('web') or '').strip()
        if w and not w.startswith('http'): w='http://'+w
        if PERS.search(w): w=''
        nm=c['n'].replace('(준)',' (준본당)').replace('(선교)',' (선교본당)') if lang=='ko' else (c.get('ne') if c.get('ne') and re.match(r'^[ -~]+$',c.get('ne')) else en_name(c['n'],c['fam']))
        fn=[f for f in FAM if f[0]==g][0]
        s=SRC.get(c['src'])
        dn=(s[0] if lang=='ko' else s[1]) if s else ''
        addr=(c.get('addr') or '').replace('@','아파트 ')
        z=re.search(r'\((\d{5})\)',addr);addr=re.sub(r'^\(\d{5}\)\s*','',addr)
        d=dict(id=c['id'],n=nm,g=g,fm=fn[2] if lang=='ko' else fn[1],dn=dn,a=addr,z=z.group(1) if z else '',b=(a['gu'] if lang=='ko' else gu_en(a['gu'])) if a else '',nt=(a['n'] if lang=='ko' else dong_en(a)) if a else '',
               la=round(c['la'],6) if c['la'] is not None else None,lo=round(c['lo'],6) if c['lo'] is not None else None,p=c['p'],w=w,t=('천주교' if g=='C' else '정교회' if g=='O' else '개신교') if lang=='ko' else ('Catholic' if g=='C' else 'Orthodox' if g=='O' else 'Protestant'),
               tb='directory' if c['ti']=='d' else 'name',ti=c['ti'],ev='',lt=lt)
        if lang=='en': d['nl']=c['n']
        if lt: d['lb']='교회 이름에 따름' if lang=='ko' else 'From the church name'
        out.append(d)
    return out
AR_BY={a['i']:a for a in AR}
# ---------- rail
R=list({(e['type'],e['id']):e for e in json.load(open(W+'raw/osm_rail.json'))['elements']+json.load(open(W+'raw/osm_rail2.json'))['elements']+json.load(open(W+'raw/osm_st.json'))['elements']}.values())
LC=[('1호선','Line 1','#0052A4',r'^(서울 지하철 )?1호선$|^경부선$|^경원선$|^경인선$|^장항선$'),('2호선','Line 2','#00A84D',r'2호선|성수지선|신정지선'),('3호선','Line 3','#EF7C1C',r'3호선|일산선'),('4호선','Line 4','#00A5DE',r'4호선|과천선|안산선|진접선'),('5호선','Line 5','#996CAC',r'5호선|하남선|마천지선'),('6호선','Line 6','#CD7C2F',r'6호선'),('7호선','Line 7','#747F00',r'7호선'),('8호선','Line 8','#E6186C',r'8호선|별내선'),('9호선','Line 9','#BDB092',r'9호선'),('우이신설선','Ui LRT','#B0CE18',r'우이신설'),('신림선','Sillim Line','#6789CA',r'신림선'),('경의·중앙선','Gyeongui–Jungang','#77C4A3',r'경의|^중앙선|용산선|수색직결'),('수인·분당선','Suin–Bundang','#F5A200',r'^분당|수인'),('신분당선','Shinbundang','#D4003B',r'신분당'),('공항철도','AREX','#0090D2',r'공항'),('경춘선','Gyeongchun','#0C8E72',r'경춘|망우선'),('GTX-A','GTX-A','#9A6292',r'GTX|수도권광역급행')]
def line_of(n):
    for ko,en,col,rx in LC:
        if n and re.search(rx,n): return ko,en,col
    return None
segs=collections.defaultdict(list)
for e in R:
    if e['type']!='way': continue
    t=e['tags']
    if t.get('service') in('siding','yard','crossover','spur') or t.get('railway') not in('rail','subway','light_rail'): continue
    l=line_of(t.get('name',''))
    if not l: continue
    segs[l].append([[round(p['lon'],5),round(p['lat'],5)] for p in e['geometry'] if p])
def lines(lang): return [dict(n=(k[0] if lang=='ko' else k[1]),c=k[2],g=v) for k,v in segs.items()]
def lines_at(la,lo,lang):
    out=[]
    for k,v in segs.items():
        if any(abs(y-la)<0.0012 and abs(x-lo)<0.0015 for g in v for x,y in g[::1]): out.append(k[0] if lang=='ko' else k[1])
    return out
st=collections.defaultdict(list)
for e in R:
    if e['type']!='node':continue
    t=e['tags']
    if t.get('railway')!='station' and t.get('public_transport')!='station': continue
    if 'lat' not in e: continue
    if not (37.42<e['lat']<37.71 and 126.76<e['lon']<127.19): continue
    nm=re.sub(r'역$','',t.get('name:ko') or t.get('name',''));st[nm].append((e['lat'],e['lon'],t.get('name:en') or ''))
SEOULPOLY=None
from shapely.ops import unary_union
SEOULPOLY=unary_union([shape(f['geometry']) for f in GU]).buffer(0.004)
def stations(lang):
    out=[]
    for nm,pts in st.items():
        la=sum(p[0] for p in pts)/len(pts);lo=sum(p[1] for p in pts)/len(pts)
        if not SEOULPOLY.contains(Point(lo,la)): continue
        ls=lines_at(la,lo,lang);en=next((p[2] for p in pts if p[2]),'') or cap(rom(nm))
        out.append([round(la,5),round(lo,5),nm+('역' if lang=='ko' else '') if lang=='ko' else en+(' ('+nm+')'),', '.join(ls),1 if len(ls)>=2 else 0])
    return out
for lang in('ko','en'):
    fam=[[f[0],f[2] if lang=='ko' else f[1],f[3]] for f in FAM]
    cg=cong(lang);used=set(c['g'] for c in cg);fam=[f for f in fam if f[0] in used]
    D=dict(nta=dict(type='FeatureCollection',features=feats(lang)),boro=boro(lang),fam=fam,cong=cg,lay=dict(lines=lines(lang),st=stations(lang),hs=[],sch=[]),
           gap=dict(n=N,sens=sens,drop=drop,top5=top5,topn=TOPN,chk=chk))
    json.dump(D,open(W+'D_%s.json'%lang,'w'),ensure_ascii=False,separators=(',',':'))
    print(lang,'churches',len(cg),'stations',len(D['lay']['st']),'transfer',sum(s[4] for s in D['lay']['st']),'lines',len(D['lay']['lines']))
print('check gu religion (rebuilt, survey):',list(chk.items())[:6])
import os;print({k:os.path.getsize(W+'D_%s.json'%k) for k in('ko','en')})
