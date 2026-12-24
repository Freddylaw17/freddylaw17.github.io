# fetch the Moscow City Diocese map balloon for every temple/podvorye point (address, affiliation, website, status only are kept later)
import json,subprocess,os,time
f=json.load(open('/tmp/mo/raw/mp_data.json'))['result']['features']
for x in f:
    if x['properties']['type'] not in ('3','42','19'): continue
    i=x['properties']['infoId'];o='/tmp/mo/raw/mpi/%s.html'%i
    if os.path.exists(o) and os.path.getsize(o)>200: continue
    subprocess.run(['curl','-s','-m','30','-X','POST','https://moseparh.ru/wp-content/scripts/service.php','--data','action=getInfo&id=%s&url_mode=0&iconPath=&imgPath='%i,'-o',o]);time.sleep(0.2)
print('done',len(os.listdir('/tmp/mo/raw/mpi')))
