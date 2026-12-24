# Build area units: 16 City of Geneva sectors + 44 other Geneva communes + 47 Nyon district communes + 117 French communes
import json,glob,shapefile
from shapely.geometry import shape,mapping
from shapely.ops import unary_union,transform
from pyproj import Transformer
T=Transformer.from_crs(2056,4326,always_xy=True).transform
r=shapefile.Reader('/tmp/gva/dl/girec/GEO_GIREC')
comm={};sect={}
for sr in r.shapeRecords():
    rec=sr.record.as_dict(); g=shape(sr.shape.__geo_interface__)
    if not g.is_valid: g=g.buffer(0)
    comm.setdefault(rec['NO_COM_FED'],[]).append(g)
    if rec['NO_COM_FED']==6621: sect.setdefault(rec['SECT_VILLE'],[]).append(g)
U=[]
for k,v in sect.items(): U.append(dict(id='GVA-'+k,kind='sector',country='CH',canton='GE',ofs=6621,name=k,geom=transform(T,unary_union(v))))
for k,v in comm.items():
    if k!=6621: U.append(dict(id='CH-%d'%k,kind='commune',country='CH',canton='GE',ofs=k,name=None,geom=transform(T,unary_union(v))))
ny=json.load(open('/tmp/gva/raw/nyon_communes.json'))
for c,f in ny.items():
    p=f['feature']; U.append(dict(id='CH-%d'%int(c),kind='commune',country='CH',canton='VD',ofs=int(c),name=p['properties']['gemname'],geom=shape(p['geometry'])))
for fn in glob.glob('/tmp/gva/data/fr_*.json'):
    d=json.load(open(fn))
    for f in d['features']:
        p=f['properties']; U.append(dict(id='FR-'+p['code'],kind='commune',country='FR',dep=p['codeDepartement'],insee=p['code'],name=p['nom'],epci=fn.split('_')[1][:-5],popapi=p.get('population'),geom=shape(f['geometry'])))
print(len(U),sum(u['country']=='CH' for u in U))
import pickle; pickle.dump(U,open('/tmp/gva/units.pkl','wb'))
allg=unary_union([u['geom'] for u in U]); print(allg.bounds, allg.area)
# clip Vaud communes (swissBOUNDARIES3D includes their share of the lake) with Lake Geneva from swisstopo VECTOR25 lakes (fetched by identify call, saved in raw/lake_ident.json)
from shapely.geometry import shape as _shape
lk=_shape(json.load(open('/tmp/gva/raw/lake_ident.json'))['results'][0]['geometry'])
lk=lk if lk.is_valid else lk.buffer(0)
pickle.dump(lk,open('/tmp/gva/raw/lake.pkl','wb'))
for u in U:
    if u['country']=='CH' and u.get('canton')=='VD': u['geom']=u['geom'].difference(lk)
pickle.dump(U,open('/tmp/gva/units.pkl','wb'))
