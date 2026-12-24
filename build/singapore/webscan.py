# fetch church homepages and about pages; save text for denomination evidence
import json,subprocess,re,os,html
from concurrent.futures import ThreadPoolExecutor
from urllib.parse import urljoin,urlparse
W='/tmp/sg/'
ind=json.load(open(W+'ind.json'))
def get(u):
    r=subprocess.run(['curl','-sL','-m','20','-A','Mozilla/5.0 (churchmaps research)','--max-filesize','3000000',u],capture_output=True)
    return r.stdout.decode('utf8','ignore')
def text(h):
    h=re.sub(r'(?is)<(script|style|noscript)[^>]*>.*?</\1>',' ',h)
    return re.sub(r'\s+',' ',html.unescape(re.sub(r'<[^>]+>',' ',h)))
def one(rec):
    i,n,w=rec
    if not w: return
    out={'url':w,'pages':{}}
    h=get(w); out['pages'][w]=text(h)[:60000]
    links=set()
    for m in re.finditer(r'href=["\']([^"\'#]+)["\']',h):
        u=urljoin(w,m.group(1))
        if urlparse(u).netloc.replace('www.','')==urlparse(w).netloc.replace('www.','') and re.search(r'about|who-we|history|belief|faith|story|affiliat|denomin|our-church|vision',u,re.I): links.add(u)
    for u in list(links)[:4]: out['pages'][u]=text(get(u))[:60000]
    json.dump(out,open(W+'web/'+i+'.json','w'))
with ThreadPoolExecutor(12) as ex: list(ex.map(one,ind))
print(len(os.listdir(W+'web')))
