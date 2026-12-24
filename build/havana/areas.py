# Havana (La Habana province, 15 municipalities, ONEI codes 2301-2315): OCHA COD-AB municipality boundaries and the
# populated 400 m hexagons (H3 level 8) of the Kontur 1 Dec 2026 population grid, each piece cut to the municipality
# it falls in. Each hexagon is named after the nearest OpenStreetMap neighbourhood (reparto) point.
import json,pickle,collections,h3,duckdb
from shapely.geometry import shape,Polygon
from shapely.strtree import STRtree
from shapely.ops import unary_union
from scipy.spatial import cKDTree
R='/tmp/hv/raw/';W='/tmp/hv/work/'
FIX={'Diez De Octubre':'Diez de Octubre','La Habana Del Este':'La Habana del Este','La Habana Vieja':'La Habana Vieja','Plaza De La Revolución':'Plaza de la Revolución','San Miguel Del Padrón':'San Miguel del Padrón'}
cod=json.load(open(R+'cod/cub_admin2.geojson'))
D=[]
for f in cod['features']:
    p=f['properties']
    if p['adm1_pcode']!='CUB.009': continue
    D.append(dict(u=p['adm2_pcode'],src=p['adm2_pcode'][-3:],n=FIX.get(p['adm2_name'],p['adm2_name']),mun=FIX.get(p['adm2_name'],p['adm2_name']),g=shape(f['geometry']).buffer(0)))
osm=pickle.load(open(W+'osm.pkl','rb'))
seeds=[(la,lo,t['name']) for la,lo,t in osm['place'] if t.get('place') in('neighbourhood','suburb','quarter','village','town')]
print('seeds',len(seeds))
ST=cKDTree([(s[1]*102400,s[0]*110700) for s in seeds])
TR=STRtree([d['g'] for d in D]); X0,Y0,X1,Y1=unary_union([d['g'] for d in D]).bounds
c=duckdb.connect();c.execute('load spatial')
areas=[]
for hx,pop in c.execute("select h3,population from st_read('"+R+"kcu.gpkg')").fetchall():
    la,lo=h3.cell_to_latlng(hx)
    if not(Y0-.01<la<Y1+.01 and X0-.01<lo<X1+.01): continue
    geom=Polygon([(b,a) for a,b in h3.cell_to_boundary(hx)])
    for k in TR.query(geom):
        d=D[k]; piece=geom.intersection(d['g'])
        if piece.is_empty or piece.area<0.02*geom.area: continue
        if piece.geom_type not in('Polygon','MultiPolygon'):
            piece=unary_union([g for g in getattr(piece,'geoms',[]) if g.geom_type=='Polygon'])
            if piece.is_empty: continue
        cp=piece.representative_point(); dd,j=ST.query((cp.x*102400,cp.y*110700))
        areas.append(dict(id=hx+('' if piece.area>0.98*geom.area else '-'+d['src']),geom=piece,la=cp.y,lo=cp.x,pop=int(round(pop*piece.area/geom.area)),u=d['u'],b=d['n'],mun=d['mun'],n=seeds[j][2],nd=dd))
for d in D:
    A=[a for a in areas if a['u']==d['u']]; d['pop']=sum(a['pop'] for a in A); d['nh']=len(A)
print('areas',len(areas),'residents',sum(a['pop'] for a in areas),'res>=100',sum(a['pop']>=100 for a in areas),'res>=1000',sum(a['pop']>=1000 for a in areas))
for d in sorted(D,key=lambda d:-d['pop']): print(d['n'],d['pop'],d['nh'])
print('name dist >1.2km',sum(a['nd']>1200 for a in areas))
pickle.dump(dict(areas=areas,dist=D),open(W+'areas.pkl','wb'))
