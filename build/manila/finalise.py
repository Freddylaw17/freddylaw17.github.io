# Final church list: extra exclusions, network names, quality filter, sources. Writes churches.json.
import json,re,collections,unicodedata
W='/tmp/mn/work/'
d=json.load(open(W+'merged.json'))
def norm(s):
    s=unicodedata.normalize('NFKD',s or '').encode('ascii','ignore').decode().upper()
    return re.sub(r'\s+',' ',re.sub(r'[^A-Z0-9 ]',' ',s)).strip()
XX=r'WORD BRIDE|BRANHAM|END TIME MESSAGE|IGLESIA NI KRISTO|IGLESIA NI JESUKRISTO|BAGONG JERUSALEM|IGLESIA NI ROSE|\bBELL CHURCH\b|BAGUIO|TAGAYTAY|ANTIPOLO CITY|RIZAL\b(?! ?(AVE|ST|STREET|AVENUE))|CAVITE|BULACAN|LAGUNA|PAMPANGA|BATANGAS|\bYOUTH MINISTRY\b|ALTAR SERVERS|PAGE GALLERY'
DN=[('G','Jesus Is Lord Church Worldwide',r'JESUS IS LORD|\bJIL\b'),('G','Victory (Every Nation)',r'\bVICTORY\b|EVERY NATION'),('G','Assemblies of God (PGCAG)',r'ASSEMBL(Y|IES) OF GOD|\bAOG\b'),
 ('G','Foursquare Gospel Church',r'FOURSQUARE'),('G','Church of God',r'CHURCH OF GOD\b|^COG\b|IGLESIA DE DIOS'),('G','Pentecostal Missionary Church of Christ (4th Watch)',r'PMCC|4TH WATCH|FOURTH WATCH'),
 ('G','Bread of Life Ministries',r'BREAD OF LIFE'),('G','Jesus Miracle Crusade',r'JESUS MIRACLE'),('G','Word for the World',r'WORD FOR THE WORLD'),('G','Word International Ministries',r'WORD INTERNATIONAL'),
 ('G','Word of Hope',r'WORD OF HOPE'),('G','Door of Faith',r'DOOR OF FAITH'),('G','Day by Day Christian Ministries',r'DAY BY DAY'),('G','Jesus Is Alive Community',r'JESUS IS ALIVE|^JIA\b'),('G','Christ the Living Stone Fellowship',r'LIVING STONE'),
 ('G','Church So Blessed',r'CHURCH SO BLESSED'),('G','C3 Church',r'^C3\b'),('G','Hillsong',r'HILLSONG'),('G','City Harvest',r'CITY HARVEST'),('G','Christ to the World',r'CHRIST TO THE WORLD'),
 ('F',"Christ's Commission Fellowship",r'CHRIST S COMMISSION FELLOWSHIP|\bCCF\b'),('F','Christian and Missionary Alliance (CAMACOP)',r'ALLIANCE|CAMACOP|\bC AND MA\b'),('F','Evangelical Free Church',r'EVANGELICAL FREE|\bEFC\b'),
 ('F','Salvation Army',r'SALVATION ARMY'),('F','Evangelical Friends',r'EVANGELICAL FRIENDS|FRIENDS CHURCH'),('F','Calvary Chapel',r'CALVARY CHAPEL'),('F','Brethren assemblies',r'BRETHREN|GOSPEL HALL'),('F','Greenhills Christian Fellowship',r'GREENHILLS CHRISTIAN|\bGCF\b'),('F','Churches of Christ',r'CHURCH OF CHRIST\b|CHURCHES OF CHRIST'),
 ('W','United Methodist Church',r'UNITED METHODIST|\bUMC\b'),('W','IEMELIF',r'IEMELIF|IGLESIA EVANGELICA METODISTA'),('W','Free Methodist Church',r'FREE METHODIST'),('W','Church of the Nazarene',r'NAZARENE'),('W','Wesleyan Church',r'WESLEYAN'),
 ('U','United Church of Christ in the Philippines (UCCP)',r'\bUCCP\b|UNITED CHURCH OF CHRIST IN THE PHILIPPINES'),('U','Presbyterian',r'PRESBYTERIAN'),('U','Reformed',r'REFORMED'),
 ('E','Episcopal Church in the Philippines',r'EPISCOPAL|ANGLICAN'),('E','Iglesia Filipina Independiente',r'AGLIPAY|IGLESIA FILIPINA INDEPENDIENTE|PHILIPPINE INDEPENDENT CHURCH|\bIFI\b'),
 ('B','Southern Baptist / Philippine Baptist Convention',r'SOUTHERN BAPTIST|CONVENTION BAPTIST'),('B','Southern Baptist',r'\bSBC\b'),('B','Baptist Bible Fellowship',r'BAPTIST BIBLE|\bBBF\b'),('B','International Baptist Church',r'INTERNATIONAL BAPTIST|^M?IBC\b'),('B','Baptist (convention not stated)',r'BAPTIST|BAUTISTA'),
 ('D','Seventh-day Adventist Church',r'.'),('L','Lutheran Church in the Philippines',r'.'),('O','Orthodox',r'.'),('I','IRM Ministries',r'^IRM\b')]
FAMS={'C':'Catholic','E':'Anglican, Episcopal and Aglipayan (IFI)','O':'Orthodox','W':'Methodist, Wesleyan and Nazarene','U':'UCCP, Presbyterian and Reformed','L':'Lutheran','B':'Baptist','F':'Evangelical networks (CCF, Alliance, Brethren and others)','G':'Pentecostal and charismatic','D':'Seventh-day Adventist','I':'Evangelical, network not identified'}
out=[];drop=collections.Counter()
for c in d['cat']:
    out.append(dict(n=c['n'],sub=c.get('sub',''),g='C',dn=c.get('dn') or 'Catholic (diocese not matched)',typ=c.get('typ',''),a=c.get('a',''),z=c.get('z',''),la=c['la'],lo=c['lo'],p='area' if c.get('p')=='area' else 'building',w=c.get('w',''),ti='d' if c.get('ti')=='d' else 'osm',sk='gc' if c.get('ti')=='d' else 'osm',osm=c.get('osm',''),ov=''))
for c in d['oth']:
    t=norm(c['n'])
    if re.search(XX,t): drop['excluded or outside']+=1;continue
    if c['ti']=='ov' and c['g']=='I' and c.get('conf',1)<0.6: drop['low-confidence listing']+=1;continue
    if re.search(r'BACLARAN|^ST JOSEPH\b',t): drop['Catholic (not a parish entry)']+=1;continue
    g=c['g'];dn=''
    for gg,name,pat in DN:
        if re.search(pat,t) and (gg==g or (g=='I' and pat!='.')):
            g=gg;dn=name;break
    if g in('G','F') and not dn:
        if g=='G' and re.search(r'PENTECOST|FULL GOSPEL|CHARISMATIC|APOSTOLIC|SPIRIT EMPOWERED',t): dn=''
        elif c.get('tag') in ('pentecostal','full_gospel','4th_Watch','Jesus Is Lord'): dn=''
        else: g='I'
    if g=='D': dn='Seventh-day Adventist Church'
    if g=='L': dn='Lutheran'
    if g=='O': dn='Orthodox'
    w=c.get('w') or ''
    if re.search(r'facebook\.com/(profile\.php|people)',w): w=''
    out.append(dict(n=c['n'],sub='',g=g,dn=dn,typ='',a=c.get('a',''),z=c.get('z',''),la=c['la'],lo=c['lo'],p='building' if c['ti'] in('osm','m') else 'listing',w=w,ti=c['ti'],sk=c['ti'],osm=c.get('osm',''),ov=c.get('ov','')))
print(len(out),drop,collections.Counter(c['g'] for c in out),collections.Counter(c['ti'] for c in out))
print('with network name',sum(1 for c in out if c['dn']),'I no dn',sum(1 for c in out if c['g']=='I' and not c['dn']))
json.dump(out,open(W+'churches.json','w'),ensure_ascii=False)
