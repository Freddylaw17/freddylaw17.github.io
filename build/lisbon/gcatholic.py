import re,json
def v(t,e):
    i=ord(t[e]);return (i+205)>>2 if i<48 else i-48-(i>64)*7-(i>96)*6
def dec(t):
    return ((v(t,0)<<18)+(v(t,1)<<12)+(v(t,2)<<6)+v(t,3))/4e4-90,((v(t,4)<<18)+(v(t,5)<<12)+(v(t,6)<<6)+v(t,7))/4e4-180
out=[]
for dio,f in (('Patriarchate of Lisbon','/tmp/lx/raw/gc_lisb.html'),('Diocese of Setúbal','/tmp/lx/raw/gc_setu.html')):
    s=open(f).read()
    for code,typ,url,name,place in re.findall(r"\['([^']{8,10})','(c[^']*)','([^']*)','([^']*)','([^']*)'\]",s):
        la,lo=dec(code);parts=name.split('<br>')
        out.append(dict(dio=dio,typ=typ,url='https://gcatholic.org'+url,names=parts,place=place,la=la,lo=lo,approx=code.endswith('.')))
json.dump(out,open('/tmp/lx/raw/gcatholic.json','w'),ensure_ascii=False,indent=0)
import collections;print(len(out),collections.Counter((o['dio'],o['typ']) for o in out))
print(out[0])
