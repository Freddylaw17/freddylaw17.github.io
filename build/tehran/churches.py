# Hand-checked Tehran church list (23 Dec 2026). Safety rule: only church buildings of Iran's recognised Armenian and Assyrian/Chaldean
# Christian communities, and historic church buildings of other recognised churches, that are already publicly documented
# (Wikidata/Wikipedia entries, English Wikipedia "List of Armenian churches in Iran", GCatholic, OpenStreetMap landmarks).
# Left out on purpose: all Protestant and evangelical churches, cemeteries and cemetery or stadium chapels, schools, offices,
# points whose church could not be identified, and anything not publicly documented. No addresses, leaders, contacts or service times.
# Fields: ev (source id), n English name, ul Persian name, uh Armenian name, g family, net denomination, ti source (s=OSM, w=Wikidata point), how, year built (public sources), la, lo.
import json
AAC='Armenian Apostolic Church';ACC='Armenian Catholic Church';CHC='Chaldean Catholic Church';ACE='Assyrian Church of the East'
LAT='Latin (Roman) Catholic Church';ROC='Russian Orthodox Church';GOC='Greek Orthodox Church'
src=json.load(open('/tmp/te/raw/techr/techr.geojson'))['features']
from shapely.geometry import shape
OSM={f['properties']['osm_type'][0]+str(f['properties']['osm_id']):shape(f['geometry']).representative_point() for f in src}
L=[
 ('w480654425',"St Sarkis Cathedral",'کلیسای سرکیس مقدس','Սուրբ Սարգիս մայր տաճար','A',AAC,'Q2082848','1970'),
 ('w1044069617',"Holy Mother of God Church (Surp Asdvadzadzin)",'کلیسای مریم مقدس','Սուրբ Աստվածածին','A',AAC,'Q25432591','1945'),
 ('n8590447899',"Sts Thaddeus and Bartholomew Church",'کلیسای تادئوس و بارتوقیمئوس مقدس','Սուրբ Թադևոս-Բարդուղիմեոս','A',AAC,'Q5895373','1768'),
 ('r12035096',"St George Church (Surp Gevorg)",'کلیسای گئورگ مقدس','Սուրբ Գևորգ','A',AAC,'Q5885262','1795'),
 ('w468283384',"St Minas Church, Vanak",'کلیسای میناس مقدس','Սուրբ Մինաս','A',AAC,'Q5887322','1854'),
 ('n4574875035',"St Vartanants Church",'کلیسای وارطان مقدس','Սրբոց Վարդանանց','A',AAC,'Q7592037','1986'),
 ('w305400723',"St Gregory the Illuminator Church, Majidieh",'کلیسای گریگور لوساووریچ مقدس','Սուրբ Գրիգոր Լուսավորիչ','A',AAC,'Q25424410','1982'),
 ('wd:Q25424409',"Holy Translators Church (Surp Targmanchats), Vahidieh",'کلیسای تارگمانچاتس مقدس','Սուրբ Թարգմանչաց','A',AAC,'Q25424409','1968'),
 ('n8882768704',"St Gregory the Illuminator Armenian Catholic Cathedral",'کلیسای گریگور مقدس (ارمنی کاتولیک)','Սուրբ Գրիգոր Լուսավորիչ','C',ACC,'Q99398868','1955'),
 ('n8488813698',"St Joseph Chaldean Cathedral",'کلیسای جامع حضرت یوسف','','C',CHC,'Q28519114',''),
 ('w1298989861',"Cathedral of the Consolata",'کلیسای جامع کنسولاتا','','C',LAT,'Q27925123',''),
 ('wd:Q5938922',"St Abraham's Church",'کلیسای حضرت ابراهیم','','C',LAT,'Q5938922','1966'),
 ('n8810926832',"Church of St Joan of Arc",'کلیسای ژاندارک','','C',LAT,'',''),
 ('w491713995',"Mar Gewargis (St George) Assyrian Church",'کلیسای مارگیورگیز','','E',ACE,'Q131314938',''),
 ('n14276656691',"St Mary's Assyrian Church",'کلیسای آشوری حضرت مریم','','E',ACE,'',''),
 ('n5265243722',"St Nicholas Russian Orthodox Church",'کلیسای سنت نیکولاس','','O',ROC,'Q7590822',''),
 ('w1288862423',"Greek Orthodox Church of St Mary",'کلیسای ارتدوکس یونانی مریم مقدس','','O',GOC,'Q65069304',''),
]
WD={'wd:Q25424409':(35.712638888,51.479166666),'wd:Q5938922':(35.703444444,51.387027777)}
out=[]
for ev,n,fa,hy,g,net,q,y in L:
    if ev in WD: la,lo=WD[ev];ti='w'
    else: p=OSM[ev];la,lo=p.y,p.x;ti='s'
    how='wikidata' if q else ('gcatholic' if 'Joan' in n else 'osm')
    out.append(dict(ev=ev,n=n,ul=fa,uh=hy,g=g,net=net,ti=ti,how=how,q=q,y=y,la=la,lo=lo))
json.dump(out,open('/tmp/te/work/churches.json','w'),ensure_ascii=False,indent=0)
print(len(out))
