# Catholic Diocese of Auckland "Parish Mass Times" page: one accordion item per parish/church, with address, Google Maps pin and website
import re,json,html
s=open('/tmp/akl/dir/cath_mt.html').read()
out=[]
for m in re.finditer(r'<a class="fl-accordion-button-label" role="none">(.*?)</a>.*?<div[^>]*class="fl-accordion-content[^"]*"[^>]*>(.*?)(?=<div class="fl-accordion-item"|</div>\s*</div>\s*</div>\s*</div>)',s,re.S):
    lab=html.unescape(re.sub('<[^>]+>','',m.group(1))).strip();b=m.group(2)
    a=re.search(r'Address:\s*(.*?)<br',b,re.S);a=html.unescape(re.sub('<[^>]+>','',a.group(1))).strip().replace(',,',',') if a else ''
    g=re.search(r'!3d(-?\d+\.\d+)!4d(-?\d+\.\d+)',b) or re.search(r'@(-?\d+\.\d+),(-?\d+\.\d+)',b)
    w=re.search(r'Website:\s*<a href="([^"]+)"',b)
    out.append(dict(n=lab,a=a,la=float(g.group(1)) if g else None,lo=float(g.group(2)) if g else None,w=w.group(1) if w else ''))
print(len(out),sum(1 for o in out if o['la']));json.dump(out,open('/tmp/akl/work/cath.json','w'),ensure_ascii=False)
for o in out[:8]: print(o)
