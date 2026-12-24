# Archdiocese of Dublin parish pages (dublindiocese.ie/parish-sitemap.xml): each parish's churches with name and address.
# Only church names, addresses and parish website are kept (no phone, e-mail or clergy).
import re,html,json,time,subprocess,os
O='/tmp/dub/raw/dd/';os.makedirs(O,exist_ok=True)
urls=[u.strip() for u in open('/tmp/dub/raw/dd_parish_urls.txt') if '/parish/' in u]
def get(u):
    f=O+re.sub(r'\W+','_',u)+'.html'
    if not os.path.exists(f):
        subprocess.run(['curl','-s','--compressed','-m','40','-A','Mozilla/5.0','-o',f,u]);time.sleep(0.7)
    return open(f,errors='replace').read()
T=lambda x:re.sub(r'\s+',' ',html.unescape(re.sub(r'<[^>]+>',' ',x))).strip()
out=[]
for u in urls:
    s=get(u)
    m=re.search(r'<h1[^>]*>(.*?)</h1>',s,re.S);pn=T(m.group(1)) if m else u
    web=''
    m=re.search(r'Website</h3>\s*<a href="([^"]+)"',s)
    if m: web=m.group(1)
    ch=[]
    for b in s.split('<div class="parish-church ')[1:]:
        n=re.search(r'<h3 class="h4">(.*?)</h3>',b,re.S);a=re.search(r'Address</h4>\s*<p>(.*?)</p>',b,re.S)
        ch.append({'n':T(n.group(1)) if n else '','a':T(a.group(1)) if a else ''})
    out.append({'parish':pn,'url':u,'web':web,'churches':ch})
json.dump(out,open('/tmp/dub/work/dd_parishes.json','w'),ensure_ascii=False,indent=0)
print(len(out),sum(len(p['churches']) for p in out))
