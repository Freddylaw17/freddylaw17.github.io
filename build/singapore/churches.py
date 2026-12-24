import json,glob,re,math,collections,sys
sys.path.insert(0,'build')
from common import *
L=json.load(open('chx.json'))['charityInfosData']; meta={x['UENNo']:x for x in L}
geo=json.load(open('geocache.json'))
OSMPC=json.load(open('osm/postcodes.json'))
hdb=set(json.load(open('hdb_postals.json')))
H={}
for f in json.load(open('raw/hdb_exist.geojson'))['features']:
    p=f['properties'].get('POSTAL_COD'); g=f['geometry']
    cs=g['coordinates'][0] if g['type']=='Polygon' else g['coordinates'][0][0]
    H[p]=[sum(c[1] for c in cs)/len(cs), sum(c[0] for c in cs)/len(cs)]
ADDR=json.load(open('osm/addr.json')); STREETS=json.load(open('osm/streets.json'))
ABBR=[(r'\bRD\b','ROAD'),(r'\bST\b(?=\s*\d|$)','STREET'),(r'\bAVE\b','AVENUE'),(r'\bLOR\b','LORONG'),(r'\bUPP\b','UPPER'),(r'\bBT\b','BUKIT'),(r'\bDR\b','DRIVE'),(r'\bCRES\b','CRESCENT'),(r'\bCL\b','CLOSE'),(r'\bJLN\b','JALAN'),(r'\bNTH\b','NORTH'),(r'\bSTH\b','SOUTH'),(r'\bCTRL\b','CENTRAL')]
def addr_geo(addr):
    first=addr.split(',')[0].upper().strip()
    first=re.sub(r'^NO\.?\s+','',first)
    m=re.match(r'^([0-9]+[A-Z]?(?:-[0-9]+[A-Z]?)?)\s+(.+)$',first)
    if not m: return None,None
    hn,st=m.group(1),m.group(2).strip()
    for a,b in ABBR: st=re.sub(a,b,st)
    st=re.sub(r'\s+',' ',st)
    for h in [hn,hn.split('-')[0]]:
        if h+'|'+st in ADDR: return ADDR[h+'|'+st],'address'
    return None,None
COMM=re.compile(r'building|bldg|centre|center|industrial|house|plaza|complex|tower|point|hub|mall|shopping|factory|enterprise|mapex|halcyon|wintech|citiraya|guilin|union|ingolstadt|e-centre|techplace|warehouse|hotel|cinema|school|church|chapel|hall|chambers|square|park\b.*(?:tech|business)|mansion|lin ho|amtech|tan boon liat|ocbc|marina|tradehub|ubi|pemimpin',re.I)
OFFICE_PC={'309936'}
out=[];seen=set()
for f in sorted(glob.glob('prof/*.json')):
    d=json.load(open(f)); u=f.split('/')[-1][:-5]; m=meta[u]
    if m['CharityStatus']=='Deregistered': continue
    nm=(d.get('CharityName') or m['CharityIPCName']).strip()
    isch=(CH.search(nm) and not EXCLUDE_RX.search(nm)) or nm in INCLUDE
    if re.search('fellowship',nm,re.I) and not re.search('church|chapel|assembly',nm,re.I) and nm not in KEEP_FELLOWSHIP: isch=False
    if not isch: continue
    addr=(d.get('Address') or '').strip(); pcm=re.findall(r'\b(\d{6})\b',addr); pc=pcm[-1] if pcm else ''
    unit=re.search(r'#\s*(\d{1,2})\s*-',addr)
    parts=[x.strip() for x in addr.split(',')]
    bname=' '.join(p for p in parts[2:-1] if not re.match(r'^\d{6}$',p)) if len(parts)>3 else ''
    RES=re.compile(r'condo|court|heights|\bview\b|villa|residence|apartment|grove|horizon|trizon|neptune|tropical spring|lake life|ripple bay|simei green|clementiwoods|loyang valley|greenwood',re.I)
    hi= bool(unit and int(unit.group(1))>=2)
    flat= hi and pc not in OFFICE_PC and ((pc in hdb and not re.search(r'complex|centre|center|building|mall',addr,re.I)) or bool(RES.search(bname)) or bool(re.search(r'boon leat terrace',addr,re.I)))
    ll=OSMPC.get(pc) or (geo.get(pc) if isinstance(geo.get(pc),list) else None)
    prec='postcode' if ll else None
    if pc in H: ll=H[pc]; prec='building'
    if not ll:
        g2,pr2=addr_geo(addr)
        if g2: ll,prec=g2,pr2
    web=d.get('Website') or ''
    if not web.lower().startswith('http'): web=''
    ph=re.sub(r'\D','',d.get('OfficeNo') or '')
    ph=ph if len(ph)==8 and ph[0]=='6' else ''
    out.append(dict(id='R'+u,uen=u,n=title(nm),legal=nm,g=family(nm),a='' if flat else addr,z=pc,flat=bool(flat),la=ll[0] if ll else None,lo=ll[1] if ll else None,p=prec,w=web,ph=ph,
        reg=d.get('RegistrationDate',''),setup=m['CharitySetup'],status=m['CharityStatus'],lt=langs(nm),ti='d',src='Charity Portal (Commissioner of Charities), profile updated '+(d.get('LastProfileUpdate') or '')))
print(len(out), collections.Counter(FN[c['g']] for c in out).most_common())
print('no coords',sum(1 for c in out if c['la'] is None),'flats withheld',sum(c['flat'] for c in out))
json.dump({'fam':FAM,'cong':out},open('churches_reg.json','w'))
