# final area units: municipalities, with the five largest cities split into city districts (OSM admin boundaries)
import json,geopandas as gpd,pandas as pd
from shapely import wkb
from shapely.ops import unary_union
A=json.load(open('/tmp/fr/osm_admin.json'))
g=gpd.read_file('/tmp/fr/gem.gpkg').to_crs(4326)
k=gpd.read_file('/tmp/fr/krs.gpkg').to_crs(4326)
hanau='06415000'
SPLIT={'06412000':'10','06414000':'9','07315000':'9','06411000':'9','06413000':'10',hanau:'10'}
geo=[(t,wkb.loads(w,hex=True)) for t,w in A if t.get('admin_level') in ('9','10')]
rows=[]
for _,r in g.iterrows():
    G=r.geometry
    if r.AGS in SPLIT:
        subs=[(t,s.intersection(G)) for t,s in geo if t['admin_level']==SPLIT[r.AGS] and G.contains(s.representative_point()) and s.area<G.area*0.9]
        cov=unary_union([s for _,s in subs]).area/G.area if subs else 0
        print(r.GEN,len(subs),'cover %.3f'%cov)
        if r.AGS=='06412000' and cov<0.97:  # Frankfurt: OSM lacks some Stadtteile; fill the rest from the Ortsbezirke
            U=unary_union([s for _,s in subs])
            for t,s in geo:
                if t['admin_level']=='9' and G.contains(s.representative_point()):
                    rest=s.intersection(G).difference(U)
                    if rest.area>s.area*0.05: subs.append((dict(t,name=t.get('name','')),rest))
            cov=unary_union([s for _,s in subs]).area/G.area;print('  Frankfurt filled, cover %.3f'%cov,len(subs))
        if len(subs)>=4 and cov>0.95:
            for i,(t,s) in enumerate(sorted(subs,key=lambda x:x[0].get('name',''))):
                rows.append(dict(id=r.AGS+'-%02d'%(i+1),n=t.get('name'),city=r.GEN,ags=r.AGS,krs=r.krs,geometry=s))
            rest=G.difference(unary_union([s for _,s in subs]))
            if rest.area>G.area*0.001: print('  gap km2',rest.area*1e4*0.7)
            continue
    rows.append(dict(id=r.AGS,n=r.GEN,city='',ags=r.AGS,krs=r.krs,geometry=G))
u=gpd.GeoDataFrame(rows,crs=4326)
u['kreis']=u.krs.map(dict(zip(k.AGS,k.GEN)))
u.to_file('/tmp/fr/units.gpkg');print(len(u),'units')
