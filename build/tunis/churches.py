# Grand Tunis: the church buildings that are officially recognised, publicly listed and open, each checked by hand.
# Coordinates: OpenStreetMap building centroids (Dec 2026). Left-out points are counted, not listed by place.
import json
FAM=[('C','Catholic','#b23a3a'),('A','Anglican','#7d3c98'),('P','Reformed (Protestant)','#2e6fb0'),('O','Orthodox','#c07a12')]
WK='https://en.wikipedia.org/wiki/';FR='https://fr.wikipedia.org/wiki/';EC='https://www.eglisecatholiquetunisie.com/les-paroisses/'
OSM='https://www.openstreetmap.org/'
C=[
 dict(id='TUN01',n='Cathedral of St Vincent de Paul and St Olive',g='C',t='Catholic: Archdiocese of Tunis (cathedral)',osm='way/200161972',la=36.80016,lo=10.17891,
      w='https://www.eglisecatholiquetunisie.com/',src=[EC+'tunis-cathedrale/',WK+'Cathedral_of_St._Vincent_de_Paul_(Tunis)',OSM+'way/200161972'],
      note='In French: Cathédrale Saint-Vincent-de-Paul et Sainte-Olive. Cathedral of the Archdiocese of Tunis on the Avenue Habib Bourguiba, inaugurated at Christmas 1897. The archdiocese lists Mass here every day.'),
 dict(id='TUN02',n='Church of St Joan of Arc',g='C',t='Catholic: Archdiocese of Tunis (parish)',osm='way/364183884',la=36.81895,lo=10.18067,
      w='https://www.eglisecatholiquetunisie.com/',src=[EC+'tunis-sainte-jeanne-darc/',FR+'%C3%89glise_Sainte-Jeanne-d%27Arc_de_Tunis',OSM+'way/364183884'],
      note='In French: Église Sainte-Jeanne-d\u2019Arc. Parish church of central Tunis, near the Place Pasteur and the Belvédère park. The archdiocese lists Mass here in French and Italian.'),
 dict(id='TUN03',n='Church of St Augustine and St Fidelis, La Goulette',g='C',t='Catholic: Archdiocese of Tunis (parish)',osm='way/186328532',la=36.81610,lo=10.30163,
      w='https://www.eglisecatholiquetunisie.com/',src=[EC,FR+'%C3%89glise_Saint-Augustin-et-Saint-Fid%C3%A8le_de_La_Goulette',OSM+'way/186328532'],
      note='In French: Église Saint-Augustin-et-Saint-Fidèle. Parish church of La Goulette, the port of Tunis, built in the 19th century. The archdiocese lists it as a parish; Mass is held in French and English.'),
 dict(id='TUN04',n='Parish of St Cyprian, La Marsa (Sidi Dhrif)',g='C',t='Catholic: Archdiocese of Tunis (parish chapel)',osm='way/178046956',la=36.87594,lo=10.33867,
      w='https://www.eglisecatholiquetunisie.com/',src=[EC+'la-marsa-saint-cyprien/',OSM+'way/178046956'],
      note='In French: Paroisse Saint-Cyprien. The Catholic parish for the northern suburbs (La Marsa, Carthage, Sidi Bou Saïd) meets in the chapel of the Sidi Dhrif villa in La Marsa. The archdiocese lists Mass here daily except Thursday.'),
 dict(id='TUN05',n='St George\u2019s Anglican Church',g='A',t='Anglican: Episcopal/Anglican Province of Alexandria',osm='way/2236207698',la=36.80324,lo=10.17362,
      w='',src=[FR+'%C3%89glise_anglicane_Saint-Georges_de_Tunis','https://www.wikidata.org/wiki/Q3585457',OSM+'way/2236207698'],
      note='In French: Église anglicane Saint-Georges. Anglican church on the Place Bab Carthagène, beside the old Protestant cemetery granted to the English community in the 17th century; the present church was consecrated in 1901.'),
 dict(id='TUN06',n='Reformed Church of Tunisia (Protestant Church of Christ the Redeemer)',g='P',t='Reformed: Église réformée de Tunisie',osm='way/1345735656',la=36.79570,lo=10.17829,
      w='',src=[FR+'Temple_protestant_de_Tunis','https://www.wikidata.org/wiki/Q16963422',OSM+'way/1345735656'],
      note='In French: Temple protestant de Tunis, Église réformée de Tunisie. Protestant church at 36 rue Charles-de-Gaulle, dedicated to Christ the Redeemer; the Reformed Church is one of the recognised churches of the foreign communities in Tunisia.'),
 dict(id='TUN07',n='Greek Orthodox Church of St George',g='O',t='Greek Orthodox: Patriarchate of Alexandria (Metropolis of Carthage)',osm='way/200161932',la=36.80066,lo=10.17884,
      w='',src=['https://www.webdo.tn/fr/actualite/chroniques/diversite-tunisienne-les-orthodoxes-fetent-paques-ce-dimanche/204872/',WK+'Christianity_in_Tunisia',OSM+'way/200161932'],
      note='In French: Église orthodoxe grecque Saint-Georges. Greek Orthodox church founded in 1901 on the rue de Rome, just behind the Catholic cathedral.'),
 dict(id='TUN08',n='Russian Orthodox Church of the Resurrection',g='O',t='Russian Orthodox: Moscow Patriarchate',osm='way/1344111486',la=36.80228,lo=10.18559,
      w='',src=[WK+'Russian_Orthodox_Church,_Tunis','https://www.webdo.tn/fr/actualite/chroniques/lintrouvable-premiere-eglise-russe-orthodoxe-de-tunis/187264/',OSM+'way/1344111486'],
      note='In French: Église orthodoxe russe de la Résurrection. Russian Orthodox church on the Avenue Mohamed V, consecrated on 10 June 1956; it replaced an earlier chapel of 1922 in the Medina.'),
]
# Christian-tagged OpenStreetMap points in Grand Tunis that are not shown: former churches now used for other
# purposes (Acropolium, Ste Monique chapel, Aouina, Mégrine, Radès, Hassan Zmerli centre, a police office), ruins,
# museums and cemeteries. The diocese also lists a place of worship in Radès and a monastery in La Marsa with no
# public building point; they are not shown.
LEFT=dict(osm=7,listed=2)
if __name__=='__main__':
    json.dump(dict(fam=FAM,cong=C,left=LEFT),open('/tmp/tun/work/churches.json','w'),indent=1,ensure_ascii=False);print(len(C))
