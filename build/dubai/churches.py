# Dubai churches: licensed church buildings and congregations that publicly name a licensed site.
# Each row carries its public sources. Coordinates: OSM node where the church is mapped; otherwise
# placed at its compound (p='compound') or not placed (p='none').
import json
FAM=[('C','Catholic','#b23a3a'),('E','Anglican','#7d3c98'),('O','Orthodox (Eastern and Oriental)','#8a6d1f'),
     ('M','Mar Thoma','#2e8b57'),('V','Evangelical and charismatic','#c2185b')]
OUD='Oud Metha church compound, Umm Hurair 2 / Oud Metha, Bur Dubai'
JA='Churches Complex, Jebel Ali Village'
W='https://en.wikipedia.org/wiki/'
C=[
 dict(id='DXB01',n="St Mary's Catholic Church",g='C',t='Catholic: Apostolic Vicariate of Southern Arabia',a=OUD,site='oud',la=25.24023,lo=55.31761,p='building',osm='node/1532272198',
      w='',src=[W+"St._Mary%27s_Catholic_Church,_Dubai",'https://www.openstreetmap.org/node/1532272198'],
      lt=['Arabic','English','French','Konkani','Malayalam','Sinhala','Swahili','Tamil','Tagalog','Ukrainian','Urdu'],ti='d',
      note='First church blessed 1967; present church dedicated 3 November 1989. Masses in 11 languages (Wikipedia).'),
 dict(id='DXB02',n='Holy Trinity Church, Dubai',g='E',t='Anglican: Diocese of Cyprus and the Gulf (Chaplaincy of Dubai, Sharjah and the Northern Emirates)',a=OUD,site='oud',p='compound',
      w='https://holytrinitychurchdubai.org/',src=['https://holytrinitychurchdubai.org/guest-congregation/',W+'Holy_Trinity_Church,_Dubai'],lt=[],ti='d',
      note='Land dedicated 1970. The church says it is home to "over a hundred guest congregations" with "some 30,000 or more" worshippers; they are not listed one by one here.'),
 dict(id='DXB03',n='St Thomas Orthodox Cathedral',g='O',t='Malankara Orthodox Syrian Church (Indian Orthodox)',a=OUD,site='oud',la=25.23963,lo=55.31519,p='building',osm='way/386190754',
      w='https://www.stthomascathedraldubai.com/',src=['https://www.stthomascathedraldubai.com/parishhistory','https://www.openstreetmap.org/way/386190754'],lt=[],ti='d',
      note='Land granted 1972; first church consecrated 31 December 1976; renovated church consecrated 22 December 2006 (parish history).'),
 dict(id='DXB04',n='St Mark and Anba Bishoy Coptic Orthodox Church',g='O',t='Coptic Orthodox',a='Bur Dubai (exact site not confirmed in an open source)',site='',p='none',
      w='',src=[W+'Lists_of_Coptic_church_buildings',W+'Christianity_in_the_United_Arab_Emirates'],lt=[],ti='d',
      note='Named as a Dubai Coptic church by Wikipedia and listed under Bur Dubai by a church directory; not placed until its site is confirmed.'),
 dict(id='DXB05',n='Dubai City Church',g='V',t='Non-denominational, charismatic',a=OUD+' (meets at Holy Trinity)',site='oud',p='compound',host='DXB02',
      w='',src=[W+'Dubai_City_Church'],lt=[],ti='s',note='A guest congregation that meets in the Holy Trinity compound (Wikipedia).'),
 dict(id='DXB06',n='St Francis of Assisi Catholic Church',g='C',t='Catholic: Apostolic Vicariate of Southern Arabia',a=JA,site='ja',la=25.02586,lo=55.11384,p='building',osm='node/4314213484',
      w='https://sfacja.org/',src=[W+'St._Francis_of_Assisi_Catholic_Church,_Jebel_Ali',W+'Churches_Complex','https://www.openstreetmap.org/node/4314213484'],lt=[],ti='d',note=''),
 dict(id='DXB07',n='Christ Church Jebel Ali',g='E',t='Anglican: Diocese of Cyprus and the Gulf',a=JA,site='ja',la=25.02648,lo=55.11434,p='building',osm='node/4314213485',
      w='https://christchurchjebelali.org/',src=[W+'Churches_Complex','https://www.openstreetmap.org/node/4314213485'],lt=[],ti='d',note=''),
 dict(id='DXB08',n='Dubai Evangelical Church Centre',g='V',t='Evangelical church centre shared by several congregations',a=JA,site='ja',la=25.02609,lo=55.11463,p='building',osm='way/545704075',
      w='',src=['https://www.eccdubai.org/visit-us',W+'Churches_Complex','https://www.openstreetmap.org/way/545704075'],lt=[],ti='d',
      note='A church building used by several evangelical congregations, including the two listed below it.'),
 dict(id='DXB09',n='Evangelical Christian Church of Dubai',g='V',t='Evangelical (formerly United Christian Church of Dubai)',a=JA+' (meets at Dubai Evangelical Church Centre)',site='ja',p='compound',host='DXB08',
      w='https://www.eccdubai.org/',src=['https://www.eccdubai.org/visit-us',W+'Evangelical_Christian_Church_of_Dubai'],lt=[],ti='s',note='Founded 1962 as a fellowship of expatriate workers; took back its earlier name in 2022.'),
 dict(id='DXB10',n='Arab Evangelical Church of Dubai',g='V',t='Evangelical, Arabic-speaking',a=JA+' (meets at Dubai Evangelical Church Centre)',site='ja',p='compound',host='DXB08',
      w='',src=['https://www.angloinfo.com/dubai/directory/lifestyle/religion'],lt=['Arabic'],ti='s',note='Listed in a third-party directory; the meeting time was not checked.'),
 dict(id='DXB11',n='St Mina Coptic Orthodox Church',g='O',t='Coptic Orthodox',a=JA,site='ja',la=25.02682,lo=55.11368,p='building',osm='node/4314213487',
      w='',src=[W+'Churches_Complex','https://www.openstreetmap.org/node/4314213487'],lt=[],ti='d',note=''),
 dict(id='DXB12',n='Dubai Mar Thoma Parish',g='M',t='Mar Thoma Syrian Church of Malabar',a=JA,site='ja',la=25.02566,lo=55.11420,p='building',osm='node/4314213483',
      w='',src=[W+'Churches_Complex','https://www.openstreetmap.org/node/4314213483'],lt=[],ti='d',note=''),
 dict(id='DXB13',n='Mor Ignatius Jacobite Syrian Orthodox Cathedral',g='O',t='Syriac Orthodox (Jacobite)',a=JA,site='ja',la=25.02652,lo=55.11396,p='building',osm='node/4314213486',
      w='http://www.dubaichurch.com/',src=['http://www.dubaichurch.com/History','https://www.openstreetmap.org/node/4314213486'],lt=[],ti='d',note='Consecrated 14 to 15 June 2001 on a plot granted by the rulers of Dubai.'),
 dict(id='DXB14',n='Saint Mary Greek Orthodox Parish',g='O',t='Greek (Rum) Orthodox',a=JA,site='ja',la=25.02650,lo=55.11335,p='building',osm='node/4314213488',
      w='',src=[W+'Churches_Complex','https://www.openstreetmap.org/node/4314213488'],lt=[],ti='d',note='Called the Archdiocese of Roum Orthodox Church in Wikipedia.'),
]
SITES={'oud':dict(n='Oud Metha church compound',la=25.2398,lo=55.3164),'ja':dict(n='Jebel Ali Churches Complex',la=25.02625,lo=55.11400)}
if __name__=='__main__':
    json.dump(dict(fam=FAM,cong=C,sites=SITES),open('/tmp/dx/churches.json','w'),indent=1,ensure_ascii=False)
    print(len(C))
