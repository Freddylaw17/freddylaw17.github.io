# Parishes and chapels of the Archdiocese of Kuala Lumpur (archkl.org district pages), with the map pin each page links to.
import re,html,json,glob
out=[]
for f in sorted(glob.glob('/tmp/kl/raw/arch_*.html')):
    s=open(f,encoding='utf-8',errors='replace').read()
    s=re.sub(r'<(script|style)[^>]*>.*?</\1>','',s,flags=re.S)
    s=re.sub(r'<a[^>]*href="(https://www\.google\.[^"]*)"[^>]*>',lambda m:'|MAP['+m.group(1)+']|',s)
    t=html.unescape(re.sub(r'\s+',' ',re.sub(r'<[^>]+>','|',s))); t=re.sub(r'(\|\s*)+','|',t)
    t=t[t.find('Foreign Catholic Community')+26:t.find('Quick Links')]
    items=t.split('|')
    i=0
    while i<len(items):
        x=items[i].strip()
        if re.match(r'^(Church of|Cathedral of|Chapel of)',x):
            name=x;addr=items[i+1].strip() if i+1<len(items) else ''
            if re.match(r'^\(\d{4}\)$',addr): addr=items[i+2].strip()
            j=i+1;lang=set();mp=None
            while j<len(items) and not re.match(r'^(Church of|Cathedral of|Chapel of|-{5,})',items[j].strip()):
                y=items[j]
                for l in re.findall(r'\((E|T|M|B|BM|C|ML|E/BM|E/T|E/B|BM/T|E & Tagalog)\)',y):
                    for k in re.split(r'[/ &]+',l): lang.add({'E':'English','T':'Tamil','M':'Mandarin','B':'Bahasa Malaysia','BM':'Bahasa Malaysia','C':'Chinese','ML':'Multi-lingual','Tagalog':'Tagalog'}.get(k,''))
                for w in ('Myanmar','Burmese','Tagalog','Mandarin','Indonesian'):
                    if w in y: lang.add('Myanmar' if w=='Burmese' else w)
                m=re.search(r'MAP\[(.*?)\]',y)
                if m and not mp: mp=m.group(1)
                j+=1
            ll=None
            if mp:
                m=re.search(r'!3d(-?[\d.]+)!4d(-?[\d.]+)',mp)
                if m: ll=(float(m.group(1)),float(m.group(2)))
            out.append(dict(n=name,a=addr,lang=sorted(l for l in lang if l),ll=ll,chapel=name.startswith('Chapel'),src=f.split('arch_')[1][:-5]))
            i=j;continue
        i+=1
json.dump(out,open('/tmp/kl/work/catholic.json','w'),ensure_ascii=False,indent=0)
for o in out: print(o['chapel'],o['n'],'|',o['a'],'|',o['ll'],o['lang'])
