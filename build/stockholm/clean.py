# clean the merged Warsaw list: drop chapels (house, convent, hospital, prison, cemetery, airport, adoration), wayside shrines,
# unnamed rooms and churches under construction unless a church body lists them; merge duplicate OSM points; set traditions
import json,re,collections,math
import geopandas as gpd,pandas as pd
from shapely.geometry import Point
W='/tmp/wa/'
D=json.load(open(W+'churches0.json'));C=D['cong']
U=gpd.GeoDataFrame(pd.read_pickle(W+'units0.pkl'),crs=4326)
RIGHT={'Praga-Północ','Praga-Południe','Targówek','Białołęka','Rembertów','Wawer','Wesoła'}
def dz(c):
    p=Point(c['lo'],c['la']);h=U[U.contains(p)];return h.dz.iloc[0] if len(h) else None
CHAPEL=re.compile(r'^\s*(kaplica|kapliczka|dom zakonny|sala\b)',re.I)
INST=re.compile(r'szpital|więzien|areszt|cmentarn|przedpogrzeb|zamkow|lotnisk|kapelania|hospicj|wieczystej adoracji|na miejscu objawień|halpertów',re.I)
KEEP_CH=re.compile(r'kaplica (kościoła|wspólnoty)|tymczasowa kaplica parafialna|kaplica akademicka|prawosławn',re.I)
def dist(a,b): return math.hypot((a['la']-b['la'])*111200,(a['lo']-b['lo'])*111320*0.6127)
drop=[];keep=[]
for c in C:
    n=c.get('n_dir') or c['n'] or ''
    body=bool(set(c['srcs'])-{'osm','wd'})
    if re.search(r'w budowie',n,re.I): drop.append((n,'under construction'));continue
    if not body and INST.search(n+' '+(c.get('w') or '')): drop.append((n,'hospital, prison, cemetery, castle, airport or adoration chapel, or a shrine'));continue
    if not body and CHAPEL.search(n) and not KEEP_CH.search(n): drop.append((n,'house, convent or other chapel that no church body lists as a parish or congregation'));continue
    if not body and c.get('bld') in ('wayside_shrine','presbytery','convent','kindergarten'): drop.append((n or '(no name)','not a church building (shrine, presbytery, convent)'));continue
    if not n and c.get('bld') not in ('church','cathedral'): drop.append(('(no name)','OpenStreetMap point with no name, not mapped as a church building'));continue
    dup=[k for k in keep if k['g']==c['g'] and n and ((dist(k,c)<120 and (k['n'] or '')==(c['n'] or '')) or (dist(k,c)<150 and re.sub(r'\bpw\.?\s*','',k['n'] or '')==re.sub(r'\bpw\.?\s*','',c['n'] or '')))]
    if dup: dup[0]['ids']+=c['ids'];dup[0]['srcs']=sorted(set(dup[0]['srcs'])|set(c['srcs']));continue
    keep.append(c)
TRAD={'greek_catholic':('Ukrainian Greek Catholic Church','Kościół greckokatolicki (ukraiński)'),'roman_catholic;greek_catholic':('Catholic Church (Latin and Greek Catholic)','Kościół katolicki (obrządek łaciński i greckokatolicki)'),
 'fsspx':('Society of St Pius X (traditionalist Catholic, not in full communion with Rome)','Bractwo Kapłańskie Świętego Piusa X (tradycjonalistyczni katolicy)'),
 'mariavite':('Old Catholic Mariavite Church','Kościół Starokatolicki Mariawitów'),'old_catholic':('Polish National Catholic Church (PNCC)','Polskokatolicki Kościół Narodowy (PNKK)'),
 'orthodox':('Polish Autocephalous Orthodox Church','Polski Autokefaliczny Kościół Prawosławny'),'polish_orthodox':('Polish Autocephalous Orthodox Church','Polski Autokefaliczny Kościół Prawosławny'),
 'reformed':('Evangelical Reformed Church in Poland','Kościół Ewangelicko-Reformowany w RP'),'lutheran':('Evangelical Church of the Augsburg Confession in Poland (Lutheran)','Kościół Ewangelicko-Augsburski w RP'),
 'quaker':('Religious Society of Friends (Quakers)','Religijne Towarzystwo Przyjaciół (kwakrzy)')}
NAMED=[(r'Ewangelicznych Chrześcijan','V','Church of Evangelical Christians (Kościół Ewangelicznych Chrześcijan)','Kościół Ewangelicznych Chrześcijan','church website z10.pl and Polish Wikipedia'),
 (r'Puławska|LIFE Kościół','V','Church of Christ in Poland (Kościół Chrystusowy w RP)','Kościół Chrystusowy w RP','OpenStreetMap operator tag and the church website'),
 (r'Społeczność Chrześcijańska Zachód','V','Church of Christ in Poland (Kościół Chrystusowy w RP)','Kościół Chrystusowy w RP','church website schzachod.pl'),
 (r'Społeczność Chrześcijańska Północ','V','Church of Christ in Poland (Kościół Chrystusowy w RP)','Kościół Chrystusowy w RP','name: the Zachód community’s website says several Warsaw “Społeczność Chrześcijańska” churches belong to the Church of Christ'),
 (r'^Kościół Zielonoświątkowy','T','Pentecostal Church in Poland (Kościół Zielonoświątkowy)','Kościół Zielonoświątkowy w RP','name and OpenStreetMap denomination tag'),
 (r'Kościół dla Warszawy','T','Pentecostal (OpenStreetMap denomination tag)','zielonoświątkowy (tag OpenStreetMap)','OpenStreetMap denomination tag'),
 (r'Wspólnoty Odkupionych','T','Redeemed Christian Church of God (Pentecostal)','Redeemed Christian Church of God (zielonoświątkowy)','name')]
for c in keep:
    n=c.get('n_dir') or c['n'] or '';c['dz']=dz(c)
    if c.get('den') and not re.fullmatch(r'[a-z_;]+',c['den']): c.setdefault('ev','list');continue
    d=c.get('den') or ''
    for rx,g,en,pl,ev in NAMED:
        if re.search(rx,n): c['g'],c['den'],c['den_pl'],c['ev']=g,en,pl,ev;break
    else:
        if d in TRAD: c['den'],c['den_pl']=TRAD[d];c['ev']='OpenStreetMap denomination tag'
        elif c['g']=='C' or d in ('roman_catholic','catholic'):
            c['g']='C'
            if c['dz'] in RIGHT: c['den'],c['den_pl']='Catholic Church – Diocese of Warsaw-Praga','Kościół rzymskokatolicki – diecezja warszawsko-praska'
            else: c['den'],c['den_pl']='Catholic Church – Archdiocese of Warsaw (not on its parish list: rectoral, monastery or other church)','Kościół rzymskokatolicki – archidiecezja warszawska (poza listą parafii: kościół rektoralny, zakonny lub inny)'
            c['ev']='OpenStreetMap denomination tag; diocese from the Vistula boundary'
        else: c['den'],c['den_pl'],c['ev']='','',''
    if not c.get('g'): c['g']='X'
print('kept',len(keep),'dropped',len(drop));print(collections.Counter(c['g'] for c in keep));print(collections.Counter(x[1] for x in drop))
for c in keep:
    if c['g'] in ('X',): print('X',c['n'],c['srcs'],c.get('a'))
json.dump(dict(cong=keep,drop=drop,excl=D['excl'],nog=D['nog']),open(W+'churches1.json','w'),ensure_ascii=False,indent=0)
