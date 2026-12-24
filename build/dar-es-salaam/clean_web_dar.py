# drop tracking query strings (igsh, utm_*, fbclid) from church websites; drop wa.me / phone links
import json,re
p='/tmp/dar/out/D.json';D=json.load(open(p));n=0
for c in D['cong']:
    w=c.get('w') or ''
    if re.search(r'wa\.me|api\.whatsapp|tel:',w): c['w']='';n+=1;continue
    w2=re.sub(r'[?&](igsh|igshid|utm_[a-z]+|fbclid|mibextid|si)=[^&#]*','',w)
    if '?' not in w2 and '&' in w2: w2=w2.replace('&','?',1)
    if w2!=w: c['w']=w2;n+=1
json.dump(D,open(p,'w'),ensure_ascii=False,separators=(',',':'));print('changed',n)
# no personal names of pastors/prophets in church names: keep the church part only
FIX=[(r'^Apostle Shemeji Melayeki - ',''),(r'^Eagt-Jolly Worship Centre- Kwa Pastor Richard Mtanke$','EAGT Jolly Worship Centre'),
     (r'^Kanisa [Ll]a Mchungaji Johaness$','Kanisa'),(r'\s*Kwa Nabii Malisa$',''),(r'^Nabii Bendera Church$','Church'),(r'^Pastor Masawe Church$','Church'),(r'^(Kwa )?Mama (Deo|Tarimo|Teresha) Church$','Church'),(r"''$",'')]
m=0
for c in D['cong']:
    for a,b in FIX:
        n2=re.sub(a,b,c['n'])
        if n2!=c['n']: c['n']=n2;m+=1
json.dump(D,open(p,'w'),ensure_ascii=False,separators=(',',':'));print('names cleaned',m)
