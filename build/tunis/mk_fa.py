t=open('fa.js').read()
t=t[:t.index('function about(){')]
R=[
("findings about the few church buildings that are officially open in Algiers","findings about the few church buildings that are officially open in Grand Tunis"),
("They are not a count of Christians in Algiers.","They are not a count of Christians in Tunis."),
("open church buildings with a public source, all in the old centre and the hills above it","open church buildings with a public source: six in central Tunis, one in La Goulette and one in La Marsa"),
("residents in the wilaya of Algiers in 2025 (WorldPop estimate)","residents in Grand Tunis in 2025 (WorldPop estimate)"),
("'<h3>Where the churches are</h3><p>All '+nb+' are within 7 km of each other: the Sacred Heart Cathedral in Alger-Centre, Holy Trinity in El Mouradia, the diocesan house in El Biar and the Basilica of Our Lady of Africa above Bologhine. Algiers has grown far beyond that colonial-era core. Many of its people now live in the eastern and southern communes, in Bab Ezzouar, Bordj El Kiffan, Baraki, Eucalyptus, Gué de Constantine and the new towns beyond, where no church building is open.</p>'",
 "'<h3>Where the churches are</h3><p>Six of the '+nb+' stand within 2 km of each other in the colonial-era centre of Tunis, around the Avenue Habib Bourguiba and the Avenue Mohamed V: the Catholic cathedral, St Joan of Arc, St George\\u2019s Anglican Church, the Reformed church and the Greek and Russian Orthodox churches. The other two are on the coast to the north-east, in La Goulette and La Marsa. Grand Tunis has since grown far to the west and south, into Ben Arous, La Manouba and the outer parts of Ariana, where no church building is open. By road, the average resident of the Tunis governorate lives about 6 km from a church shown, of Ariana 11 km, of Ben Arous 14 km and of La Manouba 21 km.</p>'"),
("A commune is counted in one band as a whole","An area is counted in one band as a whole"),
("Distance gap: the 20 highest communes","Distance gap: the 20 highest areas"),
("Algeria publishes no religion figures, and with","Tunisia publishes no religion figures, and with"),
("each ranked 0 to 100 across the '+D.gap.n+' communes","each ranked 0 to 100 across the '+D.gap.n+' areas with residents"),
("<th>Commune</th><th>Daïra</th>","<th>Area</th><th>Delegation</th>"),
("' communes):</b> '","' areas):</b> '"),
("'<p class=\"hint\">The list is led by the large eastern communes along the bay and the airport (Reghaïa, Bordj El Kiffan, Rouiba, Bab Ezzouar, Bordj El Bahri, Oued Smar), 15 to 35 km by road from the centre, and by the dense southern communes (Eucalyptus, Baraki) and the western coast (Zéralda, Douera). A high rank is a place to look, not proof that no Christian there is served.</p>'",
 "'<p class=\"hint\">The list is led by the southern suburbs of Ben Arous (Borj Cédria and Hammam Chott, Mohamedia, Fouchana, El Mourouj, Bou Mhel El Bassatine), 12 to 27 km by road from the nearest church, by the towns of La Manouba around Tebourba, Djedaïda and El Battane, 27 to 37 km away, and by Raoued and Kalaat El Andalous in Ariana. A high rank is a place to look, not proof that no Christian there is served. The areas are imadas of very different size, so the residents part favours large imadas; the variants below show how much that matters.</p>'"),
("Using density instead of residents moves the small, dense central communes up, because they are packed but close to the churches; treat that line as a different question, not a check.","Adding growth reorders part of the list. Using density instead of residents moves the small, dense inner areas up, because they are packed but nearer the churches; treat that line as a different question, not a check."),
("Fastest growing communes, 2020","Fastest growing areas, 2020"),
("<th>Commune</th><th class=\"num\">Residents 2025</th>","<th>Area</th><th class=\"num\">Residents 2025</th>"),
("WorldPop estimates, not a census: Algeria\\u2019s last published census was in 2008. The fastest growth is in the outer communes where new housing estates have been built, far from the churches.","WorldPop estimates, not a census (Tunisia held a census in November 2024, but its figures by imada were not available to this build). The fastest growth is on the edge of the city, in Kalaat El Andalous, Mornag, Mornaguia, Raoued, Sidi Thabet and around Tebourba, all far from the churches."),
]
for a,b in R:
    assert t.count(a)==1,a[:60];t=t.replace(a,b)
t=t.replace('average road distance in each commune,','average road distance in each area,')
t+=open('about_tn.js').read()
open('fa_tn.js','w').write(t)
