# Hand-checked Baghdad church list (23 Dec 2026). candidate id -> (English name, Arabic name override or '', family, denomination, how).
# how: 'listed' = denomination from Arabic Wikipedia "قائمة كنائس بغداد" (list of churches of Baghdad) matched by name and area;
# 'name' = from the church's own name; 'judged' = judged from its name and history.
# Left out on purpose: monasteries and convents, offices of patriarchates and dioceses, schools, hospitals and their chapels,
# cemeteries, unnamed points, duplicates, and independent congregations with no recognised denomination.
import json,collections
W='/tmp/bg/work/'
CH='Chaldean Catholic Church';SC='Syriac Catholic Church';LAT='Latin (Roman) Catholic Church';ARC='Armenian Catholic Church';MEL='Melkite Greek Catholic Church'
ACE='Assyrian Church of the East';ANC='Ancient Church of the East';SO='Syriac Orthodox Church';AO='Armenian Apostolic (Orthodox) Church';GO='Greek Orthodox Church of Antioch';CO='Coptic Orthodox Church'
ANG='Anglican (Episcopal Church in Jerusalem and the Middle East)';CMA='Christian and Missionary Alliance (National Evangelical Alliance Church)';AEV='Armenian Evangelical Church';APO='Apostolic church (evangelical)';SDA='Seventh-day Adventist Church'
K={
 'w829062109':("St Jacob's (Mar Yaqub) Church, Dora",'C',CH,'listed'),
 'w829067309':("St John the Baptist Chaldean Church, Dora",'C',CH,'listed'),
 'w829068006':("Mar Gewargis Church, Dora",'E',ACE,'listed'),
 'w829062962':("St Shmuni (Mart Shmuni) Church, Dora",'E',ACE,'listed'),
 'n7161989985':("Church of the Virgin Mary, Zafaraniya",'I','',''),
 'ov:0256125e428f':("Church of the Virgin Mary, Protector of the Crops, Bayaa",'C',CH,'listed'),
 'w849308578':("Church of Jesus the King",'I','',''),
 'w828989006':("Church of the Virgin Mary, Queen of the Rosary, Karrada",'C',CH,'listed'),
 'w829063627':("St Joseph the Worker Chaldean Church",'C',CH,'listed'),
 'w828988674':("St Joseph's (Khirbanda) Chaldean Church, Karrada",'C',CH,'listed'),
 'w828988672':("Armenian Catholic Cathedral of Our Lady of Narek (Sacred Heart), Karrada",'L',ARC,'listed'),
 'w828988673':("St Nicholas Melkite Greek Catholic Church, Karrada",'L',MEL,'listed'),
 'w828982518':("Church of the Sacred Heart, Tahriyat Square",'C',CH,'listed'),
 'w828978276':("St Thomas the Apostle Church, Nairiya",'I','',''),
 'w828978275':("Church of the Virgin Mary, Nairiya",'E',ACE,'listed'),
 'w829064102':("St Thomas Syriac Orthodox Church, Mansour",'O',SO,'listed'),
 'w1252972608':("St Joseph Syriac Catholic Church, Mansour",'K',SC,'listed'),
 'w828988670':("St Raphael's Latin Church, Karrada",'L',LAT,'listed'),
 'w828982521':("New Life Apostolic Church",'P',APO,'listed'),
 'w828982520':("National Evangelical Alliance Church",'P',CMA,'listed'),
 'w828988671':("Our Lady of Salvation Syriac Catholic Cathedral, Karrada",'K',SC,'listed'),
 'ov:eda273bad49c':("St Joseph's Latin Cathedral",'L',LAT,'listed'),
 'w828982519':("Church of the Apostles Peter and Paul (Syriac Orthodox)",'O',SO,'listed'),
 'w829069996':("Mar Odisho Church",'E',ACE,'listed'),
 'ov:5e6f951dfefb':("Cathedral of the Virgin Mary (Ancient Church of the East), Hay Al-Riyadh",'E',ANC,'listed'),
 'w1237587991':("Coptic Cathedral of the Virgin Mary and St Paula, New Baghdad",'R',CO,'listed'),
 'w828979949':("Mar Gewargis Chaldean Church, New Baghdad",'C',CH,'listed'),
 'w828979948':("Mar Elia Al-Hiri Chaldean Church, New Baghdad",'C',CH,'listed'),
 'n7738866316':("Church of the Assumption of the Virgin Mary, Mansour",'C',CH,'listed'),
 'n9879871194':("Church of Our Lady of Mount Carmel",'L',LAT,'listed'),
 'w829065681':("Our Lady of Fatima Latin Church, Karradat Maryam",'L',LAT,'listed'),
 'w828975635':("Seventh-day Adventist Church, Nidhal Street",'D',SDA,'listed'),
 'w829068667':("Church of the Holy Family, Bataween",'C',CH,'listed'),
 'w829068259':("Church of Our Lady of Perpetual Help, Saadoun",'C',CH,'listed'),
 'w828977206':("Mar Matti Syriac Orthodox Church, Ghadir",'O',SO,'listed'),
 'w828977207':("Mar Behnam and Sarah Syriac Catholic Church, Ghadir",'K',SC,'listed'),
 'w829071090':("Church of the Ascension, Mashtal",'C',CH,'listed'),
 'n12086914069':("St Therese's Church, Sinak",'I','',''),
 'w829066058':("St George's Anglican Church",'P',ANG,'listed'),
 'n7738934445':("Church of Mary Immaculate, Camp Gailani",'I','',''),
 'w1085956708':("St Gregory the Illuminator Armenian Church",'R',AO,'listed'),
 'w829074158':("St Andrew's Greek Orthodox Cathedral",'R',GO,'listed'),
 'w665374398':("Armenian Evangelical Church",'P',AEV,'listed'),
 'w829069188':("Church of Our Lady (Syriac Orthodox)",'O',SO,'name'),
 'w829072750':("Mar Yaqub Church, Zayouna",'I','',''),
 'w829072749':("Syriac Orthodox Church, Zayouna",'O',SO,'listed'),
 'w829072209':("Church of the Visitation of the Virgin Mary, Zayouna",'C',CH,'listed'),
 'w1160117212':("Mar Pethion Chaldean Church, Baladiyat",'C',CH,'listed'),
 'w944023692':("Mar Ephrem Chaldean Church, Shalchiya",'C',CH,'listed'),
 'w860339409':("Church of St Mary (Meskinta)",'I','',''),
 'w846013221':("Church of the Virgin Mary",'I','',''),
 'w934226600':("Church of Jesus the Saviour",'I','',''),
 'ov:c47d4aed7cf2':("Church of Our Lady of the Annunciation, Palestine Street",'I','',''),
 'w829071815':("Church of the Holy Trinity, Habibiya",'C',CH,'listed'),
 'w828972900':("Church of the Divine Wisdom, Shamasiya",'C',CH,'listed'),
 'w967580409':("St Anne's Church",'C',CH,'listed'),
 'w828972901':("Mar Mari Chaldean Church",'C',CH,'name'),
 'w828975633':("Church of the Virgin Mary (Carmelite Fathers)",'L',LAT,'judged'),
}
C={}
for c in json.load(open(W+'cands.json')):
    C[c['id']]=c
    if c['src']=='o': C['ov:'+c['id'][-12:]]=c
out=[]
for i,(n,g,net,how) in K.items():
    c=C[i];out.append(dict(n=n,g=g,net=net,how=how,la=c['la'],lo=c['lo'],ti=c['src'],ev=c['id'],w=c.get('w',''),ul=c['n'] if any('\u0600'<=ch<='\u06ff' for ch in c['n']) else ''))
print(len(out),collections.Counter(r['g'] for r in out),collections.Counter(r['how'] for r in out))
json.dump(out,open(W+'churches.json','w'),ensure_ascii=False,indent=0)
