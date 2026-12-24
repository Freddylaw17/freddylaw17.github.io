# Christian places of worship in the region: OpenStreetMap + the Baptist (BEFG) church finder
import json,re,math,collections,geopandas as gpd
from shapely.geometry import Point
from shapely.prepared import prep
from shapely.strtree import STRtree
P=json.load(open('/tmp/fr/osm_pow.json'))
U=gpd.read_file('/tmp/fr/units.gpkg').to_crs(4326)
REG=prep(U.union_all())
# families: key, German, English, colour
FAM=[('C','Katholisch','Catholic','#b23a3a'),('E','Evangelisch (Landeskirche)','Protestant (EKD regional church)','#2f6fb0'),
     ('O','Orthodox und orientalisch','Orthodox and Oriental','#8a6d1f'),('A','Altkatholisch und anglikanisch','Old Catholic and Anglican','#7d3c98'),
     ('B','Baptisten','Baptist','#d2691e'),('F','Freie evangelische Gemeinden','Free Evangelical (FeG)','#6b8e23'),('M','Methodisten','Methodist','#2e8b57'),
     ('T','Pfingstlich und charismatisch','Pentecostal and charismatic','#c2185b'),('R','Mennoniten, Brüder- und Gemeinschaftsgemeinden','Mennonite, Brethren and fellowship','#8d6e63'),
     ('L','Selbständige Lutheraner (SELK)','Independent Lutheran (SELK)','#1f9aa8'),('N','Neuapostolisch','New Apostolic','#5c6bc0'),('D','Adventisten','Adventist','#5d7a1f'),
     ('I','Freikirchlich, unabhängig und international','Independent, free and international churches','#455a64'),('X','Konfession nicht angegeben','Denomination not stated','#9aa0a6')]
EXCL_DEN={'jehovahs_witness','mormon','latter_day_saints','christian_community','christian_science','unitarian','unitarian_universalist','iglesia_ni_cristo','spiritist','new_church'}
EXCL_NAME=re.compile(r'zeugen jehovas|königreichssaal|k[oö]nigreichsaal|heiligen der letzten|christengemeinschaft|christliche wissenschaft|apostelamt|johannische|universelles leben|shincheonji|gemeinde gottes des allm|bruno gr[oö]ning|church of scientology|vereinigungskirche|unitari|freireligi|frei-religi|freie protestanten',re.I)
NOT_CONG=re.compile(r'friedhof|trauerhalle|trauerkapelle|aussegnung|leichenhalle|totenkapelle|grabkapelle|gruftkapelle|gruft\b|mausoleum|grotte|andachtsplatz|waldkapelle|bildstock|kreuzweg|wegkapelle|feldkapelle|hofkapelle|trauungskapelle|kapellenruine|ruine|krankenhaus|klinik|hospital|altenheim|seniorenheim|seniorenstift|pflegeheim|hotel|raum der stille|marterl|wegkreuz|gedenk|ruhewald|grabfeld|lapidarium|logenhaus|\\bruh\\b|den toten|heiligenh|kapellchen|freiluft|gottesacker|burgkapelle|schlosskapelle|domhaus|museum|\\behem\\.|ehemalig',re.I)
def famof(t):
    d=(t.get('denomination') or '').lower();n=(t.get('name') or '')+' '+(t.get('operator') or '');nl=n.lower()
    if d in ('jehovahs_witness',) : return None
    if 'neuapostol' in nl or d=='new_apostolic': return 'N'
    if 'adventist' in nl or d=='seventh_day_adventist' or 'adventgemeinde' in nl: return 'D'
    if re.search(r'baptist|efg\b|evangelisch[- ]freikirchliche|ev\.[- ]freikirchl',nl) or d=='baptist': return 'B'
    if re.search(r'freie evangelische|\bfeg\b',nl): return 'F'
    if 'methodist' in nl or re.search(r'\bemk\b',nl) or d=='methodist': return 'M'
    if re.search(r'selk|selbständige ev|selbstständige ev|altlutherisch',nl): return 'L'
    if re.search(r'pfingst|charismat|\bbfp\b|vineyard|icf\b|hillsong|mülheimer|biblische glaubens|gospel|foursquare|elim|\bbgg\b|glaubenszentrum|christliches zentrum|\bcz\b',nl) or d in('pentecostal','charismatic','vineyard'): return 'T'
    if re.search(r'mennonit|brüdergemeinde|bruedergemeinde|brethren|christliche gemeinde|gemeinschaft|chrischona|stadtmission|landeskirchliche gemeinschaft|\bfcg\b|evangeliums-christen|evangeliumschristen',nl) or d in('mennonite','brethren','plymouth_brethren'): return 'R'
    if re.search(r'orthodox|kopt|syr|armeni|eritre|äthiop|aethiop|serb|griech|rumän|russ|georgi',nl) or 'orthodox' in d or d in('coptic_orthodox','armenian_apostolic','syriac_orthodox','assyrian'): return 'O'
    if re.search(r'alt-?kathol|anglikan|anglican|episcopal|church of england',nl) or d in('old_catholic','anglican','episcopal'): return 'A'
    if d in('catholic','roman_catholic','catholic;protestant') or re.search(r'\bkath\b|katholisch|kath\.|pfarrei|pfarrkirche st|basilika|dom\b|liebfrauen|mariä|herz[- ]jesu|kloster|abtei|franziskaner|kapuziner|jesuit',nl): return 'C'
    if d in('protestant','lutheran','evangelical_lutheran','reformed','united','evangelisch','protestant;catholic') or re.search(r'evangelisch|\bev\.|lutherkirche|reformiert|kirchengemeinde',nl): return 'E'
    if re.search(r'gustav-adolf|bonhoeffer|melanchthon|paul-gerhardt|luther',nl): return 'E'
    if d=='evangelical' and not re.search(r'church\b|chapel|freikirch|christengemeinde|bibel|mission|jesus|ichthys|nazaren|calvary|e\.\s?v\.|zentrum|center|gebetshaus',nl): return 'E'
    if re.search(r'christengemeinde|gemeinde gottes|church of god',nl): return 'T'
    if d in('evangelical','freikirche','evang. freikirche','nondenominational','church_of_christ','nazarene','presbyterian','free_church') or re.search(r'freikirch|international|church\b|chapel\b|calvary|nazaren|bibelgemeinde|missionsgemeinde|missionshaus|jesus|ichthys|gemeinde christi|christus ?gemeinde|mosaik|enchristo|gebetshaus|e\.\s?v\.',nl): return 'I'
    if re.search(r'mari[aäe]|muttergottes|wendelin|jos[ae]?ph|josef|antonius|rochus|heilig(e|en)?[- ]?(blut|kreuz|geist)|christk[oö]nig|hl\.|sakrament|unsere(r)? (liebe|lieben) frau',nl): return 'C'
    return 'X'
rows=[]
for k,i,la,lo,t in P:
    if la is None or not REG.contains(Point(lo,la)): continue
    n=t.get('name','').strip();d=(t.get('denomination') or '').lower()
    b=t.get('building')
    if d in EXCL_DEN or EXCL_NAME.search(n): rows.append(dict(drop='non-mainstream',n=n));continue
    if t.get('historic') in('wayside_shrine','wayside_chapel','ruins') or t.get('ruins')=='yes' or b in('shrine','wayside_shrine','wayside_chapel','ruins') or t.get('abandoned')=='yes': rows.append(dict(drop='shrine or ruin',n=n));continue
    if NOT_CONG.search(n): rows.append(dict(drop='cemetery, hospital or other chapel',n=n));continue
    if not n and b!='church': rows.append(dict(drop='no name, not a church building',n=n));continue
    f=famof(t)
    if f is None: rows.append(dict(drop='non-mainstream',n=n));continue
    rows.append(dict(src='osm',oid=k+str(i),n=n,la=la,lo=lo,g=f,w=t.get('website') or t.get('contact:website') or '',
        ch=('chapel' if (b=='chapel' or 'kapelle' in n.lower()) else ''),wd=t.get('wikidata',''),a=' '.join(x for x in [t.get('addr:street',''),t.get('addr:housenumber','')] if x),
        z=t.get('addr:postcode',''),sv=t.get('service_times',''),score=len(t)+(5 if k!='n' else 0)))
drops=collections.Counter(r['drop'] for r in rows if 'drop' in r);print('dropped',dict(drops))
C=[r for r in rows if 'drop' not in r]
# de-duplicate: same family within 60 m, or same name within 150 m
def dist(a,b): return math.hypot((a['la']-b['la'])*111200,(a['lo']-b['lo'])*71600)
C.sort(key=lambda r:-r['score']);keep=[]
grid=collections.defaultdict(list)
for r in C:
    key=(round(r['la']*200),round(r['lo']*130));dup=False
    for dx in(-1,0,1):
        for dy in(-1,0,1):
            for o in grid[(key[0]+dx,key[1]+dy)]:
                dd=dist(r,o)
                if (dd<60 and (o['g']==r['g'] or 'X' in (o['g'],r['g']))) or (dd<150 and r['n'] and r['n'].lower()==o['n'].lower()):
                    dup=True;break
                if dd<150 and 'gemeindehaus' in r['n'].lower() and o['g']==r['g']: dup=True;break
    if not dup: keep.append(r);grid[key].append(r)
print('osm kept',len(keep),'duplicates',len(C)-len(keep))
# Baptist church finder: add those not on OSM
B=json.load(open('/tmp/fr/dirs/befg.json'));added=0;matched=0
for b in B:
    la,lo=float(b['latitude'] or 0),float(b['longitude'] or 0)
    if not la or not REG.contains(Point(lo,la)): continue
    nm=re.sub(r'\s+K\. ?d\. ?ö\. ?R\.?','',b['name']).strip()
    half=len(nm)//2
    if nm[:half].strip()==nm[half:].strip(): nm=nm[:half].strip()
    r=dict(la=la,lo=lo)
    near=[o for o in keep if dist(r,o)<150 and o['g'] in('B','I','X','T','F','R')]
    if near:
        matched+=1
        for o in near: o.setdefault('dirs',[]).append('BEFG');o['g']='B' if o['g'] in('X','I') else o['g']
        continue
    keep.append(dict(src='befg',oid='befg'+str(b['uid']),n=nm,la=la,lo=lo,g='B',w=b.get('website',''),ch='',wd='',a=b['address'],z=b['zip'],sv='',dirs=['BEFG']));added+=1
nb=sum(1 for b in B if b['latitude'] and REG.contains(Point(float(b['longitude']),float(b['latitude']))))
print('BEFG in region',nb,'matched to OSM',matched,'added',added)
json.dump({'fam':FAM,'cong':keep,'drops':dict(drops),'befg':{'in_region':nb,'on_osm':matched,'added':added}},open('/tmp/fr/churches.json','w'),ensure_ascii=False)
print(collections.Counter(r['g'] for r in keep))
