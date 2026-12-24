# parse religionmap.kz object pages (Almaty city Department of Religious Affairs religious map): Christian and "new religions" objects.
# Keeps name, address, district, coordinates, registration dates, ownership, capacity and regular attendance. Phones, e-mails and leader names are NOT kept.
import re,html,json,glob
W='/tmp/al/raw/rm/'
def txt(x): return re.sub(r'\s+',' ',html.unescape(re.sub(r'<[^>]+>',' ',x))).strip()
nr=set(open(W+'nr_ids.txt').read().split())
out=[]
for f in sorted(glob.glob(W+'o*.html')):
    i=f.split('/o')[-1][:-5];s=open(f).read()
    m=re.search(r'<h2>(.*?)</h2>\s*<div class="page-text">(.*?)</div>\s*</div>\s*<div class="col-35">',s,re.S)
    if not m: print('no',i);continue
    name=txt(m.group(1));body=m.group(2)
    F={}
    for k,v in re.findall(r'<p><strong>(.*?)</strong></p>\s*(.*?)(?=<p><strong>|$)',body,re.S): F[txt(k)]=txt(v)
    conf=txt((re.search(r'class="o-confession">(.*?)</p>',s,re.S) or [None,''])[1])
    addr=txt((re.search(r'class="o-row o-address">(.*?)</p>',s,re.S) or [None,''])[1])
    mm=re.search(r'data-lat="([\d.]+)"\s*data-lon="([\d.]+)"',s)
    lo,la=(float(mm.group(1)),float(mm.group(2))) if mm else (None,None)
    if la and la>60: la,lo=lo,la
    g=lambda *ks: next((F[k] for k in F for kk in ks if kk.lower() in k.lower()),'')
    out.append(dict(id=i,n=name,conf=conf,newrel=i in nr,a=addr,la=la,lo=lo,reg=g('регистрац'),own=g('собственност'),cap=g('Пропускная'),reg_att=g('Постоянное'),hol_att=g('праздник'),hall=g('Площадь культового'),branches=g('Филиал'),bin=g('БИН')))
json.dump(out,open('/tmp/al/raw/rm_objects.json','w'),ensure_ascii=False,indent=0)
print(len(out))
for o in out: print(o['id'],'|',o['conf'],'|',o['n'][:80],'|',o['a'][:70],'|',o['own'],'|',o['reg_att'],'|',o['la'],o['lo'])
