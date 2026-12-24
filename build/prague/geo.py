# geocode Czech street addresses against OSM address points (imported from RÚIAN) of the Prague extract; street centroid as fallback;
# Nominatim (1 request/second) last
import json,re,time,subprocess,urllib.parse,os,unicodedata
W='/tmp/pr/'
def fold(s): return ''.join(c for c in unicodedata.normalize('NFD',(s or '').lower()) if unicodedata.category(c)!='Mn')
ABBR=[(r'\bnam\.?(?=\s|$)','namesti'),(r'\bnabr\.?(?=\s|$)','nabrezi'),(r'\bul\.?(?=\s|$)',' '),(r'\btr\.?(?=\s|$)','trida'),(r'\bsv\.?(?=\s|$)','svateho'),(r'\bdr\.?\s*','')]
def ntok(s):
    s=fold(s)
    for a,b in ABBR: s=re.sub(a,b,s)
    s=re.sub(r'[^0-9a-z]+',' ',s);return frozenset(w for w in s.split() if len(w)>1 and w not in ('praha','u','na','v','ve'))
def nums(h):
    h=fold(h).replace(' ','');p=h.split('/');return set(x for x in p if x)
IDX={};ST={}
for pc,st,hn,la,lo in json.load(open(W+'osm_addr.json')):
    t=ntok(st)
    IDX.setdefault((t,'#'+fold(hn).replace(' ','')),(la,lo))
    for n in nums(hn): IDX.setdefault((t,n),(la,lo))
    ST.setdefault(t,[]).append((la,lo))
STC={k:(sum(x[0] for x in v)/len(v),sum(x[1] for x in v)/len(v),len(v)) for k,v in ST.items()}
CACHE=W+'raw/nominatim_cache.json';NC=json.load(open(CACHE)) if os.path.exists(CACHE) else {}
def split(a):
    a=re.sub(r'\b\d{3}\s?\d{2}\b','',a);a=a.split(',')
    for part in a:
        m=re.match(r'\s*(.+?)\s+(\d+[a-zA-Z]?(?:/\d+[a-zA-Z]?)?)\s*$',part.strip())
        if m and not re.match(r'(?i)praha',m.group(1)): return m.group(1),m.group(2)
    for part in a:
        if part.strip() and not re.match(r'(?i)\s*praha|^\s*\d',part): return part.strip(),''
    return '',''
def geocode(addr):
    st,hn=split(addr);t=ntok(st)
    if not t: return None,None
    k=(t,'#'+fold(hn).replace(' ',''))
    if hn and k in IDX: return IDX[k],'osm-address'
    for n in (nums(hn) if hn else []):
        if (t,n) in IDX: return IDX[(t,n)],'osm-address'
    if t in STC and STC[t][2]<=60: return (STC[t][0],STC[t][1]),'street'
    q=(st+' '+hn).strip()+', Praha'
    if q not in NC:
        u='https://nominatim.openstreetmap.org/search?format=json&limit=1&countrycodes=cz&q='+urllib.parse.quote(q)
        r=subprocess.run(['curl','-s','-m','30','-A','churchmaps-build/1.0 (open data map)',u],capture_output=True,text=True).stdout
        try: NC[q]=json.loads(r)
        except: NC[q]=[]
        json.dump(NC,open(CACHE,'w'),ensure_ascii=False);time.sleep(1.1)
    if NC[q]: return (float(NC[q][0]['lat']),float(NC[q][0]['lon'])),'nominatim'
    return None,None
if __name__=='__main__':
    for a in ['Klimentská 1211/18, 110 00 Praha 1 - Nové Město','Vinohradská 76/68, Vinohrady, 13000 Praha 3','Josefská ul., Praha 1, Malá Strana','Hradčanské nám., Praha 1, Hradčany','Peroutkova 57 Praha 5 PSC 150 00','Na Doubkové 8/2040, 150 00 Praha 5']:
        print(a,split(a),geocode(a))
