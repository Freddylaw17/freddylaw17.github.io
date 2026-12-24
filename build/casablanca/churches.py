# Greater Casablanca: church buildings that are officially recognised, publicly listed and open, each checked by hand.
# Catholic: the Archdiocese of Rabat's own parish list (dioceserabat.org/accueil-2/les-paroisses/, read 23 Dec 2026).
# Coordinates: OpenStreetMap (Dec 2026); Saint-François from GCatholic's plus code 8C5JH9VV+4Q (no OSM point; Overture's point is 500 m off the rue d'Azilal). Left-out points are counted, not listed by place.
import json
FAM=[('C','Catholic','#b23a3a'),('A','Anglican','#7d3c98'),('P','Protestant (EEAM)','#2f6db5'),('O','Orthodox','#c27c0e')]
DIO='https://dioceserabat.org/accueil-2/les-paroisses/';GC='https://gcatholic.org/churches/africa/'
C=[
 dict(id='CAS01',n='Notre-Dame de Lourdes',g='C',t='Catholic: Archdiocese of Rabat (parish)',osm='node/13365630026',la=33.58270,lo=-7.61574,w='',
      src=[DIO,GC+'58834','https://fr.wikipedia.org/wiki/%C3%89glise_Notre-Dame-de-Lourdes_de_Casablanca','https://www.openstreetmap.org/node/13365630026'],
      note='In French: Église Notre-Dame de Lourdes. The main Catholic parish of Casablanca, on the Rond-point d\u2019Europe; the concrete church with its large stained-glass walls was built in 1954.'),
 dict(id='CAS02',n='Saint-François d\u2019Assise',g='C',t='Catholic: Archdiocese of Rabat (parish)',osm='',la=33.59281,lo=-7.60556,w='',
      src=[DIO,GC+'58837'],
      note='In French: Église Saint-François. Catholic parish near the port, listed by the Archdiocese of Rabat. There is no OpenStreetMap point; it is placed at GCatholic\u2019s location code (8C5JH9VV+4Q), close to the street address on the rue d\u2019Azilal.'),
 dict(id='CAS03',n='Église d\u2019Anfa Maârif',g='C',t='Catholic: Archdiocese of Rabat (parish)',osm='way/2664120730',la=33.59080,lo=-7.64128,w='',
      src=[DIO,GC+'58836','https://www.openstreetmap.org/way/2664120730'],
      note='Catholic parish in the Maârif district, listed by the Archdiocese of Rabat.'),
 dict(id='CAS04',n='Carmel Saint-Joseph',g='C',t='Catholic: Archdiocese of Rabat (parish)',osm='way/839510998',la=33.55787,lo=-7.63717,w='',
      src=[DIO,'https://www.openstreetmap.org/way/839510998'],
      note='In French: Église du Carmel Saint-Joseph. Catholic church in the Oasis district, listed by the Archdiocese of Rabat.'),
 dict(id='CAS05',n='Notre-Dame de Guadalupe',g='C',t='Catholic: Archdiocese of Rabat (monastery church)',osm='way/839612862',la=33.57685,lo=-7.65786,w='',
      src=[DIO,'https://lepetitjournal.com/casablanca/communaute/culte-chretien-les-lieux-de-rendez-vous-casablanca-72946','https://www.openstreetmap.org/way/839612862'],
      note='In French: Monastère Notre-Dame de Guadalupe. Monastery church listed by the Archdiocese of Rabat among its Casablanca churches; Mass is also said in Spanish.'),
 dict(id='CAS06',n='Saint-Jacques, Mohammédia',g='C',t='Catholic: Archdiocese of Rabat (parish)',osm='way/533714776',la=33.70655,lo=-7.39803,w='',
      src=[DIO,'https://www.openstreetmap.org/way/533714776'],
      note='In French: Église Saint-Jacques. The Catholic parish of Mohammédia, listed by the Archdiocese of Rabat.'),
 dict(id='CAS07',n='St John the Evangelist',g='A',t='Anglican: Church of England Diocese in Europe',osm='node/14380641202',la=33.59533,lo=-7.62107,w='',
      src=['https://europe.anglican.org/news/latest-news/st-johns-casablanca-grand-opening-new-community-centre','https://en.wikipedia.org/wiki/Protestantism_in_Morocco','https://www.openstreetmap.org/node/14380641202'],
      note='Anglican church built in 1906, the oldest church in Casablanca still used for worship. Part of the Church of England\u2019s Diocese in Europe; services are in English.'),
 dict(id='CAS08',n='Evangelical Church in Morocco, Casablanca temple',g='P',t='Protestant: Église Évangélique au Maroc (EEAM)',osm='way/838665178',la=33.59544,lo=-7.60557,w='',
      src=['https://en.wikipedia.org/wiki/Evangelical_Church_in_Morocco','https://casablancachurch.org','https://www.openstreetmap.org/way/838665178'],
      note='In French: Temple de l\u2019Église Évangélique au Maroc. The EEAM, founded in 1958, is one of the two Protestant churches recognised in Morocco (with the Anglican church); its Casablanca temple is also used by an English-language international Protestant congregation.'),
 dict(id='CAS09',n='Church of the Dormition',g='O',t='Orthodox: Russian Orthodox Church (Moscow Patriarchate)',osm='node/2052341017',la=33.58202,lo=-7.62263,w='',
      src=['https://mospat.ru/en/news/93995','https://www.themoscowtimes.com/2012/06/06/orthodox-church-destruction-fought-in-morocco-a15295','https://www.openstreetmap.org/node/2052341017'],
      note='In French: Église orthodoxe russe de la Dormition. Built by Russian emigrants and consecrated in 1958. Threatened by a disputed sale in 2012; a 2026 Moscow Patriarchate report lists it among the churches reopened by its priest in Rabat.'),
 dict(id='CAS10',n='Church of the Annunciation',g='O',t='Orthodox: Greek Orthodox Patriarchate of Alexandria',osm='node/2052347007',la=33.58200,lo=-7.61349,w='',
      src=['https://orthodoxtimes.com/?p=4029','https://grforafrica.blogspot.com/2019/03/historic-inauguration-of-church-in.html','https://www.openstreetmap.org/node/2052347007'],
      note='In French: Église orthodoxe grecque de l\u2019Annonciation. Built in 1929\u20131934 for the Greek community of Casablanca and inaugurated in 2019 by the Patriarch of Alexandria.'),
]
LEFT=dict(osm=4,ov=6)  # map points not confirmed as officially recognised open churches; not shown, not listed by place
if __name__=='__main__':
    json.dump(dict(fam=FAM,cong=C,left=LEFT),open('/tmp/cas/work/churches.json','w'),indent=1,ensure_ascii=False);print(len(C))
