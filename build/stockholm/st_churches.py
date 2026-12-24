# Stockholm churches: OpenStreetMap places of worship + Wikidata church items + hand-checked Overture Maps listings;
# family and denomination from OSM tag, Wikidata, church body or name; non-mainstream groups and non-congregational chapels left out.
import json,re,math,collections
import geopandas as gpd,pandas as pd
from shapely.geometry import Point
from shapely.prepared import prep
W='/tmp/st/';R=W+'raw/'
PK=prep(gpd.read_file(R+'deso25.json').union_all())
def inS(la,lo): return PK.contains(Point(lo,la))
def dist(a,b): return math.hypot((a[0]-b[0])*111200,(a[1]-b[1])*111320*math.cos(math.radians(59.33)))
DEN={ # family, English denomination, Swedish denomination
 'S':('Church of Sweden','Svenska kyrkan'),'S_efs':('Church of Sweden – EFS mission congregation','Svenska kyrkan – EFS-församling'),
 'L_no':('Church of Norway (Norwegian seamen’s church)','Norska kyrkan (sjömanskyrkan)'),
 'C':('Catholic Church – Diocese of Stockholm','Katolska kyrkan – Stockholms katolska stift'),
 'C_mar':('Maronite Catholic Church','Maronitiska katolska kyrkan'),'C_syr':('Syriac Catholic Church','Syrisk-katolska kyrkan'),
 'O_syr':('Syriac Orthodox Church','Syrisk-ortodoxa kyrkan'),'O_cop':('Coptic Orthodox Church','Koptisk-ortodoxa kyrkan'),'O_gr':('Greek Orthodox Metropolis of Sweden','Grekisk-ortodoxa metropolitdömet i Sverige'),
 'O_ser':('Serbian Orthodox Church','Serbisk-ortodoxa kyrkan'),'O_eth':('Ethiopian Orthodox Tewahedo Church','Etiopisk-ortodoxa Tewahedokyrkan'),'O_eri':('Eritrean Orthodox Tewahedo Church','Eritreansk-ortodoxa Tewahedokyrkan'),
 'O_bul':('Bulgarian Orthodox Church','Bulgarisk-ortodoxa kyrkan'),'O_rus':('Russian Orthodox Church','Rysk-ortodoxa kyrkan'),'O_rom':('Romanian Orthodox Church','Rumänsk-ortodoxa kyrkan'),
 'O_fin':('Orthodox Church (Finnish-speaking parish)','Ortodoxa kyrkan (finskspråkig församling)'),'O':('Orthodox Church','Ortodoxa kyrkan'),
 'U':('Uniting Church in Sweden (Equmeniakyrkan)','Equmeniakyrkan'),'U_met':('Uniting Church in Sweden (Equmeniakyrkan), Methodist congregation','Equmeniakyrkan, metodistförsamling'),
 'P':('Baptist','Baptister'),'P_efk':('Evangelical Free Church (EFK), Baptist congregation','Evangeliska Frikyrkan (EFK), baptistförsamling'),
 'T_pingst':('Pentecostal Movement in Sweden (Pingst)','Pingströrelsen (Pingst)'),'T':('Pentecostal and charismatic','Pingst- och karismatisk'),
 'T_hill':('Hillsong Church','Hillsong Church'),'T_rccg':('Redeemed Christian Church of God','Redeemed Christian Church of God'),'T_cop':('The Church of Pentecost','The Church of Pentecost'),
 'T_vin':('Vineyard churches','Vineyard'),'T_uckg':('Universal Church of the Kingdom of God','Universal Church of the Kingdom of God'),'T_fg':('Full Gospel church (Pentecostal)','Full Gospel-församling (pingst)'),
 'T_sos':('SOS Church network (charismatic)','SOS Church-nätverket (karismatisk)'),'T_wao':('We Are One church network (charismatic)','We Are One-nätverket (karismatisk)'),
 'V_sa':('Salvation Army','Frälsningsarmén'),'V_ref':('French Reformed Church','Franska reformerta församlingen'),'V_mor':('Moravian Church (Evangeliska Brödraförsamlingen)','Evangeliska Brödraförsamlingen (herrnhutisk)'),
 'V_q':('Religious Society of Friends (Quakers)','Vännernas samfund (kväkare)'),'V_na':('New Apostolic Church','Nyapostoliska kyrkan'),'V_cal':('Calvary Chapel','Calvary Chapel'),
 'V_icoc':('International Churches of Christ','International Churches of Christ'),'V':('Evangelical free church','Evangelisk frikyrka'),'V_efk':('Evangelical Free Church (EFK)','Evangeliska Frikyrkan (EFK)'),'P_elim':('Evangelical Free Church (EFK) and Uniting Church in Sweden, Baptist congregation','Evangeliska Frikyrkan (EFK) och Equmeniakyrkan, baptistförsamling'),
 'A':('Church of England – Diocese in Europe','Engelska kyrkan – Diocese in Europe'),'D':('Seventh-day Adventist Church','Sjundedags adventistsamfundet'),'X':('','')}
EXCL_DEN={'jehovahs_witness','mormon','latter_day_saints','swedenborgian','liberal_catholic','christian_science','spiritualist','unification'}
EXCL_NAME=re.compile(r'jehovas|rikets sal|sista dagars|swedenborg|nya kyrkan|liberala katolska|kristi vetenskap|kristensamfundet|spiritualist',re.I)
# not counted: burial and cemetery chapels, museum churches, institutional chapels (no congregation of their own)
DROP=re.compile(r'^(Galärvarvskapellet|Skogskapellet|Uppståndelsekapellet|Riddarholmskyrkan|Seglora kyrka|Rosens kapell|Liljans kapell|Hässelby kapell|Khadija center Kista|Masjid Aysha)$')
OVR={ # per-name overrides of the OSM tag (checked)
 'Sankt Johannes kyrka':'S','Kronprinsesse Märthas kirke':'L_no','Betlehemskyrkan':'S_efs','Roseniuskyrkan':'S_efs','Hammarbykyrkan':'S_efs',
 'Franska reformerta kyrkan':'V_ref','Frälsningsarmén':'V_sa','Frälsningsarméns tempel':'V_sa','Kväkargården':'V_q','Nyapostoliska kyrkan':'V_na',
 'Korskyrkan':'P_efk','Citykyrkan':'T_pingst','Filadelfiakyrkan':'T_pingst','Finska Filadelfia':'T_pingst','Pingstkyrkan':'T_pingst','We Are One Church':'T_wao',
 'Kristi förklarings ortodoxa kyrka':'O_bul','Sankt Georgios kyrka':'O_gr','Engelska kyrkan':'A','Den helige Marouns kyrka':'C_mar','De heliga martyrernas syrianska katolska kyrka':'C_syr',
 'Rehabot Stockholm':'T','New Life Church':'V_efk','Folkungakyrkan':'P_elim','Internationella Evangeliska Missionen':'T'}
TAG={'lutheran':'S','church_of_sweden':'S','uniting_church_in_sweden':'U','pentecostal':'T','charismatic':'T','baptist':'P','evangelical':'V','protestant':'V','catholic':'C','roman_catholic':'C',
 'syriac_orthodox':'O_syr','coptic_orthodox':'O_cop','greek_orthodox':'O_gr','serbian_orthodox':'O_ser','ethiopian_orthodox':'O_eth','eritrean_orthodox':'O_eri','orthodox':'O',
 'salvation_army':'V_sa','seventh_day_adventist':'D','anglican':'A','quaker':'V_q','new_apostolic':'V_na','maronite':'C_mar','syriac_catholic':'C_syr'}
out=[];excl=[];drop=[]
for k,i,la,lo,t in json.load(open(W+'osm_pow.json')):
    if not inS(la,lo): continue
    n=t.get('name') or '';den=t.get('denomination','')
    if den in EXCL_DEN or EXCL_NAME.search(n): excl.append((n,den or 'name'));continue
    if not n or DROP.match(n): drop.append(n or '(no name)');continue
    key=OVR.get(n) or TAG.get(den) or 'X'
    out.append(dict(src='osm',n=n,la=la,lo=lo,k=key,w=t.get('website') or t.get('contact:website') or '',ids=['osm:%s%s'%(k,i)],
        a=' '.join(x for x in [t.get('addr:street',''),t.get('addr:housenumber','')] if x),wd=t.get('wikidata',''),en=t.get('name:en',''),ev='OpenStreetMap denomination tag' if n not in OVR else 'church body or website'))
# Wikidata items with no OpenStreetMap place of worship (checked one by one: active churches only)
WDADD={'Q10493971':'S','Q10531787':'S','Q10534724':'U','Q70446378':'S','Q18292234':'S','Q10701692':'U_met','Q10718775':'S'}
WD={}
for b in json.load(open(R+'wd.json'))['results']['bindings']:
    q=b['item']['value'].rsplit('/',1)[1];c=re.findall(r'[-\d.]+',b['coord']['value'])
    WD.setdefault(q,dict(q=q,n=b.get('svLabel',b.get('itemLabel',{})).get('value',''),en=b.get('itemLabel',{}).get('value',''),la=float(c[1]),lo=float(c[0])))
for q,key in WDADD.items():
    e=WD[q];out.append(dict(src='wd',n=re.sub(r', Stockholm$','',e['n']),la=e['la'],lo=e['lo'],k=key,w='',ids=['wd:'+q],a='',wd=q,en=e['en'] if e['en']!=e['n'] else '',ev='Wikidata and church body'))
# Overture Maps listings with no OpenStreetMap or Wikidata place (checked one by one; same-building duplicates of a listed church left out)
OV=[('Calvary Stockholm','V_cal'),('Immanuelskyrkans Forsamling',None),('Evangeliska Brödraförsamlingen','V_mor'),('Filadelfiakyrka Spånga Västerort','T_pingst'),
 ('Fridhemskyrkan','V'),('Frälsningsarmén Söderkåren','V_sa'),('Frälsningsarmén Vasakåren','V_sa'),('Full Gospel Eritrean Church Stockholm','T_fg'),('Grace Church Stockholm','V'),
 ('Heliga Konstantin och Helena Ortodoxa Församling','O'),('Helige Nikolai Ortodoxa Kyrka','O_fin'),('Hillsong Church Nalen, City/Östermalm','T_hill'),('Hässelby Villastad Kyrka',None),
 ('IMC STHLM (Official)','T'),('Iglesia Emanuel','V'),('Jerusalem Evangelic Church','V'),('Kristi Församling i Stockholm','V_icoc'),('Kvarterskyrkan på kajen','S'),
 ('Misión Evangélica Internacional',None),('Pingstkyrkan Bredäng','T_pingst'),('RCCG The Gateway Church','T_rccg'),('Redimida Estocolmo','T'),
 ('Rumänska Ortodoxa Kyrkan','O_rom'),('Ryska Ortodoxa Kyrkan','O_rus'),('SOS Church Stockholm','T_sos'),('Shalam Ministries International Church Stockholm','T'),
 ('Stockholm International Christian Church','V'),('The Church of Pentecost - Sweden','T_cop'),('Universal Church Of The Kingdom Of God Helpcentre','T_uckg'),
 ('Vineyard Hope of Life Stockholm','T_vin'),('Yewongel Berhan Church YBC Stockholm','T'),('Mision Internacional RedCristo','T'),('Kebron International Apostolic Ministry','T'),
 ('Medhanealem church - በስቶክሆልም ስዊድን የደብረሰላም መድኃኔዓለም ቤተክርስቲያን','O_eth'),('Divine Harvest Center','T'),('Stockholms Adventkyrka','D'),('Frälsningsarmén','V_sa')]
NICE={'Immanuelskyrkans Forsamling':'Immanuelskyrkan','Filadelfiakyrka Spånga Västerort':'Filadelfiakyrkan Västerort','Hillsong Church Nalen, City/Östermalm':'Hillsong Church Stockholm',
 'IMC STHLM (Official)':'IMC Stockholm','Redimida Estocolmo':'Iglesia Redimida de Dios Estocolmo','The Church of Pentecost - Sweden':'The Church of Pentecost Stockholm',
 'Universal Church Of The Kingdom Of God Helpcentre':'Universal Church (UCKG) Stockholm','Medhanealem church - በስቶክሆልም ስዊድን የደብረሰላም መድኃኔዓለም ቤተክርስቲያን':'Debre Selam Medhanealem Church',
 'Kristi Församling i Stockholm':'Kristi Församling','Frälsningsarmén':'Frälsningsarmén Söder (Södermannagatan)','Yewongel Berhan Church YBC Stockholm':'Yewongel Berhan Church','Pingstkyrkan Bredäng':'Pingstkyrkan Bredäng (Patmos)'}
ov=pd.read_pickle(W+'ov_in.pkl')
def first(x):
    try: return list(x)[0]
    except: return ''
def addr(x):
    try: return x[0]['freeform'] or ''
    except: return ''
for nm,key in OV:
    r=ov[ov.name==nm]
    if not len(r): print('missing overture',nm);continue
    r=r.sort_values('confidence',ascending=False).iloc[0]
    w=first(r.websites)
    if re.search(r'gmail|yahoo|hotmail|facebook\.com/profile|youtube|linktr',w or ''): w=''
    out.append(dict(src='ov',n=NICE.get(nm,nm),la=float(r.la),lo=float(r.lo),k=key,w=w,ids=['ov:'+r.id[:16]],a=addr(r.addresses),wd='',en='',ev='church body or website' if key not in ('V','T',None) else 'name and listing'))
# merge: same church from two sources within 120 m with a shared name word, or within 40 m
def toks(s): return {t for t in re.findall(r'[a-zåäöéü]{4,}',(s or '').lower()) if t not in ('kyrka','kyrkan','church','stockholm','församling','forsamling','sankt','sankta','official')}
merged=[]
for c in sorted(out,key=lambda c:{'osm':0,'wd':1,'ov':2}[c['src']]):
    best=None
    for m in merged:
        d=dist((c['la'],c['lo']),(m['la'],m['lo']))
        if (d<120 and toks(c['n'])&toks(m['n'])) or (d<40 and c['src']!=list(m['srcs'])[0]):
            best=m;break
    if best:
        best['srcs'].add(c['src']);best['ids']+=c['ids']
        for k in ('w','a','wd','en'):
            if not best.get(k) and c.get(k): best[k]=c[k]
        if best['k'] in (None,'X','V','T') and c['k'] not in (None,'X'): best['k']=c['k'];best['ev']=c['ev']
    else:
        c=dict(c);c['srcs']={c['src']};merged.append(c)

# confirmation only: Wikidata items and any Overture listing naming the same church nearby
for e in WD.values():
    if not inS(e['la'],e['lo']): continue
    for m in merged:
        d=dist((e['la'],e['lo']),(m['la'],m['lo']))
        if m.get('wd')==e['q'] or (d<150 and toks(e['n'])&toks(m['n'])) or (d<150 and toks(e['en'])&toks(m['n'])):
            m['srcs'].add('wd');m['wd']=m.get('wd') or e['q']
            if not m.get('en') and e['en'] and e['en']!=e['n'] and not re.search(r'\bQ\d+',e['en']): m['en']=e['en']
            break
for r in ov.itertuples():
    for m in merged:
        d=dist((r.la,r.lo),(m['la'],m['lo']))
        if d<150 and toks(r.name)&toks(m['n']):
            m['srcs'].add('ov')
            if not m.get('a'): m['a']=addr(r.addresses)
            break
for m in merged:
    if m['k'] is None: m['k']='X'
    m['g']=m['k'].split('_')[0];m['den'],m['den_sv']=DEN[m['k']]
print('merged',len(merged),collections.Counter(m['g'] for m in merged),collections.Counter(tuple(sorted(m['srcs'])) for m in merged))
print('excluded',excl);print('dropped',drop)
for m in merged:
    if m['k'] in ('X','V','T'): print('weak',m['k'],m['n'],sorted(m['srcs']))
json.dump(dict(cong=[dict(m,srcs=sorted(m['srcs'])) for m in merged],excl=excl,drop=drop),open(W+'churches1.json','w'),ensure_ascii=False,indent=0)
