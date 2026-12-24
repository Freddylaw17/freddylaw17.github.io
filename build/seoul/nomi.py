import json,re,subprocess,time,urllib.parse
W='/tmp/seoul/'
C=json.load(open(W+'dir_geo1.json'))
cache={}
try: cache=json.load(open(W+'raw/nomi_cache.json'))
except Exception: pass
def q(s):
    if s in cache: return cache[s]
    u='https://nominatim.openstreetmap.org/search?'+urllib.parse.urlencode({'q':s,'format':'jsonv2','limit':1,'countrycodes':'kr'})
    r=subprocess.run(['curl','-s','-m','30','-A','churchmaps.org map build (open data research)',u],capture_output=True,text=True)
    try: d=json.loads(r.stdout)
    except Exception: d=[]
    cache[s]=d;time.sleep(1.1);return d
n=0
for c in C:
    if c['p'] not in ('none','street'): continue
    a=re.sub(r'\(.*?\)','',c['addr']);a=re.sub(r'\s+',' ',a)
    # try full address first, then lot address (dong + number)
    tries=[]
    m=re.match(r'(서울[^ ]*)\s+(\S+구)\s+(\S+?(?:로|길)(?:\s?\d+번?길)?)\s*(\d+(?:-\d+)?)',a)
    if m: tries.append(f'서울특별시 {m.group(2)} {re.sub(" ","",m.group(3))} {m.group(4)}')
    m2=re.search(r'(\S+구)\s+([가-힣0-9\.]+동\d*가?)\s*(\d+(?:-\d+)?)?',a)
    if m2: tries.append(f'서울특별시 {m2.group(1)} {re.sub(r"\d+동$","동",m2.group(2))} {m2.group(3) or ""}'.strip())
    for t in tries:
        d=q(t)
        if d:
            x=d[0];c['la'],c['lo']=float(x['lat']),float(x['lon'])
            c['p']='address' if x.get('addresstype') in ('building','house','place_of_worship','amenity') or x.get('category') in ('building','amenity','place') and x.get('type') in ('house','yes','place_of_worship') else ('street' if x.get('category')=='highway' else 'area')
            c['nomi']=x.get('display_name','')[:80];break
    n+=1
    if n%25==0: json.dump(cache,open(W+'raw/nomi_cache.json','w'),ensure_ascii=False);print(n,flush=True)
json.dump(cache,open(W+'raw/nomi_cache.json','w'),ensure_ascii=False)
json.dump(C,open(W+'dir_geo2.json','w'),ensure_ascii=False)
import collections;print(collections.Counter(c['p'] for c in C))
