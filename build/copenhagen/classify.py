# family (g), denomination (den, den_da) and evidence (ev) for each congregation
import json,re,collections,sys
W='/tmp/cp/';D=json.load(open(W+'churches_m.json'));C=D['cong']
# (regex on any name, family, English denomination, Danish denomination, evidence)
NAMED=[
 (r'Svenska|Gustafskyrkan|svenske Kirke','L','Church of Sweden','Svenska kyrkan','OpenStreetMap, Wikidata and the register'),
 (r'Kong Haakon|Sjømannskirken|Norske Sjømann','L','Church of Norway (Norwegian Seamen’s Church)','Den norske kirke (Sjømannskirken)','OpenStreetMap operator tag and Wikidata'),
 (r'Sankt Petri|Tysk menighed','L','German-speaking Lutheran congregation (Evangelical Church in Germany partner)','Tysk luthersk menighed (Sankt Petri)','migrant church map and Wikidata'),
 (r'finske kirke','L','Evangelical Lutheran Church of Finland congregation','Den finske kirke (luthersk)','migrant church map'),
 (r'Islandsk menighed','L','Church of Iceland congregation','Den islandske kirke (luthersk)','migrant church map'),
 (r'Færøsk menighed','L','Church of the Faroe Islands congregation','Færøsk folkekirkemenighed','migrant church map'),
 (r'Grønlandsk menighed','F','Church of Denmark – Greenlandic-language congregation','Folkekirken – grønlandsk menighed','migrant church map'),
 (r'International Church of Copenhagen','L','International Church of Copenhagen (American Lutheran congregation)','International Church of Copenhagen (amerikansk luthersk menighed)','the register'),
 (r'Københavnerkirken','L','Evangelical Lutheran free congregation (Københavnerkirken)','Evangelisk-luthersk frimenighed','the register'),
 (r'Nordvestkirken|Luthersk Mission|LM-kirken','L','Danish Lutheran Mission (Luthersk Mission) free congregation','Luthersk Mission – frimenighed','the register and Wikidata'),
 (r'Glostrup Frikirke','L','Evangelical Lutheran free church','Evangelisk-luthersk frikirke','OpenStreetMap denomination tag'),
 (r'Vartov','F','Church of Denmark – Vartov elective congregation (valgmenighed)','Folkekirken – Vartov Valgmenighed','OpenStreetMap and Wikidata'),
 (r'Tolvkanten','F','Church of Denmark (Hans Egedes parish)','Folkekirken (Hans Egedes Sogn)','OpenStreetMap operator tag'),
 (r'Reformert|Reformerte|reformerte','R','Reformed Church in Denmark (German- and French-speaking Reformed congregations)','Den reformerte kirke i Danmark','OpenStreetMap, Wikidata and the register'),
 (r'Presbyterian','R','Presbyterian (migrant congregation)','Presbyteriansk (migrantmenighed)','migrant church map'),
 (r'St\. Alban|Engelske Kirke','A','Church of England (Diocese in Europe)','Church of England (Diocese in Europe)','OpenStreetMap, Wikidata and the register'),
 (r'Aleksander Nevskij|Alexander Nevsk|ROCOR|Russisk Ortodoks','O','Russian Orthodox Church','Den russisk-ortodokse kirke','OpenStreetMap, Wikidata and the register'),
 (r'Serbisk','O','Serbian Orthodox Church','Den serbisk-ortodokse kirke','OpenStreetMap, Wikidata and the register'),
 (r'Rumænsk.ortodoks|Rumænsk Ortodoks','O','Romanian Orthodox Church','Den rumænsk-ortodokse kirke','the register and migrant church map'),
 (r'Makedonske','O','Macedonian Orthodox Church','Den makedonsk-ortodokse kirke','migrant church map'),
 (r'Græsk-ortodoks','O','Greek Orthodox (Ecumenical Patriarchate)','Græsk-ortodoks','migrant church map'),
 (r'Ortodokse Kirke i Ukraine','O','Orthodox Church of Ukraine','Den ortodokse kirke i Ukraine','migrant church map'),
 (r'Ortodokse Kirke i Danmark - Gudsmoders','O','Orthodox Church (Protection of the Mother of God parish)','Den ortodokse kirke','the register'),
 (r'Koptisk|Koptiske','O','Coptic Orthodox Church','Den koptisk-ortodokse kirke','OpenStreetMap, Wikidata and the register'),
 (r'Armensk','O','Armenian Apostolic Church','Den armensk-apostolske kirke','migrant church map'),
 (r'Etiopisk','O','Ethiopian Orthodox Tewahedo Church','Den etiopisk-ortodokse Tewahedo-kirke','the register and migrant church map'),
 (r'Eritreisk Ortodoks','O','Eritrean Orthodox Tewahedo Church','Den eritreisk-ortodokse Tewahedo-kirke','migrant church map'),
 (r'Ukrainsk græsk-katolske|Ukrainske menighed','C','Ukrainian Greek Catholic Church','Den ukrainske græsk-katolske kirke','the register'),
 (r'Kaldæisk','C','Chaldean Catholic Church','Den kaldæisk-katolske kirke','the register'),
 (r'Adventist|Adventkirken|Cafékirken|Syvende Dags','D','Seventh-day Adventist Church','Syvende Dags Adventistkirken','OpenStreetMap and the register'),
 (r'Metodist|Methodist|Jerusalemskirken','M','Methodist Church in Denmark (United Methodist)','Metodistkirken i Danmark','OpenStreetMap, Wikidata and the register'),
 (r'Baptist|Baptiste|Bautista|Købnerkirken|Kristuskirken|Korskirken','P','Baptist Union of Denmark (Baptistkirken i Danmark)','Baptistkirken i Danmark','the register'),
 (r'Apostolsk|Åbenkirke|Amagerbro Frikirke|Haven|Københavns Frikirke|København Frikirke|Lyngby Frikirke','T','Apostolic Church Denmark (Pentecostal)','Apostolsk Kirke (pinsebevægelse)','FrikirkeNet, OpenStreetMap and church websites'),
 (r'\bARK\b|Evangeliekirken|Evangelieforsamlingen|Pinsekirken|City Kirken','T','Mosaik – Pentecostal movement in Denmark (Pinsekirken)','Mosaik – Pinsebevægelsen','FrikirkeNet and the register'),
 (r'Vineyard','T','Vineyard Denmark','Vineyard Danmark','Vineyard Denmark church finder'),
 (r'Hillsong','T','Hillsong Church','Hillsong Church','the register and FrikirkeNet'),
 (r'Redeemed Christian Church of God|RCCG|Jesus Centre','T','Redeemed Christian Church of God (Pentecostal)','Redeemed Christian Church of God (pinsekirke)','OpenStreetMap, the register and migrant church map'),
 (r'Church of Pentecost','T','The Church of Pentecost (Ghana)','The Church of Pentecost (Ghana)','migrant church map'),
 (r'Winners|Living Word|Lord.s Chosen|Revival|Champions|Bethel World|Zion Temple|Christian Love|Church on the Rock|Arise and Shine|Harvest|Triumphant|Victory Chapel|Disciples Assembly|God.s Amb|Mission for Nations|Temple Bridge|Central Gospel|Narrow Gate|FOW|Resurrection|Copenhagen Christian Fellowship|End of Time|Comforter|Oasis of Hope|Fountain Gate|Faithlife|Universal Church|Maranatha|Jesus Is Lord|Filadelfia|Thai Church|Thaikirken|Iglesia Latina|Eglise Protestante Baptiste \(OMP\)|Emmanuel Evangeliske|Eritreisk Kristent|Bethel Church|Nepali Christian Fellowship|Chinese Church|Gospel Fellowship','T','Pentecostal or charismatic (migrant church)','Pinse- eller karismatisk (migrantmenighed)','migrant church map (church tradition)'),
 (r'Copenhagen Community Church|Frikirken Nu','V','Independent evangelical church (FrikirkeNet member)','Uafhængig evangelisk frikirke (medlem af FrikirkeNet)','the register and FrikirkeNet'),
 (r'Vanløse Frikirke','V','Evangelical Free Church of Denmark (Evangelisk Frikirke)','Evangelisk Frikirke Danmark','the register and Evangelisk Frikirke church list'),
 (r'Kristnastova|Kristne Forsamling','V','Christian Brethren assembly (Faroese)','Brødremenighed (færøsk)','the register and migrant church map'),
 (r'Højnæskirken|Kristent Fællesskab','V','Kristent Fællesskab (independent evangelical free church, FrikirkeNet member)','Kristent Fællesskab (uafhængig frikirke, medlem af FrikirkeNet)','the register and FrikirkeNet'),
 (r'Skovlunde Frikirke','V','Independent evangelical free church (FrikirkeNet member)','Uafhængig frikirke (medlem af FrikirkeNet)','the register and FrikirkeNet'),
 (r'Familiekirke','V','Independent evangelical church','Uafhængig evangelisk kirke','the register'),
 (r'International Christian Community','V','International Christian Community (evangelical, FrikirkeNet member)','International Christian Community (evangelisk, medlem af FrikirkeNet)','the register and FrikirkeNet'),
 (r'Koreanske','R','Korean Presbyterian congregation','Koreansk presbyteriansk menighed','the register and migrant church map'),
 (r'Greater Love|Church of Love','F','Church of Denmark – Arabic- and Persian-speaking congregation','Folkekirken – arabisk- og farsisproget menighed','migrant church map (Folkekirken/Lutheran)'),
 (r'Rumænsk Evangelisk','V','Romanian evangelical church','Rumænsk evangelisk kirke','migrant church map'),
 (r'NCCC|Nordic Chinese','V','Nordic Chinese Christian Church','Nordic Chinese Christian Church','migrant church map'),
 (r'Netværkskirken Metropol','T','Pentecostal or charismatic church (Danish and Persian)','Pinse- eller karismatisk kirke (dansk og farsi)','migrant church map'),
 (r'Kristus Alliance','T','Pentecostal or charismatic (migrant church)','Pinse- eller karismatisk (migrantmenighed)','migrant church map'),
 (r'Tyrkisk menighed|Pakistansk menighed','V','Evangelical (migrant church)','Evangelisk (migrantmenighed)','migrant church map'),
 (r'Nepali Christian Community','V','Evangelical (migrant church)','Evangelisk (migrantmenighed)','migrant church map'),
]
CATH=('catholic','roman_catholic')
PARENT={'Baptistkirken i Danmark':('P','Baptist Union of Denmark (Baptistkirken i Danmark)','Baptistkirken i Danmark','the Ministry of Church Affairs register'),
 'Metodistkirken i Danmark':('M','Methodist Church in Denmark (United Methodist)','Metodistkirken i Danmark','the Ministry of Church Affairs register'),
 'Syvende Dags Adventistkirken':('D','Seventh-day Adventist Church','Syvende Dags Adventistkirken','the Ministry of Church Affairs register'),
 'Evangelisk Frikirke Danmark':('V','Evangelical Free Church of Denmark (Evangelisk Frikirke)','Evangelisk Frikirke Danmark','the Ministry of Church Affairs register'),
 'Mosaik':('T','Mosaik – Pentecostal movement in Denmark (Pinsekirken)','Mosaik – Pinsebevægelsen','the Ministry of Church Affairs register')}
for c in C:
    nm=' | '.join(c['names'])
    pr=c.get('parent') or ''
    if pr in PARENT:
        c['g'],c['den'],c['den_da'],c['ev']=PARENT[pr];continue
    for rx,g,en,da,ev in NAMED:
        if re.search(rx,nm,re.I): c['g'],c['den'],c['den_da'],c['ev']=g,en,da,ev;break
    else:
        d=c.get('den') or '';wd=c.get('wdden','')
        if d in CATH or 'Katolske' in (c.get('parent') or '') or wd=='Catholicism':
            c['g'],c['den'],c['den_da'],c['ev']='C','Catholic Church – Diocese of Copenhagen','Den katolske kirke – Københavns Stift','OpenStreetMap, Wikidata and the register'
        elif wd=='Church of Denmark' or d in ('lutheran','evangelical_lutheran') :
            c['g'],c['den'],c['den_da'],c['ev']='F','Church of Denmark (Folkekirken)','Folkekirken',('Wikidata' if wd=='Church of Denmark' else 'sogn.dk parish page' if 'sogn' in c['srcs'] else 'Hvidovre Municipality church list' if 'web' in c['srcs'] else 'OpenStreetMap denomination tag')
        else:
            c['g'],c['den'],c['den_da'],c['ev']='X','','',''
json.dump(D,open(W+'churches1.json','w'),ensure_ascii=False)
print(collections.Counter(c['g'] for c in C))
for c in []:
    if c['g'] in ('X',) or (c['g']=='T' and 'migrant' in c['ev']): print(c['g'],'|',' / '.join(c['names']),'|',c.get('a'),'|',c.get('ret'),c['srcs'])
