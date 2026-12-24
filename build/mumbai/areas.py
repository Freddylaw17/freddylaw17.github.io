# 227 BMC electoral wards (2017 delimitation, Census 2011 population) + 24 administrative wards; slum-cluster land share; locality names from OSM.
import json,pickle,re,collections
from shapely.geometry import shape,mapping,Point
from shapely.ops import unary_union
from shapely.strtree import STRtree
R='/tmp/mum/raw/Municipal_Spatial_Data-master/Mumbai/'
E=json.load(open(R+'bmc_electoral_wards_2017'))['features']
AW=json.load(open(R+'BMC_Wards.geojson'))['features']
SL=[shape(f['geometry']).buffer(0) for f in json.load(open(R+'slumClusters.geojson'))['features']]
slum=unary_union(SL);print('slum clusters',len(SL))
o=pickle.load(open('/tmp/mum/work/osm.pkl','rb'))
AWN={'A':'Colaba, Fort','B':'Dongri, Sandhurst Road','C':'Marine Lines, Bhuleshwar','D':'Grant Road, Malabar Hill','E':'Byculla','F/S':'Parel','F/N':'Matunga, Sion','G/S':'Worli, Prabhadevi','G/N':'Dadar, Mahim, Dharavi','H/E':'Bandra East, Santacruz East','H/W':'Bandra West, Khar West','K/E':'Andheri East','K/W':'Andheri West','P/S':'Goregaon','P/N':'Malad','R/S':'Kandivali','R/C':'Borivali','R/N':'Dahisar','L':'Kurla','M/E':'Govandi, Mankhurd','M/W':'Chembur','N':'Ghatkopar','S':'Bhandup, Vikhroli, Powai','T':'Mulund'}
CITY={'A','B','C','D','E','F/S','F/N','G/S','G/N'}
def code(w): return w.replace(' - North','/N').replace(' - South','/S').replace(' - East','/E').replace(' - West','/W').replace(' - Central','/C')
SUB=[(Point(lo,la),t['name'],t.get('place')) for la,lo,t in o['place'] if t.get('place') in ('suburb','neighbourhood','quarter','village','locality')]
feats=[];used=collections.Counter()
for f in E:
    p=f['properties'];g=shape(f['geometry']).buffer(0);c=code(p['WARD'])
    km2=g.area*110.95*105.2
    sl=g.intersection(slum).area/g.area*100 if g.area else 0
    inside=[s for s in SUB if g.contains(s[0])]
    cen=g.representative_point()
    pick=None
    for kind in (('suburb',),('neighbourhood','quarter'),('village','locality')):
        cand=[s for s in inside if s[2] in kind]
        if cand: pick=min(cand,key=lambda s:s[0].distance(cen));break
    if not pick: pick=min(SUB,key=lambda s:s[0].distance(cen))
    loc=pick[1]
    no=p['PRABHAG_NO'];pop=p['POPULATION']
    feats.append(dict(type='Feature',geometry=mapping(g),properties=dict(id=str(no),n=f'Ward {no}, {loc}',loc=loc,b=f'{c} ({AWN[c]})',bc=c,r='Mumbai City district' if c in CITY else 'Mumbai Suburban district',res=pop>=1000,
        m0=dict(pop=pop,dens=pop/km2 if km2 else None,sc=100*p['SC_POP']/pop,st=100*p['ST_POP']/pop,slum=sl,km2=km2))))
feats.sort(key=lambda f:int(f['properties']['id']))
BO=[]
for f in AW:
    c=f['properties']['name'];g=shape(f['geometry']).buffer(0);ct=g.representative_point()
    BO.append(dict(type='Feature',properties=dict(n=f'{c} ({AWN[c]})',c=[round(ct.y,4),round(ct.x,4)]),geometry=mapping(g.simplify(0.0002))))
json.dump(dict(type='FeatureCollection',features=feats),open('/tmp/mum/work/areas.json','w'))
json.dump(BO,open('/tmp/mum/work/boro.json','w'))
print(len(feats),sum(f['properties']['m0']['pop'] for f in feats))
for f in feats[:12]+feats[100:110]: p=f['properties'];print(p['n'],'|',p['b'],round(p['m0']['slum'],1),round(p['m0']['km2'],2),p['m0']['pop'])
print(collections.Counter(f['properties']['loc'] for f in feats).most_common(8))
