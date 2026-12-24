# HOT raw-data API snapshot of OSM inside the Sanaa box -> geojson (all features with given tags)
import json,sys,time,urllib.request,zipfile,io
name=sys.argv[1];filt=json.loads(sys.argv[2])
import ast
x0,y0,x1,y1=ast.literal_eval(sys.argv[3]) if len(sys.argv)>3 else (44.0,15.1,44.45,15.6)
box=[[x0,y0],[x1,y0],[x1,y1],[x0,y1],[x0,y0]]
body=dict(fileName=name,outputType='geojson',geometry=dict(type='Polygon',coordinates=[box]),filters=filt,bindZip=True)
rq=urllib.request.Request('https://api-prod.raw-data.hotosm.org/v1/snapshot/',data=json.dumps(body).encode(),headers={'Content-Type':'application/json'})
r=json.load(urllib.request.urlopen(rq));tid=r['task_id'];print(r)
for k in range(120):
    time.sleep(5);s=json.load(urllib.request.urlopen('https://api-prod.raw-data.hotosm.org/v1/tasks/status/'+tid+'/'))
    if s['status']=='SUCCESS':
        u=s['result']['download_url'];print(u);z=zipfile.ZipFile(io.BytesIO(urllib.request.urlopen(u).read()));z.extractall('/tmp/sa/raw/'+name);print(z.namelist());break
    if s['status'] in ('FAILURE',): print(s);break
