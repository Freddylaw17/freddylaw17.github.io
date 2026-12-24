# Trossamfundsregistret (tsreg.blkm.dk): every recognised religious community and its congregations, with registered address
import json,re
from bs4 import BeautifulSoup
h=open('/tmp/cp/raw/web/ts.html').read();S=BeautifulSoup(h,'html.parser')
out=[]
for com in S.select('div.community'):
    cat=com.get('data-category')
    top=None
    for d in com.select('div[data-type]'):
        lines=[x.get_text(' ',strip=True) for x in d.find('div').find_all('div',recursive=False)]
        nm=d.select_one('.name').get_text(' ',strip=True)
        a=[l for l in lines[1:] if not l.startswith('Anerkendt') and not l.startswith('http')]
        w=d.find('a',href=re.compile('^http'));w=w['href'] if w and 'tsreg' not in w['href'] else ''
        rec=dict(cat=cat,type=d['data-type'],n=nm,a=', '.join(a),w=w,id=d.get('data-id'))
        if d['data-type']=='community': top=nm
        rec['parent']=top;out.append(rec)
json.dump(out,open('/tmp/cp/raw/tsreg.json','w'),ensure_ascii=False,indent=0)
import collections;print(collections.Counter((r['cat'],r['type']) for r in out))
K=[r for r in out if r['cat']=='Kristne' and re.search(r'\b(1\d{3}|2[0-7]\d\d|28[0-3]\d|286\d|288\d|29[0-3]\d)\b',r['a'])]
print(len(K))
for r in K: print(r['type'][:3],'|',r['n'],'|',r['a'],'|',r['parent'] if r['type']!='community' else '')
