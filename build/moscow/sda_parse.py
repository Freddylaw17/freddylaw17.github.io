# Moscow Conference of Seventh-day Adventists (mosadvent.ru) community list: name + worship address (Moscow only)
import re,urllib.parse,html,json
s=open('/tmp/mo/raw/mosad.html').read();out=[];seen=set()
for m in re.finditer(r'href="https://yandex.ru/maps/\?text=([^"]+)"',s):
    a=urllib.parse.unquote(m.group(1))
    if not a.startswith('Москва'): continue
    ctx=html.unescape(re.sub(r'\s+',' ',re.sub(r'<[^>]+>','|',s[max(0,m.start()-700):m.start()])))
    parts=[p.strip() for p in ctx.split('|') if p.strip()]
    k=parts.index(a) if a in parts else len(parts)
    name=parts[k-1] if k>0 else ''
    if 'Яндекс' in name or name.startswith('Метро') or name.startswith('ул.'): name=parts[k-2] if k>1 else ''
    if 'кв.' in a: continue
    out.append(dict(n=name,a=a))
for o in out: print(o)
json.dump(out,open('/tmp/mo/raw/sda_moscow.json','w'),ensure_ascii=False,indent=0)
