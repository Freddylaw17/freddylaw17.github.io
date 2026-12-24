import json,csv,re,collections
F=json.load(open('/tmp/seoul/raw/dongs_osm.geojson'))['features']
R=list(csv.reader(open('/tmp/seoul/raw/pop_age_dong.csv')))
GU=['종로구','중구','용산구','성동구','광진구','동대문구','중랑구','성북구','강북구','도봉구','노원구','은평구','서대문구','마포구','양천구','강서구','구로구','금천구','영등포구','동작구','관악구','서초구','강남구','송파구','강동구']
stat=[];cur=None
for r in R[2:]:
    if len(r)>1 and r[1]=='합계':
        if r[0] in GU: cur=r[0]
        elif r[0]!='합계': stat.append((cur,r[0]))
def nz(s): return re.sub(r'[·\.ㆍ,\s]','',s).replace('제','')
osm={(f['properties']['gu'],nz(f['properties']['n'])):f for f in F}
st={(g,nz(n)):(g,n) for g,n in stat}
print(len(stat),len(osm))
print('stat not in osm',[st[k] for k in st if k not in osm])
print('osm not in stat',[(k[0],osm[k]['properties']['n']) for k in osm if k not in st])
