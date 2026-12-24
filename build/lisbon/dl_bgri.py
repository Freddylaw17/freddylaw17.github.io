import json,urllib.request,urllib.parse,os
B="https://services.arcgis.com/CCZiGSEQbAxxFVh3/arcgis/rest/services/BGRI_Censos_2021/FeatureServer/3/query"
feats=[];off=0
while True:
    q=dict(where="NUTS3_13='170'",outFields='*',outSR='4326',geometryPrecision='6',maxAllowableOffset='0.00002',resultOffset=str(off),resultRecordCount='2000',orderByFields='OBJECTID',f='geojson')
    d=json.load(urllib.request.urlopen(B+'?'+urllib.parse.urlencode(q),timeout=180))
    feats+=d['features'];print(off,len(d['features']),flush=True)
    if len(d['features'])<2000: break
    off+=2000
json.dump({'type':'FeatureCollection','features':feats},open('/tmp/lx/raw/bgri2021_aml.geojson','w'))
print(len(feats))
