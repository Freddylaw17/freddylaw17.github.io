# Auckland Region: 626 Stats NZ statistical area 2 (SA2 2023) areas with 2023 Census measures (totals by topic for
# individuals, households, dwellings), 2018->2023 growth on the same 2023 boundaries, NZDep2023 (SA1 scores, Healthspace / Otago)
# averaged to SA2 weighted by SA1 residents, and the 21 Auckland Council local board areas.
import json,collections,re
from shapely.geometry import shape,mapping
from shapely.validation import make_valid
R='/tmp/akl/raw/';W='/tmp/akl/work/'
G=json.load(open(R+'sa2_akl.geojson'))['features']
I={x['SA22023_V1_00']:x for x in json.load(open(R+'census_individuals.json'))}
Hh={x['SA22023_V1_00']:x for x in json.load(open(R+'census_households.json'))}
Dw={x['SA22023_V1_00']:x for x in json.load(open(R+'census_dwellings.json'))}
DEP=collections.defaultdict(lambda:[0,0,0])
for r in json.load(open(R+'nzdep_sa1.json')):
    p=r['URPopnSA1_2023'] or 0
    if r['NZDep2023_Score'] and p>0:
        d=DEP[r['SA22023_code']];d[0]+=p*r['NZDep2023_Score'];d[1]+=p;d[2]+=p*r['NZDep2023']
def v(t,k):
    x=t.get(k)
    return 0 if x is None or (isinstance(x,(int,float)) and x<0) else x
def pct(a,b): return round(100*a/b,2) if b else None
feats=[];chk=collections.Counter()
for f in G:
    p=f['properties'];c=p['SA22023_V1_00'];x=I[c];h=Hh[c];d=Dw[c]
    pop=v(x,'VAR_1_3');p18=v(x,'VAR_1_2')
    rs=v(x,'VAR_1_415')-v(x,'VAR_1_412')
    eth=v(x,'VAR_1_168');bp=v(x,'VAR_1_99');bp2=v(x,'VAR_1_135');ln=v(x,'VAR_1_213')
    hh=v(h,'VAR_4_189') or v(h,'VAR_4_188');cr=v(h,'VAR_4_57');rent=v(h,'VAR_4_171')
    dt=v(d,'VAR_3_82')+v(d,'VAR_3_83')+v(d,'VAR_3_84')
    m=dict(pop=pop,p18=p18,grow=round(100*(pop-p18)/p18,2) if p18>=50 else None,
      u15=pct(v(x,'VAR_1_80'),v(x,'VAR_1_84')),o65=pct(v(x,'VAR_1_83'),v(x,'VAR_1_84')),
      chr=pct(v(x,'VAR_1_405'),rs),norel=pct(v(x,'VAR_1_403'),rs),isl=pct(v(x,'VAR_1_407'),rs),hin=pct(v(x,'VAR_1_406'),rs),bud=pct(v(x,'VAR_1_404'),rs),
      mrel=pct(v(x,'VAR_1_409'),rs),objrel=pct(v(x,'VAR_1_412'),v(x,'VAR_1_415')),
      eur=pct(v(x,'VAR_1_158'),eth),mao=pct(v(x,'VAR_1_159'),eth),pac=pct(v(x,'VAR_1_160'),eth),asn=pct(v(x,'VAR_1_161'),eth),melaa=pct(v(x,'VAR_1_162'),eth),
      bornab=pct(v(x,'VAR_1_96'),bp),bpac=pct(v(x,'VAR_1_126'),bp2),basia=pct(v(x,'VAR_1_130'),bp2),buk=pct(v(x,'VAR_1_127'),bp2),
      lsam=pct(v(x,'VAR_1_207'),ln),lmao=pct(v(x,'VAR_1_206'),ln),loth=pct(v(x,'VAR_1_209'),ln),
      lnoeng=pct(v(x,'VAR_1_257'),v(x,'VAR_1_261')),
      dep=round(DEP[c][0]/DEP[c][1],1) if DEP[c][1] else None,dec=round(DEP[c][2]/DEP[c][1],1) if DEP[c][1] else None,
      crowd=pct(v(h,'VAR_4_48'),cr-v(h,'VAR_4_55') if cr else 0),
      soc=pct(v(h,'VAR_4_164')+v(h,'VAR_4_165')+v(h,'VAR_4_167'),hh),
      rentp=pct(v(h,'VAR_4_185'),hh),own=pct(v(h,'VAR_4_184')+v(h,'VAR_4_186'),hh),
      nocar=pct(v(h,'VAR_4_136'),v(h,'VAR_4_144') or v(h,'VAR_4_143') or 0),
      rent=v(h,'VAR_4_261') or None,
      joined=pct(v(d,'VAR_3_83'),dt))
    if DEP[c][1] and abs(DEP[c][1]-pop)>0.1*max(pop,50): chk['SA1 residents differ >10% from SA2']+=1
    nm=p['SA22023_V1_00_NAME']
    feats.append(dict(type='Feature',properties=dict(id=c,n=nm,b=p['lb'],res=pop>=1000,m0=m),geometry=json.loads(json.dumps(mapping(make_valid(shape(f['geometry'])).buffer(0))),parse_float=lambda x:round(float(x),5))))
print(chk,len(feats),'pop',sum(f['properties']['m0']['pop'] for f in feats),'2018',sum(f['properties']['m0']['p18'] for f in feats),'>=1000',sum(1 for f in feats if f['properties']['res']))
tot=lambda k:sum(I[f['properties']['id']].get(k) or 0 for f in feats if (I[f['properties']['id']].get(k) or 0)>0)
print('Christian %% of stated (excl. objected) %.1f'%(100*tot('VAR_1_405')/(tot('VAR_1_415')-tot('VAR_1_412'))))
json.dump(dict(type='FeatureCollection',features=feats),open(W+'areas.json','w'),ensure_ascii=False)
