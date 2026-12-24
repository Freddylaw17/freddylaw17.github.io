# Algiers: the church buildings that are officially recognised, publicly listed and open, each checked by hand.
# Coordinates: OpenStreetMap building centroids (Dec 2026). Left-out points are counted, not listed by place.
import json
FAM=[('C','Catholic','#b23a3a'),('A','Anglican','#7d3c98')]
WK='https://en.wikipedia.org/wiki/';FR='https://fr.wikipedia.org/wiki/'
C=[
 dict(id='ALG01',n='Cathedral of the Sacred Heart',g='C',t='Catholic: Archdiocese of Algiers (cathedral)',osm='way/527276118',la=36.76410,lo=3.04741,
      w='',src=[WK+"Cath%C3%A9drale_du_Sacr%C3%A9-C%C5%93ur_d'Alger",'https://gcatholic.org/churches/local/algi0-n','https://www.openstreetmap.org/way/527276118'],
      note='In French: Cathédrale du Sacré-Cœur. Cathedral of the Archdiocese of Algiers since 1962; modernist concrete church built in the 1950s. Mass is listed weekly in Catholic directories.'),
 dict(id='ALG02',n='Basilica of Our Lady of Africa',g='C',t='Catholic: Archdiocese of Algiers (minor basilica)',osm='way/53228682',la=36.80104,lo=3.04260,
      w='',src=[WK+'Notre_Dame_d%27Afrique','https://gcatholic.org/churches/local/algi0-n','https://www.openstreetmap.org/way/53228682'],
      note='In French: Basilique Notre-Dame d\u2019Afrique. Basilica consecrated in 1872 on the heights of Bologhine above the bay. Open to visitors at set hours; Mass is listed weekly in Catholic directories.'),
 dict(id='ALG03',n='Holy Trinity Anglican Church',g='A',t='Anglican: Episcopal/Anglican Province of Alexandria',osm='way/591578558',la=36.75661,lo=3.04638,
      w='',src=['https://ics-uk.org/algeria/algiers',WK+'Protestantism_in_Algeria','https://www.openstreetmap.org/way/591578558'],
      note='In French: Église anglicane de la Sainte-Trinité. Anglican church whose history in Algiers goes back to 1870; the present church was consecrated in 1908. Services are in English and the congregation is mostly students and workers from sub-Saharan Africa (Intercontinental Church Society).'),
 dict(id='ALG04',n='Diocesan House chapel, El Biar',g='C',t='Catholic: Archdiocese of Algiers (diocesan centre)',osm='way/433111528',la=36.75759,lo=3.03003,
      w='https://eglise-catholique-algerie.org/',src=['https://eglise-catholique-algerie.org/eglise-algerie/diocese-alger/','https://www.openstreetmap.org/way/433111528'],
      note='In French: Maison diocésaine d\u2019Alger. The archdiocese\u2019s centre on the chemin d\u2019Hydra, where Catholic directories list a regular Mass. It is a diocesan house with a chapel rather than a parish church.'),
]
LEFT=dict(osm=5,ov=1)  # map points not confirmed as open public churches: 5 OpenStreetMap, 1 Overture; not shown, not listed by place
if __name__=='__main__':
    json.dump(dict(fam=FAM,cong=C,left=LEFT),open('/tmp/alg/work/churches.json','w'),indent=1,ensure_ascii=False);print(len(C))
