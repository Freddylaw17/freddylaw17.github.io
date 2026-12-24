# drop tracking query strings (igsh, utm_*, fbclid) from church websites; drop wa.me / phone links
import json,re
p='/tmp/ba/out/D.json';D=json.load(open(p));n=0
for c in D['cong']: c['n']=c['n'].strip('"“”\' ')
for c in D['cong']:
    w=c.get('w') or ''
    if re.search(r'wa\.me|api\.whatsapp|tel:',w): c['w']='';n+=1;continue
    w2=re.sub(r'[?&](igsh|igshid|utm_[a-z]+|fbclid|mibextid|si)=[^&#]*','',w)
    if '?' not in w2 and '&' in w2: w2=w2.replace('&','?',1)
    if w2!=w: c['w']=w2;n+=1
json.dump(D,open(p,'w'),ensure_ascii=False,separators=(',',':'));print('changed',n)
