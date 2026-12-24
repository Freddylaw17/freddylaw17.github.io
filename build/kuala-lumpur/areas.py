# 52 constituencies of Greater Kuala Lumpur (Selangor state seats in the five Klang Valley districts, KL and Putrajaya
# federal seats) with MyCensus 2020 figures and HIES 2022 income from DOSM Kawasanku; district Christians from Census 2020.
import json,glob,re
from shapely.geometry import shape,mapping
from shapely.ops import unary_union
A=json.load(open('/tmp/kl/raw/adm2.geojson'))
DP=[(f['properties']['shapeName'],shape(f['geometry'])) for f in A['features']]
DN={'Ulu Langat':'Hulu Langat','Kuala Lumpur':'Kuala Lumpur','Petaling':'Petaling','Klang':'Klang','Gombak':'Gombak','Sepang':'Sepang'}
REL=json.load(open('/tmp/kl/work/district_religion.json'))
feats=[]
for fn in sorted(glob.glob('/tmp/kl/kaw/*.json')):
    k=json.load(open(fn));pid=k['params']['id']
    g=shape(k['geojson']['geometry']).buffer(0);c=g.representative_point()
    d=[n for n,s in DP if s.contains(c)][0]
    if pid.startswith('P.125'): d='Putrajaya'
    elif d not in DN: continue
    else: d=DN[d]
    bar={kk:{x['x']:x['y'] for x in v} for kk,v in k['bar']['data'].items()}
    J={kk:(v[0]['tooltip'] if v else None) for kk,v in k['jit'].items()}
    pop=k['population_callout']['total']
    code,name=pid.split(' ',1)
    km2=J.get('total_area')
    feats.append(dict(id=code.replace('.',''),code=code,n=name,b=d,r='W.P. Kuala Lumpur' if code.startswith('P.1') and code!='P.125' else ('W.P. Putrajaya' if code=='P.125' else 'Selangor'),
        geom=g,pop=pop,km2=km2,eth=bar['ethnicity'],nat=bar['nationality'],house=bar['housing'],inc=J.get('income_mean'),pov=J.get('poverty'),gini=J.get('gini'),age=bar['agegroup']))
print(len(feats))
# Christians by district split across its constituencies by residents who are not Bumiputera citizens (estimate)
for f in feats:
    loc=f['nat']['local']/100;f['nb']=f['pop']*(loc*(f['eth']['chinese']+f['eth']['indian']+f['eth']['other'])/100+(1-loc))
by={}
for f in feats: by.setdefault(f['b'],[]).append(f)
RK={'Hulu Langat':'Ulu Langat'}
for d,L in by.items():
    rel=REL[RK.get(d,d)]['rel'];dpop=sum(rel.values());chr_=rel['Christians']
    s=sum(f['pop'] for f in L);snb=sum(f['nb'] for f in L)
    print(d,len(L),'units pop',s,'district census',dpop,'christ %',round(100*chr_/dpop,2))
    for f in L: f['chr']=100*(chr_*(s/dpop))*(f['nb']/snb)/f['pop']
out=[]
for f in feats:
    m0=dict(pop=f['pop'],km2=f['km2'],dens=f['pop']/f['km2'] if f['km2'] else None,bumi=f['eth']['bumi'],chi=f['eth']['chinese'],ind=f['eth']['indian'],oth=f['eth']['other'],
            frn=f['nat']['foreign'],rent=f['house']['rented'],inc=f['inc'],pov=f['pov'],gini=f['gini'],chr=f['chr'],u15=f['age']['child'],o65=f['age']['elderly'])
    out.append(dict(type='Feature',properties=dict(id=f['id'],code=f['code'],n=f['n'],b=f['b'],r=f['r'],res=True,m0=m0),geometry=mapping(f['geom'])))
json.dump(dict(type='FeatureCollection',features=out),open('/tmp/kl/work/areas.json','w'))
BO=[]
for d,L in by.items():
    g=unary_union([f['geom'] for f in L]).simplify(0.0003)
    BO.append(dict(n=d,geometry=mapping(g)))
json.dump(BO,open('/tmp/kl/work/boro.json','w'))
print('total pop',sum(f['pop'] for f in feats))
