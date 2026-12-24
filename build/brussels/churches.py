import json,re,collections,math
from shapely import wkt
from shapely.geometry import Point
from shapely.ops import unary_union
A=json.load(open('areas.json'));REG=unary_union([wkt.loads(a['geom']) for a in A]).buffer(0.0003)
def inreg(la,lo): return REG.contains(Point(lo,la))
def dist(a,b,c,d): return math.hypot((a-c)*111200,(b-d)*111200*math.cos(math.radians(50.85)))
C=[]
# 1 CACPE register (Protestant and Evangelical places of worship)
NET={ # denomination name -> (family, English network name)
'Réseau Antioche':('T','Réseau Antioche (Antioch Network)'),
'Concertation des Églises Indépendantes':('F','Concertation des Églises Indépendantes (CEI)'),
'Fraternité des Églises du Réveil en Belgique':('T','Fraternité des Églises du Réveil en Belgique (Revival churches)'),
'Sous la responsabilité directe du Conseil Exécutif du Synode Fédéral':('F','Federal Synod of Protestant and Evangelical Churches (direct membership)'),
'Fédération des Églises adventistes':('A','Seventh-day Adventist Church (Belgium-Luxembourg Federation)'),
'Église Protestante Unie de Belgique':('U','United Protestant Church of Belgium (EPUB)'),
'Verbond van Vlaamse Pinkstergemeenten':('T','Verbond van Vlaamse Pinkstergemeenten (Flemish Pentecostal churches)'),
'Union des Baptistes en Belgique':('B','Union of Baptists in Belgium'),
'Association des Églises Protestantes Évangéliques de Belgique':('F','Association of Protestant Evangelical Churches of Belgium (AEPEB)'),
'Ecclesia':('T','Ecclesia (network of African-led churches)'),
'Assemblées Protestantes Évangéliques de Belgique':('F','Assemblées Protestantes Évangéliques de Belgique (Brethren)'),
'Assemblées de Dieu Francophones de Belgique':('T','Assemblies of God (French-speaking Belgium)'),
'Redeemed Christian Church of God':('T','Redeemed Christian Church of God'),
'Eglise de Dieu en Belgique':('T','Church of God (Cleveland) in Belgium'),
'Vrije Evangelische Gemeenten':('F','Vrije Evangelische Gemeenten (Free Evangelical Churches)'),
"Églises affiliées avec l'EPUB":('U','Churches affiliated with the United Protestant Church (EPUB)'),
'Armée du Salut':('S','Salvation Army'),
'Eglise Apostolique Belge':('T','Apostolic Church (Belgium)'),
"Association Évangélique d'Églises Baptistes de Belgique":('B','Evangelical Association of Baptist Churches of Belgium (AEEBB)'),
'Overleg van Autonome Evangelische Gemeenten':('F','Overleg van Autonome Evangelische Gemeenten (OAEG)'),
"Églises en entente administrative avec l'EPUB":('U','Churches in administrative agreement with the United Protestant Church (EPUB)'),
'Église Protestante Libérale':('U','Liberal Protestant Church'),
'Free Methodist Church':('W','Free Methodist Church'),
'Églises luthériennes':('L','Lutheran churches'),
'Vianova':('F','Vianova network'),
'Chiese Cristiane Italiane nel Nord Europa':('T','Chiese Cristiane Italiane nel Nord Europa (Italian Pentecostal)'),
'Gereformeerd Overleg Vlaanderen':('R','Gereformeerd Overleg Vlaanderen (Reformed)'),
}
LG={'fr':'French','nl':'Dutch','en':'English','es':'Spanish','pt':'Portuguese','ro':'Romanian','it':'Italian','de':'German','ln':'Lingala','sw':'Swahili','ar':'Arabic','ko':'Korean','zh':'Chinese','pl':'Polish','ru':'Russian','uk':'Ukrainian','fa':'Persian','am':'Amharic','ti':'Tigrinya','tw':'Twi','hy':'Armenian','el':'Greek','tr':'Turkish','rw':'Kinyarwanda','rn':'Kirundi','lu':'Tshiluba','kg':'Kikongo','yo':'Yoruba','ig':'Igbo','bg':'Bulgarian','hu':'Hungarian','sk':'Slovak','cs':'Czech','sq':'Albanian','tl':'Filipino','ja':'Japanese','vi':'Vietnamese','ta':'Tamil','hi':'Hindi','ur':'Urdu','ff':'Fula','mg':'Malagasy','wo':'Wolof','ha':'Hausa','om':'Oromo','so':'Somali','ku':'Kurdish','he':'Hebrew','ne':'Nepali','th':'Thai','id':'Indonesian','ms':'Malay','fi':'Finnish','sv':'Swedish','da':'Danish','no':'Norwegian','nb':'Norwegian','et':'Estonian','lv':'Latvian','lt':'Lithuanian','sr':'Serbian','hr':'Croatian','sl':'Slovenian','ka':'Georgian'}
unk=collections.Counter()
for c in json.load(open('raw/cacpe.json')):
    a=c.get('address') or {}
    if (a.get('province') or {}).get('id')!='BRU' or not a.get('latitude'): continue
    dn=c['denomination']['name'];g,net=NET[dn]
    langs=[]
    for s in c.get('services') or []:
        for l in s.get('languages') or []:
            x=LG.get(l.get('id'));
            if not x: unk[l.get('id'),l.get('name')]+=1
            elif x not in langs: langs.append(x)
    ex=a.get('extra') or ''
    hide=bool(re.search(r'adresse postale|correspondance|formulaire',ex,re.I)) and 'pas d' not in ex
    addr=f"{a.get('street','')} {a.get('number','')}".strip()+f", {a['place']['postal_code']} {(a['place'].get('municipality') or a['place'])['name']}"
    web=next((l['link'] for l in c.get('links') or [] if l.get('type')=='Site web'),'')
    C.append(dict(n=c['name'].strip(),g=g,net=net,src=['cacpe'],la=a['latitude'],lo=a['longitude'],addr='' if hide else addr,p='area' if hide else 'address',w=web,lt=langs,ex=ex))
print('cacpe',len(C),'unknown langs',unk.most_common(10))
# 2 Archdiocese map (Catholic churches in Brussels)
for L in json.load(open('raw/catho.json')):
    for f in L['features']:
        lines=[x.strip() for x in f.get('desc','').split('\n')]
        web=next((x for x in lines if x.startswith('http')),'')
        addr=' '.join(x for x in lines if x and not x.startswith('http')).replace(', ',' ',).strip()
        addr=re.sub(r',\s*$','',re.sub(r'\s+',' ',lines[0].rstrip(',')+(', '+lines[1] if len(lines)>1 and lines[1] and not lines[1].startswith('http') else '')))
        if not inreg(f['lat'],f['lng']): print('outside',f['name']);continue
        C.append(dict(n=f['name'].strip(),g='C',net='Archdiocese of Mechelen-Brussels',up=re.sub(r'^\d+\.\s*','',L['name']),src=['catho'],la=f['lat'],lo=f['lng'],addr=addr,p='address',w=web,lt=[]))
print('with catho',len(C))
# 3 OpenStreetMap
EXCL=re.compile(r'jehovah|mormon|latter|new_apostolic|neuapost|néo-apost|christian_science|kimbangu|antoinis|unitarian|scientolog|spiritualist|iglesia_ni_cristo|la_luz_del_mundo|unification|christadelph|swedenborg|celestial|branham',re.I)
DEN={'roman_catholic':'C','catholic':'C','dehonian':'C','ukrainian_greek_catholic':'C','greek_catholic':'C','maronite':'C','chaldean_catholic':'C','old_catholic':'K',
'orthodox':'O','greek_orthodox':'O','russian_orthodox':'O','romanian_orthodox':'O','bulgarian_orthodox':'O','serbian_orthodox':'O','syriac_orthodox':'O','armenian_apostolic':'O','coptic_orthodox':'O','polish_orthodox':'O','ethiopian_orthodox':'O','eritrean_orthodox':'O','georgian_orthodox':'O','ukrainian_orthodox':'O','assyrian':'O',
'anglican':'E','lutheran':'L','reformed':'U','protestant':'U','presbyterian':'U','united':'U','baptist':'B','seventh_day_adventist':'A','salvation_army':'S','evangelical':'F','pentecostal':'T','methodist':'W','charismatic':'T','mennonite':'F','brethren':'F'}
NETO={'anglican':'Church of England, Diocese in Europe','lutheran':'Lutheran','presbyterian':'Presbyterian','salvation_army':'Salvation Army','seventh_day_adventist':'Seventh-day Adventist Church'}
osm=[];dropped=collections.Counter()
for k,i,la,lo,t in json.load(open('osm_pow.json')):
    if t.get('religion')!='christian' or not inreg(la,lo): continue
    blob=' '.join([t.get('denomination',''),t.get('name',''),t.get('operator','')])
    if EXCL.search(blob) or EXCL.search(t.get('denomination','')): dropped[t.get('denomination') or t.get('name')]+=1;continue
    if t.get('building')=='chapel' and not t.get('name'): continue
    nm=t.get('name') or t.get('name:fr') or t.get('name:nl') or ''
    if not nm: dropped['no name']+=1;continue
    d=t.get('denomination','');g=DEN.get(d);lb=''
    if not g:
        if re.search(r"\b(christ-roi|christus-koning|kapelleke|sint|saint|sainte|notre[- ]dame|onze[- ]lieve|chapelle|kapel|basilique|basiliek|église st|abbaye|couvent|klooster|paroisse|parochie)\b",nm,re.I): g='C';lb='name'
        elif re.search(r'orthodox|ortodox|ορθόδοξ|православ',nm,re.I): g='O';lb='name'
        elif re.search(r'évangél|evangel|baptist|pentec|pinkster|réveil|gospel|assembl|tabernacle|mission|ministr|revival|christ',nm,re.I): g='F';lb='name'
        elif re.search(r'protestant',nm,re.I): g='U';lb='name'
        else: g='I'
    osm.append(dict(n=nm,g=g,net=NETO.get(d,''),src=[],la=la,lo=lo,addr=' '.join(x for x in [t.get('addr:street',''),t.get('addr:housenumber','')] if x)+(', '+t.get('addr:postcode','') if t.get('addr:postcode') else ''),p='building',w=t.get('website') or t.get('contact:website') or '',lt=[],osm=f'{k}{i}',lb=lb,bld=''))
print('osm christian',len(osm),'dropped',dropped)
def norm(s): return re.sub(r'[^a-z0-9]','',re.sub(r'\b(eglise|église|kerk|church|chapelle|kapel|saint|sainte|sint|st|ste|de|du|la|le|des|notre|dame)\b','',s.lower()))
added=0
for o in osm:
    best=None
    for c in C:
        dd=dist(o['la'],o['lo'],c['la'],c['lo'])
        same=(o['g']==c['g']) or (o['g'] in('I','F','T','U') and c['g'] in('F','T','U','B','A','S','W','L','R'))
        if dd<=90 and same and (best is None or dd<best[0]): best=(dd,c)
        elif dd<=150 and norm(o['n']) and norm(o['n'])==norm(c['n']): best=(dd,c)
    if best:
        c=best[1];c.setdefault('osm',o['osm'])
        if c['g']=='C' and c['p']=='address': c['p']='building';c['la'],c['lo']=o['la'],o['lo']
        if not c['w'] and o['w']: c['w']=o['w']
        continue
    C.append(o);added+=1
print('osm only added',added,'total',len(C))
print(collections.Counter(c['g'] for c in C))
print([c['n'] for c in C if c['g']=='I'])
json.dump(C,open('churches0.json','w'),ensure_ascii=False)
