import re,json,collections,glob
def v(t,e):
    i=ord(t[e]);return (i+205)>>2 if i<48 else i-48-(i>64)*7-(i>96)*6
def dec(t): return ((v(t,0)<<18)+(v(t,1)<<12)+(v(t,2)<<6)+v(t,3))/4e4-90,((v(t,4)<<18)+(v(t,5)<<12)+(v(t,6)<<6)+v(t,7))/4e4-180
DIO={'buen0':'Archdiocese of Buenos Aires','avel0':'Diocese of Avellaneda–Lanús','greg0':'Diocese of Gregorio de Laferrere','loma0':'Diocese of Lomas de Zamora','merl0':'Diocese of Merlo–Moreno','moro2':'Diocese of Morón','quil0':'Diocese of Quilmes','zisi0':'Diocese of San Isidro','zjus0':'Diocese of San Justo','zmar6':'Diocese of San Martín','zmig1':'Diocese of San Miguel','zara1':'Diocese of Zárate–Campana','merc0':'Archdiocese of Mercedes–Luján','lapl0':'Archdiocese of La Plata','zgre0':'Armenian Catholic Eparchy of San Gregorio de Narek','arge0':'Melkite Greek Catholic Eparchy (Argentina)','zcha0':'Maronite Eparchy of San Charbel','zmar8':'Ukrainian Catholic Eparchy of Santa María del Patrocinio'}
out=[];seen=set()
for k,dn in DIO.items():
    s=open('/tmp/ba/raw/gc_%s.html'%k).read()
    for code,typ,url,name,place in re.findall(r"\['([^']{8,10})','(c[^']*)','([^']*)','([^']*)','([^']*)'\]",s):
        if url in seen: continue
        seen.add(url);la,lo=dec(code)
        out.append(dict(dio=dn,typ=typ,url='https://gcatholic.org'+url,names=[re.sub(r'<[^>]+>','',p).strip() for p in name.split('<br>')],place=place,la=la,lo=lo,approx=code.endswith('.')))
json.dump(out,open('/tmp/ba/raw/gcatholic.json','w'),ensure_ascii=False,indent=0)
print(len(out),collections.Counter(o['typ'] for o in out))
for t in sorted(set(o['typ'] for o in out)): print(t,[o['names'] for o in out if o['typ']==t][:3])
