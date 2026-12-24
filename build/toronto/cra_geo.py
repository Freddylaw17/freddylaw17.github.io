# CRA List of charities (2025 + 2024 returns): Christian congregations with a Toronto (M) postal code; geocode on City address points.
import csv,re,json,collections,pickle
R='/tmp/tor/raw/';W='/tmp/tor/work/'
SUF={'AVENUE':'AVE','AV':'AVE','ROAD':'RD','STREET':'ST','DRIVE':'DR','BOULEVARD':'BLVD','CRESCENT':'CRES','COURT':'CRT','CT':'CRT','PLACE':'PL','TRAIL':'TRL','LANE':'LANE','LN':'LANE','SQUARE':'SQ','CIRCLE':'CRCL','CIR':'CRCL','TERRACE':'TER','GARDENS':'GDNS','GROVE':'GRV','PARKWAY':'PKWY','GATE':'GT','HEIGHTS':'HTS','PARK':'PK','CIRCUIT':'CRCT','GREEN':'GRN'}
DIR={'EAST':'E','WEST':'W','NORTH':'N','SOUTH':'S'}
def norm_street(s):
    s=re.sub(r"[.,']",' ',s.upper());w=s.split()
    w=[SUF.get(x,x) for x in w];w=[DIR.get(x,x) for x in w]
    if w and w[0]=='ST' and len(w)>2: w[0]='SAINT'
    return ' '.join(w)
def parse(a):
    a=a.upper().replace('#',' ')
    a=re.sub(r'\b(UNIT|SUITE|STE|APT|RM|ROOM|FLOOR|FL|BOX|PO BOX|P O BOX|BUREAU)\s*[\w-]+\s*,?','',a)
    a=re.sub(r'^\s*[\w]+\s*-\s*(?=\d)','',a.strip())       # 204 - 75 DUFFLAW RD
    a=re.sub(r'^\s*\d+[A-Z]?\s*-\s*(?=\d)','',a.strip())
    m=re.search(r'\b(\d+)[A-Z]?(?:-\d+)?\s+([A-Z][A-Z0-9 .\'-]+)$',a.strip())
    if not m: return None
    return m.group(1),norm_street(m.group(2))
IDX={}
for x in csv.DictReader(open(R+'addr.csv')):
    st=norm_street((x['LINEAR_NAME_FULL'] or '').replace(' None',''))
    g=json.loads(x['geometry'])['coordinates'][0]
    IDX.setdefault((x['LO_NUM'],st),(g[1],g[0],x['MUNICIPALITY_NAME']))
    if x['LINEAR_NAME_DIR'] in ('E','W','N','S'):   # allow a missing direction
        IDX.setdefault((x['LO_NUM'],norm_street(x['LINEAR_NAME']+' '+x['LINEAR_NAME_TYPE'])),(g[1],g[0],x['MUNICIPALITY_NAME']))
print('address keys',len(IDX))
pickle.dump(IDX,open(W+'addr_idx.pkl','wb'))
def geo(a1,a2):
    for a in (a1,a2,a1+' '+a2):
        p=parse(a)
        if p and p in IDX: return IDX[p],p
        if p:   # try without suffix
            for k in (p[1]+' AVE',p[1]+' ST',p[1]+' RD'):
                if (p[0],k) in IDX: return IDX[(p[0],k)],p
    return None,None
FIN={}
for f,yr in (('fin24.csv',2024),('fin25.csv',2025)):
    for x in csv.DictReader(open(R+f,encoding='latin-1')):
        try: rev=float(x.get('4700') or 0)
        except: rev=0
        FIN[x['BN']]=(rev,x.get('FPE',''),yr)
WEB={}
for x in csv.DictReader(open(R+'web25.csv',encoding='latin-1')):
    WEB.setdefault(x['BN/NE'],(x.get('Contact URL') or '').strip())
print('web cols',list(x.keys()))
rows={}
for f in ('ident24.csv','ident25.csv'):
    for x in csv.DictReader(open(R+f,encoding='latin-1')):
        if x['Category']=='0030' and x['Province']=='ON' and x['Postal Code'].upper().startswith('M') and x['Designation']=='C': rows[x['BN']]=dict(x,yr=f[5:7])
out=[];c=collections.Counter()
for bn,x in rows.items():
    g,p=geo(x['Address Line 1'],x['Address Line 2'])
    c['geocoded' if g else 'not geocoded']+=1
    unit=bool(re.search(r'\b(UNIT|SUITE|STE|APT)\b|^\s*\w+\s*-\s*\d',x['Address Line 1'].upper()))
    box=bool(re.search(r'\bBOX\b',(x['Address Line 1']+' '+x['Address Line 2']).upper()))
    out.append(dict(bn=bn,legal=x['Legal Name'],name=x['Account Name'] or x['Legal Name'],sub=x['Sub Category'],a1=x['Address Line 1'],a2=x['Address Line 2'],city=x['City'],pc=x['Postal Code'],
        la=g[0] if g else None,lo=g[1] if g else None,muni=g[2] if g else '',unit=unit,box=box,yr=2000+int(x['yr']),fin=FIN.get(bn),web=WEB.get(bn,'')))
print(len(out),c,collections.Counter(o['yr'] for o in out))
print([ (o['a1'],o['a2']) for o in out if o['la'] is None][:40])
json.dump(out,open(W+'cra.json','w'))
