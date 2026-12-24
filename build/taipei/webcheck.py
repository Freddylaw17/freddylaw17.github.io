# Fetch the home page (and an "about" link) of churches not yet identified and look for a stated denomination or network.
import json,re,sys,concurrent.futures as cf,subprocess,collections
sys.path.insert(0,'/tmp/tp/build');from denom import R,NET,EXCLUDE
C=json.load(open('/tmp/tp/churches0.json'))
U=[(i,c['w']) for i,c in enumerate(C) if c['g']=='U' and c['w'] and not re.search(r'facebook|instagram|youtube|line\.me',c['w'])]
print('to check',len(U))
def get(u):
    try: return subprocess.run(['curl','-sL','-A','Mozilla/5.0','-m','20','--max-filesize','3000000',u],capture_output=True,timeout=30).stdout.decode('utf-8','ignore')
    except Exception: return ''
def txt(h): return re.sub(r'\s+',' ',re.sub(r'<[^>]+>',' ',re.sub(r'(?s)<(script|style)[^>]*>.*?</\1>',' ',h)))
def job(a):
    i,u=a;h=get(u);t=txt(h)
    m=re.search(r'href="([^"]*(about|關於|簡介|認識|introduce|history)[^"]*)"',h,re.I)
    if m:
        v=m.group(1)
        if not v.startswith('http'): v=re.sub(r'(https?://[^/]+).*',r'\1',u)+'/'+v.lstrip('/')
        t+=' '+txt(get(v))
    return i,t[:200000]
res={}
with cf.ThreadPoolExecutor(8) as ex:
    for i,t in ex.map(job,U): res[i]=t
json.dump(res,open('/tmp/tp/web_text.json','w'),ensure_ascii=False)
print('fetched',sum(1 for t in res.values() if len(t)>200))
