import re,json,collections
def v(t,e):
    i=ord(t[e]);return (i+205)>>2 if i<48 else i-48-(i>64)*7-(i>96)*6
def dec(t): return ((v(t,0)<<18)+(v(t,1)<<12)+(v(t,2)<<6)+v(t,3))/4e4-90,((v(t,4)<<18)+(v(t,5)<<12)+(v(t,6)<<6)+v(t,7))/4e4-180
DIO={'cara0':'Archdiocese of Caracas','peta0':'Diocese of Petare','lost0':'Diocese of Los Teques'}
out=[];seen=set()
for k,dn in DIO.items():
    s=open('/tmp/ca/raw/gcl_%s.html'%k).read()
    for code,typ,url,name,place in re.findall(r"\['([^']{8,10})','(c[^']*)','([^']*)','([^']*)','([^']*)'\]",s):
        if url in seen: continue
        seen.add(url);la,lo=dec(code)
        out.append(dict(dio=dn,typ=typ,url='https://gcatholic.org'+url,names=[re.sub(r'<[^>]+>','',p).strip() for p in name.split('<br>')],place=place,la=la,lo=lo,approx=code.endswith('.')))
json.dump(out,open('/tmp/ca/raw/gcatholic.json','w'),ensure_ascii=False,indent=0)
print(len(out),collections.Counter((o['dio'],o['typ']) for o in out))
for t in sorted(set(o['typ'] for o in out)): print(t,[o['names'][0] for o in out if o['typ']==t][:4])
print(out[0])
