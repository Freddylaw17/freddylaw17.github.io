# parse the public parish pages of the Archdiocese of Prague catalogue (katalog.apha.cz/web/farnosti/<id>) for the 4 Prague vicariates:
# parish name, parish website, and every church or chapel on its territory with address and "regular services yes/no".
# Personal contacts (priests' e-mails and phones) are not kept.
import re,glob,json,html
out=[]
for f in sorted(glob.glob('/tmp/pr/raw/apha/p*.html')):
    s=open(f,encoding='utf-8',errors='replace').read()
    t=re.sub(r'<script.*?</script>','',s,flags=re.S);t=re.sub(r'<[^>]+>','\n',t);t=html.unescape(t)
    L=[x.strip() for x in t.split('\n') if x.strip()]
    i=L.index('Zpět na výpis');name=L[i+5]
    vik=L[L.index('Vikariát:')+1]
    addr=L[L.index('Adresa:')+1] if 'Adresa:' in L else ''
    kon=L[L.index('Kontakt:')+1] if 'Kontakt:' in L else ''
    w=re.search(r'www: <a[^>]*href="([^"]+)"',s);w=w.group(1) if w else ''
    gps=re.search(r'maps#F;([\d.]+);([\d.]+)',s)
    ch=[]
    if 'Kostely a kaple ležící na území farnosti' in L:
        j=L.index('Kostely a kaple ležící na území farnosti')+1
        end=L.index('Obce ležící na území farnosti') if 'Obce ležící na území farnosti' in L else len(L)
        cur=None
        k=j
        while k<end:
            x=L[k]
            if x=='Adresa:': cur['a']=L[k+1];k+=2;continue
            if x=='Pravidelné bohoslužby:': cur['reg']=L[k+1]=='ano';k+=2;continue
            if x=='Bezbariérový přístup:': k+=2;continue
            cur=dict(n=x,a='',reg=None);ch.append(cur);k+=1
    obce=[]
    if 'Obce ležící na území farnosti' in L:
        j=L.index('Obce ležící na území farnosti')+1
        while j<len(L) and L[j].startswith('Praha') : obce.append(L[j]);j+=1
    out.append(dict(id=f.split('/p')[-1][:-5],n=name,vik=vik,a=addr,w=w,gps=[float(gps.group(1)),float(gps.group(2))] if gps else None,ch=ch,obce=obce))
json.dump(out,open('/tmp/pr/raw/apha_parishes.json','w'),ensure_ascii=False,indent=0)
print(len(out),'parishes',sum(len(p['ch']) for p in out),'churches',sum(1 for p in out for c in p['ch'] if c['reg']),'with regular services')
import collections;print(collections.Counter(p['vik'] for p in out))
for p in out[:3]: print(p['n'],p['w'],[ (c['n'],c['reg']) for c in p['ch']][:4])
