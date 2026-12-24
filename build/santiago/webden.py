# Read the own websites of churches with no denomination found, look for a named denomination or network.
import pickle,re,sys,json,hashlib,subprocess,collections,os,html
sys.path.insert(0,'/tmp/sc/build')
from churches import DENOMS,norm
M=pickle.load(open('/tmp/sc/work/merged.pkl','rb'))
SOC=re.compile(r'facebook|instagram|youtube|tiktok|linktr|twitter|x\.com|wa\.me|whatsapp|google|wix|blogspot|spotify|linkedin|beacons|bit\.ly',re.I)
todo={}
for o in M['cong']:
    if o['f'] in('I','T','B','P') and not o['d']:
        for w in o['webs']:
            if w and not SOC.search(w): todo[w if w.startswith('http') else 'http://'+w]=1
print('sites',len(todo))
res={}
from concurrent.futures import ThreadPoolExecutor
def get(u):
    fn='/tmp/sc/raw/web/'+hashlib.md5(u.encode()).hexdigest()
    if not os.path.exists(fn): subprocess.run(['curl','-s','-L','-m','12','-A','Mozilla/5.0 (X11; Linux x86_64) Chrome/124.0','-o',fn,u])
list(ThreadPoolExecutor(24).map(get,todo))
for u in todo:
    fn='/tmp/sc/raw/web/'+hashlib.md5(u.encode()).hexdigest()
    try: s=open(fn,encoding='utf-8',errors='replace').read()
    except Exception: continue
    t=norm(html.unescape(re.sub('<[^>]+>',' ',re.sub(r'<script.*?</script>|<style.*?</style>','',s,flags=re.S))))[:200000]
    hit=None
    for rx,f,name in DENOMS:
        if f=='I' or name.startswith('Pentecostal (') or name.startswith('Baptist (') or 'not stated' in name: continue
        if re.search(rx,t): hit=(f,name); break
    res[u]=hit
json.dump(res,open('/tmp/sc/work/webden.json','w'),ensure_ascii=False,indent=0)
print(collections.Counter(v[1] if v else None for v in res.values()).most_common(40))
