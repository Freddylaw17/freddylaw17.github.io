# HOT raw-data API snapshot of OSM inside the Baghdad box -> geojson (all features with given tags)
import json,sys,time,urllib.request,zipfile,io
name=sys.argv[1];filt=json.loads(sys.argv[2])
box=[[51.05,35.52],[51.65,35.52],[51.65,35.86],[51.05,35.86],[51.05,35.52]]
body=dict(fileName=name,outputType='geojson',geometry=dict(type='Polygon',coordinates=[box]),filters=filt,bindZip=True)
rq=urllib.request.Request('https://api-prod.raw-data.hotosm.org/v1/snapshot/',data=json.dumps(body).encode(),headers={'Content-Type':'application/json'})
r=json.load(urllib.request.urlopen(rq));tid=r['task_id'];print(r)
for k in range(120):
    time.sleep(5);s=json.load(urllib.request.urlopen('https://api-prod.raw-data.hotosm.org/v1/tasks/status/'+tid+'/'))
    if s['status']=='SUCCESS':
        u=s['result']['download_url'];print(u);z=zipfile.ZipFile(io.BytesIO(urllib.request.urlopen(u).read()));z.extractall('/tmp/te/raw/'+name);print(z.namelist());break
    if s['status'] in ('FAILURE',): print(s);break
