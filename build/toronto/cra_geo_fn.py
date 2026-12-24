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
