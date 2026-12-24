import json,subprocess,concurrent.futures as cf
d=json.load(open('/tmp/os/raw/ks_markers.json'))
o=[x for x in d if 59.79<x['coordinates']['lat']<60.15 and 10.47<x['coordinates']['lng']<10.97]
def g(i): return json.loads(subprocess.run(['curl','-s','-m','40','https://kirkesokapi.azurewebsites.net/api/churches/id/'+i],capture_output=True,text=True).stdout)
with cf.ThreadPoolExecutor(6) as ex: R=list(ex.map(g,[x['id'] for x in o]))
R=[r for r in R if r.get('municipalityName')=='Oslo']
json.dump(R,open('/tmp/os/raw/kirkesok_oslo.json','w'),ensure_ascii=False)
print(len(R));[print(r['description'],'|',r['parishName'],'|',r['street'],'|',r['constructionYear'],r['approvedCapacity']) for r in R]
