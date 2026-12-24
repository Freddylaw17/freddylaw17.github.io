# Warsaw churches: merge the Archdiocese of Warsaw parish list (archwwa.pl), OpenStreetMap, Wikidata (confirmation only)
# and church-body lists (Baptist Union, Church of God in Christ, Seventh-day Adventists, Methodists, Polish Catholic Church);
# classify family; leave out non-mainstream groups, chapels, institutional chapels.
import json,re,math,collections,sys
import geopandas as gpd,pandas as pd
from shapely.geometry import Point
from shapely.prepared import prep
sys.path.insert(0,'/tmp/wa/build');from geo import geocode,fold
W='/tmp/wa/';R=W+'raw/'
U=gpd.GeoDataFrame(pd.read_pickle(W+'units0.pkl'),crs=4326);MO=prep(U.union_all())
def inW(la,lo): return MO.contains(Point(lo,la))
def norm(s): return re.sub(r'[^0-9a-z ]',' ',fold(s or ''))
STOP=set('kosciol kosciola parafia parafii pw p w sw swietego swietej swietych matki bozej najswietszej maryi panny nmp boga bozego pana panskiego chrystusa jezusa rzymskokatolicka rzymskokatolicki rektoralny rektoralna bazylika sanktuarium kaplica cerkiew zbor zboru w na warszawa warszawie i ii blogoslawionego bl'.split())
def toks(s): return {t[:6] for t in norm(s).split() if len(t)>2 and t not in STOP}
def dist(a,b): return math.hypot((a[0]-b[0])*111200,(a[1]-b[1])*111320*math.cos(math.radians(52.23)))
EXCL_DEN={'jehovahs_witness','mormon','latter_day_saints','christian_science','unification','unitarian','spiritist','new_apostolic','bible_students'}
EXCL_NAME=re.compile(r'świadk[óo]w jehowy|sala królestwa|sala zgromadzeń|świętych w dniach ostatnich|mormon|badacz[ey] pisma|chrześcijańska nauka|kościół zjednoczeniowy|kościół katolicki mariawitów|schulza 5',re.I)
def fam(den,name,extra=''):
    d=(den or '').lower();n=norm(name)+' '+norm(extra)
    if 'adventist' in d or 'adwentyst' in n: return 'D'
    if d in('orthodox','polish_orthodox','russian_orthodox','ukrainian_orthodox','armenian_apostolic','georgian_orthodox') or re.search(r'prawoslaw|cerkiew(?!.*grekokat)|ormiansk',n) and 'greek_catholic' not in d: return 'O'
    if d in('polish_catholic','old_catholic','mariavite','polish_national_catholic') or re.search(r'polskokatol|starokatol|mariawit|pnkk',n): return 'K'
    if d in('catholic','roman_catholic','latin','greek_catholic','fsspx','roman_catholic;greek_catholic') or re.search(r'grekokatol|katolick|rzymskokat|parafia pw|bazylika|sanktuarium|kosciol pw|kosciol rektoralny',n): return 'C'
    if 'lutheran' in d or re.search(r'ewangelicko augsburs|luteran',n): return 'L'
    if 'reformed' in d or 'ewangelicko reformowan' in n: return 'L'
    if 'baptist' in d or 'baptyst' in n: return 'P'
    if d in('pentecostal','charismatic') or re.search(r'zielonoswiat|charyzmat|kosciol bozy w chrystusie',n): return 'T'
    if 'anglican' in d or 'anglikan' in n: return 'A'
    if d in('evangelical','protestant','methodist','presbyterian','quaker','free_church') or re.search(r'ewangeliczn|metodyst|spolecznosc chrzescijanska|wolnych chrzescijan|chrystusow|protestanc|international christian|koreansk',n): return 'V'
    return None
out=[]
# ---------- 1. Archdiocese of Warsaw parish list (left bank)
nog=[]
for p in json.load(open(R+'aw_parishes.json')):
    if not p['n'].startswith('Warszawa'): continue
    nm=re.sub(r'^Warszawa[.,]?\s*','',p['n']).strip()
    a=next((x for x in p['addr'] if re.search(r'\d',x) and not re.match(r'\d\d-\d{3}',x)),'')
    pc=next((x for x in p['addr'] if re.match(r'\d\d-\d{3}',x)),'')
    if not a: nog.append((nm,'no address on the list'));continue
    ll,how=geocode(a)
    if not ll or not inW(*ll): nog.append((nm,'not geocoded inside Warsaw: '+a));continue
    w=p['w'];w=('https://'+w) if w and not w.startswith('http') else w
    out.append(dict(src='aw',n='Parafia '+nm[0].lower()+nm[1:] if not re.match(r'(Bazylika|Sanktuarium|Parafia|Katedra|Kościół)',nm) else nm,la=ll[0],lo=ll[1],g='C',den='Catholic Church – Archdiocese of Warsaw',den_pl='Kościół rzymskokatolicki – archidiecezja warszawska',w=w,a=a,ids=['aw:'+nm]))
naw=len(out)
# ---------- 2. OSM
excl=[]
for k,i,la,lo,t in json.load(open(W+'osm_pow.json')):
    if not inW(la,lo): continue
    n=t.get('name') or t.get('name:pl') or '';den=t.get('denomination','')
    if den in EXCL_DEN or EXCL_NAME.search(n+' '+t.get('operator','')+' '+t.get('addr:street','')+' '+t.get('addr:housenumber','')): excl.append((n,den or 'name','osm'));continue
    if t.get('disused') or t.get('abandoned') or 'disused:amenity' in t or t.get('building')=='construction' or t.get('construction'): excl.append((n,'disused or under construction','osm-skip'));continue
    out.append(dict(src='osm',n=n,la=la,lo=lo,g=fam(den,n,t.get('operator','')),w=t.get('website') or t.get('contact:website') or '',den=den,ids=['osm:%s%s'%(k,i)],
        a=' '.join(x for x in [t.get('addr:street',''),t.get('addr:housenumber','')] if x),wd=t.get('wikidata',''),bld=t.get('building',''),en=t.get('name:en','')))
# ---------- 3. Wikidata (confirmation only)
WD={}
for b in json.load(open(R+'wd.json'))['results']['bindings']:
    q=b['i']['value'].rsplit('/',1)[1];c=re.findall(r'[-\d.]+',b['c']['value']);lo,la=float(c[0]),float(c[1])
    e=WD.setdefault(q,dict(q=q,n=b.get('iLabel',{}).get('value',''),en=b.get('en',{}).get('value',''),la=la,lo=lo,rel=set(),inst=set(),dis=False))
    if 'relLabel' in b: e['rel'].add(b['relLabel']['value'])
    e['inst'].add(b.get('instLabel',{}).get('value',''))
    if 'dis' in b: e['dis']=True
WDL=[e for e in WD.values() if inW(e['la'],e['lo']) and not e['dis']]
# ---------- 4. church-body lists
BODY={'bap':('P','Baptist Union of Poland (Kościół Chrześcijan Baptystów w RP)','Kościół Chrześcijan Baptystów w RP','Baptist Union list'),
 'kbw':('T','Church of God in Christ (Kościół Boży w Chrystusie)','Kościół Boży w Chrystusie','Church of God in Christ list'),
 'sda':('D','Seventh-day Adventist Church in Poland','Kościół Adwentystów Dnia Siódmego w RP','Adventist list'),
 'met':('V','Evangelical Methodist Church in Poland','Kościół Ewangelicko-Metodystyczny w RP','Methodist list'),
 'pk':('K','Polish Catholic Church (Old Catholic, Union of Utrecht)','Kościół Polskokatolicki w RP','Polish Catholic Church list')}
dirs=[]
for src,n,a,w in json.load(open(R+'dirs.json')):
    g,den,denpl,dn=BODY[src];ll,how=geocode(a)
    if not ll or not inW(*ll): nog.append((n,'not geocoded: '+a));continue
    dirs.append(dict(src=src,n=n,la=ll[0],lo=ll[1],g=g,w=w,den=den,den_pl=denpl,ids=[src+':'+n],a=re.sub(r'^(ul\.|Ul\.)\s*','',a),dirn=dn))
for n in ['Centrum Uwielbienia Pentecost','Ekklesia International','Społeczność Formacja Transformacja','Kościół Doxa','Misja Wiary Apostolskiej','Wspólnota Dom Jezusa']:
    nog.append((n,'Church of God in Christ list gives no service address'))
print('archdiocese',naw,'osm',sum(1 for c in out if c['src']=='osm'),'wd',len(WDL),'dirs',len(dirs),'not used',nog)
# ---------- merge
def similar(a,b): return bool(toks(a['n'])&toks(b['n']))
merged=[]
for c in sorted(out,key=lambda c:{'osm':0,'aw':1}[c['src']]):
    best=None;bd=1e9
    for m in merged:
        d=dist((c['la'],c['lo']),(m['la'],m['lo']))
        if d>300: continue
        if c['src']=='aw' and ('aw' in m['srcs'] or m['g'] not in ('C',None)): continue
        ok=(d<40 and (similar(c,m) or not m['n'] or c['src']!=m['src'])) or (d<300 and similar(c,m) and c['src']!=list(m['srcs'])[0]) or (c['src']=='aw' and d<120 and re.search(r'^(Kościół|Bazylika|Sanktuarium|Kolegiata|Katedra|Parafia)',m['n'] or '') and not re.search(r'^Kaplica',m['n'] or ''))
        if ok and d<bd: best,bd=m,d
    if best:
        best['srcs'].add(c['src']);best['ids']+=c['ids']
        for k in('w','a','wd','den_pl','en'):
            if not best.get(k) and c.get(k): best[k]=c[k]
        if c['src']=='aw':
            best['n_dir']=c['n'];best['den']=c['den'];best['den_pl']=c['den_pl'];best['g']='C';best['a']=c['a'] or best.get('a','');best['dirn']='Archdiocese'
        if not best['n'] and c['n']: best['n']=c['n']
        if not best['g']: best['g']=c['g']
    else:
        c=dict(c);c['srcs']={c['src']};merged.append(c)
for e in WDL:
    best=None;bd=1e9
    for m in merged:
        d=dist((e['la'],e['lo']),(m['la'],m['lo']))
        if (m.get('wd')==e['q']) or ((d<40 or (d<200 and toks(e['n'])&toks(m['n']))) and d<bd): best,bd=m,(0 if m.get('wd')==e['q'] else d)
    if best:
        best['srcs'].add('wd');best['wd']=best.get('wd') or e['q'];best['rel']=' '.join(e['rel'])
        if not best.get('en') and e['en']: best['en']=e['en']
        if not best['g']: best['g']=fam('',e['n'],best['rel']+' '+' '.join(e['inst']))
    elif e['inst']&{'kościół parafialny','kościół protestancki'} and not EXCL_NAME.search(e['n']):
        g='V' if 'kościół protestancki' in e['inst'] else 'C'
        den,denpl=('Free Christians (Kościół Wolnych Chrześcijan)','Kościół Wolnych Chrześcijan') if 'Wolnych' in e['n'] else ('','')
        merged.append(dict(src='wd',n=re.sub(r' w Warszawie$','',e['n']),la=e['la'],lo=e['lo'],g=g,w='',den=den,den_pl=denpl,ids=['wd:'+e['q']],srcs={'wd'},wd=e['q'],en=e['en'],a=''))
dadd=0
for c in dirs:
    best=None;bd=1e9
    for m in merged:
        d=dist((c['la'],c['lo']),(m['la'],m['lo']))
        if ((d<120 and (similar(c,m) or m['g'] in (None,'X'))) or (d<40 and m['g']==c['g']) or (d<500 and similar(c,m) and m['g']==c['g'])) and m['g'] not in ('C','O') and d<bd: best,bd=m,d
    if best and not (best['srcs']&set(BODY)):
        best['srcs'].add(c['src']);best['g']=c['g'];best['dirn']=c['dirn'];best['den']=c['den'];best['den_pl']=c['den_pl'];best['n_dir']=c['n']
        for k in('w','a'):
            if not best.get(k): best[k]=c[k]
    else:
        c=dict(c);c['srcs']={c['src']};merged.append(c);dadd+=1
print('merged',len(merged),'dir added',dadd,'excluded',len(excl),collections.Counter(x[1] for x in excl))
json.dump(dict(cong=[dict(m,srcs=sorted(m['srcs'])) for m in merged],excl=excl,nog=nog),open(W+'churches0.json','w'),ensure_ascii=False,indent=0)
print(collections.Counter(m['g'] for m in merged));print(collections.Counter(tuple(sorted(m['srcs'])) for m in merged))
