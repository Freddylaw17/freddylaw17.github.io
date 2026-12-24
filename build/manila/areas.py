# Metro Manila barangays (HDX COD-AB 2025 boundaries) joined to 2020 and 2015 Census populations by barangay (PSA via HDX).
import pyogrio,pandas as pd,openpyxl,json,re,numpy as np
from shapely.geometry import mapping
R='/tmp/mn/raw/';W='/tmp/mn/work/'
g=pyogrio.read_dataframe(R+'phl_admin_boundaries.gdb',layer='phl_admin4');n=g[g['adm1_srcid']=='PH13'].copy().to_crs(4326)
def nk(s): s=re.sub(r'\s+',' ',str(s)).strip().upper();s=re.sub(r'\(POB\.?\)|POBLACION','POB',s);return re.sub(r'[^A-Z0-9]','',s)
CITY=lambda s:re.sub(r'^City of |\s*City$','',s).strip()
n['city']=n['adm3_name'].map(CITY)
# 2020 age file: total, u15, o65
wb=openpyxl.load_workbook(R+'b2020age.xlsx',read_only=True);ws=wb.worksheets[0];it=ws.iter_rows(values_only=True);hd=list(next(it))
iT=hd.index('Total_MF');ages=[i for i,h in enumerate(hd) if h and str(h).endswith('_MF') and h!='Total_MF']
def age(h):
    h=h[:-3];return 0 if h.startswith('Under') else int(re.match(r'\d+',h).group())
A={}
for r in it:
    if not r[0] or 'NATIONAL CAPITAL' not in str(r[0]).upper(): continue
    tot=r[iT] or 0;u15=sum(r[i] or 0 for i in ages if age(hd[i])<15);o65=sum(r[i] or 0 for i in ages if age(hd[i])>=65)
    A[r[5]]=dict(pop=tot,u15=u15,o65=o65,name=r[3],mun=r[2])
print('age rows',len(A),sum(a['pop'] for a in A.values()))
c=pd.read_csv(R+'b2015.csv',dtype=str,encoding='latin1');c=c[c.adm1_code.str.startswith('PH13')]
num=[x for x in c.columns if re.match(r'^[FM]',x) and x not in ('adm1_code',)];P15={r.adm4_code:sum(int(float(r[k] or 0)) for k in num) for _,r in c.iterrows()}
N15={}
for _,r in c.iterrows(): N15.setdefault((r.adm3_code[:6],nk(r.adm4_name)),[]).append(r.adm4_code)
print('2015 total',sum(P15.values()))
def oldkey(src): return src[:4]+src[5:]
byname={}
for k,a in A.items():
    if k.startswith('PH1339'): byname.setdefault(nk(a['name']),[]).append(k)
feats=[];miss=[]
for _,r in n.iterrows():
    src=r['adm4_srcid'];ok_=oldkey(src)
    if src.startswith('PH13039'):
        cand=byname.get(nk(r['adm4_name']),[]);ok_=cand[0] if len(cand)==1 else None
    a=A.get(ok_)
    if not a: miss.append((src,r['adm4_name'],r['city']));continue
    p15=P15.get(ok_)
    feats.append(dict(type='Feature',properties=dict(id=src,n=r['adm4_name'],b=r['city'],old=ok_,km2=float(r['area_sqkm']),pop=a['pop'],u15=100*a['u15']/max(a['pop'],1),o65=100*a['o65']/max(a['pop'],1),p15=p15),geometry=mapping(r.geometry)))
print('features',len(feats),'missing',len(miss),miss[:10],'pop',sum(f['properties']['pop'] for f in feats),'no2015',sum(1 for f in feats if f['properties']['p15'] is None))
json.dump(dict(type='FeatureCollection',features=feats),open(W+'areas.json','w'))
# cities
from shapely.ops import unary_union
BO=[]
for cty,gg in n.groupby('city'):
    BO.append(dict(n=cty,geometry=mapping(unary_union(gg.geometry.buffer(0)))))
json.dump(BO,open(W+'boro.json','w'));print('cities',len(BO))
