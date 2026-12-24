# geocode Polish street addresses against OSM address points of the Warsaw extract (fallback: Nominatim, 1 request/second)
import json,re,time,subprocess,urllib.parse,os,unicodedata
W='/tmp/wa/'
TYPES=r'\b(ul|ulica|al|aleja|aleje|pl|plac|os|osiedle|rondo|skwer|pasaż|pasaz|bulwar)\b\.?'
def fold(s): return ''.join(c for c in unicodedata.normalize('NFD',s.lower()) if unicodedata.category(c)!='Mn').replace('ł','l')
def ntok(s):
    s=fold(s);s=re.sub(TYPES,' ',s);s=re.sub(r'\b(sw|sw\.|swietego|swietej|ks|gen|marsz|kard|abp|prymasa|bp|plk|plk\.|pulkownika|generala|kardynala|ksiedza|marszalka)\b\.?',' ',s);s=re.sub(r'[^0-9a-z]+',' ',s)
    return frozenset(w for w in s.split() if len(w)>1)
def nhn(h): return re.sub(r'\s+','',fold(h)).split('/')[0]
IDX={};BYHN={}
import pandas as pd,geopandas as gpd
from shapely.geometry import Point
from shapely.prepared import prep
_C=prep(gpd.GeoDataFrame(pd.read_pickle(W+'units0.pkl'),crs=4326).union_all().buffer(0.002))
for pc,st,hn,la,lo in json.load(open(W+'osm_addr.json')):
    if not _C.contains(Point(lo,la)): continue
    k=(ntok(st),nhn(hn));IDX.setdefault(k,(la,lo));BYHN.setdefault(nhn(hn),[]).append((ntok(st),la,lo))
CACHE=W+'raw/nominatim_cache.json';NC=json.load(open(CACHE)) if os.path.exists(CACHE) else {}
def split(a):
    a=re.sub(r',?\s*\d\d-\d{3}\s*,?\s*Warszawa.*$','',a.strip(),flags=re.I);a=re.sub(r',?\s*Warszawa\s*$','',a,flags=re.I)
    a=re.sub(r'\b(lok(al)?|u|piętro|lokal)\.?\s*\d+.*$','',a,flags=re.I).strip(' ,;')
    m=re.match(r'(.+?)\s+(\d+[a-zA-Z]?(?:[/-]\d+[a-zA-Z]?)?)\b',a)
    return (m.group(1),m.group(2)) if m else (a,'')
def geocode(addr):
    st,hn=split(addr);t=ntok(st);h=nhn(hn)
    if (t,h) in IDX: return IDX[(t,h)],'osm-address'
    for h2 in (h,re.sub(r'[a-z]$','',h)):
        c=[x for x in BYHN.get(h2,[]) if t and (t<=x[0] or x[0]<=t) and len(t&x[0])>=1]
        if c: return (c[0][1],c[0][2]),'osm-address'
    q=st+' '+hn+', Warszawa'
    if q not in NC:
        u='https://nominatim.openstreetmap.org/search?format=json&limit=1&countrycodes=pl&q='+urllib.parse.quote(q)
        r=subprocess.run(['curl','-s','-m','30','-A','churchmaps-build/1.0 (open data map)',u],capture_output=True,text=True).stdout
        try: NC[q]=json.loads(r)
        except: NC[q]=[]
        json.dump(NC,open(CACHE,'w'),ensure_ascii=False);time.sleep(1.1)
    if NC[q]: return (float(NC[q][0]['lat']),float(NC[q][0]['lon'])),'nominatim'
    return None,None
if __name__=='__main__':
    for a in ['ul. Prymasa Augusta Hlonda 1','Pasaż Chomiczówka ul. Josepha Conrada 15A, 01-922 Warszawa','Mińska 48/u4, 03-193 Warszawa','ul. Kondratowicza 23, lokal 6, piętro 1','Al. Jerozolimskie 11/19 lokal 42','al. Solidarności 52','ul. Świętojańska 8']:
        print(a,split(a),geocode(a))
