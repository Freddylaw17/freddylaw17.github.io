# Jerusalem census units: Israel CBS 2022 statistical areas (ArcGIS layer Statistical_Areas_2022, SEMEL_YISHUV 3000),
# merged where the 2022 census publishes them together (StatAreaCmb); grouped by CBS quarter (ROVA).
# Residents, wage, cars, degrees, under-20s and majority religion: CBS Census 2022 selected data (data.gov.il datastore).
# Growth 2020-2025 and walking cells: WorldPop R2025A constrained 100 m (ISR + PSE rasters summed: East Jerusalem is in PSE).
import json,numpy as np,rasterio,rasterio.features,collections,pickle,re
from shapely.geometry import mapping,shape,Point
from shapely.ops import unary_union
R='/tmp/jlm/raw/';W='/tmp/jlm/work/'
G={f['properties']['STAT_2022']:(f['properties'],shape(f['geometry']).buffer(0)) for f in json.load(open(R+'jsa_geo.json'))['features']}
REC=[r for r in json.load(open(R+'jsa.json'))['result']['records'] if r['StatArea']]
REL={'יהודים':'Jewish','מוסלמים':'Muslim','נוצרים':'Christian','דרוזים':'Druze'}
used=set();U=[]
for r in REC:
    parts=sorted(set(int(x) for x in (r['StatAreaCmb'] or str(r['StatArea'])).split('+')))
    parts=[p for p in parts if p in G]
    used|=set(parts)
    g=unary_union([G[p][1] for p in parts]).buffer(0)
    f=lambda k:(None if r[k] in (None,'') else float(r[k]))
    U.append(dict(id='a'+str(r['StatArea']),sa=parts,rova=G[parts[0]][0]['ROVA'],g=g,p22=float(r['pop_approx']),rel=REL.get(r['ReligionHeb'],r['ReligionHeb']),
       wage=f('employeesAnnual_medWage'),nocar=f('Vehicle0_pcnt'),deg=f('AcadmCert_pcnt'),young=f('age0_19_pcnt'),old=f('age65_pcnt'),hhsize=f('size_avg'),relig=r['hh_MidatDatiyut']))
for k,(p,g) in G.items():
    if k not in used:
        U.append(dict(id='a'+str(k),sa=[k],rova=p['ROVA'],g=g,p22=0.0,rel='',wage=None,nocar=None,deg=None,young=None,old=None,hhsize=None,relig=''))
print('units',len(U),'with residents',sum(1 for u in U if u['p22']>0),'pop',sum(u['p22'] for u in U))
# names from OpenStreetMap place nodes (suburb > neighbourhood > quarter) inside each unit
o=pickle.load(open(W+'osm.pkl','rb'))
PL=[(Point(lo,la),t) for la,lo,t in o['place'] if t.get('place') in ('suburb','neighbourhood','quarter','village') and (t.get('name:en') or t.get('name')) and t.get('name:en')!='Beit Iksa']
PR={'suburb':0,'neighbourhood':1,'village':1,'quarter':2}
OLD={2511:'Old City, Muslim Quarter',2512:'Old City, Jewish Quarter',2513:'Old City, Armenian Quarter',2514:'Old City, Christian Quarter'}
OLDH={2511:'העיר העתיקה, הרובע המוסלמי',2512:'העיר העתיקה, הרובע היהודי',2513:'העיר העתיקה, הרובע הארמני',2514:'העיר העתיקה, הרובע הנוצרי'}
OLDA={2511:'البلدة القديمة، الحي الإسلامي',2512:'البلدة القديمة، حارة اليهود',2513:'البلدة القديمة، حارة الأرمن',2514:'البلدة القديمة، حارة النصارى'}
for u in U:
    g=u['g'];inside=[(PR[t['place']],-len(t),t) for pt,t in PL if g.contains(pt)]
    inside.sort(key=lambda x:x[:2])
    if not inside:
        c=g.representative_point();pt,t=min(PL,key=lambda x:x[0].distance(c));inside=[(0,0,t)]
    nm=[];nh=[];na=[]
    for _,_,t in inside:
        en=t.get('name:en') or ''
        if not en or en in nm or en.startswith(('Hosh','Haret')): continue
        nm.append(en);nh.append(t.get('name:he') or en);na.append(t.get('name:ar') or '')
        if len(nm)==2: break
    if not nm:
        t=inside[0][2];nm=[t.get('name:en') or t.get('name')];nh=[t.get('name:he') or nm[0]];na=[t.get('name:ar') or '']
    s=u['sa'][0]
    if s in OLD: nm,nh,na=[OLD[s]],[OLDH[s]],[OLDA[s]]
    nm=[x.replace('\u200e','') for x in nm];na=[x.replace('\u200e','') for x in na];nh=[x.replace('\u200e','') for x in nh]
    u['en']=', '.join(nm);u['he']=', '.join(nh);u['ar']='، '.join(x for x in na if x)
c=collections.Counter(u['en'] for u in U)
for u in U:
    if c[u['en']]>1: u['en']+=' (area '+u['id'][1:]+')';u['he']+=' (אזור '+u['id'][1:]+')';u['ar']=(u['ar']+' (منطقة '+u['id'][1:]+')') if u['ar'] else ''
# quarter (ROVA) names: the two most populous unit names
QN={}
for q in sorted(set(u['rova'] for u in U)):
    us=sorted([u for u in U if u['rova']==q],key=lambda u:-u['p22'])
    nm=[];nh=[];na=[]
    for u in us:
        for a,b,cc in zip(re.sub(r' \(area \d+\)','',u['en']).split(', '),re.sub(r' \(אזור \d+\)','',u['he']).split(', '),(re.sub(r' \(منطقة \d+\)','',u['ar']).split('، ') if u['ar'] else [''])*3):
            if a not in nm and not a.startswith('Old City'): nm.append(a);nh.append(b);na.append(cc)
        if len(nm)>=2: break
    if q==25: nm,nh,na=['Old City'],['העיר העתיקה'],['البلدة القديمة']
    if q==26: nm,nh,na=['Ras al-Amud','Silwan'],['ראס אל-עמוד','סילוואן'],['رأس العمود','سلوان']
    if q==19: nm,nh,na=['Gilo'],['גילה'],['جيلو']
    if q==29: nm,nh,na=['Beit Safafa','Sharafat'],['בית צפאפא','שרפאת'],['بيت صفافا','شرفات']
    QN[q]=(', '.join(nm[:2]),', '.join(nh[:2]),'، '.join(x for x in na[:2] if x))
for u in U: u['q']='Quarter %d (%s)'%(u['rova'],QN[u['rova']][0]);u['qn']=QN[u['rova']]
for q in QN: print(q,QN[q][0])
def rasters(y):
    return [rasterio.open(R+'wp%d.tif'%y),rasterio.open(R+'pse%d.tif'%y)]
def zon(y):
    out=[]
    S=rasters(y)
    for u in U:
        t=0
        for src in S:
            win=rasterio.windows.from_bounds(*u['g'].bounds,transform=src.transform).round_offsets().round_lengths()
            a=src.read(1,window=win,boundless=True,fill_value=0).astype(float);a[a<0]=0
            m=rasterio.features.geometry_mask([mapping(u['g'])],a.shape,src.window_transform(win),invert=True)
            t+=float(a[m].sum())
        out.append(t)
    return out
p25=zon(2025);p20=zon(2020)
print('WorldPop 2025',round(sum(p25)),'2020',round(sum(p20)),'census 2022',sum(u['p22'] for u in U))
for u,a,b in zip(U,p25,p20): u['w25']=a;u['w20']=b;u['km2']=u['g'].area*111320*94800/1e6
fc=dict(type='FeatureCollection',features=[dict(type='Feature',properties={k:v for k,v in u.items() if k!='g'},geometry=mapping(u['g'].simplify(0.00003,preserve_topology=True))) for u in U])
json.dump(fc,open(W+'areas.json','w'),ensure_ascii=False)
import random;random.seed(3)
for u in random.sample(U,12): print(u['id'],u['en'],'|',u['he'],'|',u['ar'],'|',u['q'],round(u['p22']),round(u['w25']))
