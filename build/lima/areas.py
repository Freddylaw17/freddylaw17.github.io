# Lima Metropolitana areas: 50 districts (official, COD-AB/INEI) and the populated 400 m hexagons (H3 level 8) of the
# Kontur 2026 population grid, each given to the district holding its centre. Residents: INEI Census 2025 district
# totals shared out by the Kontur grid. Each hexagon is named after the nearest OpenStreetMap neighbourhood point.
import json,pickle,collections,re,h3,duckdb,numpy as np,osmium,unicodedata
from shapely.geometry import shape,Point,Polygon
from shapely.prepared import prep
from scipy.spatial import cKDTree
R='/tmp/li/raw/';W='/tmp/li/work/'
CP=json.load(open(W+'cpop.json'))
NM={'150101':'Cercado de Lima','150103':'Ate','150118':'Lurigancho-Chosica','150121':'Pueblo Libre','150135':'San Martín de Porres','070107':'Mi Perú','150127':'Punta Negra','070103':'Carmen de la Legua Reynoso'}
def dname(u): return NM.get(u) or re.sub(r'\s*[\(\[].*$','',CP[u]['name']).strip()
cod=json.load(open(R+'cod/per_admin3.geojson'))
D=[]
for f in cod['features']:
    p=f['properties']
    if p['adm2_name'] not in('Lima','Callao'): continue
    u=p['adm3_srcid'][2:]; g=shape(f['geometry']).buffer(0)
    D.append(dict(u=u,n=dname(u),prov='Callao' if u.startswith('07') else 'Lima',g=g,cp=CP[u],pg=prep(g)))
c=duckdb.connect();c.execute('load spatial')
seeds=[]
class S(osmium.SimpleHandler):
    def node(s,n):
        t={x.k:x.v for x in n.tags}
        if t.get('place') in('neighbourhood','suburb','quarter') and t.get('name'): seeds.append((n.location.lat,n.location.lon,t['name']))
S().apply_file(R+'Lima.osm.pbf')
ST=cKDTree([(s[1]*109000,s[0]*110570) for s in seeds])
from shapely.strtree import STRtree
TR=STRtree([d['g'] for d in D])
areas=[]
for hx,pop in c.execute("select h3,population from st_read('"+R+"kpe.gpkg')").fetchall():
    la,lo=h3.cell_to_latlng(hx)
    if not(-12.6<la<-11.5 and -77.3<lo<-76.5): continue
    geom=Polygon([(b,a) for a,b in h3.cell_to_boundary(hx)])
    for k in TR.query(geom):
        d=D[k]; piece=geom.intersection(d['g'])
        if piece.is_empty or piece.area<0.02*geom.area: continue
        if piece.geom_type not in('Polygon','MultiPolygon'):
            piece=__import__('shapely').ops.unary_union([g for g in getattr(piece,'geoms',[]) if g.geom_type=='Polygon'])
            if piece.is_empty: continue
        cp=piece.representative_point(); dd,j=ST.query((cp.x*109000,cp.y*110570))
        areas.append(dict(id=hx+('' if piece.area>0.98*geom.area else '-'+d['u'][-2:]),geom=piece,la=cp.y,lo=cp.x,kont=pop*piece.area/geom.area,u=d['u'],b=d['n'],prov=d['prov'],n=seeds[j][2],nd=dd))
for d in D:
    A=[a for a in areas if a['u']==d['u']]; tot=d['cp']['p25']; s=sum(a['kont'] for a in A)
    raw=[a['kont']*tot/s for a in A]; fl=[int(x) for x in raw]; rem=tot-sum(fl)
    for j in np.argsort([-(x-int(x)) for x in raw])[:rem]: fl[j]+=1
    for a,v in zip(A,fl): a['pop']=v
    d['nh']=len(A)
for d in D: del d['pg']
print('areas',len(areas),sum(a['pop'] for a in areas),'res>=100',sum(a['pop']>=100 for a in areas))
print(sorted((d['nh'],d['n']) for d in D)[:8])
print('median pop',np.median([a['pop'] for a in areas]),'max',max(a['pop'] for a in areas),'name dist >1.5km',sum(a['nd']>1500 for a in areas))
pickle.dump(dict(areas=areas,dist=D),open(W+'areas.pkl','wb'))
