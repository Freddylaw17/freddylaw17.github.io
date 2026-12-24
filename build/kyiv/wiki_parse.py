import re,json
s=open('/tmp/ky/raw/hramy.wiki').read()
lines=s.split('\n');sec=[None,None,None,None];rows=[];cur=None;intable=False
def clean(x):
    x=re.sub(r'<ref[^>]*/>','',x);x=re.sub(r'<ref.*?</ref>','',x,flags=re.S);x=re.sub(r'<!--.*?-->','',x,flags=re.S)
    x=re.sub(r'\{\{Webarchive[^}]*\}\}','',x,flags=re.I)
    x=re.sub(r'\[\[(?:Файл|File|Зображення):[^\]]*\]\]','',x)
    x=re.sub(r'\[\[[^\]|]*\|([^\]]*)\]\]',r'\1',x);x=re.sub(r'\[\[([^\]]*)\]\]',r'\1',x)
    x=re.sub(r'\[https?://\S+\s*([^\]]*)\]',r'\1',x);x=re.sub(r"'''?",'',x);x=re.sub(r'<br\s*/?>',' ',x)
    return re.sub(r'\s+',' ',x).strip()
def coord(x):
    m=re.search(r'\{\{coord\|([^}]*)\}\}',x,re.I)
    if not m: return None
    p=[q.strip() for q in m.group(1).split('|')]
    try:
        if 'N' in p:
            i=p.index('N');la=sum(float(v or 0)/60**k for k,v in enumerate(p[:i]));j=p.index('E');lo=sum(float(v or 0)/60**k for k,v in enumerate(p[i+1:j]));return la,lo
        return float(p[0]),float(p[1])
    except Exception: return None
buf=''
for L in lines+['']:
    m=re.match(r'^(=+)\s*(.*?)\s*\1\s*$',L)
    if m:
        lv=len(m.group(1));sec[lv-2]=clean(m.group(2));sec[lv-1:]=[None]*(4-lv+1);continue
    if L.startswith('{|'): intable=True;buf='';continue
    if L.startswith('|}') or L.startswith('|-'):
        if intable and buf.strip():
            raw=buf;cells=[c for c in re.split(r'\|\||\n\|',('\n'+buf).replace('\n!','\n|'))]
            cells=[c[1:] if c.startswith('|') else c for c in cells];cells=[c for c in cells if c.strip()!='' or True]
            cells=[c for c in re.split(r'\s*\|\|\s*|\n\|\s*',buf.strip().lstrip('|'))]
            if not raw.lstrip().startswith('!'):
                rows.append(dict(sec=sec[:],cells=[clean(c) for c in cells],coord=coord(raw),raw=raw[:600]))
        buf=''
        if L.startswith('|}'): intable=False
        continue
    if intable: buf+='\n'+L
json.dump(rows,open('/tmp/ky/wiki_rows.json','w'),ensure_ascii=False,indent=0)
import collections
print(len(rows),collections.Counter(str(r['sec'][:3]) for r in rows))
print(sum(1 for r in rows if r['coord']))
for r in rows[60:64]+rows[200:203]: print(r['sec'],r['cells'][:4],r['cells'][7:9] if len(r['cells'])>8 else r['cells'][4:],r['coord'])
