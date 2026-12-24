# convert dagirlite (CRAN, DAGI 2021) parish and municipality polygons from R data to GeoPackage-like pickles
import rdata,warnings,numpy as np,geopandas as gpd,pandas as pd
from shapely.geometry import Polygon,MultiPolygon
warnings.filterwarnings('ignore')
R='/tmp/cp/raw/dagirlite/data/'
def load(n):
    d=rdata.conversion.convert(rdata.parser.parse_file(R+n+'.rdata'),default_encoding='utf8')[n]
    gs=[]
    for g in d.geometry:
        polys=[]
        for p in g:
            rings=[np.asarray(r) for r in p]
            polys.append(Polygon(rings[0],rings[1:]))
        gs.append(MultiPolygon(polys))
    d=d.drop(columns='geometry')
    return gpd.GeoDataFrame(d,geometry=gs,crs=4326)
S=load('geo_sogne');K=load('geo_kommuner')
print(S.columns.tolist(),len(S));print(S.drop(columns='geometry').head(3).to_string());print(K.columns.tolist(),len(K))
S.to_pickle('/tmp/cp/sogne21.pkl');K.to_pickle('/tmp/cp/kommuner21.pkl')
