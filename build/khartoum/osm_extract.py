# Extract from the Sudan OSM extract (download.openstreetmap.fr, 23 Dec 2026), Khartoum State bbox: place nodes, Christian places, rail, schools.
import osmium,json,re,sys
B=(31.5,14.9,34.4,16.7)
inb=lambda lo,la:B[0]<lo<B[2] and B[1]<la<B[3]
CH=re.compile(r'church|cathedral|chapel|كنيس|كاتدرائ|مطرانية|coptic|قبط|parish|evangel|انجيل|إنجيل|orthodox|ارثوذكس|أرثوذكس|كاثوليك|catholic|episcopal|أسقف|presbyter|مشيخية|adventist|سبتي',re.I)
class H(osmium.SimpleHandler):
    def __init__(s): super().__init__();s.pl=[];s.ch=[];s.sch=[];s.st=[];s.rail=[]
    def node(s,n):
        if not n.location.valid(): return
        lo,la=n.location.lon,n.location.lat
        if not inb(lo,la): return
        t=dict(n.tags)
        if t.get('place') in ('suburb','neighbourhood','quarter','village','town','city','hamlet','locality'): s.pl.append(dict(id=n.id,la=la,lo=lo,t=t))
        s.chk('n',n.id,la,lo,t)
        if t.get('railway') in ('station','halt'): s.st.append(dict(id=n.id,la=la,lo=lo,t=t))
    def chk(s,ty,i,la,lo,t):
        txt=' '.join(v for k,v in t.items() if k.startswith('name') or k in('denomination','religion','building','amenity','operator'))
        if t.get('religion')=='christian' or t.get('building') in('church','cathedral','chapel') or (CH.search(txt) and (t.get('amenity') in ('place_of_worship',None) or t.get('building'))):
            s.ch.append(dict(ty=ty,id=i,la=la,lo=lo,t=t))
        if t.get('amenity') in ('school','college','university') and CH.search(txt+' '+t.get('name','')) or (t.get('amenity')=='school' and re.search(r'comboni|كمبوني|st\.? |saint|قديس|sister|راهبات|la salle|clarke',t.get('name','')+t.get('name:en',''),re.I)):
            s.sch.append(dict(ty=ty,id=i,la=la,lo=lo,t=t))
    def way(s,w):
        t=dict(w.tags)
        try: cs=[(x.lon,x.lat) for x in w.nodes]
        except osmium.InvalidLocationError: return
        if not cs or not any(inb(*c) for c in cs): return
        if t.get('railway') in ('rail','subway','light_rail') : s.rail.append(dict(id=w.id,t=t,g=cs))
        if len(cs)>=3 and (t.get('amenity') or t.get('building')):
            lo=sum(c[0] for c in cs)/len(cs);la=sum(c[1] for c in cs)/len(cs);s.chk('w',w.id,la,lo,t)
    def area(s,a):
        if a.from_way(): return
        t=dict(a.tags)
        try:
            pts=[(n.lon,n.lat) for r in a.outer_rings() for n in r]
        except Exception: return
        if not pts: return
        lo=sum(p[0] for p in pts)/len(pts);la=sum(p[1] for p in pts)/len(pts)
        if inb(lo,la): s.chk('r',a.orig_id(),la,lo,t)
h=H();h.apply_file(sys.argv[1],locations=True)
json.dump(dict(pl=h.pl,ch=h.ch,sch=h.sch,st=h.st,rail=h.rail),open('/tmp/khr/raw/osm.json','w'),ensure_ascii=False)
print(len(h.pl),len(h.ch),len(h.sch),len(h.st),len(h.rail))
