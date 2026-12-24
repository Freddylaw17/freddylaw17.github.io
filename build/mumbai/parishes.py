# Parse the Archdiocese of Bombay parish pages: name, address, PIN, Mass languages (no phone, email or clergy kept).
import re,html,glob,json,os
out=[]
LANGS=['English','Marathi','Konkani','Hindi','Tamil','Malayalam','Kannada','Gujarati','Telugu','Latin','Syro-Malabar','Syro-Malankara','Mangalorean']
for f in sorted(glob.glob('/tmp/mum/raw/par/*.html')):
    t=open(f,errors='replace').read()
    s=re.sub(r'<script.*?</script>|<style.*?</style>','',t,flags=re.S)
    x=html.unescape(re.sub(r'<[^>]+>','\n',s));x=re.sub(r'\n\s*\n+','\n',x)
    L=[l.strip() for l in x.split('\n') if l.strip()]
    try: i=L.index('WITNESS')
    except ValueError: continue
    name,addr=L[i+1],L[i+2]
    j=L.index('– LOCATION –') if '– LOCATION –' in L else len(L)
    body=' '.join(L[i:j])
    sun=body[body.find('MASSES ON SUNDAY'):body.find('MASSES ON WEEKDAYS')] if 'MASSES ON SUNDAY' in body else ''
    langs=[l for l in LANGS if re.search(r'\b'+l+r'\b',body,re.I)]
    pin=re.search(r'(4\d{2})\s?(\d{3})\b',addr)
    web=[l for l in L[i:j] if re.match(r'^(https?://|www\.)',l)]
    out.append(dict(slug=os.path.basename(f)[:-5],n=name,a=addr,pin=(pin.group(1)+pin.group(2)) if pin else '',langs=langs,sun=len(re.findall(r'\d\d:\d\d',sun)),w=web[0] if web else ''))
json.dump(out,open('/tmp/mum/work/parishes.json','w'),indent=0)
print(len(out))
import collections
print(collections.Counter(p['pin'][:3] for p in out))
for p in out[:200]: print(p['pin'],p['n'],'|',p['a'][:70],'|',','.join(p['langs']),p['sun'],p['w'])
