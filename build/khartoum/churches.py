# Khartoum State churches, checked one by one (23 Dec 2026) against OpenStreetMap (Sudan extract of 23 Dec 2026), Overture Maps places
# (release 2026-12-16) and GCatholic. Public church buildings of established churches only.
# Fields: English name, Arabic name (only where a source gives one), family, denomination, how known (listed/name/judged), lat, lon,
#         source (s OSM, o Overture, g GCatholic), placed (building/listed/gcatholic), evidence, war note.
# Left out on purpose (see Method): unnamed buildings tagged as churches, congregations with no named church or denomination
# ("Nouba church", "Open Pentecostal Church", "Khartoum Christian Center"), prayer groups, offices and compounds of church bodies,
# NGOs, schools, convents as such, a mosque wrongly tagged, and places outside Khartoum State (Shendi).
import json,collections
CAT='Catholic Church (Archdiocese of Khartoum)'
F={'C':['Catholic','#b23a3a'],'K':['Coptic Orthodox','#6d4c41'],'O':['Other Orthodox (Greek, Ethiopian)','#0f7c86'],
   'A':['Episcopal Church of Sudan (Anglican)','#7d3c98'],'P':['Presbyterian and Evangelical','#1f63c6'],
   'E':['Other Protestant (Baptist, Africa Inland, Church of Christ)','#d2691e'],'I':['Church, denomination not identified','#9aa0aa']}
FAM=[[k,v[0],v[1]] for k,v in F.items()]
CH=[
 ("St Matthew's Catholic Cathedral, Nile Street","",'C',CAT+' · cathedral','listed',15.61047,32.53382,'g','gcatholic','Cathedral of the Archdiocese of Khartoum (GCatholic 3246, location code 7G7JJG6M+7G); also mapped as a church building on OpenStreetMap and listed in Overture'),
 ("Saints Peter and Paul Catholic Church, Al Amarat","كنيسة مار بطرس وبولس الكاثوليكية",'C',CAT+' · parish','listed',15.57161,32.54797,'s','building','OpenStreetMap church building tagged Catholic, Overture listing agrees (37th Street). The Archbishop reported in July 2025 that the parish was broken into and looted'),
 ("Catholic Church at Comboni College, Al Qasr Street","كنيسة كمبوني الكاثوليكية",'C',CAT+' · Comboni Missionaries','name',15.60100,32.52835,'s','listed','Two OpenStreetMap points 30 m apart inside the Comboni College grounds ("Catholic church", "Comboni Catholic church"), counted once'),
 ("Mary Mediatrix of All Graces Catholic Church, Bahri","",'C',CAT,'name',15.65944,32.54527,'o','listed','Overture listing (confidence 0.71); not mapped on OpenStreetMap'),
 ("Melkite Greek Catholic Church, Gamhuria Street","الكنيسة الكاثوليكية الروم الملكيين",'C','Melkite Greek Catholic Church','listed',15.60712,32.53682,'s','listed','OpenStreetMap place of worship with English and Arabic names; Overture listing agrees'),
 ("Church of the Two Martyrs, Al Amarat","كنيسة الشهيدين",'K','Coptic Orthodox Church','listed',15.57942,32.54371,'s','building','OpenStreetMap church building tagged Coptic; Overture listing agrees (Street 15)'),
 ("Church of the Virgin Mary, Khartoum","كنيسة العذراء",'K','Coptic Orthodox Church','name',15.60701,32.51794,'s','building','OpenStreetMap church building, beside the Coptic sisters\u2019 house of the Virgin and St George; Overture lists "St. Mary Coptic Orthodox Church" and "كنيسة العذراء" at the same place. Counted once'),
 ("St George's Coptic Orthodox Church, Bahri","الكنيسة القبطية بحري",'K','Coptic Orthodox Church','name',15.62006,32.52950,'s','building','OpenStreetMap point "St. George Orthodox Church – Coptic church, Bahri" on a mapped church building'),
 ("Church of the Virgin Mary and St George, Omdurman","كنيسة العذراء مريم · كنيسة الشهيد العظيم مارجرجس",'K','Coptic Orthodox Church (judged from the dedications)','judged',15.65340,32.48262,'s','listed','Two OpenStreetMap points 20 m apart in one compound, counted once'),
 ("St Mina's Church (Mar Mina), Omdurman","كنيسة ماري مينا",'K','Coptic Orthodox Church (judged from the dedication)','judged',15.65952,32.47880,'s','building','OpenStreetMap church building named "Marmina Church"'),
 ("Greek Orthodox Church, Khartoum","",'O','Greek Orthodox Patriarchate of Alexandria','name',15.60686,32.53325,'s','building','OpenStreetMap church building'),
 ("Medhane Alem Ethiopian Orthodox Church","",'O','Ethiopian Orthodox Tewahedo Church','listed',15.59130,32.54217,'s','building','OpenStreetMap church tagged Ethiopian Orthodox; Overture listing agrees'),
 ("All Saints' Cathedral","جميع القديسين كاتدرائية",'A','Episcopal Church of Sudan · provincial cathedral','listed',15.58588,32.54320,'s','building','OpenStreetMap church tagged Anglican; Overture lists the cathedral and the provincial office beside it. Religion News Service reported in April 2025 that the cathedral still stands but is badly damaged and its houses and offices were looted'),
 ("Khartoum Evangelical Church, Gamhuria Avenue","الكنيسة الإنجيلية بالخرطوم",'P','Sudan Presbyterian Evangelical Church (judged from the name and history)','judged',15.60375,32.51947,'s','building','OpenStreetMap church building; Overture listing agrees'),
 ("Bahri Evangelical Church","الكنيسة الإنجيلية بحري",'P','Sudan Presbyterian Evangelical Church (judged from the name)','judged',15.62321,32.53230,'s','listed','OpenStreetMap point; Overture has two listings near it, counted once'),
 ("Evangelical Church of the Saviour, Omdurman","الكنيسة الإنجيلية امدرمان - المخلص",'P','Sudan Presbyterian Evangelical Church','name',15.64188,32.49032,'s','listed','OpenStreetMap point; the Overture listing names it a Presbyterian evangelical church'),
 ("Baptist Church, Bahri","كنيسة المعمدانية",'E','Baptist (union not identified)','name',15.62259,32.53095,'o','listed','Overture listing (confidence 0.51) in central Bahri; not mapped on OpenStreetMap'),
 ("Africa Inland Church, Haj Yousif","كنيسة افريقيا الداخلية",'E','Africa Inland Church Sudan','name',15.61482,32.64118,'o','listed','Overture listing (confidence 0.91) "AIC Haj Yousif Dar El Salam"; a second Overture listing 1.4 km away may be the same church'),
 ("Sudanese Church of Christ, Soba","",'E','Sudanese Church of Christ (judged from the name)','judged',15.49019,32.59940,'s','building','OpenStreetMap church building named "Kenisa Mesih Sudani", tagged Protestant'),
 ("St Michael's Church, Khartoum","",'I','','',15.56631,32.56967,'s','listed','OpenStreetMap place of worship named "St. Michael church"; denomination not recorded'),
 ("St Stephen's Church, Haj Yousif","كنيسة القديس إستفانوس",'I','','',15.60006,32.64656,'s','listed','OpenStreetMap place of worship; denomination not recorded'),
]
out=[dict(n=n,nl=ar,g=g,net=d,how=h,la=la,lo=lo,ti=t,p=p,ev=e) for n,ar,g,d,h,la,lo,t,p,e in CH]
json.dump(out,open('/tmp/khr/work/churches.json','w'),ensure_ascii=False,indent=0);json.dump(FAM,open('/tmp/khr/work/fam.json','w'),ensure_ascii=False)
print(len(out),collections.Counter(c['g'] for c in out),collections.Counter(c['ti'] for c in out))
