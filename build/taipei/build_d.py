# Assemble the map data D for Taipei + New Taipei (same structure as the Madrid map)
import json,re,collections,numpy as np,os,sys
from shapely import wkt
from shapely.geometry import mapping,Point,LineString
from shapely.ops import unary_union
from shapely.strtree import STRtree
from scipy.stats import spearmanr
A=json.load(open('/tmp/tp/areas.json'));AC=json.load(open('/tmp/tp/access.json'));C=json.load(open('/tmp/tp/churches0.json'))
for a in A: a['g']=wkt.loads(a['geom'])
def pct(vals):
    v=np.array(vals,float);o=v.argsort();r=np.empty(len(v));r[o]=np.arange(len(v))
    for x in set(v.tolist()):
        m=v==x;r[m]=r[m].mean()
    return 100*r/(len(v)-1)
# need = low median income per tax unit; villages without a figure take their district's residents-weighted mean
for a in A:
    a['nf']=''
    if a['med'] is None:
        Q=[x for x in A if x['b']==a['b'] and x['city']==a['city'] and x['med'] is not None];a['medv']=sum(x['med']*x['pop'] for x in Q)/sum(x['pop'] for x in Q);a['nf']='c'
    else: a['medv']=a['med']
R=[a for a in A if a['pop']>=1000]
def parts(walk):
    ppc=[AC[walk][a['id']]['ppc'] if AC[walk][a['id']]['ppc'] is not None else 1e9 for a in R]
    P1=pct([-a['medv'] for a in R]);P2=pct(ppc);P3=pct([a['chg'] if a['chg'] is not None else 0 for a in R])
    return np.vstack([P1,P2,P3]).T
Pm=parts('1200');score=Pm.mean(1)
def ranks(s): o=(-s).argsort(kind='stable');r=np.empty(len(s),int);r[o]=np.arange(1,len(s)+1);return r
rk=ranks(score);n=len(R);K=round(0.15*n);top5=n/5
rng=np.random.default_rng(20261223);Wt=rng.dirichlet([1,1,1],1000)
RR=np.array([ranks(Pm@w) for w in Wt]);lo=np.percentile(RR,5,axis=0).round().astype(int);hi=np.percentile(RR,95,axis=0).round().astype(int);robust=(RR<=top5).mean(0)>=0.95
def cmp(s2): r2=ranks(s2);return [round(float(spearmanr(score,s2)[0]),3),int(len(set(np.where(rk<=K)[0])&set(np.where(r2<=K)[0])))]
sens={'Walk limit 10 minutes (800 m)':cmp(parts('800').mean(1)),'Walk limit 20 minutes (1,600 m)':cmp(parts('1600').mean(1))}
drop={'Without need':cmp(Pm[:,[1,2]].mean(1)),'Without residents per church':cmp(Pm[:,[0,2]].mean(1)),'Without growth':cmp(Pm[:,[0,1]].mean(1))}
GR={a['id']:i for i,a in enumerate(R)};print('ranked',n,'K',K,'robust',int(robust.sum()),sens,drop)
G=[a['g'] for a in A];TR=STRtree(G)
def unit(la,lo):
    p=Point(lo,la);c=TR.query(p,predicate='within')
    if len(c): return A[c[0]]['id']
    return A[int(TR.nearest(p))]['id']
AI={a['id']:a for a in A}
pts=collections.Counter()
for c in C:
    c['u']=unit(c['la'],c['lo']);pts[c['u']]+=1
def r2(x,d=2): return None if x is None else round(float(x),d)
def en_name(a): return f"{a['en']} ({a['name']})"
NT=[]
for a in A:
    i=a['id'];ac=AC['1200'][i]
    m={'pop':[int(a['pop']),None,1],'chg':[r2(a['chg']),None,1],'u15':[r2(a['u15']),None,1],'o65':[r2(a['o65']),None,1],
       'med':[int(round(a['medv']*1000)) if a['medv'] else None,None,1]+(['c'] if a['nf'] else []),'q1':[int(round(a['q1']*1000)) if a['q1'] else None,None,1],
       'hhs':[r2(a['pop']/a['hh']) if a['hh'] else None,None,1],
       'ch':[r2(1e4*pts[i]/a['pop']) if a['pop']>=100 else None,None,1],
       'ppc':[r2(ac['ppc'],0),None,1],'beyond':[r2(ac['beyond'],1),None,1],'gap':[None,None,1]}
    cityen='Taipei City' if a['city']=='臺北市' else 'New Taipei City'
    p=dict(id=i,n=en_name(a),nz=a['name'],b=a['ben'],bz=a['b'],r=cityen,rz=a['city'],cm=a['ben'],cy='TW',res=a['pop']>=100,m=m,cc='')
    if i in GR:
        j=GR[i];m['gap'][0]=r2(score[j],1);p['gr']=[int(rk[j]),int(lo[j]),int(hi[j]),[int(round(x)) for x in Pm[j]]];p['cc']='l' if robust[j] else ''
    NT.append({'type':'Feature','properties':p,'geometry':mapping(a['g'].simplify(0.0001,preserve_topology=True))})
def rnd(o):
    if isinstance(o,float): return round(o,5)
    if isinstance(o,(list,tuple)): return [rnd(x) for x in o]
    if isinstance(o,dict): return {k:rnd(v) for k,v in o.items()}
    return o
for f in NT: f['geometry']=rnd(json.loads(json.dumps(f['geometry'])))
BO=[]
for (city,b),grp in sorted(collections.defaultdict(list,{}).items()): pass
groups=collections.OrderedDict()
for a in sorted(A,key=lambda a:a['dcode']): groups.setdefault((a['city'],a['b']),[]).append(a)
for (city,b),grp in groups.items():
    g=unary_union([a['g'] for a in grp]).buffer(0.0002).buffer(-0.0002).simplify(0.0003,preserve_topology=True);c=g.representative_point()
    BO.append({'type':'Feature','properties':{'n':grp[0]['ben'],'nz':b,'r':'Taipei City' if city=='臺北市' else 'New Taipei City','c':[round(c.y,4),round(c.x,4)]},'geometry':rnd(json.loads(json.dumps(mapping(g))))})
AREA=unary_union(G)
FAM=[('C','Catholic','天主教','#b23a3a'),('O','Orthodox','東正教','#8a6d1f'),('E','Anglican (Episcopal)','聖公會','#7d3c98'),
('P','Presbyterian Church in Taiwan','台灣基督長老教會','#1f5f8b'),('R','Other Presbyterian and Reformed','其他長老會及改革宗','#4f86b5'),('L','Lutheran','信義會','#2f6fb0'),
('W','Methodist and Holiness','衛理、循理及聖潔宗','#a05a2c'),('B','Baptist','浸信會','#d2691e'),('Q','Friends (Quaker)','貴格會','#8d6e63'),('N','Mennonite','門諾會','#6d4c41'),
('H','Christian assemblies (Brethren tradition)','基督徒聚會處（禮拜堂）','#0f7c86'),('G','Bread of Life churches','靈糧堂','#2e8b57'),('K','Other evangelical denominations','其他福音派宗派','#3f9b6e'),
('T','Pentecostal and charismatic','五旬節及靈恩派','#c2185b'),('V','Other church networks','其他教會網絡','#7b8f3a'),('I','International and foreign-language churches','國際及外語教會','#5c6bc0'),
('S','Salvation Army','救世軍','#e0a020'),('A','Seventh-day Adventist','基督復臨安息日會','#5d7a1f'),('U','Independent or not yet identified','獨立教會或尚未辨識','#6b7f8a')]
used={c['g'] for c in C};FAM=[f for f in FAM if f[0] in used]
FE={f[0]:f[1] for f in FAM};FZ={f[0]:f[2] for f in FAM}
TRAD={'C':'Catholic','O':'Orthodox'};TRADZ={'Catholic':'天主教','Orthodox':'東正教','Protestant':'基督新教'}
SRC={'ow':'Chinese Church Directory (CCNDA)','gc':'GCatholic, Archdiocese of Taipei churches','tpe':'Taipei City registered religious bodies','tpf':'Taipei City church foundations','ntf':'New Taipei City church foundations'}
SRCZ={'ow':'華人教會名錄（中華基督教網路發展協會）','gc':'GCatholic 天主教台北總教區堂區','tpe':'臺北市已立案宗教團體','tpf':'臺北市財團法人教會','ntf':'新北市教會資料（財團法人）'}
ORDER=['ow','gc','tpe','tpf','ntf']
LANG=[(r'English|International|國際|英語','English'),(r'韓|Korean','Korean'),(r'日語|日本|Japanese','Japanese'),(r'印尼|Indonesia','Indonesian'),(r'菲律賓|Filipino|Tagalog','Filipino'),(r'越南|Vietnam','Vietnamese'),(r'泰友|泰國|泰語|Thai','Thai'),
 (r'台語|臺語|閩南','Taiwanese Hokkien'),(r'客家|崇真|Hakka','Hakka'),(r'原住民|阿美|泰雅|太魯閣|布農|排灣|魯凱|(?<!台)泰中|阿美中會','Indigenous (Amis, Atayal and others)'),(r'聾|手語','Sign language'),(r'緬甸|Myanmar','Burmese')]
CO=[];GEN=re.compile(r'^(教會|基督教會|天主堂)$')
for k,c in enumerate(sorted(C,key=lambda c:(c['u'],c['n']))):
    a=AI[c['u']];n=c['n']
    d=[s for s in ORDER if s in c['src']]
    lt=sorted({l for p,l in LANG if re.search(p,c['n']+' '+c.get('nick',''),re.I)})
    ev='name'
    if c.get('gev')=='web': ev='website'
    elif c['g'] in ('C',) and 'gc' in c['src']: ev='list'
    elif c['g']=='U': ev=''
    CO.append(dict(id='T%04d'%(k+1),n=n,g=c['g'],fm=FE[c['g']],ff=FZ[c['g']],dn=' · '.join(SRC[s] for s in d),dnf=' · '.join(SRCZ[s] for s in d),a=c.get('addr',''),z='',
        b=a['ben'],bz=a['b'],cm=a['ben'],nt=en_name(a),ntz=a['name'],ni=a['id'],r='Taipei City' if a['city']=='臺北市' else 'New Taipei City',
        la=round(c['la'],6),lo=round(c['lo'],6),p=c['p'],w=c.get('w','') if (c.get('w','') or '').startswith('http') else '',t=TRAD.get(c['g'],'Protestant'),tb='directory' if d else 'name',ti='d' if d else 's',ev=ev,lt=lt,
        lb='Inferred from the church’s name',ch=0,osm=c.get('osm',''),bld='',fed=c.get('net') or '',fedz=c.get('netzh') or ''))
print(len(CO),collections.Counter(c['ti'] for c in CO),collections.Counter(c['g'] for c in CO).most_common())
routes=json.load(open('/tmp/tp/raw/osm_routes.json'))['elements'];AB=AREA.buffer(0.01)
lines=[]
for kinds,col,lab,mk,flt in ((('train',),'#3d3d3d','Taiwan Railway and High Speed Rail','RAIL',None),(('subway','monorail'),'#1f5fbf','Taipei Metro, New Taipei Metro and Taoyuan Airport MRT','METRO',None),(('light_rail','tram'),'#0a7d3c','Light rail (Danhai, Ankeng)','TRAM',None)):
    segs=set()
    for r in routes:
        if r['tags'].get('route') not in kinds: continue
        for m in r.get('members',[]):
            if m['type']=='way' and m.get('geometry') and m.get('role','') in ('','forward','backward','main'):
                s=[(round(p['lon'],5),round(p['lat'],5)) for p in m['geometry']]
                if len(s)>1 and AB.intersects(LineString(s)): segs.add(json.dumps([[y,x] for x,y in s]))
    lines.append({'n':lab,'c':col,'m':mk,'g':[json.loads(s) for s in segs]})
print([(l['n'],len(l['g'])) for l in lines])
st=[];seen=set()
for e in json.load(open('/tmp/tp/raw/osm_st.json'))['elements']:
    t=e['tags'];nm=t.get('name:en') or t.get('name');nz=t.get('name')
    if not nm or not AREA.buffer(0.004).contains(Point(e['lon'],e['lat'])): continue
    s=t.get('station') or ''
    typ='Tram' if s in('light_rail','tram') else ('Metro' if s in ('subway','monorail') else 'Train')
    key=(nz,typ)
    if key in seen: continue
    seen.add(key);st.append([round(e['lat'],5),round(e['lon'],5),nm if nm==nz else f"{nm} ({nz})",typ,0 if typ=='Tram' else 1])
print('stations',len(st),collections.Counter(x[3] for x in st))
LEFT=collections.Counter(w for n,w in json.load(open('/tmp/tp/left_out.json')) if 'not Christian' not in w)
D=dict(left=dict(LEFT),nta={'type':'FeatureCollection','features':NT},boro=BO,fam=[[f[0],f[1],f[3]] for f in FAM],famfr=[[f[0],f[2],f[3]] for f in FAM],cong=CO,lay=dict(lines=lines,st=st,hs=[],sch=[]),gap=dict(n=n,k=K,sens=sens,drop=drop))
os.makedirs('/tmp/tp/out',exist_ok=True)
json.dump(D,open('/tmp/tp/out/D.json','w'),ensure_ascii=False,separators=(',',':'))
print('D',os.path.getsize('/tmp/tp/out/D.json')//1024,'KB')
for f in sorted([f for f in NT if 'gr' in f['properties']],key=lambda f:f['properties']['gr'][0])[:15]:
    p=f['properties'];print(p['gr'],p['n'],p['b'],p['m']['pop'][0],p['m']['med'][0],p['m']['ppc'][0],p['m']['chg'][0],p['cc'])
tp=sum(a['pop'] for a in A);print('pop',tp,'churches/10k',round(1e4*len(CO)/tp,2))
