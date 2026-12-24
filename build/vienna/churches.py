# Vienna churches: merge Stadt Wien places of worship (RELIGIONOGD), OpenStreetMap, Wikidata and the
# Free Churches in Austria (FKÖ) directory; classify denomination family; leave out non-mainstream groups.
import json,re,math,collections,unicodedata
import geopandas as gpd
from shapely.geometry import Point
W='/tmp/vi/';R=W+'raw/'
VI=gpd.read_file(R+'BEZIRKSGRENZEOGD.json').to_crs(4326).union_all()
def inV(la,lo): return VI.contains(Point(lo,la))
def norm(s):
    s=unicodedata.normalize('NFKD',(s or '').lower());s=''.join(c for c in s if not unicodedata.combining(c))
    return re.sub(r'[^a-z0-9 ]',' ',s.replace('ß','ss'))
STOP=set('kirche pfarre pfarrkirche kapelle st sankt hl heilige heiligen heiligste zum zur der die das des und wien evangelische evangelisch katholische katholisch gemeinde church of the zu am im in an maria'.split())
def toks(s): return {t for t in norm(s).split() if len(t)>2 and t not in STOP}
def dist(a,b): return math.hypot((a[0]-b[0])*111200,(a[1]-b[1])*111320*math.cos(math.radians(48.2)))
# ---------- non-mainstream rules
EXCL_DEN={'jehovahs_witness','new_apostolic','mormon','latter_day_saints','spiritist','christian_science','unification','christian_community','unitarian','swedenborgian'}
EXCL_NAME=re.compile(r'neuapostol|k[öo]nigreichssaal|jehova|christengemeinschaft|christliche wissenschaft|christian science|heiligen der letzten tage|mormon|bruno gr[öo]ning|johannische|apostelamt|universelles leben|vereinigungskirche|sungrak|gemeinde gottes weltmission|weltmissionsgesellschaft|unitar|swedenborg|spiritis',re.I)
# ---------- family from tags / names
def fam_from(den,name,extra=''):
    d=(den or '').lower();n=norm(name)+' '+norm(extra)
    if 'adventist' in d or 'adventist' in n or 'siebenten tags' in n: return 'D'
    if d in('old_catholic',) or 'altkathol' in n: return 'A'
    if d=='anglican' or 'anglican' in n or 'christ church vienna' in n: return 'A'
    if 'methodist' in d or 'methodist' in n: return 'M'
    if 'baptist' in d or 'baptist' in n: return 'B'
    if 'mennonit' in d+n or 'brethren' in d or 'bruedergemeinde' in n: return 'R'
    if d in('pentecostal','charismatic') or 'pfingst' in n or 'pentecost' in n: return 'T'
    if 'orthodox' in d or 'coptic' in d or 'armenian_apostolic' in d or re.search(r'orthodox|koptisch|armenisch apostol|syrisch orth|georgisch|rumaenisch|rumanisch|serbisch|russisch|bulgarisch|griechisch orient',n): return 'O'
    if d in('catholic','roman_catholic') or 'catholic' in d or re.search(r'katholisch|catholic|pfarrkirche|pfarre ',n): return 'C'
    if d in('lutheran','reformed','protestant','evangelical_lutheran') or re.search(r'\bevang a b|\bevang h b|evangelische pfarr|lutherisch|reformiert',n): return 'E'
    if d in('evangelical','free_evangelical','free_church') or re.search(r'evangelikal|freikirche|christengemeinde',n): return 'V'
    if d in('nondenominational',) : return 'I'
    return None
out=[]
# ---------- 1. Stadt Wien layer
SW=json.load(open(R+'RELIGIONOGD.json'))['features']
HK={'Katholische Kirche':'C','Evangelische Kirche':'E','Griechisch-orientalische Kirche':'O','Orientalisch-orthodoxe Kirchen in Österreich':'O','Armenisch-apostolische Kirche in Österreich':'O','Syrisch-Orthodoxe Kirche in Österreich':'O','Altkatholische Kirche Österreichs':'A','Evangelisch-methodistische Kirche in Österreich':'M'}
for f in SW:
    p=f['properties'];lo,la=f['geometry']['coordinates'][:2]
    if p['TYP']!='Kirche/Kapelle': continue
    g=HK.get(p['HAUPTKATEGORIE']) or ('A' if 'Christ Church' in p['NAME'] else None)
    if not g: continue
    sub=p['UNTERKATEGORIE'] if p['UNTERKATEGORIE']!=p['HAUPTKATEGORIE'] else ''
    out.append(dict(src='sw',n=p['NAME'],la=la,lo=lo,g=g,w=p.get('WEBLINK1') or '',den=p['HAUPTKATEGORIE']+(' – '+sub if sub else ''),ids=['sw:%s'%p['OBJECTID']]))
nsw=len(out)
# ---------- 2. OSM
excl=[]
for k,i,la,lo,t in json.load(open(W+'osm_pow.json')):
    if not inV(la,lo): continue
    n=t.get('name') or t.get('name:de') or '';den=t.get('denomination','')
    if den in EXCL_DEN or EXCL_NAME.search(n+' '+t.get('operator','')): excl.append((n,den,'osm'));continue
    if t.get('disused') or t.get('abandoned') or 'disused:amenity' in t: continue
    out.append(dict(src='osm',n=n,la=la,lo=lo,g=fam_from(den,n,t.get('operator','')),w=t.get('website') or t.get('contact:website') or '',den=den,ids=['osm:%s%s'%(k,i)],
        a=' '.join(x for x in [t.get('addr:street',''),t.get('addr:housenumber','')] if x),z=t.get('addr:postcode',''),wd=t.get('wikidata','')))
# ---------- 3. Wikidata
WD={}
for b in json.load(open(R+'wd.json'))['results']['bindings']:
    q=b['i']['value'].rsplit('/',1)[1];c=re.findall(r'[-\d.]+',b['c']['value']);lo,la=float(c[0]),float(c[1])
    e=WD.setdefault(q,dict(q=q,n=b.get('iLabel',{}).get('value',''),la=la,lo=lo,rel=set(),inst=set(),dis=False))
    if 'relLabel' in b: e['rel'].add(b['relLabel']['value'])
    e['inst'].add(b.get('instLabel',{}).get('value',''))
    if 'dis' in b: e['dis']=True
WDL=[e for e in WD.values() if inV(e['la'],e['lo']) and not e['dis'] and not ({'Kloster','Altenheim','Abtei'}>=e['inst'])]
# ---------- 4. FKÖ directory (geocode via OSM address points)
ADDR={}
for pc,st,hn,la,lo in json.load(open(W+'osm_addr.json')):
    ADDR[(norm(st).replace('strasse','str').replace(' ',''),hn.split('-')[0].split('/')[0].lower())]=(la,lo)
def geocode(street,hn):
    st=norm(street.replace('Gehard','Gerhard')).replace('strasse','str').replace(' ','')
    for h in (hn.lower(),re.sub(r'[a-z]$','',hn.lower())):
        if (st,h) in ADDR: return ADDR[(st,h)]
BUND={'BPF':'T','BBGÖ':'B','BEG':'V','ECG':'V','MFÖ':'R'}
BUNDN={'BPF':'Free Christian Community – Pentecostal (BPF)','BBGÖ':'Baptist Union (BBGÖ)','BEG':'Federation of Evangelical Churches (BEG)','ECG':'Elaia Christian Communities (ECG)','MFÖ':'Mennonite Free Church (MFÖ)'}
dirs=[];nog=[]
for e in json.load(open(R+'fk_wien.json')):
    m=re.search(r'Bundesland: Wien (?:Büro: )?(.+?) (1[0-2]\d0|2\d{3}) ',e['txt'])
    if not m or not m.group(2).startswith('1'): nog.append(e['n']);continue
    addr=m.group(1).strip();mm=re.match(r'(?:SPACES - )?(.+?)\s+(\d+[a-zA-Z]?)',addr.replace('SPACES - ',''))
    ll=geocode(mm.group(1),mm.group(2)) if mm else None
    if not ll: nog.append(e['n']+' @ '+addr);continue
    n=re.sub(r' – (Freie Christengemeinde – Pfingstgemeinde|Bund Pfingstlicher Freikirchen|Mitglied im Bund Evangelikaler Gemeinden)$','',e['n'])
    web=[l for l in e['links'] if l.startswith('http') and 'freikirchen.at' not in l]
    dirs.append(dict(src='fk',n=n,la=ll[0],lo=ll[1],g=BUND[e['bund']],w=web[0] if web else '',den=BUNDN[e['bund']],ids=['fk:'+n],a=addr,z=m.group(2),dirn='FKÖ'))
# extra directory entries from church bodies (Evangelical Church A.B. international congregations, EmK) placed at their published worship address
EXTRA=[('Vienna Community Church','Dorotheergasse','16','1010','I','https://www.viennacommunitychurch.org','Protestant international congregation (associated with the Evangelical Church A.B.)'),
 ('Evangelisch-koreanische Gemeinde','Schützengasse','13','1030','E','https://viennachurch.at','Evangelical Church A.B. – Korean congregation'),
 ('Finnische und Schwedische Evangelische Gemeinde A.B.','Gentzgasse','10','1180','E','https://www.svenskakyrkan.se/wien','Evangelical Church A.B. – Finnish and Swedish congregations')]
for n,st,hn,z,g,w,dn in EXTRA:
    ll=geocode(st,hn)
    if ll: dirs.append(dict(src='dir',n=n,la=ll[0],lo=ll[1],g=g,w=w,den=dn,ids=['dir:'+n],a=st+' '+hn,z=z,dirn='Evangelische Kirche'))
    else: nog.append(n)
print('stadt wien',nsw,'osm',len(out)-nsw,'wd',len(WDL),'fk geocoded',len(dirs),'not geocoded',nog)
# ---------- merge: Stadt Wien + OSM clusters
def similar(a,b):
    ta,tb=toks(a['n']),toks(b['n'])
    return bool(ta&tb)
merged=[]
for c in sorted(out,key=lambda c:0 if c['src']=='osm' else 1):
    best=None;bd=1e9
    for m in merged:
        d=dist((c['la'],c['lo']),(m['la'],m['lo']))
        ok=(d<35) or (d<150 and similar(c,m)) or (d<70 and (not c['n'] or not m['n']))
        if ok and d<bd and not (c['src']=='osm' and m['srcs']=={'osm'} and d>35 and not similar(c,m)): best,bd=m,d
    if best:
        best['srcs'].add(c['src']);best['ids']+=c['ids']
        for k in('w','a','z','wd'):
            if not best.get(k) and c.get(k): best[k]=c[k]
        if c['src']=='sw':
            best['g']=c['g'] or best['g'];best['den_sw']=c['den']
            if not best['n'] or len(c['n'])>len(best['n']) and toks(c['n'])>=toks(best['n']): best['n_sw']=c['n']
        if not best['n'] and c['n']: best['n']=c['n']
        if not best['g']: best['g']=c['g']
    else:
        c=dict(c);c['srcs']={c['src']};merged.append(c)
# Wikidata confirmation / additions
wdadd=0
for e in WDL:
    best=None;bd=1e9
    for m in merged:
        d=dist((e['la'],e['lo']),(m['la'],m['lo']))
        if (d<60 or (d<200 and toks(e['n'])&toks(m['n'])) or (m.get('wd')==e['q'])) and d<bd: best,bd=m,d
    rel=' '.join(e['rel'])
    if best:
        best['srcs'].add('wd');best.setdefault('wd',e['q']);best['wd']=best['wd'] or e['q']
        if not best['g']: best['g']=fam_from('',e['n'],rel)
        best['rel']=rel
    elif re.search(r'kirche|kapelle|church|basilika|dom\b',e['n'],re.I) and not EXCL_NAME.search(e['n']):
        merged.append(dict(src='wd',n=e['n'],la=e['la'],lo=e['lo'],g=fam_from('',e['n'],rel),w='',den='',ids=['wd:'+e['q']],srcs={'wd'},wd=e['q'],rel=rel));wdadd+=1
# directory congregations: confirm a matching church or add as a separate congregation
dadd=0
for c in dirs:
    best=None
    for m in merged:
        if dist((c['la'],c['lo']),(m['la'],m['lo']))<60 and (toks(c['n'])&toks(m['n']) or m['g'] in (None,'X',c['g'],'I')) and 'C'!=m['g'] and 'E'!=m['g']: best=m;break
    if best and 'fk' not in best['srcs'] and 'dir' not in best['srcs']:
        best['srcs'].add(c['src']);best['g']=c['g'];best['dirn']=c['dirn'];best['den']=c['den'];best['n_dir']=c['n']
        for k in('w','a','z'):
            if not best.get(k): best[k]=c[k]
    else:
        c=dict(c);c['srcs']={c['src']};merged.append(c);dadd+=1
print('merged',len(merged),'wd added',wdadd,'dir added',dadd,'excluded',len(excl),collections.Counter(x[1] for x in excl))
json.dump(dict(cong=[dict(m,srcs=sorted(m['srcs'])) for m in merged],excl=excl,nog=nog),open(W+'churches0.json','w'),ensure_ascii=False,indent=0)
print(collections.Counter(m['g'] for m in merged))
print(collections.Counter(tuple(sorted(m['srcs'])) for m in merged))
print('no name',sum(1 for m in merged if not m['n']))
