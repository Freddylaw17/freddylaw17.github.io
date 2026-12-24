# Niamey: church buildings of the Catholic Church and established Protestant/evangelical churches that are publicly listed,
# each checked by hand. Catholic parishes: the archdiocese's own site (eglisecatholiqueniger.org) and GCatholic (map codes
# decoded by gcdec.py); Protestant: named OpenStreetMap places of worship with a stated or findable church family.
# Coordinates: OpenStreetMap or GCatholic; three parishes with no mapped building are placed at their quartier (approximate).
import json
FAM=[('C','Catholic','#b23a3a'),('B','Baptist','#1f6fb2'),('E','Evangelical (EERN)','#2e8b57'),('P','Pentecostal','#d98c1f'),('S','Seventh-day Adventist','#7d3c98'),('I','Evangelical (network not confirmed)','#6b6b6b')]
ECN='https://eglisecatholiqueniger.org/';GC='https://gcatholic.org/churches/africa/';OSM='https://www.openstreetmap.org/'
FRW='https://fr.wikipedia.org/wiki/Archidioc%C3%A8se_de_Niamey'
def C_(i,n,fr,g,t,la,lo,src,note,p='building',w=''): return dict(id='NIA%02d'%i,n=n,fr=fr,g=g,t=t,la=la,lo=lo,src=src,note=note,p=p,w=w)
C=[
 C_(1,'Cathedral of Our Lady of Perpetual Help','Cathédrale Notre-Dame du Perpétuel Secours','C','Catholic: Archdiocese of Niamey (cathedral)',13.51777,2.11060,
   [GC+'1937','https://en.wikipedia.org/wiki/Our_Lady_of_Perpetual_Help_Cathedral,_Niamey',OSM+'way/760035514'],
   'Cathedral of the Archdiocese of Niamey, on the Plateau near the city centre; built in the early 1960s.',w=ECN),
 C_(2,'St Gabriel, Garbado','Paroisse Saint-Gabriel de Garbado','C','Catholic: Archdiocese of Niamey (parish)',13.51862,2.14488,
   [GC+'152919',ECN,OSM+'way/1942717726'],'Parish church in the Garbado quartier, east of the centre. Named on the archdiocese\u2019s website.'),
 C_(3,'St Augustine, Bobiel','Paroisse Saint-Augustin de Bobiel','C','Catholic: Archdiocese of Niamey (parish)',13.55114,2.08659,
   [GC+'152921',ECN+'index.php/2026/05/26/sacrement-de-la-confirmation-pour-198-jeunes-a-la-paroisse-saint-augustin-de-bobiel/',OSM+'node/7359511043'],
   'Parish in Bobiel in the north-west of the city; the community began around a chapel and health centre and has Sunday Mass (archdiocese\u2019s website).'),
 C_(4,'St John, Yantala','Paroisse Saint-Jean de Yantala','C','Catholic: Archdiocese of Niamey (parish)',13.53361,2.08260,
   [GC+'152920',ECN,OSM+'node/3180552484'],'Parish church in Yantala, north-west of the centre. Named on the archdiocese\u2019s website.'),
 C_(5,'St Paul, Harobanda','Paroisse Saint-Paul de Harobanda','C','Catholic: Archdiocese of Niamey (parish)',13.48885,2.10147,
   [GC+'152918',ECN],'Parish on the right bank of the Niger, in Harobanda (Niamey V). Placed from GCatholic\u2019s map.'),
 C_(6,'St Thérèse of the Child Jesus, Banifandou','Paroisse Sainte-Thérèse-de-l\u2019Enfant-Jésus de Banifandou','C','Catholic: Archdiocese of Niamey (parish)',13.54977,2.12013,
   [GC+'92224',ECN],'Parish in Banifandou, north of the centre. Placed from GCatholic\u2019s map.'),
 C_(7,'St Michael, Aéroport','Paroisse Saint-Michel de l\u2019Aéroport','C','Catholic: Archdiocese of Niamey (parish)',13.4685,2.1840,
   [ECN+'index.php/2025/10/01/la-paroisse-saint-michel-du-quartier-aeroport-de-niamey-celebre-son-20eme-anniversaire/'],
   'Parish of the Aéroport quartier, founded in 2005 (20th anniversary in 2025, archdiocese\u2019s website). The building is not on open maps, so the point is the middle of the quartier, accurate to about 1 km.',p='area'),
 C_(8,'St Joseph, Saga','Paroisse Saint-Joseph de Saga','C','Catholic: Archdiocese of Niamey (parish)',13.4700,2.1395,
   [ECN,'https://secourstiersmonde.org/projets/soutien-a-la-paroisse-de-saga/'],
   'Young parish in Saga in the south-east of the city (archdiocese\u2019s website). The building is not on open maps, so the point is the middle of Saga, accurate to about 1 km.',p='area'),
 C_(9,'St Monica, Francophonie','Communauté Sainte-Monique de la Francophonie','C','Catholic: Archdiocese of Niamey (parish community)',13.5720,2.1056,
   [ECN+'index.php/2023/11/08/10-ans-a-sainte-monique-de-la-francophonie/'],
   'Catholic community of the Village de la Francophonie in the north, founded in 2013 (archdiocese\u2019s website). The building is not on open maps, so the point is the middle of the quartier, accurate to about 1 km.',p='area'),
 C_(10,'Evangelical Church of the Republic of Niger (EERN), Boukoki','Église Évangélique de la République du Niger (EERN), Boukoki','E','Evangelical: EERN',13.53303,2.12274,
   [OSM+'node/2633810951',OSM+'way/79674410','https://www.copticsolidarity.org/2016/01/24/a-year-after-70-churches-destroyed-in-anti-charlie-niger-riots/'],'Church of the EERN, Niger\u2019s largest Protestant church, in Boukoki. The EERN church in Boukoki 2 was damaged in the January 2015 riots and rebuilt.'),
 C_(11,'Evangelical Baptist Church, centre','Église Évangélique Baptiste','B','Baptist',13.51099,2.12126,
   [OSM+'node/2728338446',OSM+'way/758054978'],'Baptist church building in the city centre, as named on OpenStreetMap.'),
 C_(12,'Evangelical Baptist Church, right bank','Église Évangélique Baptiste','B','Baptist',13.48613,2.09600,
   [OSM+'node/3987503418'],'Baptist church on the right bank (Niamey V), as named on OpenStreetMap.'),
 C_(13,'Evangelical Baptist Church, Goudel','Église Évangélique Baptiste de Goudel','B','Baptist',13.52404,2.06879,
   [OSM+'node/11051677280'],'Baptist church in Goudel, west of the centre, as named on OpenStreetMap.'),
 C_(14,'Assemblies of God, Kombo','Église des Assemblées de Dieu de Kombo','P','Pentecostal: Assemblies of God of Niger',13.51373,2.09565,
   [OSM+'node/11012856160'],'Church of the Assemblies of God of Niger in the Kombo quartier, as named on OpenStreetMap.'),
 C_(15,'Seventh-day Adventist Church','Église Adventiste du Septième Jour','S','Seventh-day Adventist',13.50800,2.11374,
   [OSM+'node/4953706036',OSM+'way/911764774'],'Adventist church near the centre, as named on OpenStreetMap.'),
 C_(16,'Deeper Life Bible Church','Église Vie Profonde','P','Pentecostal: Deeper Life Bible Church',13.52614,2.12014,
   [OSM+'node/2758082590'],'\u201cVie profonde\u201d is the French name of the Deeper Life Bible Church, a holiness-Pentecostal church founded in Nigeria. As named on OpenStreetMap.'),
 C_(17,'Redeemed Christian Church of God','Église Chrétienne Rachetée de Dieu','P','Pentecostal: Redeemed Christian Church of God',13.52626,2.12909,
   [OSM+'node/5010401914'],'French name of the Redeemed Christian Church of God, a Pentecostal church founded in Nigeria. As named on OpenStreetMap.'),
 C_(18,'Filadelfia International Chapel','Chapel International de la Filadelfia','I','Evangelical: network not confirmed',13.54445,2.12686,
   [OSM+'node/4470162849',OSM+'way/856445416'],'Church building north of the centre, as named on OpenStreetMap. Its church family could not be confirmed.'),
 C_(19,'International Evangelical Church, Saga','Église Évangélique Internationale de Saga','I','Evangelical: network not confirmed',13.45704,2.14936,
   [OSM+'node/4402186897'],'Evangelical church in Saga, as named on OpenStreetMap. Its church family could not be confirmed.'),
 C_(20,'Bethel Victory Tabernacle','Église Tabernacle Béthel Victoire','I','Evangelical: network not confirmed',13.48071,2.09857,
   [OSM+'node/3195345558'],'Church on the right bank (Niamey V), as named on OpenStreetMap. Its church family could not be confirmed.'),
 C_(21,'Irkoy Bakasina Church','Église Irkoy Bakasina','I','Evangelical: network not confirmed',13.52876,2.07846,
   [OSM+'node/5926667992'],'Church in the west of the city, as named on OpenStreetMap (the name is Zarma). Its church family could not be confirmed.'),
 C_(22,'Abundant Life Church','Église Vie Abondante','I','Evangelical: network not confirmed',13.49119,2.09432,
   [OSM+'node/6855900912'],'Church on the right bank (Niamey V), as named on OpenStreetMap. Its church family could not be confirmed.'),
 C_(23,'JTP Church','Église JTP','I','Evangelical: network not confirmed',13.54312,2.09659,
   [OSM+'way/2928681538'],'Evangelical church building in the north-west, as named on OpenStreetMap. Its church family could not be confirmed.'),
]
# points not shown: 4 OpenStreetMap church points with no name, 1 independent "neo-Catholic" church outside the Catholic communion,
# 1 Jehovah's Witnesses hall, 1 mis-placed duplicate of the cathedral; 13 Overture places (unconfirmed or with rounded, shared coordinates)
LEFT=dict(osm=7,ov=13)
if __name__=='__main__':
    json.dump(dict(fam=FAM,cong=C,left=LEFT),open('/tmp/nia/work/churches.json','w'),indent=1,ensure_ascii=False);print(len(C))
