# Helsinki churches: OpenStreetMap places of worship + Wikidata church items + hand-checked Overture Maps listings;
# Lutheran churches checked against the Helsinki parish union's own list of its 39 churches (classification request 12 Dec 2024);
# family and denomination from church body, OSM tag, Wikidata or name; non-mainstream groups and non-congregational chapels left out.
import json,re,math,collections
import geopandas as gpd,pandas as pd
from shapely.geometry import Point
from shapely.prepared import prep
W='/tmp/hl/';R=W+'raw/'
PK=prep(gpd.read_file(R+'Maavesi_osa_alueet.json').union_all())
def inS(la,lo): return PK.contains(Point(lo,la))
def dist(a,b): return math.hypot((a[0]-b[0])*111200,(a[1]-b[1])*111320*math.cos(math.radians(60.19)))
DEN={ # key: (English denomination, Finnish denomination)
 'E':('Evangelical Lutheran Church of Finland','Suomen evankelis-luterilainen kirkko'),
 'E_sv':('Evangelical Lutheran Church of Finland, Swedish-speaking parish','Suomen evankelis-luterilainen kirkko, ruotsinkielinen seurakunta'),
 'E_de':('Evangelical Lutheran Church of Finland, German parish','Suomen evankelis-luterilainen kirkko, saksalainen seurakunta'),
 'E_sley':('Evangelical Lutheran Church of Finland – Lutheran Evangelical Association (Sley) revival movement','Suomen evankelis-luterilainen kirkko – Suomen Luterilainen Evankeliumiyhdistys (Sley)'),
 'E_slef':('Evangelical Lutheran Church of Finland – Swedish Lutheran Evangelical Association (SLEF)','Suomen evankelis-luterilainen kirkko – Svenska lutherska evangeliföreningen i Finland (SLEF)'),
 'E_fms':('Evangelical Lutheran Church of Finland – Finnish Evangelical Lutheran Mission','Suomen evankelis-luterilainen kirkko – Suomen Lähetysseura'),
 'E_srk':('Evangelical Lutheran Church of Finland – Laestadian revival movement (SRK)','Suomen evankelis-luterilainen kirkko – vanhoillislestadiolaisuus (SRK)'),
 'E_fb':('Firstborn Laestadian revival movement','Esikoislestadiolaisuus'),
 'E_rs':('Laestadian revival movement (Rauhan Sana)','Lestadiolainen herätysliike (Rauhan Sana)'),
 'L_md':('Evangelical Lutheran Mission Diocese of Finland','Suomen evankelisluterilainen Lähetyshiippakunta'),
 'L_stlk':('Confessional Lutheran Church of Finland','Suomen Tunnustuksellinen Luterilainen Kirkko'),
 'L_ind':('Independent Evangelical Lutheran congregation','Itsenäinen evankelisluterilainen seurakunta'),
 'C':('Catholic Church – Diocese of Helsinki','Katolinen kirkko – Helsingin hiippakunta'),
 'O':('Orthodox Church of Finland – Orthodox Parish of Helsinki','Suomen ortodoksinen kirkko – Helsingin ortodoksinen seurakunta'),
 'O_mp':('Russian Orthodox Church (Moscow Patriarchate)','Venäjän ortodoksinen kirkko (Moskovan patriarkaatti)'),
 'T':('Pentecostal and charismatic','Helluntai- ja karismaattinen'),
 'T_h':('Pentecostal Movement in Finland (Helluntaiherätys)','Helluntaiherätys'),
 'T_rp':('Raamattu Puhuu (Word of Life, charismatic)','Raamattu Puhuu (karismaattinen)'),
 'T_rccg':('Redeemed Christian Church of God','Redeemed Christian Church of God'),'T_dl':('Deeper Christian Life Ministry','Deeper Christian Life Ministry'),
 'T_mfm':('Mountain of Fire and Miracles Ministries','Mountain of Fire and Miracles Ministries'),'T_cac':('Christ Apostolic Church','Christ Apostolic Church'),
 'T_cop':('The Church of Pentecost','The Church of Pentecost'),'T_vin':('Vineyard churches','Vineyard-seurakunnat'),'T_uckg':('Universal Church of the Kingdom of God','Universal Church of the Kingdom of God'),
 'T_ph':('The Potter’s House (Christian Fellowship Ministries)','The Potter’s House (Christian Fellowship Ministries)'),
 'F':('Free Church of Finland (Suomen Vapaakirkko)','Suomen Vapaakirkko'),
 'F_sv':('Swedish-speaking free church (Svenska Frikyrkan i Finland)','Ruotsinkielinen vapaaseurakunta (Svenska Frikyrkan i Finland)'),
 'P':('Baptist Church of Finland','Suomen Baptistikirkko'),'P_x':('Baptist','Baptistit'),
 'M':('Methodist Church in Finland','Suomen Metodistikirkko'),'M_sv':('United Methodist Church, Finland Swedish Provisional Annual Conference','Metodistikirkko, Finlands svenska metodistkyrka'),
 'D':('Seventh-day Adventist Church','Seitsemännen päivän adventtikirkko'),
 'V_sa':('Salvation Army','Pelastusarmeija'),'V_iec':('International Evangelical Church (independent, evangelical)','International Evangelical Church (itsenäinen, evankelinen)'),
 'V_icoc':('International Churches of Christ','International Churches of Christ'),'V_ow':('One Way (independent evangelical)','One Way (itsenäinen evankelinen)'),'V':('Evangelical free church','Evankelinen vapaa seurakunta'),
 'X':('','')}
FAMOF={'E':'E','L':'L','C':'C','O':'O','T':'T','F':'F','P':'P','M':'M','D':'D','V':'V','X':'X'}
EXCL_DEN={'jehovahs_witness','mormon','latter_day_saints','christian_science','spiritualist','unification','iglesia_ni_cristo'}
EXCL_NAME=re.compile(r'jehovan|valtakunnansali|myöhempien aikojen|latter-day|mormon|iglesia ni cristo|luz del mundo|mcgi|kristiyhteisö|ruusu-risti|krishna',re.I)
# not counted: churches out of use (parish union list Dec 2024), museum and cemetery chapels, institutional chapels, offices
DROP=re.compile(r'^(Karunan vanha kirkko|Karunan museokirkko|Hietaniemen vanha kappeli|Hietaniemi Old Chapel|Kampin kappeli|Diakonissalaitoksen kirkko|Diakonia-ammattikorkeakoulun kappeli|Vartiosaaren metsäkirkko|Mustasaaren kappeli|Merimieskirkko|Suomen merimieskirkko - Finnish Seamen\'s Church|Tammisalon kirkko|Alppilan kirkko|Hehku|Silta|Paikka|Pelastusarmeija|Hakavuoren kirkko|Kaaren seurakuntakoti|Koskelan kirkko)$')
OVR={ # per-name keys (checked against church body or own website)
 'Johanneskyrkan':'E_sv','Matteuksenkirkko':'E_sv','Deutsche Kirche':'E_de','Lauttasaaren kirkko':'E','Olaus Petrin kirkko':'E_sv','Mikaelinkirkko':'E','Pihlajamäen kirkko':'E','Puistolan kirkko':'E','Tapanilan kirkko':'E','Malmin kirkko':'E',
 'Mikael Agricolan kirkko':'E','Luther-kirkko':'E_sley','Pyhän Sydämen kappeli':'E_sley','Pyhän sydämen kappeli':'E_sley','Lähetyskirkko':'E_fms','Helsingin Rauhanyhdistys':'E_srk','Puistolan esikoislestadiolainen rukoushuone':'E_fb',
 'Etelä-Suomen Rauhan Sana':'E_rs','Luthersalen':'E_slef','Kaaren seurakuntakoti':'E','Katukappeli':'E','Hyvän toivon kappeli':'E','Suomenlinnan kirkko':'E','Östersundomin kirkko':'E','Malminkartanon kappeli':'E',
 'Pyhän Markuksen luterilainen seurakunta':'L_md','Helsingin itsenäinen evankelisluterilainen seurakunta':'L_ind',
 'Uspenskin katedraali':'O','Pyhän Kolminaisuuden kirkko':'O','Profeetta Elian kirkko':'O','Pyhien lapsimarttyyrien Pistiksen, Elpiksen, Agapen ja heidän äitinsä Sofian kirkko':'O','Munkkiniemen ortodoksinen kirkko':'O_mp','Kotikirkko':'O','Pyhän Nikolauksen kirkko':'O_mp',
 'Pyhän Henrikin katedraali':'C','Pyhän Marian kirkko':'C',
 'Helsingin Saalem':'T_h','Malmin Saalem':'T_h','Fila Church Helsinki':'T_h','Lähetysseurakunta':'T_h','Risteyspaikka':'T_h','Suhe':'T_h','Kontulan Metrokappeli':'T_h','Vuosaaren Ankkuriseurakunta':'T_h','Siiloan-seurakunta':'T_h','Helsingin Siion-seurakunta':'T',
 'Helsingin Raamattu Puhuu -seurakunta':'T_rp','Lighthouse Christian Center':'T','ESY Church':'T','Citykirkko':'T','Love Story - Kingdom Family':'T','Sila Church':'T',
 'Helsingin vapaaseurakunta':'F','Vuosaaren vapaaseurakunta':'F','Helsingin venäläinen vapaaseurakunta':'F','Andreaskyrkan':'F_sv',
 'Helsingin baptistiseurakunta, Betel':'P','Beroian Baptistiseurakunta':'P_x','Helsingin baptistilähetys':'P_x',
 'Helsingin metodistiseurakunta':'M','Kristuskyrkan':'M_sv','Helsingfors svenska metodistförsamling':'M_sv',
 'Helsingfors Adventkyrka':'D','Living Spring Outreach SDA':'D','International Evangelical Church in Finland':'V_iec','One Way -seurakunta':'V_ow'}
TAG={'lutheran':'E','evangelical_lutheran':'E','pentecostal':'T','charismatic':'T','baptist':'P_x','methodist':'M','united_methodist':'M_sv','free_evangelical':'F','evangelical':'V','protestant':'V',
 'catholic':'C','roman_catholic':'C','orthodox':'O','greek_orthodox':'O','adventist':'D','seventh_day_adventist':'D','salvation_army':'V_sa','firstborn_laestadian':'E_fb'}
NICE_OSM={'Lauttasaaren kirkko':'Lauttasaaren kirkko ja St. Jacobs kyrka','Pyhien lapsimarttyyrien Pistiksen, Elpiksen, Agapen ja heidän äitinsä Sofian kirkko':'Pyhän Sofian kirkko (Pyhien lapsimarttyyrien kirkko)',
 'Kotikirkko':'Helsingin ortodoksisen seurakunnan kotikirkko','Munkkiniemen ortodoksinen kirkko':'Jumalansynnyttäjän suojeluksen kirkko (Pokrova)','Pyhän sydämen kappeli':'Pyhän Sydämen kappeli','Kontulan Metrokappeli':'Metrokappeli (Kontula)','Paavalinkirkko':'Paavalin kirkko'}
out=[];excl=[];drop=[]
for k,i,la,lo,t in json.load(open(W+'osm_pow.json')):
    if not inS(la,lo): continue
    n=t.get('name') or '';den=t.get('denomination','')
    if den in EXCL_DEN or EXCL_NAME.search(n): excl.append((n,den or 'name'));continue
    if not n or DROP.match(n): drop.append(n or '(no name)');continue
    key=OVR.get(n) or TAG.get(den) or 'X'
    out.append(dict(src='osm',n=NICE_OSM.get(n,n),la=la,lo=lo,k=key,w=t.get('website') or t.get('contact:website') or '',ids=['osm:%s%s'%(k,i)],
        a=' '.join(x for x in [t.get('addr:street',''),t.get('addr:housenumber','')] if x),wd=t.get('wikidata',''),en=t.get('name:en',''),sv=t.get('name:sv',''),ev='OpenStreetMap denomination tag' if n not in OVR else 'church body or website'))
# Wikidata items with no OpenStreetMap place of worship (checked one by one: in use, on the parish union list or the church body's own site)
WDADD={'Q659175':None,'Q11872315':'E','Q4320867':None,'Q16686791':'O_mp','Q110034082':None,'Q126952104':None,'Q25451643':None,'Q18690540':None}
WD={e['q']:e for e in json.load(open(W+'wd_items.json'))}
for q,key in WDADD.items():
    e=WD[q]
    if key is None: continue
    out.append(dict(src='wd',n=e['n'],la=e['c'][1],lo=e['c'][0],k=key,w='',ids=['wd:'+q],a='',wd=q,en=e['en'] if e['en']!=e['n'] else '',sv=e.get('sv',''),ev='Wikidata and church body'))
# Overture Maps listings with no OpenStreetMap or Wikidata place (checked one by one; same-building duplicates left out)
OV=[('Konalan kirkko','E'),('Siltamäen seurakuntakoti','E'),('Pukinmäen seurakuntakoti','E'),('Pajamäen Seurakuntakoti','E'),('Länsi-Pasilan kappeli','E'),('Petrus församling','E_sv'),
 ('Suomen Tunnustuksellinen Luterilainen Kirkko','L_stlk'),('Ortodoksinen Pokrovan Seurakunta','O_mp'),('Pyhittäjä Aleksanteri Syväriläisen kappeli','O'),('Jumalansynnyttäjän syntymän kappeli','O'),
 ('Helsingin Vapaaseurakunta','F'),('Pelastusarmeija Helsingin osasto','V_sa'),('Frälsningsarmén Templet Helsingfors','V_sa'),
 ('Graceland Revival Church','T'),('Northwind Church','T'),('Family-seurakunta','T'),('Suomen Arken seurakunta','T'),('Redeemed Christian Church of God','T_rccg'),('Deeper Life Bible Church','T_dl'),
 ('MFM Finland, Helsinki Branch','T_mfm'),('CAC Helsinki Finland','T_cac'),('CAC GMPM Finland','T_cac'),('IFChrist Miracle Centre','T'),('PIWC Helsinki','T_cop'),('Watchman Charismatic Church','T'),
 ('Henotes-Seurakunta','T'),('The Potter\'s House Church','T_ph'),('TOP Finland','T'),('UCKG Apukeskus','T_uckg'),('Helsinki Church of Christ','V_icoc'),('Living Spring Adventist Outreach','D'),('Esy Church','T')]
NICE={'Helsingin Vapaaseurakunta':'Helsingin vapaaseurakunta, Haaga','Pelastusarmeija Helsingin osasto':'Pelastusarmeija, Helsingin osasto','Frälsningsarmén Templet Helsingfors':'Pelastusarmeijan temppeli (Templet)',
 'Suomen Arken seurakunta':'Arken (Suomen Arken seurakunta)','MFM Finland, Helsinki Branch':'MFM Helsinki','CAC Helsinki Finland':'Christ Apostolic Church Helsinki','CAC GMPM Finland':'Christ Apostolic Church (GMPM) Helsinki',
 'PIWC Helsinki':'The Church of Pentecost – PIWC Helsinki','TOP Finland':'Temple of Praise Finland','UCKG Apukeskus':'Universal Church (UCKG) Helsinki','Ortodoksinen Pokrovan Seurakunta':'Pokrovan seurakunta (Jumalansynnyttäjän suojeluksen kirkko)',
 'Petrus församling':'Maunulan kirkko (Petruskyrkan)','The Potter\'s House Church':'The Potter’s House Church Helsinki'}
ov=pd.read_pickle(W+'ov_in.pkl')
def first(x):
    try: return list(x)[0] or ''
    except: return ''
def addr(x):
    try: return x[0]['freeform'] or ''
    except: return ''
for nm,key in OV:
    r=ov[ov.name==nm]
    if not len(r): print('missing overture',nm);continue
    r=r.sort_values('confidence',ascending=False).iloc[0]
    w=first(r.websites)
    if re.search(r'gmail|yahoo|hotmail|facebook\.com|youtube|linktr|instagram|spotify|hsl\.fi',w or ''): w=''
    out.append(dict(src='ov',n=NICE.get(nm,nm),la=float(r.la),lo=float(r.lo),k=key,w=w,ids=['ov:'+r.id[:16]],a=addr(r.addresses),wd='',en='',sv='',ev='church body or website' if key not in ('V','T',None) else 'name and listing'))
def toks(s): return {t for t in re.findall(r'[a-zåäöéü]{4,}',(s or '').lower()) if t not in ('kirkko','kirkon','church','helsinki','helsingin','seurakunta','seurakunnan','kyrka','kyrkan','finland','official','kappeli')}
merged=[]
for c in sorted(out,key=lambda c:{'osm':0,'wd':1,'ov':2}[c['src']]):
    best=None
    for m in merged:
        d=dist((c['la'],c['lo']),(m['la'],m['lo']))
        if (d<150 and toks(c['n'])&toks(m['n'])) or (d<25 and c['src']!=list(m['srcs'])[0]):
            best=m;break
    if best:
        best['srcs'].add(c['src']);best['ids']+=c['ids']
        for k in ('w','a','wd','en','sv'):
            if not best.get(k) and c.get(k): best[k]=c[k]
        if best['k'] in (None,'X','V','T') and c['k'] not in (None,'X','V','T'): best['k']=c['k'];best['ev']=c['ev']
        best.setdefault('also',[]).append(c['n'])
    else:
        c=dict(c);c['srcs']={c['src']};merged.append(c)
# confirmation only: Wikidata items and any Overture listing naming the same church nearby
for e in WD.values():
    for m in merged:
        d=dist((e['c'][1],e['c'][0]),(m['la'],m['lo']))
        if m.get('wd')==e['q'] or (d<150 and (toks(e['n'])|toks(e['en'])|toks(e.get('sv','')))&(toks(m['n'])|toks(m.get('sv',''))|toks(m.get('en','')))):
            m['srcs'].add('wd');m['wd']=m.get('wd') or e['q']
            if not m.get('en') and e['en'] and e['en']!=e['n'] and not re.search(r'\bQ\d+',e['en']): m['en']=e['en']
            break
for r in ov.itertuples():
    for m in merged:
        d=dist((r.la,r.lo),(m['la'],m['lo']))
        if d<150 and toks(r.name)&(toks(m['n'])|toks(m.get('sv',''))|toks(m.get('en',''))):
            m['srcs'].add('ov')
            if not m.get('a'): m['a']=addr(r.addresses)
            break
for m in merged:
    if m['k'] is None: m['k']='X'
    m['g']=m['k'].split('_')[0];m['den'],m['den_fi']=DEN[m['k']]
print('merged',len(merged),collections.Counter(m['g'] for m in merged),collections.Counter(tuple(sorted(m['srcs'])) for m in merged))
print('excluded',excl);print('dropped',drop)
for m in merged: print(m['k'],'|',m['n'],'|',m.get('en',''),'|',m['a'],'|',sorted(m['srcs']),m.get('also',''))
json.dump(dict(cong=[dict(m,srcs=sorted(m['srcs'])) for m in merged],excl=excl,drop=drop),open(W+'churches1.json','w'),ensure_ascii=False,indent=0)
