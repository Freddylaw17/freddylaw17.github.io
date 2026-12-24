# geocode Romanian addresses with Nominatim (1 request/second, cached); returns (lat,lon), precision
import json,re,time,subprocess,urllib.parse,os,unicodedata
CACHE='/tmp/bu/raw/nominatim_cache.json';NC=json.load(open(CACHE)) if os.path.exists(CACHE) else {}
def fold(s): return ''.join(c for c in unicodedata.normalize('NFD',(s or '').lower()) if unicodedata.category(c)!='Mn')
def nom(q,extra=''):
    k=q+extra
    if k not in NC:
        u='https://nominatim.openstreetmap.org/search?format=json&limit=1&addressdetails=1&countrycodes=ro&q='+urllib.parse.quote(q)+extra
        for i in range(3):
            r=subprocess.run(['curl','-s','-m','30','-A','churchmaps-build/1.0 (open data map)',u],capture_output=True,text=True).stdout
            try: NC[k]=json.loads(r);break
            except: time.sleep(10*(i+1))
        else: return None
        json.dump(NC,open(CACHE,'w'),ensure_ascii=False);time.sleep(2.0)
    return NC[k]
def parse_ro(a):
    """'Str. Neagoe Vodă, Nr 20, sector 1, București' -> street, number, sector, locality"""
    a=re.sub(r'\s+',' ',a)
    a=re.split(r',?\s*(?:tel|telefon|tel\.|e-?mail|email|site|fax)\b',a,flags=re.I)[0]
    sec=re.search(r'sector(?:ul)?\s*(\d)',a,re.I);sec=sec.group(1) if sec else ''
    num=re.search(r'\bnr\.?\s*([0-9]+[A-Za-z]?)',a,re.I);num=num.group(1) if num else ''
    a=re.sub(r'^(Str|Bld|Bd|Șos|Sos|Al|Intr|Drm|Spl|Prel)\.(?=\S)',r'\1. ',a.strip(),flags=re.I);a=re.sub(r'^Str\.\s+(Intrarea|Aleea|Drumul|Calea|Șoseaua|Bulevardul|Fundătura|Prelungirea)\b',r'\1',a,flags=re.I)
    st=re.match(r'\s*((?:str|strada|calea|bd|bld|blvd|bdul|b-dul|bulevardul|șos|sos|șoseaua|soseaua|aleea|al|intr|intrarea|drm|drumul|splaiul|spl|piața|pța|p-ța|prelungirea|prel|fundătura)\.?\s+[^,;]+)',a,re.I)
    st=st.group(1).strip() if st else ''
    st=re.sub(r'\s+nr\.?.*$','',st,flags=re.I)
    loc=None
    for rx in (r'\bsat(?:ul)?\.?\s+([0-9A-ZĂÂÎȘȚŞŢ][^,;]+)',r'\b(?:oraș|oras|orașul)\.?\s+([A-ZĂÂÎȘȚŞŢ][^,;]+)',r'\b(?:com\.|comuna)\s*([0-9A-ZĂÂÎȘȚŞŢ][^,;]+)',r'\b(?:localitatea|loc\.)\s*([A-ZĂÂÎȘȚŞŢ][^,;]+)'):
        loc=re.search(rx,a,re.I)
        if loc: break
    return st,num,sec,(loc.group(1).strip() if loc else '')
EXP={'bld':'Bulevardul','blvd':'Bulevardul','fundătura':'Fundătura','str':'Strada','strada':'Strada','bd':'Bulevardul','bdul':'Bulevardul','b-dul':'Bulevardul','bulevardul':'Bulevardul','șos':'Șoseaua','sos':'Șoseaua','șoseaua':'Șoseaua','soseaua':'Șoseaua','al':'Aleea','aleea':'Aleea','intr':'Intrarea','intrarea':'Intrarea','drm':'Drumul','drumul':'Drumul','spl':'Splaiul','splaiul':'Splaiul','calea':'Calea','pța':'Piața','p-ța':'Piața','piața':'Piața','prel':'Prelungirea','prelungirea':'Prelungirea'}
def full_street(st):
    m=re.match(r'([A-Za-zșȘ\-ăâîțţş]+)\.?\s+(.*)',st)
    if not m: return st
    w=m.group(1).lower();return (EXP.get(w,m.group(1))+' '+m.group(2)).strip()
def geocode(a,city_hint='București'):
    st,num,sec,loc=parse_ro(a)
    town=loc or city_hint
    if st:
        q=f"{full_street(st)} {num}, {town}".replace('  ',' ')
        r=nom(q)
        if r is None: r=[]
        if r and r[0].get('class')!='boundary':
            ad=r[0].get('address',{});prec='address' if num and ad.get('house_number') else 'street'
            return (float(r[0]['lat']),float(r[0]['lon'])),prec
    ref=None
    if loc:
        r=nom(loc+', Ilfov') or []
        if r: ref=(float(r[0]['lat']),float(r[0]['lon']))
    near=ref or ((44.4325,26.1039) if not loc else None)
    if st and near:
        p=street_geocode(full_street(st),near)
        if p: return p,'street'
    if ref: return ref,'locality'
    return None,None

import duckdb
from shapely import wkt
_ST=None
def _streets():
    global _ST
    if _ST is None:
        _ST={}
        for n,g in duckdb.connect().execute("select n,g from '/tmp/bu/raw/ov_streets.parquet'").fetchall():
            c=wkt.loads(g).interpolate(0.5,normalized=True);_ST.setdefault(skey(n),[]).append((c.y,c.x))
    return _ST
def skey(n):
    n=fold(n);n=re.sub(r'^(strada|str|calea|bulevardul|bd|soseaua|sos|aleea|intrarea|drumul|splaiul|piata|prelungirea|fundatura)\.?\s+','',n)
    return re.sub(r'[^a-z0-9]','',n.replace('ş','s').replace('ţ','t'))
def street_geocode(st,near):
    """centre of the named street's segments closest to a reference point (lat,lon) within 6 km"""
    c=_streets().get(skey(st))
    if not c: return None
    import math
    d=sorted(c,key=lambda p:(p[0]-near[0])**2+((p[1]-near[1])*0.71)**2)
    p=d[0]
    if math.hypot((p[0]-near[0])*111,(p[1]-near[1])*79)>6: return None
    cl=[q for q in c if math.hypot((q[0]-p[0])*111,(q[1]-p[1])*79)<1.0]
    return (sum(q[0] for q in cl)/len(cl),sum(q[1] for q in cl)/len(cl))
