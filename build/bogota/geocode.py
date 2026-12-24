# Bogotá street addresses -> point, using the Catastro (IDECA) house-number plate layer (placadomiciliaria).
import re,json,os,unicodedata,subprocess,urllib.parse,statistics
CACHE='/tmp/bo/work/geo_cache.json'
cache=json.load(open(CACHE)) if os.path.exists(CACHE) else {}
URL='https://serviciosgis.catastrobogota.gov.co/arcgis/rest/services/catastro/placadomiciliaria/MapServer/0/query'
def q(where):
    if where in cache: return cache[where]
    r=subprocess.run(['curl','-s','-m','60',URL,'--data-urlencode','where='+where,'--data','outFields=PDONVIAL,PDOTEXTO&outSR=4326&resultRecordCount=200&f=json'],capture_output=True,text=True).stdout
    try: f=[(x['attributes']['PDONVIAL'],x['attributes']['PDOTEXTO'],x['geometry']['x'],x['geometry']['y']) for x in json.loads(r)['features']]
    except Exception: return None
    cache[where]=f; return f
def save(): json.dump(cache,open(CACHE,'w'))
def norm(s):
    s=unicodedata.normalize('NFKD',s or '').encode('ascii','ignore').decode().upper()
    return s
TYP=[(r'AVENIDA CARRERA|AV\.? ?CRA?\.?|AK\b|AV\.? CARRERA|AV\.? KR','KR'),(r'AVENIDA CALLE|AV\.? ?CALLE|AC\b|AV\.? CL','CL'),
     (r'CARRERA|CRA\.?|CR\.?|KRA\.?|KR\.?|CARERRA|K\b','KR'),(r'CALLE|CLL\.?|CL\.?|CALL\b','CL'),(r'DIAGONAL|DG\.?|DIAG\.?','DG'),(r'TRANSVERSAL|TV\.?|TR\.?|TRANSV\.?|TRV\.?','TV')]
def parse(a):
    s=norm(a); s=s.split('/')[0].replace(',',' '); s=re.sub(r'\(.*?\)','',s)
    s=re.sub(r'\bNRO\.?|\bN\.(?=\s*\d)|\bN(?=\s*\d)',' # ',s); s=s.replace('AVENIDA CARACAS','AK 14').replace('DIG ','DG ').replace('NO.',' # ').replace('N°',' # ').replace('NO ',' # ').replace('Nº',' # ').replace(' N ',' # ')
    for rx,t in TYP:
        m=re.search(r'(?<![A-Z])(?:'+rx+r')\s*',s)
        if m: typ=t; rest=s[m.end():]; break
    else: return None
    sur=bool(re.search(r'\bSUR\b|\bS\b(?!\w)',rest)); este=bool(re.search(r'\bESTE\b|\bE\b(?!\w)',rest))
    rest=re.sub(r'\bSUR\b|\bESTE\b','',rest); rest=re.sub(r'\s*BIS\b',' BIS ',rest)
    m=re.match(r'\s*(\d{1,3})\s*([A-Z]{1,2}(?![A-Z]))?\s*(BIS)?\s*([A-Z](?![A-Z]))?\s*(?:#|-|\s)\s*#?\s*(\d{1,3})\s*([A-Z]{1,2}(?![A-Z]))?\s*(BIS)?\s*([A-Z](?![A-Z]))?\s*(?:-|\s|#)\s*(\d{1,3})',rest)
    if not m: return None
    def via(n,l,b,l2):
        l=l or ''; l=re.sub(r'^(S|E)$','',l)
        return n+l+('BIS' if b else '')+(l2 or '' if b else '')
    v=via(*m.group(1,2,3,4)); c=via(*m.group(5,6,7,8)); num=m.group(9)
    return dict(typ=typ,via=v,cross=c,num=num,sur=sur,este=este)
def crossnum(c):
    m=re.match(r'(\d+)([A-Z]*)',c or ''); 
    return (int(m.group(1))+ (ord(m.group(2)[0])-64)/30 if m.group(2) and m.group(2)[0]!='B' else int(m.group(1))+0.01) if m else 9999
def geocode(a):
    p=parse(a)
    if not p: return None
    t=p['typ']
    vs=' S' if p['sur'] and t in('CL','DG') else (' E' if p['este'] and t in('KR','TV') else '')
    ts=' E' if p['este'] and t in('CL','DG') else (' S' if p['sur'] and t in('KR','TV') else '')
    for tt in ([t,'AK'] if t=='KR' else [t,'AC'] if t=='CL' else [t]):
        r=_g(p,tt,vs,ts)
        if r: return r
    return None
def _g(p,t,vs,ts):
    vv=t+' '+p['via']+vs
    def numv(x):
        m=re.match(r'\S+\s+(\d+)',x); return int(m.group(1)) if m else 999
    def okt(x): return x.endswith(ts) if ts else not re.search(r' (S|E)$',x)
    f=q(f"PDONVIAL='{vv}' AND PDOTEXTO LIKE '{p['cross']} %'")
    g=[x for x in (f or []) if okt(x[1])]
    if g:
        best=min(g,key=lambda x:abs(numv(x[1])-int(p['num'])))
        return dict(lo=best[2],la=best[3],q='exact' if numv(best[1])==int(p['num']) else 'block',m=vv+' '+best[1])
    # same street, nearest cross street
    cn=crossnum(p['cross'])
    f=q(f"PDONVIAL='{vv}' AND PDOTEXTO LIKE '{re.match(r'\d+',p['cross']).group(0)}%'")
    g=[x for x in (f or []) if okt(x[1])]
    if g:
        best=min(g,key=lambda x:abs(crossnum(x[1].split()[0])-cn))
        if abs(crossnum(best[1].split()[0])-cn)<1.5: return dict(lo=best[2],la=best[3],q='street',m=vv+' '+best[1])
    return None
if __name__=='__main__':
    for a in ['Calle 94 No. 61A - 55','Diagonal 69B # 73C-18 sur','Calle 58 Sur No. 18B - 21 / San Benito','Carrera 5H bis Este N° 93 - 86 Sur / Alfonso López','Transversal 5J No. 48D - 41 Sur / Chircales','Calle141 No 7B - 47 Barrio Belmira','Calle 75 Sur No. 12 A-44 Este (La Flora)','Transversal 3 bis Este # 47b-45, Barrio Pardo Rubio']:
        print(a,'->',parse(a),geocode(a))
    save()
