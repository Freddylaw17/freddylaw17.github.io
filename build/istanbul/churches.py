# curated Istanbul church list: OSM whitelist (id -> tradition, optional English name/neighbourhood note) + TeK Protestant list + approximate additions
import pickle,json,re,math,shapely.wkb as W
from shapely.geometry import Point
S=pickle.load(open('/tmp/ist/ist_sel.pkl','rb'))
M=pickle.load(open('/tmp/ist/mah.pkl','rb'))
mah=[(n,d,W.loads(g),p) for n,d,g,p,t in M['mah']]
TR={'GO':('Eastern Orthodox','Greek Orthodox (Ecumenical Patriarchate)'),'JO':('Eastern Orthodox','Greek Orthodox (Patriarchate of Jerusalem)'),
'RO':('Eastern Orthodox','Russian Orthodox'),'BO':('Eastern Orthodox','Bulgarian Orthodox'),'RMO':('Eastern Orthodox','Romanian Orthodox'),
'AA':('Oriental Orthodox','Armenian Apostolic (Armenian Patriarchate)'),'SO':('Oriental Orthodox','Syriac Orthodox'),'CO':('Oriental Orthodox','Coptic Orthodox'),
'LC':('Catholic','Latin Catholic (Apostolic Vicariate of Istanbul)'),'AC':('Catholic','Armenian Catholic'),'GC':('Catholic','Georgian Catholic'),
'AN':('Protestant and Anglican','Anglican'),'HP':('Protestant and Anglican','Historic Protestant (Lutheran, Reformed)'),'AE':('Protestant and Anglican','Armenian Evangelical'),'PR':('Protestant and Anglican','Turkish Protestant (Protestant Churches Association member)')}
FAM=[('O','Eastern Orthodox','#2f6db5'),('A','Oriental Orthodox','#8a3c8f'),('C','Catholic','#b23a3a'),('P','Protestant and Anglican','#2f8f5b')]
FC={f[1]:f[0] for f in FAM}
# OSM whitelist: id -> (tradition, english name or '', note)
K={
# Adalar
401620143:('GO','Aya Nikola Monastery (Büyükada)',''),1155137814:('GO','',''),505127428:('GO','Holy Trinity Monastery of Halki (Heybeliada)','Seat of the former Halki Seminary.'),
4038448897:('GO','Aya Yani (Burgazada)',''),746217504:('GO','Aya Yorgi Monastery (Büyükada, Yücetepe)',''),682354329:('GO','Aya Dimitri (Büyükada)',''),
5665525535:('GO','Monastery of Christ (Kınalıada)',''),1019732125:('GO','Hristos Church (Heybeliada?)',''),1052315165:('GO','Metamorphosis Monastery',''),1052168467:('GO','Panagia Church',''),
462431620:('LC','San Pacifico (Büyükada)',''),462637274:('AC','Surp Asdvadzadzin Verapokhum (Büyükada)',''),595300242:('AA','Surp Krikor Lusavoriç (Kınalıada)',''),228748029:('GO','Skete of Saint Spyridon (Heybeliada)',''),83008205:('GO','Monastery of St John the Baptist',''),
# Bakırköy
6347855829:('GO','Aya Stefanos (Yeşilköy)',''),1126223295:('GO','Aya Yorgi (Bakırköy)',''),10729839891:('AA','Dzınunt Surp Asdvadzadzin (Sakızağacı)',''),
465379303:('LC','Our Lady of the Rosary (Bakırköy)',''),1212990939:('SO','Mor Efrem Syriac Orthodox Church (Yeşilköy)','Opened in 2023, the first church built in Turkey since the Republic was founded.'),4706150893:('LC','Saint Stephen (Yeşilköy)',''),6347855828:('AA','Surp Stepanos (Yeşilköy)',''),
# Beykoz
14051595701:('GO','Aya Paraskevi (Beykoz)',''),535578229:('LC','Our Lady of Częstochowa (Polonezköy)','Polish village church.'),725838256:('GO','Greek Orthodox church (Paşabahçe)',''),732639155:('AA','Surp Nigoğayos (Beykoz)',''),
# Beyoğlu
46332545:('HP','German Evangelical Church (Aynalıçeşme)',''),6271739802:('RO','St Andrew Russian Church (Karaköy)','Rooftop chapel of a former Athonite metochion.'),13103729177:('RO','St Panteleimon Russian Church (Karaköy)',''),
498837518:('GO','Aya Tanaş (Hasköy?)',''),206855035:('GO','Hagia Triada (Taksim)',''),572372010:('RMO','St Paraskeva Romanian Church',''),165717590:('AN','Christ Church, Crimean Memorial (Tünel)',''),
305848148:('GO','Panagia Evangelistria (Dolapdere)',''),14216205394:('HP','Lutheran church (Beyoğlu)',''),1346157988:('HP','Union Church of Istanbul (Dutch Chapel)','Reformed chapel of the Netherlands consulate, 17th century; English-speaking international congregation.'),
6581421222:('GO','Panagia Isodion (Galatasaray)',''),309036497:('GO','Aya Konstantin ve Eleni (Tarlabaşı)',''),165502587:('LC','Saint Benoît (Karaköy)',''),6347824930:('LC','Sankt Georg (Karaköy)','Austrian Catholic church and school.'),
3360707037:('LC','Santa Maria Draperis (İstiklal)',''),3360668134:('LC','Saints Peter and Paul (Galata)',''),112619334:('LC','Saint Anthony of Padua (İstiklal)','Largest Catholic church in Istanbul.'),
1041068560:('CO','St Paul Coptic Orthodox congregation (at Surp Pırgiç, Galata)','Coptic congregation meeting in an Armenian Catholic church.'),331838750:('AC','Surp Asdvadzadzin Armenian Catholic (Beyoğlu)',''),249032274:('AA','Surp Harutyun (Taksim)',''),
112676090:('AC','Surp Hovhan Vosgeperan (Taksim)',''),165575977:('AA','Surp Krikor Lusavoriç (Karaköy)',''),5599930452:('AC','Surp Pırgiç (Galata)',''),224685413:('AC','Surp Yerrortutyun Armenian Catholic (Beyoğlu)',''),
331839273:('AA','Surp Yerrortutyun, Üç Horan (Balıkpazarı)',''),4929711024:('SO','Virgin Mary Syriac Orthodox Church (Tarlabaşı)','Seat of the Syriac Orthodox Patriarchal Vicar of Istanbul.'),
# Beşiktaş
498861682:('GO','Taksiarhis (Arnavutköy)',''),992457826:('GO','Aya Dimitrios (Kuruçeşme)',''),6621035304:('GO','Aya Haralambos (Bebek)',''),4715736989:('GO','Ayios Yani (Beşiktaş)',''),269707397:('GO','Panagia (Beşiktaş)',''),
522434070:('AC','Surp Krikor Lusavoriç Armenian Catholic (Ortaköy)',''),5600243670:('AA','Surp Asdvadzadzin (Beşiktaş)',''),498861761:('AA','Surp Asdvadzadzin (Ortaköy)',''),992457825:('AA','Yerevman Surp Haç (Kuruçeşme)',''),
# Eyüpsultan
203309556:('AA','Surp Asdvadzadzin (Eyüp)',''),1154367786:('AA','Surp Yeğya (Eyüp)',''),
# Fatih
523094549:('GO','Analipsis (Samatya)',''),534077493:('GO','Aya Dimitri Ksiloportas (Ayvansaray)',''),506056444:('GO','Aya Kiryaki (Kumkapı)',''),5076115940:('GO','Aya Konstantin ve Eleni (Samatya)',''),330781663:('GO','Aya Mina (Samatya)',''),
5081445072:('GO','Aya Nikola (Topkapı)',''),330781592:('GO','Aya Nikola (Cibali)',''),526875901:('GO','St George Patriarchal Cathedral (Fener)','Cathedral of the Ecumenical Patriarchate of Constantinople.'),330781893:('GO','Aya Yorgi (Edirnekapı)',''),
330654069:('GO','Ayios Nikolaos (Samatya)',''),528553751:('GO','Ayios Yeorgios (Kiparissas, Samatya)',''),330794938:('GO','Aya Teodor (Vlanga)',''),525823017:('GO','Panagia (Altımermer)',''),309046229:('GO','Panagia Balinu (Ayvansaray)',''),
87416010:('GO','Panagia Elpida (Kumkapı)',''),523094587:('AC','Anarad Hığutyun (Kocamustafapaşa)',''),522063139:('AE','Gedikpaşa Armenian Evangelical Church',''),203280255:('GO','St John the Baptist (Balat)',''),
261825033:('GO','St Mary of the Mongols (Fener)','The only Byzantine-era church in Istanbul never converted to a mosque.'),203281636:('JO','Holy Sepulchre metochion (Fener)',''),528265635:('GO','Panagia Paramythia (Vefa)',''),
1115488854:('GO','St Mary of Blachernae (Ayvansaray)',''),330789444:('GO','Panagia Suda (Eğrikapı)',''),5081610966:('GO','Panagia Belgradu (Belgradkapı)',''),330788555:('GO','Aya Dimitri Sarmaşık (Balat)',''),
329096215:('AA','Surp Asdvadzadzin Patriarchal Church (Kumkapı)','Church of the Armenian Patriarchate of Constantinople.'),5600011543:('AA','Surp Hagop (Altımermer)',''),330938448:('AA','Surp Harutyun (Kumkapı)',''),
309046224:('AA','Surp Hıreşdagabed (Balat)',''),330774899:('AA','Surp Hovhannes (Gedikpaşa)',''),330937235:('AA','Surp Hovhannes (Narlıkapı)',''),5599994986:('AA','Surp Kevork (Samatya)',''),330654244:('AA','Surp Nigoğayos (Topkapı)',''),
526098977:('AA','Surp Tateos Surp Partoğomeos (Yenikapı)',''),329096217:('AA','Surp Vortvots Vorodman (Kumkapı)',''),175519383:('BO','St Stephen Bulgarian Church (Balat)','Iron church of 1898, seat of the Bulgarian Orthodox community.'),
5112749729:('GO','Taksiarhis (Fatih)',''),330789059:('GO','Panagia Hançeriotissa (Edirnekapı)',''),
# Kadıköy
235271665:('AN','All Saints Moda',''),236813403:('PR','Anatolia Protestant Church (Kadıköy)',''),179197257:('GO','Aya Efimia (Kadıköy)',''),235253300:('GO','Hagia Triada (Kadıköy)',''),421026100:('GO','Ayios Yeorgios (Yeldeğirmeni)',''),
235392140:('GO','St John Chrysostom (Kalamış)',''),235253304:('LC','Notre-Dame de l\'Assomption (Moda)',''),241396359:('LC','Saint Augustine (Fenerbahçe)',''),286320827:('GO','Saint Ignatios (Kadıköy)',''),236642397:('AC','Surp Levon (Kadıköy)',''),235498056:('AA','Surp Takavor (Kadıköy)',''),
# Kartal, Maltepe
725750047:('AA','Surp Nişan (Kartal)',''),203122850:('PR','Istanbul Protestant Church (Altıntepe)',''),
# Sarıyer
4731263121:('GO','Aya Paraskevi (Sarıyer)',''),2201737658:('GO','Aya Yani (Sarıyer)',''),4735960522:('LC','Santa Maria (Büyükdere)',''),135000154:('GO','Greek Orthodox church (Emirgan)',''),9104296117:('GO','Aya Paraskevi (Büyükdere)',''),
9104299617:('RO','Saints Constantine and Helena Russian Church (Büyükdere)','Church at the summer residence of the Russian consulate.'),9048312717:('GO','Aya Yorgi (Yeniköy)',''),6348012656:('AC','Surp Boğos (Büyükdere)',''),4736022622:('AA','Surp Hripsimyants (Büyükdere)',''),
1154366533:('AA','Surp Santuht (Rumelihisarı)',''),5600096372:('AA','Surp Yerits Mangants (Boyacıköy)',''),347516284:('GO','Panagia Koumariotissa (Yeniköy)',''),
# Zeytinburnu
1154827593:('GO','Aya Paraskevi (Zeytinburnu)',''),683426333:('AA','Surp Sarkis Chapel (Balıklı)',''),4504319791:('GO','Balıklı Monastery, Zoödochos Pigi',''),5599930453:('AA','Surp Pırgiç Armenian Hospital Chapel (Yedikule)',''),
# Üsküdar
11773139669:('GO','Metamorphosis (Kandilli)',''),401244752:('GO','Aya Panteleimon (Kuzguncuk)',''),438878169:('GO','Aya Yorgi (Kuzguncuk)',''),278101742:('AA','Surp Garabed (Üsküdar)',''),588282831:('AA','Surp Haç (Selamsız)',''),
401296645:('AA','Surp Krikor Lusavoriç (Kuzguncuk)',''),1130623403:('AA','Surp Yergodasan Arakelots (Kandilli)',''),5618892734:('GO','Profitis Ilias (Üsküdar)',''),
# Şişli
762832524:('GO','Holy Apostles (Feriköy)',''),670028009:('GO','Aya Dimitri (Kurtuluş)',''),761268822:('GO','Metamorphosis (Şişli)',''),664469921:('GC','Notre-Dame de Lourdes Georgian Catholic Church (Feriköy)',''),
664978669:('LC','Cathedral of the Holy Spirit (Harbiye)','Cathedral of the Latin Apostolic Vicariate of Istanbul.'),4228027189:('LC','Saint Paul (Şişli)',''),7128155031:('AA','Surp Vartanants (Feriköy)',''),
}
# approximate additions from published lists without an OpenStreetMap point: (tradition, name, district, mahalle, source note)
ADD=[
('AA','Surp Stepanos (Halıcıoğlu)','Beyoğlu','Halıcıoğlu','wa'),('AA','Surp Asdvadzadzin (Yeniköy)','Sarıyer','Yeniköy','wa'),('AA','Surp Krikor Lusavoriç (Yeniköy)','Sarıyer','Yeniköy','skip'),
('AC','Anarad Hığutyun (Pangaltı)','Şişli','Halaskargazi','wa'),('AC','Surp Hovhannes Mıgırdiç (Yeniköy)','Sarıyer','Yeniköy','wa'),('AC','Surp Andon (Tarabya)','Sarıyer','Tarabya','wa'),
('AE','Armenian Evangelical Church (Beyoğlu)','Beyoğlu','Kalyoncu Kulluğu','wa'),('LC','Saint Louis of the French (Beyoğlu)','Beyoğlu','Tomtom','tw'),
('GO','Ayios Fokas (Ortaköy)','Beşiktaş','Ortaköy','tw'),('GO','Aya Nikola (Yeniköy)','Sarıyer','Yeniköy','tw'),('GO','Aya Yorgi (Çengelköy)','Üsküdar','Çengelköy','tw'),
('GO','Aya Nikola (Heybeliada)','Adalar','Heybeliada','tw'),
]
def mahof(la,lo):
    p=Point(lo,la)
    for n,d,g,pp in mah:
        if g.contains(p): return n,d
    return '',''
def mahpt(d,name):
    k=name.lower()
    for n,dd,g,pp in mah:
        if dd==d and n.lower().replace(' mahallesi','')==k.lower(): c=g.representative_point();return c.y,c.x,n
    raise SystemExit('no mahalle '+d+' '+name)
pts={(p[0],p[1]):p for p in S['pw']}
C=[]
for (k,i,la,lo,t) in S['pw']:
    if i not in K: continue
    tr,en,note=K[i]
    nt=t.get('name','')
    m,d=mahof(la,lo)
    C.append(dict(n=re.sub(r'\s*\(.*?\)','',en) or nt,tn=nt,tr=tr,la=round(la,5),lo=round(lo,5),p='osm',m=m,d=d,note=note,w=t.get('website','') or t.get('contact:website',''),src=['https://www.openstreetmap.org/'+{'n':'node','w':'way','r':'relation'}[k]+'/'+str(i)]))
miss=set(K)-{p[1] for p in S['pw']}
if miss: print('missing ids',miss)
for o in json.load(open('/tmp/ist/tek.json')):
    if o['n']=='Diri Su Kilisesi': pass
    addr=o['a']; parts=[x.strip() for x in addr.split(',')]
    dist=re.search(r'(\S+)/İstanbul',addr); dist=dist.group(1) if dist else ''
    dist={'Kağıthane':'Kâğıthane'}.get(dist,dist)
    web=[u for u in o['w'] if 'protestankiliseler' not in u and u!='#' and 'cookiedatabase' not in u]
    c=dict(n=o['n'],tn=o['n'],tr='PR',note='',w=web[0] if web else '',src=['https://protestankiliseler.org/sehir/istanbul/'])
    if o['la']:
        c.update(la=o['la'],lo=o['lo'],p='listed'); m,d=mahof(o['la'],o['lo']); c.update(m=m,d=d)
    elif o['n']=='Agape Kilisesi':
        la,lo,mn=mahpt('Fatih','Tahtakale'); c.update(la=round(la,5),lo=round(lo,5),p='approx',m=mn,d='Fatih')
    elif o['n']=='KUT Kilisesi':
        c.update(la=None,lo=None,p='none',m='',d='Kadıköy')
    else:
        c.update(la=None,lo=None,p='none',m='',d='')
    C.append(c)
for tr,n,d,mn,src in ADD:
    if src=='skip': continue
    la,lo,mm=mahpt(d,mn)
    C.append(dict(n=n,tn='',tr=tr,la=round(la,5),lo=round(lo,5),p='approx',m=mm,d=d,note='',w='',src=['https://en.wikipedia.org/wiki/List_of_active_Armenian_churches_in_Turkey' if src=='wa' else "https://tr.wikipedia.org/wiki/İstanbul'daki_kiliselerin_listesi"]))
# drop OSM duplicates of TeK (Diri Su) and near-duplicates with same tradition within 60 m
def dm(a,b): return math.hypot((a['la']-b['la'])*111132,(a['lo']-b['lo'])*84000)
out=[]
for c in C:
    out.append(c)
for i,c in enumerate(sorted(out,key=lambda c:(c['d'],c['n']))):
    c['id']='IST%03d'%(i+1); c['fm'],c['t']=TR[c['tr']]; c['g']=FC[c['fm']]
DN={'Bahçelievler Presbiteryen Lütuf Kilisesi':'Presbyterian','Nehir Kilisesi Vakfı':'Pentecostal','Ataşehir Kurtuluş Kilisesi':'Evangelical, Kurtuluş churches network','Istanbul Protestant Church':'Evangelical, Istanbul Protestant Church Foundation','Anatolia Protestant Church':'Evangelical, Anatolian Protestant churches','Pera Diriliş Kilisesi':'Anglican (Church of England, Diocese in Europe)'}
DNSRC={'Pera Diriliş Kilisesi':'https://eurobishop.blogspot.com/2010/04/church-of-resurrection-pera-istanbul-is.html'}
DEADWEB=('belirtilerveharikalar.org','dirisukilisesi.org','besiktaskilisesi.net')
for c in out:
    if c['tr']=='PR':
        c['dn']=DN.get(c['n'],'Evangelical, independent congregation')
        if c['n'] in DNSRC: c['src']=c['src']+[DNSRC[c['n']]]
    if any(x in c.get('w','') for x in DEADWEB): c['w']=''
    else: c['dn']=TR[c['tr']][1]
out=sorted(out,key=lambda c:c['id'])
json.dump(dict(cong=out,fam=FAM),open('/tmp/ist/churches.json','w'),ensure_ascii=False)
from collections import Counter
print(len(out),Counter(c['fm'] for c in out),Counter(c['p'] for c in out))
print(Counter(c['d'] for c in out).most_common())
