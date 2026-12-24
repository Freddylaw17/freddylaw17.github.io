import json,re,collections,numpy as np
from shapely import wkt
from shapely.geometry import mapping,Point,LineString
from shapely.ops import unary_union
from scipy.stats import spearmanr
from shapely.strtree import STRtree
O='/tmp/mil/'
A=json.load(open(O+'areas.json'));AC=json.load(open(O+'access.json'));C=json.load(open(O+'churches0.json'))
FIXN={"Parco Bosco in citta'":'Parco Bosco in Città',"Monlue' - Ponte Lambro":'Monluè - Ponte Lambro',"Citta' studi":'Città Studi','Pta Romana':'Porta Romana','Giardini P.ta Venezia':'Giardini Porta Venezia','Magenta - S.Vittore':'Magenta - San Vittore','Niguarda - Ca’ Granda - Prato Centenaro - Q.re Fulvio Testi':"Niguarda - Ca' Granda - Prato Centenaro - Q.re Fulvio Testi"}
for a in A: a['g']=wkt.loads(a['geom']);a['name']=FIXN.get(a['name'],a['name'])
def pct(vals):
    v=np.array(vals,float);o=v.argsort();r=np.empty(len(v));r[o]=np.arange(len(v))
    for x in set(v.tolist()):
        m=v==x;r[m]=r[m].mean()
    return 100*r/(len(v)-1)
# income missing (new district): Municipio average weighted by residents
for a in A:
    a['nf']=''
    if a['inc'] is None:
        Q=[x for x in A if x['b']==a['b'] and x['inc'] is not None];a['inc']=sum(x['inc']*x['pop'] for x in Q)/sum(x['pop'] for x in Q);a['nf']='c'
        a['need']=sum(x['need']*x['pop'] for x in Q)/sum(x['pop'] for x in Q)
R=[a for a in A if a['pop']>=1000]
chmax=max(a['chg'] for a in R if a['chg'] is not None)
def parts(walk):
    ppc=[AC[walk][a['id']]['ppc'] if AC[walk][a['id']]['ppc'] is not None else 1e9 for a in R]
    P1=pct([-a['inc'] for a in R]);P2=pct(ppc);P3=pct([a['chg'] if a['chg'] is not None else chmax for a in R])
    return np.vstack([P1,P2,P3]).T
Pm=parts('1200');score=Pm.mean(1)
def ranks(s): o=(-s).argsort(kind='stable');r=np.empty(len(s),int);r[o]=np.arange(1,len(s)+1);return r
rk=ranks(score);n=len(R);K=round(0.15*n);top5=n/5
rng=np.random.default_rng(20261223);Wt=rng.dirichlet([1,1,1],1000)
RR=np.array([ranks(Pm@w) for w in Wt]);lo=np.percentile(RR,5,axis=0).round().astype(int);hi=np.percentile(RR,95,axis=0).round().astype(int);robust=(RR<=top5).mean(0)>=0.95
def cmp(s2): r2=ranks(s2);return [round(float(spearmanr(score,s2)[0]),3),int(len(set(np.where(rk<=K)[0])&set(np.where(r2<=K)[0])))]
sens={'Walk limit 10 minutes (800 m)':cmp(parts('800').mean(1)),'Walk limit 20 minutes (1,600 m)':cmp(parts('1600').mean(1))}
drop={'Without need':cmp(Pm[:,[1,2]].mean(1)),'Without residents per church':cmp(Pm[:,[0,2]].mean(1)),'Without growth':cmp(Pm[:,[0,1]].mean(1))}
GR={a['id']:i for i,a in enumerate(R)};print('ranked',n,'K',K,'robust',robust.sum(),sens,drop)
G=[a['g'] for a in A];TR=STRtree(G)
def unit(la,lo):
    p=Point(lo,la);c=TR.query(p,predicate='within')
    if len(c): return A[c[0]]['id']
    return A[int(TR.nearest(p))]['id']
pts=collections.Counter()
for c in C:
    c['u']=unit(c['la'],c['lo']);pts[c['u']]+=1
def r2(x,d=2): return None if x is None else round(float(x),d)
NT=[]
for a in A:
    i=a['id'];ac=AC['1200'][i]
    m={'pop':[int(a['pop']),None,1],'chg':[r2(a['chg']),None,1],'u15':[r2(a['u15']),None,1],'o65':[r2(a['o65']),None,1],
       'etr':[r2(a['abroad']),None,1],'sa':[r2(a['need'],1),None,1]+(['c'] if a['nf'] else []),'pov':[r2(a['one'],1),None,1],
       'med':[int(round(a['inc'])),None,1]+(['c'] if a['nf'] else []),'ch':[r2(1e4*pts[i]/a['pop']) if a['pop']>=100 else None,None,1],
       'ppc':[r2(ac['ppc'],0),None,1],'beyond':[r2(ac['beyond'],1),None,1],'gap':[None,None,1]}
    p=dict(id=i,n=a['name'],b=a['b'],r='Milano',cm='Milano',cy='IT',res=a['pop']>=100,m=m,cc='')
    if i in GR:
        j=GR[i];m['gap'][0]=r2(score[j],1);p['gr']=[int(rk[j]),int(lo[j]),int(hi[j]),[int(round(x)) for x in Pm[j]]];p['cc']='l' if robust[j] else ''
    NT.append({'type':'Feature','properties':p,'geometry':json.loads(json.dumps(mapping(a['g'].simplify(0.00006,preserve_topology=True))))})
def rnd(o):
    if isinstance(o,float): return round(o,5)
    if isinstance(o,(list,tuple)): return [rnd(x) for x in o]
    if isinstance(o,dict): return {k:rnd(v) for k,v in o.items()}
    return o
for f in NT: f['geometry']=rnd(f['geometry'])
BO=[]
for b in sorted({a['b'] for a in A},key=lambda b:int(b.split()[-1])):
    g=unary_union([a['g'] for a in A if a['b']==b]).buffer(0.0002).buffer(-0.0002).simplify(0.0002,preserve_topology=True);c=g.representative_point()
    BO.append({'type':'Feature','properties':{'n':b,'c':[round(c.y,4),round(c.x,4)]},'geometry':rnd(json.loads(json.dumps(mapping(g))))})
AREA=unary_union(G)
FAM=[('C','Catholic (Ambrosian and Roman rite)','Cattolica (rito ambrosiano e romano)','#b23a3a'),('O','Orthodox and Eastern','Ortodossa e orientale','#8a6d1f'),('E','Anglican','Anglicana','#7d3c98'),
('L','Lutheran (incl. Church of Sweden)','Luterana (incl. Chiesa di Svezia)','#2f6fb0'),('R','Waldensian, Reformed and Presbyterian','Valdese, riformata e presbiteriana','#1f5f8b'),('W','Methodist','Metodista','#a05a2c'),
('B','Baptist','Battista','#d2691e'),('H','Churches of Christ','Chiese di Cristo','#0f7c86'),('F','Evangelical networks and interdenominational','Reti evangeliche e interdenominazionali','#2e8b57'),
('T','Pentecostal and charismatic','Pentecostale e carismatica','#c2185b'),('S','Salvation Army','Esercito della Salvezza','#e0a020'),('A','Adventist','Avventista','#5d7a1f'),
('V','Evangelical, network not identified','Evangelica, rete non identificata','#6b7f8a'),('I','Not yet identified','Non ancora identificata','#455a64')]
used={c['g'] for c in C};FAM=[f for f in FAM if f[0] in used]
FE={f[0]:f[1] for f in FAM};FF={f[0]:f[2] for f in FAM}
TRAD={'C':'Catholic','O':'Orthodox'}
SRC={'arch':'Archdiocese of Milan, church list (mass-times directory)','albo':'City of Milan, register of religious associations and organisations','cccm':'Council of Christian Churches of Milan, member churches','adi':'Assemblies of God in Italy (ADI), church finder','valdese':'Waldensian Church, local churches in Milan'}
SRCN={'arch':'Arcidiocesi di Milano, elenco delle chiese (orari delle messe)','albo':'Comune di Milano, Albo delle associazioni e organizzazioni religiose','cccm':'Consiglio delle Chiese Cristiane di Milano, chiese membro','adi':'Assemblee di Dio in Italia (ADI), elenco delle chiese','valdese':'Chiesa Valdese, chiese locali di Milano'}
ORDER=['arch','albo','cccm','adi','valdese']
LANG=[(r'\bcines|chinese','Chinese'),(r'corean|korean|hanmaum|chanyang','Korean'),(r'romen|romanian','Romanian'),(r'filippin|filipin','Filipino'),(r'luterana e riformata|protestante in milano','German'),
 (r'svezia|svenska','Swedish'),(r'anglican|baptist church|international|gospel church|new body|slalom|bethany|landmark','English'),(r'russ','Russian'),(r'greca|ellenic','Greek'),(r'copt','Coptic'),(r'eritre','Eritrean'),(r'etiop','Ethiopian'),(r'armen','Armenian')]
ARCHK={'chiesa parrocchiale':'parish church','basilica parrocchiale':'parish church (basilica)','santuario parrocchiale':'parish church (shrine)','chiesa cattedrale':'cathedral','chiesa sussidiaria':'church served by a parish (chiesa sussidiaria)','chiesa rettoria':'rectory church','chiesa rettoriale':'rectory church','chiesa santuario':'shrine','chiesa conventuale':'convent church','chiesa periferica':'outlying church of a parish'}
ARCHKI={'chiesa parrocchiale':'chiesa parrocchiale','basilica parrocchiale':'basilica parrocchiale','santuario parrocchiale':'santuario parrocchiale','chiesa cattedrale':'cattedrale','chiesa sussidiaria':'chiesa sussidiaria','chiesa rettoria':'chiesa rettoria','chiesa rettoriale':'chiesa rettoria','chiesa santuario':'santuario','chiesa conventuale':'chiesa conventuale','chiesa periferica':'chiesa periferica'}
EVN={'ADI':'Assemblies of God in Italy (ADI)'}
CO=[];AN={a['id']:a for a in A}
for k,c in enumerate(sorted(C,key=lambda c:(c['n'].lower(),c['u'] or ''))):
    nm=AN[c['u']]
    d=[s for s in ORDER if s in c['src']]
    lt=sorted({l for p,l in LANG if re.search(p,c['n'],re.I)})
    w=c['w'] or ''
    if w and not w.startswith('http'): w='https://'+w
    a=re.sub(r'\s+',' ',c.get('addr','')).strip(' ,')
    fed='Assemblies of God in Italy (ADI)' if 'adi' in c['src'] or re.search(r'assemblee di dio|\bADI\b',c['n']) else ''
    CO.append(dict(id='MI%03d'%(k+1),n=c['n'],g=c['g'],fm=FE[c['g']],ff=FF[c['g']],dn=' · '.join(SRC[s] for s in d),dnf=' · '.join(SRCN[s] for s in d),a=a,z='',b=nm['b'],cm=nm['b'],nt=nm['name'],ni=c['u'],
        la=round(c['la'],6),lo=round(c['lo'],6),p=c['p'],w=w,t=TRAD.get(c['g'],'Protestant and other'),tb='directory' if d else 'name',ti='d' if d else 's',ev=c.get('gev',''),lt=lt,
        lb='Inferred from the church’s name',ch=0,osm=c.get('osm',''),bld='',fed=fed,k=ARCHK.get(c.get('kind',''),''),ki=ARCHKI.get(c.get('kind',''),'')))
print(len(CO),collections.Counter(c['ti'] for c in CO),collections.Counter(c['g'] for c in CO),collections.Counter(c['p'] for c in CO))
routes=json.load(open(O+'osm_routes.json'));AB=AREA.buffer(0.01)
lines=[]
for kinds,col,lab,mk,nets in ((('train',),'#3d3d3d','Suburban (S) and regional train lines','RAIL',('SFR','STIBM','Trenitalia','RFI')),(('subway',),'#1f5fbf','Metro lines (M1–M5)','METRO',None),(('tram','light_rail'),'#0a7d3c','Tram lines','TRAM',None)):
    segs=set()
    for r in routes:
        if r['route'] in kinds and (nets is None or r.get('network') in nets):
            for s in r['segs']:
                if len(s)>1 and AB.intersects(LineString(s)): segs.add(json.dumps(s))
    lines.append({'n':lab,'c':col,'m':mk,'g':[json.loads(s) for s in segs]})
print([(l['n'],len(l['g'])) for l in lines])
st=[];seen=set()
for s in json.load(open(O+'osm_stations.json')):
    la,lo,nm_,rw,stn=s[0],s[1],s[2],s[3],s[4]
    if not nm_ or not AREA.buffer(0.004).contains(Point(lo,la)): continue
    if rw=='tram_stop': typ='Tram'
    elif stn=='subway' or s[7]=='yes': typ='Metro'
    elif rw in ('station','halt'): typ='Train'
    else: continue
    key=(nm_,typ)
    if key in seen: continue
    seen.add(key);st.append([round(la,5),round(lo,5),nm_,typ,0 if typ=='Tram' else 1])
print('stations',len(st),collections.Counter(x[3] for x in st))
D=dict(nta={'type':'FeatureCollection','features':NT},boro=BO,fam=[[f[0],f[1],f[3]] for f in FAM],famfr=[[f[0],f[2],f[3]] for f in FAM],cong=CO,lay=dict(lines=lines,st=st,hs=[],sch=[]),gap=dict(n=n,k=K,sens=sens,drop=drop))
json.dump(D,open(O+'out/D.json','w'),ensure_ascii=False,separators=(',',':'))
import os;print('D',os.path.getsize(O+'out/D.json')//1024,'KB')
for f in sorted([f for f in NT if 'gr' in f['properties']],key=lambda f:f['properties']['gr'][0])[:15]:
    p=f['properties'];print(p['gr'],p['n'],p['b'],p['m']['pop'][0],p['m']['med'][0],p['m']['ppc'][0],p['m']['chg'][0],p['cc'])
tp=sum(a['pop'] for a in A);print('pop',tp,'churches/10k',round(1e4*len(CO)/tp,2))
