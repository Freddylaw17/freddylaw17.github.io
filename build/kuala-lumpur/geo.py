# Geocode Malaysian directory addresses against OpenStreetMap street names, named places and postcode points.
import pickle,re,statistics,math
A=pickle.load(open('/tmp/kl/work/addr.pkl','rb'))
def norm(s):
    s=s.lower().replace('jln.','jalan ').replace('jln ','jalan ').replace('lrg ','lorong ').replace('lrg.','lorong ').replace('psn ','persiaran ').replace('bkt ','bukit ').replace('sg ','sungai ').replace('sg.','sungai ').replace('tmn ','taman ')
    s=re.sub(r'[^a-z0-9/ ]',' ',s); s=re.sub(r'\s*/\s*','/',s)
    s=re.sub(r'\b([a-z]+)\s+(\d)',lambda m:m.group(1)+m.group(2) if m.group(1) in ('ss','pjs','pju','usj','bk','sr','ku','bg','pbp','sl','tp') else m.group(0),s)
    return re.sub(r'\s+',' ',s).strip()
ST={};[ST.setdefault(norm(k),[]).extend(v) for k,v in A['streets'].items()]
NM={};[NM.setdefault(norm(k),[]).extend(v) for k,v in A['names'].items()]
PC={k:v for k,v in A['pc'].items() if re.fullmatch(r'\d{5}',k)}
def dist(a,b): return math.hypot((a[0]-b[0])*110950,(a[1]-b[1])*110600)
def pc_centre(pc):
    v=PC.get(pc,[])
    if len(v)<3: return None
    return (statistics.median(x[0] for x in v),statistics.median(x[1] for x in v))
def near(cands,ref,lim):
    if not cands: return None
    if ref is None: return cands[0] if len(cands)==1 or max(dist(cands[0],c) for c in cands)<1500 else None
    b=min(cands,key=lambda c:dist(c,ref))
    return b if dist(b,ref)<lim else None
def geocode(addr):
    a=addr.replace('\n',' ')
    pcs=re.findall(r'\b(\d{5})\b',a); pc=pcs[-1] if pcs else None
    ref=pc_centre(pc) if pc else None
    parts=[p.strip() for p in re.split(r',',a) if p.strip()]
    # streets: any part containing Jalan/Lorong/Persiaran/Lebuh/Leboh
    for p in parts:
        p2=re.sub(r'^(no\.?|lot|unit)?\s*[\w\-&/ ]*\d[\w\-]*\s*(?=(jalan|jln|lorong|lrg|persiaran|lebuh|leboh|lebuhraya)\b)','',p,flags=re.I)
        m=re.search(r'\b(jalan|jln\.?|lorong|lrg\.?|persiaran|psn|lebuh|leboh|lingkaran)\b.*',p2,re.I)
        if not m: continue
        n=norm(m.group(0))
        n=re.sub(r'\b(off|bt|batu)\b.*','',n).strip()
        for cand in (n,re.sub(r'^jalan ','jalan ',n)):
            r=near(ST.get(cand),ref,4000)
            if r: return r,'street',m.group(0).strip()
    # named places (taman/bandar/building names)
    for p in parts:
        n=norm(re.sub(r'^\d[\w\-&/ ]*\s','',p))
        if len(n)<5 or n.isdigit(): continue
        r=near(NM.get(n),ref,4000)
        if r: return r,'place',p
    if ref: return ref,'postcode',pc
    return None,None,None
