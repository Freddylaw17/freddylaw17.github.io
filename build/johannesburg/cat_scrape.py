# Catholic Archdiocese of Johannesburg online directory (catholicjhb.org.za/directory): every listing page -> name, category, physical address, website.
import re,json,time,html,subprocess,os
U=[l.strip() for l in open('/tmp/jhb/raw/cat_listings.txt') if l.strip()]
out=[];os.makedirs('/tmp/jhb/raw/cat',exist_ok=True)
def txt(s): return re.sub(r'\s+',' ',html.unescape(re.sub(r'<[^>]+>',' ',s))).strip()
for i,u in enumerate(U):
    fn='/tmp/jhb/raw/cat/%d.html'%i
    if not os.path.exists(fn):
        subprocess.run(['curl','-s','-m','40','-o',fn,u]);time.sleep(0.2)
    s=open(fn,errors='ignore').read()
    t=re.search(r'<title>([^<]*?)\s*&#8211; Catholic Archdiocese',s);t=html.unescape(t.group(1)).strip() if t else ''
    cats=sorted(set(re.findall(r"category/([a-z0-9-]+)/'",s)))
    lines=[l.strip() for l in txt(re.sub(r'<(br|/div|/p|/li|/span|/h\d)[^>]*>','\n',s)).split('  ')]
    T=re.sub(r'<(br|/div|/p|/li|/h\d)[^>]*>','\n',s);T=html.unescape(re.sub(r'<[^>]+>',' ',T));T=re.sub(r'[ \t]+',' ',T)
    m=re.search(r'Physical\s*\n?\s*([^\n]{5,200})',T);phy=m.group(1).strip() if m else ''
    mt=re.search(r'Mass Times\s*([^\n]{3,300})',T);mass=mt.group(1).strip() if mt else ''
    w=re.search(r"href=['\"](https?://(?!catholicjhb)[^'\"]+)['\"][^>]*>\s*Visit Website",s);w=w.group(1) if w else ''
    out.append(dict(u=u,n=t,cats=cats,a=phy,mass=mass,w=w))
json.dump(out,open('/tmp/jhb/work/cat_dir.json','w'),ensure_ascii=False,indent=0)
import collections;print(len(out),collections.Counter(c for o in out for c in o['cats']).most_common(20))
