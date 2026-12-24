from fx import *
from seeds import *
import re,json,urllib.parse
from concurrent.futures import ThreadPoolExecutor
def site_addrs(web):
    if not web: return []
    if not web.startswith('http'): web='https://'+web
    s=get(web,20);out=addrs(s)
    host=urllib.parse.urlparse(web).netloc
    L=[l for l in re.findall(r'href="([^"#]+)"',s) if re.search(r'contact|adres|locatie|route|over-ons|about|visit|bezoek|kerkgebouw|where|find',l,re.I)]
    L=[urllib.parse.urljoin(web,l) for l in L];L=[l for l in L if urllib.parse.urlparse(l).netloc==host][:4]
    for l in L: out+=addrs(get(l,20))
    seen=[];[seen.append(a) for a in out if a not in seen]
    return seen
R={}
items=[('rvk',)+x for x in RVK]+[('skin',)+x for x in SKIN]
with ThreadPoolExecutor(12) as ex:
    res=list(ex.map(lambda x:site_addrs(x[3]),items))
out=[]
for it,a in zip(items,res):
    print(it[1],'|',a[:4]);out.append(dict(src=it[0],n=it[1],fam=it[2],web=it[3],addrs=a))
json.dump(out,open('/tmp/ams/dir_web.json','w'),ensure_ascii=False,indent=0)
