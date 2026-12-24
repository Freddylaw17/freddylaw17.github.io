# Parse citypopulation.de district pages (INEI census 2017 + 2025 figures) for the 50 districts of Lima + Callao.
import re,html,json,glob
out={}
idx=open('/tmp/li/raw/cp.html',encoding='utf8').read()
for row in re.findall(r'<tr[^>]*>(.*?)</tr>',idx,re.S):
    m=re.search(r"sym\('(\d{6})'\)",row)
    if not m: continue
    cells=[html.unescape(re.sub('<[^>]+>','',c)).strip() for c in re.findall(r'<td[^>]*>(.*?)</td>',row,re.S)]
    ar=re.search(r'data-area="([\d.]+)"',row)
    num=lambda x: None if x in('...','') else int(x.replace(',',''))
    out[m.group(1)]=dict(name=cells[0],prov=cells[2],p93=num(cells[3]),p07=num(cells[4]),p17=num(cells[5]),p25=num(cells[6]),area=float(ar.group(1)) if ar else None)
for f in glob.glob('/tmp/li/raw/cpd/*.html'):
    i=f.split('/')[-1][:6]; s=open(f,encoding='utf8').read()
    d=out[i]
    for name,data in re.findall(r'\{"name":"([^"]+)","type":"[a-z]+","format":"f0","data":(\[\[.*?\]\])',s):
        try: d[name]=json.loads(data)[1:]
        except Exception: pass
    for lab in ('Counted','Estimated'):
        m=re.search(lab+r'</td><td[^>]*>([\d,]+)',s)
        if m: d['c25_'+lab.lower()]=int(m.group(1).replace(',',''))
    t=html.unescape(re.sub('<[^>]+>','|',s))
    i2=t.find('Religion (A12+)')
    if i2>0:
        seg=t[i2:i2+400]
        for k in ('Catholics','Evangelicals','Other religion','No religion'):
            m=re.search(k+r'\|+([\d,]+)',seg)
            if m: d.setdefault('rel',{})[k]=int(m.group(1).replace(',',''))
json.dump(out,open('/tmp/li/work/cpop.json','w'),ensure_ascii=False,indent=0)
for k,v in sorted(out.items()): print(k,v['name'],v['p17'],v['p25'],v.get('rel'),v.get('c25_counted'),list(v.keys())[7:])
print(sum(v['p25'] for v in out.values()),sum(v['p17'] or 0 for v in out.values()))
