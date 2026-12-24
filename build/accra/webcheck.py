# fetch the home page of churches whose family is not yet known (V, N) and look for a named denomination or network in the page text
import json,re,concurrent.futures as cf,urllib.request,ssl,html,hashlib,os
C=json.load(open('/tmp/acc/churches0.json'))
todo=sorted({c['w'] for c in C if c['g'] in 'VNF' and c['w'] and not re.search(r'facebook|instagram|youtube|tiktok|twitter|x\.com|gmail|yahoo|blogspot\.com/?$|linktr',c['w'])})
print(len(todo))
ctx=ssl.create_default_context()
def get(u):
    f='/tmp/acc/web/'+hashlib.md5(u.encode()).hexdigest()
    if os.path.exists(f): return u,open(f).read()
    try:
        r=urllib.request.urlopen(urllib.request.Request(u,headers={'User-Agent':'Mozilla/5.0 (churchmaps.org research)'}),timeout=12,context=ctx)
        t=r.read(600000).decode('utf-8','ignore')
    except Exception as e: t=''
    t=re.sub(r'<script.*?</script>|<style.*?</style>',' ',t,flags=re.S|re.I);t=html.unescape(re.sub(r'<[^>]+>',' ',t));t=re.sub(r'\s+',' ',t)
    open(f,'w').write(t);return u,t
with cf.ThreadPoolExecutor(24) as ex: R=dict(ex.map(get,todo))
json.dump(R,open('/tmp/acc/web.json','w'),ensure_ascii=False)
print('fetched',sum(1 for v in R.values() if v))
