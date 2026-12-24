# Jerusalem churches: hand-checked list built from OpenStreetMap Christian places of worship inside the CBS municipal area,
# plus Overture Maps places (named entries checked one by one) and three official/organisation sources.
# Each row: ids (OSM n/w/r ids or ov:<name fragment> or src:<url>), English name, family, denomination or network, kind,
# optional (lat,lon) when no source gives a point. Chapels inside one complex are folded into the complex.
import json,pickle,duckdb,re,collections
from shapely.geometry import shape,Point
from shapely.ops import unary_union
W='/tmp/jlm/work/';R='/tmp/jlm/raw/'
FAM=[['G','Greek Orthodox (Patriarchate of Jerusalem)','#1f4e9c'],['R','Other Eastern Orthodox (Russian, Romanian, Serbian)','#5b7fc7'],
     ['O','Oriental Orthodox (Armenian, Syriac, Coptic, Ethiopian)','#8e3b2f'],['C','Catholic, Latin rite (incl. Franciscan Custody)','#b23a3a'],
     ['K','Eastern Catholic (Melkite, Maronite, Syriac, Armenian)','#d4793a'],['E','Anglican','#7d3c98'],['L','Lutheran','#0f7c86'],
     ['P','Evangelical and other Protestant','#2e8b57'],['J','Messianic Jewish congregation','#c2185b'],['S','Seventh-day Adventist','#5d6d7e'],
     ['X','Shared by several churches','#333333'],['I','Not identified','#9aa0aa']]
# kinds: c = a local congregation meets for weekly worship; h = holy site or pilgrimage church; m = monastery, convent or religious house chapel
L=[
 (['w939092040','w1022672085','w690894834','n2710872400','n2710872404','n2710872409','n2710872413','n2710872417','n2710872418','n2710872422','n3021822681','n3021822682','n3021823969','n3021823970','n3021810660','n5794128189','n5794128190','n5794128191','n5794128192'],
  'Church of the Holy Sepulchre (Church of the Resurrection)','X','Shared under the Status Quo: Greek Orthodox, Latin (Franciscan), Armenian, Coptic, Syriac and Ethiopian','h'),
 (['w1394466517','n10732544528'],'Deir es-Sultan Ethiopian Monastery','O','Ethiopian Orthodox Tewahedo Church','m'),
 (['ov:Coptic Orthodox Patriarchate'],'St Anthony Coptic Monastery and Coptic Patriarchate','O','Coptic Orthodox Patriarchate of Jerusalem','m',(31.77885,35.23035)),
 (['w278851729','ov:Kidane Mehret'],'Kidane Mehret Church (Ethiopian)','O','Ethiopian Orthodox Tewahedo Church','c'),
 (['w265410575','n2710783601','ov:St. James Cathedral'],'St James Cathedral (Armenian)','O','Armenian Patriarchate of Jerusalem','c'),
 (['w290677052'],'Church of the Holy Archangels (Armenian)','O','Armenian Patriarchate of Jerusalem','m'),
 (['w161058936','w161058903'],'Armenian Monastery of the Holy Saviour, Mount Zion','O','Armenian Patriarchate of Jerusalem','m'),
 (['n563992070','n2710911176'],"St Mark's Syriac Orthodox Church and Monastery",'O','Syriac Orthodox Church','c'),
 (['w280346241'],'Tomb of the Virgin Mary','O','Shared by the Greek Orthodox and Armenian Patriarchates (with Syriac, Coptic and Ethiopian altars)','h'),
 (['n2710817403'],'Assyrian Church','O','Assyrian Church of the East','c'),
 (['w166965387'],'Church of St John the Baptist, Old City','G','Greek Orthodox Patriarchate of Jerusalem','h'),
 (['w744679915'],'Praetorium (Prison of Christ)','G','Greek Orthodox Patriarchate of Jerusalem','h'),
 (['w280346237'],"St Stephen's Church, Kidron Valley",'G','Greek Orthodox Patriarchate of Jerusalem','h'),
 (['w280394876'],'Viri Galilaei Church, Mount of Olives','G','Greek Orthodox Patriarchate of Jerusalem','h'),
 (['w20216954'],'Monastery of the Cross','G','Greek Orthodox Patriarchate of Jerusalem','m'),
 (['w296699691','ov:Mar Elias'],'Mar Elias Monastery','G','Greek Orthodox Patriarchate of Jerusalem','m'),
 (['n4410141990'],'Birthplace of the Virgin Mary (St Anne, Greek Orthodox)','G','Greek Orthodox Patriarchate of Jerusalem','h'),
 (['n685534929'],"Apostle Peter's Prison",'G','Greek Orthodox Patriarchate of Jerusalem','h'),
 (['w253598353'],'St John the Baptist Greek Orthodox Church, Ein Kerem','G','Greek Orthodox Patriarchate of Jerusalem','h'),
 (['ov:Greek patriarchate','ov:بطريركية الروم'],'Greek Orthodox Patriarchate and Church of Sts Constantine and Helena','G','Greek Orthodox Patriarchate of Jerusalem','c',(31.77815,35.22895)),
 (['w29881867','n4671325943','ov:Свято-Троицкий'],'Holy Trinity Cathedral, Russian Compound','R','Russian Orthodox Church (Moscow Patriarchate), Russian Ecclesiastical Mission','c'),
 (['n5106889429','ov:Церковь Мученицы'],'Church of St Alexandra, Russian Compound','R','Russian Orthodox Church (Moscow Patriarchate)','c'),
 (['w612045244'],'Alexander Nevsky Church','R','Russian Orthodox Church Outside Russia (Imperial Orthodox Palestine Society)','h'),
 (['w280347366'],'Church of St Mary Magdalene, Gethsemane','R','Russian Orthodox Church Outside Russia','m'),
 (['w192383786','ov:Спасо-Вознесенский'],'Russian Convent of the Ascension, Mount of Olives','R','Russian Orthodox Church Outside Russia','m'),
 (['w254153415','w254154110','w254156485','ov:Горненский'],'Gorny Convent, Ein Kerem','R','Russian Orthodox Church (Moscow Patriarchate)','m'),
 (['n679212724','ov:Biserica Ortodoxa Romana Ierusalim'],'Romanian Orthodox Church','R','Romanian Orthodox Church','c'),
 (['w1392256448'],'Holy Archangels Serbian Church','R','Serbian Orthodox Church','m'),
 (['w1392261827','ov:Co-Cathedral','ov:Latin Patriarchate of Jerusalem'],'Co-Cathedral of the Most Holy Name of Jesus (Latin Patriarchate)','C','Latin Patriarchate of Jerusalem','c'),
 (['w106249447','ov:Monastery of Saint Saviour','ov:Custodia Terrae'],"St Saviour's Church (Franciscan parish)",'C','Custody of the Holy Land (Franciscans), Latin parish of Jerusalem','c'),
 (['w126864879'],"St Anne's Church",'C','White Fathers (Missionaries of Africa), French national domain','h'),
 (['w137729554'],'Church of All Nations (Basilica of the Agony)','C','Custody of the Holy Land (Franciscans)','h'),
 (['w280346242'],'Grotto of Gethsemane','C','Custody of the Holy Land (Franciscans)','h'),
 (['w280345343'],'Dominus Flevit Church','C','Custody of the Holy Land (Franciscans)','h'),
 (['n2772835990'],'Church of the Pater Noster','C','Discalced Carmelite nuns, French national domain','h'),
 (['w744674226'],'Church of the Condemnation','C','Custody of the Holy Land (Franciscans)','h'),
 (['w744674450'],'Church of the Flagellation','C','Custody of the Holy Land (Franciscans)','h'),
 (['w744676490'],'Ecce Homo Basilica','C','Sisters of Our Lady of Sion','m'),
 (['w321360436'],"St Stephen's Basilica (Dominican, École Biblique)",'C','Dominican Order','m'),
 (['w376137590'],'St Peter in Gallicantu','C','Assumptionists','h'),
 (['n6992244482','ov:Dormition Abbey'],'Dormition Abbey','C','Benedictines (German-speaking Dormition Abbey)','m'),
 (['w256278896'],'Cenacle (Room of the Last Supper)','C','Israel Antiquities Authority site; Franciscan Custody holds rights of worship','h'),
 (['w1554512618','w1554385230'],'St Francis ad Coenaculum, Mount Zion','C','Custody of the Holy Land (Franciscans)','m'),
 (['w290733222'],'Church of St Mary of the Germans (ruin)','C','Remains of a Crusader church, no worship','h'),
 (['w227867312','ov:St. John Baharim'],'Church of St John the Baptist (St John in the Mountains), Ein Kerem','C','Custody of the Holy Land (Franciscans)','c'),
 (['w254157058','ov:Church of the Visitation'],'Church of the Visitation, Ein Kerem','C','Custody of the Holy Land (Franciscans)','h'),
 (['w253527105','ov:מנזר האחיות מציון','ov:Notre Dame de Sion'],'Notre Dame de Sion, Ein Kerem','C','Sisters of Our Lady of Sion','m'),
 (['w158437707'],'Notre Dame of Jerusalem Center','C','Pontifical institute (Legionaries of Christ)','m'),
 (['w119441046','ov:Ratisbonne'],'Ratisbonne Monastery','C','Salesians of Don Bosco','m'),
 (['w158476956'],'Salesian Sisters convent','C','Salesian Sisters (Daughters of Mary Help of Christians)','m'),
 (['w158756778'],"St Antony's Monastery, Talbiya",'C','Franciscan friars','m'),
 (['w126905626','ov:Holy Rosary Sisters Church Jerusalem','ov:Agron Catholic'],'Holy Rosary Sisters Chapel, Agron Street','C','Rosary Sisters (founded in Jerusalem)','m'),
 (['n899465011'],'Terra Sancta Chapel','C','Custody of the Holy Land (Franciscans)','m'),
 (['n673445099'],'Bridgettine Sisters Chapel','C','Bridgettine Sisters','m'),
 (['n1699969440'],'Chapel of St Vincent de Paul','C','Daughters of Charity of St Vincent de Paul','m'),
 (['n432276329'],'Comboni Sisters (Pie Madri della Nigrizia) chapel','C','Comboni Missionary Sisters','m'),
 (['w177272539'],'Casa Sacri Cuori','C','Sisters of the Sacred Hearts','m'),
 (['n1606122169'],'Bethphage Monastery','C','Custody of the Holy Land (Franciscans)','h'),
 (['n2417519384'],'Sisters of Charity, Mar Mansour','C','Daughters of Charity of St Vincent de Paul','m'),
 (['ov:Terra Sancta Parish Center'],'Terra Sancta parish, Beit Hanina','C','Latin parish (Custody of the Holy Land)','c'),
 (['n13587995701'],'Monastery of Sts Theodore (Agioi Theodoroi)','G','Greek Orthodox Patriarchate of Jerusalem','m'),
 (['n13587995801'],'Gethsemane Metochion','G','Greek Orthodox Patriarchate of Jerusalem','m'),
 (['w376134177'],'Aceldama Monastery (St Onuphrius)','G','Greek Orthodox Patriarchate of Jerusalem','m'),
 (['n2417519375'],'Monastery of St Martha','G','Greek Orthodox Patriarchate of Jerusalem','m'),
 (['n1606190053'],"Monastery of Abraham's House (Mamre)",'G','Greek Orthodox Patriarchate of Jerusalem','m'),
 (['w1394461451','ov:Cathedral of the Annunciation of the Virgin'],'Cathedral of the Annunciation (Melkite)','K','Melkite Greek Catholic Patriarchal Exarchate of Jerusalem','c'),
 (['n9351109889','w744682480'],'Church of St Veronica (Melkite)','K','Little Sisters of Jesus, Melkite Greek Catholic','h'),
 (['n4057349707','w290692945'],'Maronite Church and Convent of St Maron','K','Maronite Patriarchal Exarchate of Jerusalem','c'),
 (['n1908958184','ov:Church of Saint Thomas'],'St Thomas Syriac Catholic Church','K','Syriac Catholic Patriarchal Exarchate of Jerusalem','c'),
 (['w277705915'],'Church of Our Lady of the Spasm (Armenian Catholic)','K','Armenian Catholic Patriarchal Exarchate of Jerusalem','c'),
 (['w375110590','n648666161','ov:St. George\'s Anglican'],"St George's Cathedral",'E','Episcopal Church in Jerusalem and the Middle East, Diocese of Jerusalem','c'),
 (['n679219193'],"St Paul's Church, Shivtei Israel Street",'E','Episcopal Church in Jerusalem and the Middle East, Diocese of Jerusalem (Arabic-speaking parish)','c'),
 (['w126755060','ov:Christ Church Jerusalem Congregation','ov:كنيسة المسيح القدس'],'Christ Church, Jaffa Gate','E',"Anglican, Church's Ministry Among Jewish People (CMJ)",'c'),
 (['w161067744',"ov:St Andrew's Scots",'ov:כנסיית סנט אנדרוז','ov:Church of Scotland'],"St Andrew's Scots Memorial Church",'P','Church of Scotland','c'),
 (['w29268902'],'Lutheran Church of the Redeemer','L','Evangelical Lutheran Church in Jordan and the Holy Land, with German, English and Danish congregations','c'),
 (['n582854961','ov:Церковь Вознесения','ov:אוגוסטה ויקטוריה'],'Church of the Ascension, Augusta Victoria','L','Evangelical Church in Germany (EKD) / Lutheran World Federation','c'),
 (['n3703608914'],'Chapel of the Order of St John (Johanniterkapelle)','L','Johanniter Order (German Protestant)','m'),
 (['w159993329','ov:Narkis Street Congregation','ov:Baptist House'],'Narkis Street Congregation (Baptist House)','P','Association of Baptist Churches in Israel','c'),
 (['w241545372'],'Calvary Baptist Church','P','Baptist','c'),
 (['ov:Alliance Church in the Holy Land'],'Alliance Church in the Holy Land','P','Christian and Missionary Alliance','c'),
 (['ov:Church of the Nazarene, Jerusalem'],'Church of the Nazarene, Jerusalem','P','Church of the Nazarene','c'),
 (['n2424000634'],'An-Nasiri Church','P','Church of the Nazarene (Arabic-speaking)','c'),
 (['ov:Vision Nepali Church'],'Vision Nepali Church Jerusalem','P','Nepali-speaking evangelical congregation','c'),
 (['ov:JIL Jerusalem Church'],'JIL Jerusalem Church','P',"Jesus Is Lord Church Worldwide (Filipino)",'c'),
 (['ov:예루살렘교회'],'Jerusalem Church (Korean)','P','Korean-speaking Protestant congregation','c'),
 (['ov:예루살렘중앙교회'],'Jerusalem Central Church (Korean)','P','Korean-speaking Protestant congregation','c'),
 (['n4153733094'],'King of Kings Community','J','King of Kings Community (Messianic, charismatic)','c'),
 (['ov:Shemen Sasson'],'Shemen Sasson Congregation','J','Messianic Jewish congregation','c'),
 (['ov:Jerusalem Assembly'],'Jerusalem Assembly (Beit Ha\'Ma\'ayan)','J','Messianic Jewish congregation','c'),
 (['ov:Jerusalem Adventist Ministry'],'Jerusalem Seventh-day Adventist Church','S','Seventh-day Adventist Church, Israel Field','c'),
 (['n329348517'],'Garden Tomb','P','The Garden Tomb (Jerusalem) Association, interdenominational Protestant','h'),
 (['w156839219'],'Chapel of the Ascension, Mount of Olives','X','Waqf site; Christian churches hold rights of worship on the feast of the Ascension','h'),
 (['n2400351792'],'Al-Adwar Church','I','','c'),
]
o=pickle.load(open(W+'osm.pkl','rb'))
OSM={}
for typ,i,la,lo,t in o['pow']+o['bchurch']+o['otherpow']*0:
    OSM[typ+str(i)]=(la,lo,t)
ov=duckdb.connect().execute("select id,name,confidence,lat,lon,websites from '"+R+"ov_jlm.parquet'").fetchall()
A=json.load(open(W+'areas.json'))['features'];AA=unary_union([shape(f['geometry']) for f in A]).buffer(0.0005)
used=set();out=[]
for row in L:
    ids,n,g,net,kind=row[:5];pt=row[5] if len(row)>5 else None
    la=lo=None;t={};src=[];web=''
    for i in ids:
        if i.startswith('ov:'):
            frag=i[3:];hits=[x for x in ov if x[1] and x[1].startswith(frag) and AA.contains(Point(x[4],x[3]))]
            if not hits: hits=[x for x in ov if x[1] and frag in x[1]]
            hits.sort(key=lambda x:-x[2])
            if hits:
                src.append('o');
                if la is None and pt is None: la,lo=hits[0][3],hits[0][4];placed='listed'
                if not web and hits[0][5]: web=hits[0][5][0]
            else: print('NO OV',frag)
        else:
            if i not in OSM: print('NO OSM',i);continue
            a,b,tt=OSM[i];used.add(i);src.append('s')
            if la is None and a is not None: la,lo=a,b;t=tt;placed='building'
            web=web or tt.get('website') or tt.get('contact:website') or ''
            t=t or tt
    if pt: la,lo=pt;placed='approx'
    if la is None: print('UNPLACED',n);continue
    if not AA.contains(Point(lo,la)): print('OUTSIDE',n,la,lo);continue
    na=(t.get('name:ar') or (t.get('name') if re.search('[\u0600-\u06ff]',t.get('name','')) else '') or '')
    nh=(t.get('name:he') or (t.get('name') if re.search('[\u0590-\u05ff]',t.get('name','')) else '') or '')
    out.append(dict(n=n,na=na,nh=nh,g=g,net=net,k=kind,la=la,lo=lo,p=placed,ti='s' if 's' in src else 'o',src=''.join(sorted(set(src))),ev=ids[0],w=web))
left=[k for k,(la,lo,t) in OSM.items() if la and AA.contains(Point(lo,la)) and k not in used]
print('OSM in area not used',len(left))
for k in left: print('  ',k,OSM[k][2].get('name:en') or OSM[k][2].get('name'))
print(len(out),collections.Counter(r['g'] for r in out),collections.Counter(r['k'] for r in out),collections.Counter(r['p'] for r in out))
json.dump(out,open(W+'churches.json','w'),indent=0,ensure_ascii=False);json.dump(FAM,open(W+'fam.json','w'))
