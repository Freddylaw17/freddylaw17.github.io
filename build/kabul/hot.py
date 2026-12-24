# HOT raw-data API snapshot of OSM inside a box -> geojson
import json,sys,time,urllib.request,zipfile,io
name=sys.argv[1];filt=json.loads(sys.argv[2]);x0,y0,x1,y1=map(float,sys.argv[3].split(','))
box=[[x0,y0],[x1,y0],[x1,y1],[x0,y1],[x0,y0]]
body=dict(fileName=name,outputType='geojson',geometry=dict(type='Polygon',coordinates=[box]),filters=filt,bindZip=True)
rq=urllib.request.Request('https://api-prod.raw-data.hotosm.org/v1/snapshot/',data=json.dumps(body).encode(),headers={'Content-Type':'application/json'})
r=json.load(urllib.request.urlopen(rq));tid=r['task_id']
for k in range(120):
    time.sleep(5);s=json.load(urllib.request.urlopen('https://api-prod.raw-data.hotosm.org/v1/tasks/status/'+tid+'/'))
    if s['status']=='SUCCESS':
        u=s['result']['download_url'];z=zipfile.ZipFile(io.BytesIO(urllib.request.urlopen(u).read()));z.extractall('/tmp/kb/raw/hot/'+name);print(name,z.namelist());break
    if s['status']=='FAILURE': print(s);break
