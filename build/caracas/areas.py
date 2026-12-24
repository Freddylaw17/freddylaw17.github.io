# Caracas (Distrito Metropolitano: Libertador + Chacao, Baruta, El Hatillo, Sucre): 32 official parishes (OCHA COD-AB,
# INE codes) and the populated 400 m hexagons (H3 level 8) of the Kontur 1 Dec 2026 population grid, each piece cut to
# the parish it falls in. Residents = Kontur modelled count. Change = WorldPop R2025A 2015 -> 2025 (same piece).
# Each hexagon is named after the nearest OpenStreetMap neighbourhood point.
import json,pickle,collections,h3,duckdb,numpy as np,rasterio
from rasterio.mask import mask as rmask
from shapely.geometry import shape,Polygon,mapping
from shapely.strtree import STRtree
from scipy.spatial import cKDTree
R='/tmp/ca/raw/';W='/tmp/ca/work/'
MUN={'VEN.001.001':('Libertador','Distrito Capital'),'VEN.015.003':('Baruta','Miranda'),'VEN.015.007':('Chacao','Miranda'),'VEN.015.009':('El Hatillo','Miranda'),'VEN.015.019':('Sucre','Miranda')}
FIX={'San Bernandino':'San Bernardino','Caucaguita':'Caucagüita','Antimano':'Antímano','Nuestra Señora del Rosario de Baruta':'Baruta','Filas de Mariches':'Filas de Mariche'}
cod=json.load(open(R+'cod/ven_admin3.geojson'))
D=[]
for f in cod['features']:
    p=f['properties']
    if p['adm2_pcode'] not in MUN: continue
    g=shape(f['geometry']).buffer(0)
    D.append(dict(u=p['adm3_pcode'],src=p['adm3_srcid'],n=FIX.get(p['adm3_name'],p['adm3_name']),mun=MUN[p['adm2_pcode']][0],state=MUN[p['adm2_pcode']][1],g=g))
osm=pickle.load(open(W+'osm.pkl','rb'))
seeds=[(la,lo,t['name']) for la,lo,t in osm['place'] if t.get('place') in('neighbourhood','suburb','quarter')]
ST=cKDTree([(s[1]*109500,s[0]*110600) for s in seeds])
TR=STRtree([d['g'] for d in D])
c=duckdb.connect();c.execute('load spatial')
areas=[]
for hx,pop in c.execute("select h3,population from st_read('"+R+"kve.gpkg')").fetchall():
    la,lo=h3.cell_to_latlng(hx)
    if not(10.28<la<10.62 and -67.22<lo<-66.63): continue
    geom=Polygon([(b,a) for a,b in h3.cell_to_boundary(hx)])
    for k in TR.query(geom):
        d=D[k]; piece=geom.intersection(d['g'])
        if piece.is_empty or piece.area<0.02*geom.area: continue
        if piece.geom_type not in('Polygon','MultiPolygon'):
            from shapely.ops import unary_union
            piece=unary_union([g for g in getattr(piece,'geoms',[]) if g.geom_type=='Polygon'])
            if piece.is_empty: continue
        cp=piece.representative_point(); dd,j=ST.query((cp.x*109500,cp.y*110600))
        areas.append(dict(id=hx+('' if piece.area>0.98*geom.area else '-'+d['src'][-4:]),geom=piece,la=cp.y,lo=cp.x,pop=int(round(pop*piece.area/geom.area)),u=d['u'],b=d['n'],mun=d['mun'],n=seeds[j][2],nd=dd))
# WorldPop 2015 and 2025 inside each piece (and each parish)
def wp(path,geoms):
    out=[]
    with rasterio.open(path) as r:
        for g in geoms:
            try:
                a,_=rmask(r,[mapping(g)],crop=True,all_touched=False,filled=True,nodata=0)
                a=a[0]; a=a[a>0]; out.append(float(a.sum()))
            except ValueError: out.append(0.0)
    return out
for y in (2015,2025):
    for a,v in zip(areas,wp(R+'wp%d.tif'%y,[a['geom'] for a in areas])): a['wp%d'%y]=v
    for d,v in zip(D,wp(R+'wp%d.tif'%y,[d['g'] for d in D])): d['wp%d'%y]=v
for d in D:
    A=[a for a in areas if a['u']==d['u']]; d['pop']=sum(a['pop'] for a in A); d['nh']=len(A)
print('areas',len(areas),'residents',sum(a['pop'] for a in areas),'res>=100',sum(a['pop']>=100 for a in areas),'res>=1000',sum(a['pop']>=1000 for a in areas))
for d in sorted(D,key=lambda d:-d['pop']): print(d['mun'],d['n'],d['pop'],d['nh'],round(d['wp2015']),round(d['wp2025']),round(100*(d['wp2025']/d['wp2015']-1),1) if d['wp2015'] else None)
m=collections.defaultdict(lambda:[0,0,0])
for d in D: x=m[d['mun']]; x[0]+=d['pop']; x[1]+=d['wp2015']; x[2]+=d['wp2025']
print({k:[round(v) for v in x] for k,x in m.items()})
print('name dist >1.2km',sum(a['nd']>1200 for a in areas))
pickle.dump(dict(areas=areas,dist=D),open(W+'areas.pkl','wb'))
