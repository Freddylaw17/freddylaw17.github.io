# Doha / Qatar churches: buildings on the government-allotted Religious Complex (Mesaimeer, Abu Hamour) and
# congregations that a published source says meet in one of them. Coordinates: OSM where the church is mapped;
# otherwise placed inside the complex (p='compound', approximate).
import json
FAM=[('C','Catholic','#b23a3a'),('E','Anglican and Church of South India','#7d3c98'),('O','Orthodox (Eastern and Oriental)','#8a6d1f'),
     ('M','Mar Thoma','#2e8b57'),('V','Evangelical, Brethren and Pentecostal','#c2185b')]
RC='Religious Complex, Mesaimeer / Abu Hamour, Doha'
IDCC='Inter-Denominational Christian Churches (IDCC) buildings, '+RC
W='https://en.wikipedia.org/wiki/'
DG='https://www.dohaguides.com/churches-in-qatar-religious-complex/'
DO='https://www.dohaguides.com/orthodox-churches-in-qatar/'
CQ=W+'Christianity_in_Qatar'
C=[
 dict(id='DOH01',n='Church of Our Lady of the Rosary',g='C',t='Catholic: Apostolic Vicariate of Northern Arabia',a=RC,site='rc',la=25.21268,lo=51.52193,p='building',osm='way/239713638',
      w='http://www.rosarychurchqatar.com',src=[W+'Church_of_Our_Lady_of_the_Rosary_(Doha)','https://www.openstreetmap.org/way/239713638'],lt=[],ti='d',
      note='First church in Qatar in modern times. Foundation stone December 2005; consecrated 15 March 2008 on land given by the Emir. Holds about 2,700 people (Wikipedia).'),
 dict(id='DOH02',n='Church of the Epiphany and the Anglican Centre',g='E',t='Anglican: Diocese of Cyprus and the Gulf',a=RC,site='rc',la=25.2126,lo=51.52346,p='building',osm='way/239712848',
      w='https://www.anglicanchurchinqatar.org/',src=['https://www.anglicanchurchinqatar.org/anglican-centre',CQ,'https://www.openstreetmap.org/way/239712848'],lt=['English','Tamil'],ti='d',
      note='Church opened 21 September 2013 and consecrated a week later; seats up to 650. The Anglican Centre around it has 26 worship spaces and says it is home to more than 85 Christian congregations and groups, mostly evangelical and Pentecostal; they are not listed one by one here.'),
 dict(id='DOH03',n='St Isaac and St George Greek Orthodox Church',g='O',t='Greek (Rum) Orthodox: Patriarchate of Jerusalem',a=RC,site='rc',p='compound',
      w='',src=[DO,CQ],lt=[],ti='d',note='Named on the Wikipedia page on Christianity in Qatar and in a Doha directory. Services in several languages.'),
 dict(id='DOH04',n='St Peter and St Paul Coptic Orthodox Church',g='O',t='Coptic Orthodox',a=RC,site='rc',p='compound',
      w='',src=[DO,CQ],lt=['Arabic'],ti='d',note='Serves mainly the Egyptian Coptic community.'),
 dict(id='DOH05',n='St James Jacobite Syrian Orthodox Church',g='O',t='Syriac Orthodox (Jacobite Syrian Christian Church, Malankara)',a=RC,site='rc',p='compound',
      w='',src=[DO],lt=['Malayalam'],ti='d',note='Foundation laid January 2006, consecrated February 2009 (Doha directory). Serves mainly Jacobite Christians from Kerala.'),
 dict(id='DOH06',n='Immanuel Mar Thoma Church',g='M',t='Mar Thoma Syrian Church of Malabar',a=IDCC+' (IDCC building 1)',site='rc',p='compound',
      w='',src=[DG],lt=['Malayalam'],ti='d',note='One of the IDCC buildings for Indian congregations (Doha directory).'),
 dict(id='DOH07',n='IDCC building 2: Pentecostal churches',g='V',t='Pentecostal (Indian congregations)',a=IDCC+' (IDCC building 2)',site='rc',p='compound',
      w='',src=[DG],lt=[],ti='d',note='A building shared by Indian Pentecostal congregations (Doha directory). The congregations are not named one by one in an open source.'),
 dict(id='DOH08',n='IDCC building 3: shared evangelical building',g='V',t='Evangelical, Brethren and Pentecostal (Indian congregations)',a=IDCC+' (IDCC building 3)',site='rc',p='compound',
      w='',src=[DG],lt=['Malayalam','Tamil','Telugu'],ti='d',note='Shared by The Pentecostal Mission, St Thomas Evangelical Church, Tamil churches, Telugu Christian Fellowship and Brethren assemblies (Doha directory).'),
 dict(id='DOH09',n='St Thomas Syro-Malabar Catholic Church',g='C',t='Catholic: Syro-Malabar Church (Apostolic Vicariate of Northern Arabia)',a=IDCC+' (IDCC building 4)',site='rc',p='compound',
      w='',src=[DG],lt=['Malayalam'],ti='d',note='Listed by a Doha directory as IDCC building 4.'),
 dict(id='DOH10',n='Malankara Orthodox Church, Doha',g='O',t='Malankara Orthodox Syrian Church (Indian Orthodox)',a=IDCC+' (IDCC building 5)',site='rc',la=25.21356,lo=51.52327,p='building',osm='node/7432622986',
      w='',src=[DO,'https://www.openstreetmap.org/node/7432622986'],lt=['Malayalam'],ti='d',note='Foundation laid December 2005, consecrated 2009 (Doha directory).'),
 dict(id='DOH11',n='St Thomas CSI Church',g='E',t='Church of South India (united Protestant)',a=IDCC+' (IDCC building 6)',site='rc',p='compound',
      w='',src=[DG],lt=['Malayalam'],ti='d',note='Listed by a Doha directory as IDCC building 6.'),
 dict(id='DOH12',n="St Mary's Malankara Catholic Church",g='C',t='Catholic: Syro-Malankara Church',a=IDCC+' (IDCC building 7)',site='rc',p='compound',
      w='',src=[DG],lt=['Malayalam'],ti='d',note='Listed by a Doha directory as IDCC building 7.'),
 dict(id='DOH13',n='The Pentecostal Mission',g='V',t='Pentecostal: The Pentecostal Mission (TPM)',a=IDCC+' (meets in IDCC building 3)',site='rc',p='compound',host='DOH08',
      w='',src=[DG],lt=[],ti='s',note='Meets in IDCC building 3 (Doha directory).'),
 dict(id='DOH14',n='St Thomas Evangelical Church',g='V',t='St Thomas Evangelical Church of India',a=IDCC+' (meets in IDCC building 3)',site='rc',p='compound',host='DOH08',
      w='',src=[DG],lt=['Malayalam'],ti='s',note='Meets in IDCC building 3 (Doha directory).'),
 dict(id='DOH15',n='Telugu Christian Fellowship',g='V',t='Evangelical, Telugu-speaking',a=IDCC+' (meets in IDCC building 3)',site='rc',p='compound',host='DOH08',
      w='',src=[DG],lt=['Telugu'],ti='s',note='Meets in IDCC building 3 (Doha directory).'),
]
SITES={'rc':dict(n='Religious Complex, Mesaimeer',la=25.2128,lo=51.5222)}
if __name__=='__main__':
    json.dump(dict(fam=FAM,cong=C,sites=SITES),open('/tmp/dq/churches.json','w'),indent=1,ensure_ascii=False)
    print(len(C),sum(1 for c in C if c['ti']=='d'))
