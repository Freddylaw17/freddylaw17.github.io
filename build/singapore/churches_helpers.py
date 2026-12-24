import re,sys
ABBR=[(r'\bRD\b','ROAD'),(r'\bST\b(?=\s*\d|$)','STREET'),(r'\bAVE\b','AVENUE'),(r'\bLOR\b','LORONG'),(r'\bUPP\b','UPPER'),(r'\bBT\b','BUKIT'),(r'\bDR\b','DRIVE'),(r'\bCRES\b','CRESCENT'),(r'\bCL\b','CLOSE'),(r'\bJLN\b','JALAN'),(r'\bNTH\b','NORTH'),(r'\bSTH\b','SOUTH'),(r'\bCTRL\b','CENTRAL')]
def norm_street(addr):
    first=re.sub(r'^NO\.?\s+','',addr.split(',')[0].upper().strip())
    m=re.match(r'^([0-9]+[A-Z]?(?:-[0-9]+[A-Z]?)?)\s+(.+)$',first)
    if not m: return None
    st=m.group(2).strip()
    for a,b in ABBR: st=re.sub(a,b,st)
    return re.sub(r'\s+',' ',st)
