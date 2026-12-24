# geocode Danish addresses ("Street 12A, 2300 København S") against OSM address points of the extract (fallback: Nominatim, 1 request/second)
import json,re,time,subprocess,urllib.parse,os,unicodedata
W='/tmp/cp/'
def fold(s): return ''.join(c for c in unicodedata.normalize('NFD',(s or '').lower()) if unicodedata.category(c)!='Mn').replace('ø','o').replace('æ','ae').replace('å','aa').replace('aa','a')
def ntok(s):
    s=fold(s);s=re.sub(r'\b(gl|gammel)\b\.?','gammel',s);s=re.sub(r'alle\b','alle',s);s=re.sub(r'[^0-9a-z]+',' ',s)
    return ' '.join(w for w in s.split() if w)
def nhn(h): return re.sub(r'\s+','',fold(h)).split('-')[0].split(',')[0]
IDX={};BYST={}
for pc,st,hn,la,lo in json.load(open(W+'osm_addr.json')):
    k=(ntok(st),nhn(hn));IDX.setdefault(k,(la,lo));BYST.setdefault(ntok(st),[]).append((pc,nhn(hn),la,lo))
CACHE=W+'raw/nominatim_cache.json';NC=json.load(open(CACHE)) if os.path.exists(CACHE) else {}
def split(a):
    a=re.sub(r'\s*,?\s*(Danmark|Denmark|Kongeriget Danmark)\s*$','',a.strip(),flags=re.I)
    m=re.search(r'(\d{4})\s+[^,]*$',a);pc=m.group(1) if m else ''
    a=re.sub(r',?\s*\d{4}\s+[^,]*$','',a)
    parts=[p.strip() for p in a.split(',') if p.strip()]
    for p in parts:
        m=re.match(r"(.+?)\s+(\d+\s?[A-Za-z]?(?:-\d+[A-Za-z]?)?)\b",p)
        if m and not re.match(r'^\d',p): return m.group(1),m.group(2).replace(' ',''),pc
    return (parts[0] if parts else a),'',pc
def geocode(addr):
    st,hn,pc=split(addr);t=ntok(st);h=nhn(hn)
    if not h: return None,None
    h2=re.sub(r'[a-z]$','',h)
    c=[x for x in BYST.get(t,[]) if x[1] in (h,h2)]
    if pc: c=[x for x in c if x[0]==pc or not x[0]] or ([] if any(x[0] for x in BYST.get(t,[])) else c)
    if c:
        c.sort(key=lambda x:(x[1]!=h,x[0]!=pc));return (c[0][2],c[0][3]),'osm-address'
    q=st+' '+hn+', '+pc+', Danmark'
    if q not in NC:
        u='https://nominatim.openstreetmap.org/search?format=json&limit=1&countrycodes=dk&q='+urllib.parse.quote(q)
        r=subprocess.run(['curl','-s','-m','30','-A','churchmaps-build/1.0 (open data map)',u],capture_output=True,text=True).stdout
        try: NC[q]=json.loads(r)
        except: NC[q]=[]
        json.dump(NC,open(CACHE,'w'),ensure_ascii=False);time.sleep(1.1)
    if NC[q] and NC[q][0].get('class')!='boundary' and NC[q][0].get('addresstype') not in ('road','postcode','suburb','city'): return (float(NC[q][0]['lat']),float(NC[q][0]['lon'])),'nominatim'
    return None,None
if __name__=='__main__':
    for a in ['Tingvej 11, 2300 København S','Drejervej 11-21, 2400 København NV','Hvidovrevej 131 st.tv., 2650 Hvidovre','City Kirken, Ahornvej 3, 2630 Taastrup','International City Baptist Church, Esajasskolen, Kirkegade 16-18, 2650 Hvidovre','Gammel Køge Landevej 135, København, Valby, Danmark','Christian X\'s Alle 120, 2800 Kongens Lyngby, Danmark','st, Saxogade 13, København, Danmark']:
        print(a,split(a),geocode(a))
