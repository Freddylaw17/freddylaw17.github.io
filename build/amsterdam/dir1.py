from fx import *
import re,json
E=[]
def add(n,src,web='',addr=None,fam=None,note=''):
    E.append(dict(n=n,src=src,web=web,addr=addr,fam=fam,note=note))
# A) PKA
s=get('https://www.protestantsamsterdam.nl/kerken/')
for u in links(s,r'https://www.protestantsamsterdam.nl/kerk/[^"]+'):
    p=get(u);t=text(p)
    nm=t[t.index('Adres:')-1] if 'Adres:' in t else u.split('/')[-2].replace('-',' ').title()
    web=''
    if 'Adres:' in t:
        j=t.index('Adres:');web=next((x for x in t[j+1:j+6] if re.match(r'(https?://|www\.|[a-z0-9-]+\.nl)',x)),'')
    A=[a for a in addrs(p) if 'Herengracht 18' not in a[0]]
    if not A: add(nm,'pka',web,None,'P')
    for a in A: add(nm,'pka',web,a,'P')
# B) Unie-ABC
t=text(get('https://unie-abc.nl/over-ons/aangesloten-gemeenten'))
for k,x in enumerate(t):
    if x.startswith('Adres samenkomsten:') :
        nm=t[k-1]; a=addrs(x.replace('Adres samenkomsten:',''))
        if a and nm not in [e['n'] for e in E]: add(nm,'abc','',a[0],'B')
json.dump(E,open('/tmp/ams/dir1.json','w'),ensure_ascii=False,indent=0)
for e in E: print(e)
