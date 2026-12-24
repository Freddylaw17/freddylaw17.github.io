import subprocess,urllib.parse,json
Q='''SELECT ?i ?iLabel ?en ?c ?relLabel ?instLabel ?dis WHERE {
 SERVICE wikibase:box { ?i wdt:P625 ?c . bd:serviceParam wikibase:cornerSouthWest "Point(14.22 49.94)"^^geo:wktLiteral . bd:serviceParam wikibase:cornerNorthEast "Point(14.71 50.18)"^^geo:wktLiteral . }
 ?i wdt:P31/wdt:P279* wd:Q16970 .
 OPTIONAL { ?i wdt:P140 ?rel } OPTIONAL { ?i wdt:P31 ?inst }
 OPTIONAL { ?i wdt:P576 ?dis } OPTIONAL { ?i rdfs:label ?en FILTER(lang(?en)="en") }
 SERVICE wikibase:label { bd:serviceParam wikibase:language "cs,en". } }'''
r=subprocess.run(['curl','-s','-m','180','-H','Accept: application/sparql-results+json','-A','churchmaps-build/1.0 (open data map)','https://query.wikidata.org/sparql?query='+urllib.parse.quote(Q)],capture_output=True,text=True).stdout
d=json.loads(r);json.dump(d,open('/tmp/pr/raw/wd.json','w'),ensure_ascii=False);print(len(d['results']['bindings']))
