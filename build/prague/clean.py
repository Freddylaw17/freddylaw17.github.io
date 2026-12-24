# clean the merged Prague list. The Archdiocese of Prague catalogue (katalog.apha.cz) lists every Catholic church and chapel with a
# "regular services" flag, monastery and rectoral churches included, so a Catholic or untagged OpenStreetMap/Wikidata point that
# the catalogue does not list with services is dropped. Hospital, care-home, convent, cemetery and wayside chapels are dropped
# unless a church body lists them as a congregation. Duplicate points of one congregation are merged. Denomination names set here.
import json,re,collections,math
import geopandas as gpd,pandas as pd
from shapely.geometry import Point
W='/tmp/pr/'
D=json.load(open(W+'churches0.json'));C=D['cong']
U=gpd.GeoDataFrame(pd.read_pickle(W+'units0.pkl'),crs=4326)
def unit(c):
    h=U[U.contains(Point(c['lo'],c['la']))];return (h.n.iloc[0],h.so.iloc[0]) if len(h) else (None,None)
def dist(a,b): return math.hypot((a['la']-b['la'])*111200,(a['lo']-b['lo'])*111320*0.6420)
BODY={'aph','cce','bjb','sda','sk','ang','ov'}
INST=re.compile(r'nemocni|hospic|domov(ě)? pro seniory|léčebn|vězen|hřbitov|pohřeb|hrob|kolumbári|klášterní kaple|kaple malých sester|bývalá|gloriet|rezidence|děkanství|konvent|zrcadlová kaple|kaplička|boží muka',re.I)
CHAPEL=re.compile(r'^\s*(kaple|kaplička|modlitebna v|oratoř)',re.I)
drop=[];keep=[]
for c in C:
    n=c.get('n_dir') or c['n'] or c.get('en') or ''
    body=bool(set(c['srcs'])&BODY)
    c['un'],c['dz']=unit(c)
    if c['un'] is None: drop.append((n,'outside the City of Prague'));continue
    if INST.search(n) and not (body and not re.search(r'nemocni|domov|hřbitov|klášterní kaple|malých sester',n,re.I)):
        drop.append((n,'hospital, care-home, convent, cemetery or other chapel, tomb or shrine'));continue
    if not body:
        if c['g'] in ('C',None) and c.get('den')!='greek_catholic':
            drop.append((n or '(no name)','Catholic or untagged building that the Archdiocese of Prague catalogue does not list with regular services'));continue
        if not n: drop.append(('(no name)','OpenStreetMap point with no name'));continue
        if c.get('bld')=='chapel' or CHAPEL.search(n):
            drop.append((n,'chapel that no church body lists as a congregation'));continue
    keep.append(c)
# merge duplicates: an OpenStreetMap/Wikidata-only point within 150 m of a listed congregation of the same family, or two unlisted points of one family within 100 m
out=[]
for c in sorted(keep,key=lambda c:-len(set(c['srcs'])&BODY)):
    body=bool(set(c['srcs'])&BODY)
    m=[k for k in out if k['g']==c['g'] and not body and ((k.get('den') or '')=='greek_catholic')==((c.get('den') or '')=='greek_catholic') and dist(k,c)<(150 if 'greek_catholic'!=c.get('den') else 60)]
    if m: m[0]['ids']+=c['ids'];m[0]['srcs']=sorted(set(m[0]['srcs'])|set(c['srcs']));continue
    out.append(c)
keep=out
# same listing twice (Salvation Army corps and its social centre)
keep=[c for c in keep if (c.get('n_dir') or c['n'])!='Armáda spásy']
# former churches now used as community centres (Radio Prague on Žižkostel; heritage record and Novinky on Milíčova modlitebna)
for c in [c for c in keep if c['n'] in ('Žižkův sbor','Milíčova modlitebna')]:
    keep.remove(c);drop.append((c['n'],'former church now a community centre, no congregation'))
CATH=('Catholic Church – Archdiocese of Prague','Římskokatolická církev – Arcidiecéze pražská')
TRAD={'greek_catholic':('Greek Catholic Church – Apostolic Exarchate in the Czech Republic','Řeckokatolická církev – Apoštolský exarchát v ČR'),
 'czechoslovak_hussite':('Czechoslovak Hussite Church','Církev československá husitská (CČSH)'),
 'orthodox':('Orthodox Church of the Czech Lands and Slovakia','Pravoslavná církev v českých zemích a na Slovensku'),
 'russian_orthodox':('Russian Orthodox Church (Moscow Patriarchate, podvorie in Prague)','Ruská pravoslavná církev (podvorje Moskevského patriarchátu)'),
 'greek_orthodox':('Orthodox Church of the Czech Lands and Slovakia','Pravoslavná církev v českých zemích a na Slovensku'),
 'old_catholic':('Old Catholic Church in the Czech Republic','Starokatolická církev v ČR'),
 'czech_brethren':('Evangelical Church of Czech Brethren (ČCE)','Českobratrská církev evangelická (ČCE)')}
FAMDEN={'H':TRAD['czechoslovak_hussite'],'O':TRAD['orthodox'],'K':TRAD['old_catholic'],'E':TRAD['czech_brethren'],
 'B':('Church of Brethren (Církev bratrská)','Církev bratrská'),'P':('Baptist Union in the Czech Republic (BJB)','Bratrská jednota baptistů (BJB)')}
for c in keep:
    d=c.get('den') or ''
    if 'aph' in c['srcs']:
        c['g']='C';c['den'],c['den_cs']=CATH;c['ev']='Archdiocese of Prague catalogue (regular services)';continue
    if d and not re.fullmatch(r'[a-z_;]+',d): c.setdefault('ev','church body list or website');continue
    if d in TRAD: c['den'],c['den_cs']=TRAD[d];c['ev']='OpenStreetMap denomination tag'
    elif c['g'] in FAMDEN: c['den'],c['den_cs']=FAMDEN[c['g']];c['ev']='OpenStreetMap name'
    else: c['den'],c['den_cs'],c['ev']='Protestant (OpenStreetMap tag; congregation not on a church body list)','protestantská (tag OpenStreetMap; sbor není na seznamu církve)','OpenStreetMap denomination tag'
    if not c.get('g'): c['g']='X'
print('kept',len(keep),'dropped',len(drop));print(collections.Counter(c['g'] for c in keep));print(collections.Counter(x[1] for x in drop))
for c in keep:
    if not (set(c['srcs'])&BODY): print('UNLISTED',c['g'],c['n'],c['den'],c['srcs'],c['un'])
json.dump(dict(cong=keep,drop=drop,excl=D['excl'],nog=D['nog']),open(W+'churches1.json','w'),ensure_ascii=False,indent=0)
