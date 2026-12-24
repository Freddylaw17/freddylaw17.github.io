# Hand-checked Karachi church list (23 Dec 2026). Each kept row: candidate id -> (English name, family, network, how).
# how: 'listed' = network named by the church itself or by the Archdiocese/Wikipedia list; 'name' = read from its name; 'judged' = judged from dedication or history.
# Left out on purpose: independent congregations and ministries with no named denomination, offices, schools, seminaries,
# convents and friaries, TV studios, cemeteries, unnamed points and the city-centre placeholder points in Overture.
import json,collections
W='/tmp/kar/work/'
CAT='Catholic Church (Archdiocese of Karachi)';COP='Church of Pakistan (Diocese of Karachi)';PCP='Presbyterian Church of Pakistan'
ARP='Associate Reformed Presbyterian Church of Pakistan';MCP='Methodist Church in Pakistan';SA='The Salvation Army';SDA='Seventh-day Adventist Church'
AOG='Assemblies of God (Pakistan)';PPC='Philadelphia Pentecostal Church of Pakistan';UPC='United Pentecostal Church';BB='Brethren Church';BAP='Baptist churches'
NAZ='Church of the Nazarene';UMC='Unity Methodist Church of Pakistan'
K={
 'w1280095715':("St Paul's Church, Manora",'A',COP,'listed'),
 'w1280102028':("St Anthony's Church, Manora",'C',CAT,'listed'),
 'n4801932699':("Stella Maris Church, Clifton",'C',CAT,'name'),
 'w1278944744':("Stella Maris Church, Defence",'C',CAT,'judged'),
 'w687683200':("St George's Church, Keamari",'I','','') ,
 'w909795945':("Sacred Heart Church, Keamari",'C',CAT,'listed'),
 'n5143276351':("Philadelphia Pentecostal Church, Keamari",'T',PPC,'name'),
 'n4786500671':("Salvation Army Church, Qayyumabad",'S',SA,'name'),
 'ov:b98ce20af6a4':("St James' Parish",'C',CAT,'listed'),
 'n5143276360':("Catholic Church, Korangi",'C',CAT,'name'),
 'n4786500677':("United Pentecostal Church, Qayyumabad",'T',UPC,'name'),
 'n4786500678':("ARP Church, Qayyumabad",'P',ARP,'name'),
 'ov:68e2d2dbd2a0':("St Monica's Catholic Church, Korangi",'C',CAT,'name'),
 'w681525553':("St Anthony's Church",'C',CAT,'listed'),
 'ov:1c1f77d6f5da':("St Peter's Catholic Church, Akhtar Colony",'C',CAT,'listed'),
 'n12157741663':("St Andrew's Church, Akhtar and Kashmir Colony",'A',COP,'name'),
 'n12157841230':("Seventh-day Adventist Church, Akhtar Colony",'D',SDA,'name'),
 'ov:1f2dafa8a3ee':("Bethany Brethren Church",'B',BB,'name'),
 'w687683620':("Holy Trinity Cathedral",'A',COP,'listed'),
 'ov:7e52b80a2298':("St Joseph's Catholic Church, Kala Pul",'C',CAT,'name'),
 'n5143276373':("St Thomas Church, Azam Town",'I','',''),
 'w629864282':("Philadelphia Pentecostal Church, Azam Town",'T',PPC,'name'),
 'w637884755':("ARP Church, Azam Town",'P',ARP,'name'),
 'w628555129':("Salvation Army Church, Azam Town",'S',SA,'name'),
 'w628010274':("Seventh-day Adventist Church, Azam Town",'D',SDA,'name'),
 'w610131404':("St Paul's Church, Azam Town",'I','',''),
 'n5143276361':("Holy Rosary Church, Azam Town",'C',CAT,'listed'),
 'ov:6da8eef34301':("St Dominic's Catholic Church, Mehmoodabad",'C',CAT,'name'),
 'n4791866147':("St Michael's Church, Manzoor Colony",'C',CAT,'listed'),
 'n12187763194':("St Michael's Church (Church of Pakistan), Manzoor Colony",'A',COP,'name'),
 'w681526005':("Christ Church, Lea Market",'I','',''),
 'w782313857':("St Andrew's Church, Saddar",'A',COP,'listed'),
 'w681527007':("Brooks Memorial Methodist Church",'M',MCP,'listed'),
 'w723899556':("Salvation Army Church, Saddar",'S',SA,'name'),
 'w681523986':("St Patrick's Cathedral",'C',CAT,'listed'),
 'ov:9dcf3ddca219':("St Paul's Parish, Azam Basti",'C',CAT,'listed'),
 'ov:481be810bdd3':("Philadelphia Pentecostal Church, Mehmoodabad",'T',PPC,'name'),
 'n5105487604':("Angelo Church (Monastery of the Angels)",'C',CAT,'name'),
 'n5270200923':("St Vincent's Church, Landhi",'C',CAT,'judged'),
 'n5091556140':("St Matthew's Catholic Church",'C',CAT,'name'),
 'n14434597393':("Assemblies of God Church, Lyari",'T',AOG,'name'),
 'ov:e399496f8b60':("Bible Baptist Church",'B',BAP,'name'),
 'w681525552':("Our Lady of Fatima Church",'C',CAT,'listed'),
 'n5143276355':("Christ the King Church",'C',CAT,'listed'),
 'ov:b1ee36170762':("Assemblies of God Church (Holy Mary), Bin Qasim",'T',AOG,'name'),
 'w687681273':("St Lawrence's Church",'C',CAT,'listed'),
 'ov:e6d86cedf849':("Central Baptist Church",'B',BAP,'name'),
 'w449414787':("Christ Church, Drigh Road",'A',COP,'name'),
 'w687681646':("Methodist Church, Drigh Road",'M',MCP,'name'),
 'ov:39977872512a':("Assemblies of God Church, Drigh Road",'T',AOG,'name'),
 'w449452009':("St John's Church, Drigh Road",'C',CAT,'listed'),
 'n12231774439':("Catholic Church, Gulbahar",'C',CAT,'name'),
 'n4767455717':("St Joseph's Church, Malir",'C',CAT,'judged'),
 'w681525103':("St Christopher's Church, Old Airport",'C',CAT,'name'),
 'ov:00739413e716':("Phoebe Assemblies of God Church, Khokhrapar",'T',AOG,'name'),
 'ov:f05b19ae5c7d':("Divine Mercy Catholic Church, Nazimabad",'C',CAT,'name'),
 'ov:2b29fdeca752':("Divine Mercy Catholic Church, Gulistan-e-Johar",'C',CAT,'name'),
 'n12213975917':("St Mark's Church, Federal B Area",'A',COP,'name'),
 'ov:22e2085ea8f5':("St Philip's Parish",'C',CAT,'name'),
 'n5143276379':("Seventh-day Adventist Church, Gulshan-e-Iqbal",'D',SDA,'name'),
 'n12273356421':("St John's Church, Baldia Town",'I','',''),
 'n12273371762':("Assemblies of God Church, Baldia Town",'T',AOG,'name'),
 'n5143276369':("Catholic Church, Baldia Town",'C',CAT,'name'),
 'n12278203790':("St Matthew's Church, Qazafi Colony",'A',COP,'name'),
 'w693641112':("Christ Church, Qazafi Colony",'I','',''),
 'ov:0e1c0ff1da8a':("St Jude's Parish, North Nazimabad",'C',CAT,'listed'),
 'ov:dd1768f3e068':("St Dominic's Catholic Church, Federal B Area",'C',CAT,'name'),
 'n12132080793':("ARP Church, Azizabad",'P',ARP,'name'),
 'n12204743106':("Philadelphia Pentecostal Church, Paposh Nagar",'T',PPC,'name'),
 'ov:3f544e60cdcd':("St Joseph's Church, North Nazimabad",'C',CAT,'judged'),
 'ov:24294e2bbb2f':("ARP Church, Orangi",'P',ARP,'name'),
 'ov:737a51251103':("Holy Family Catholic Church",'C',CAT,'name'),
 'n5143276375':("St Vincent's Church, Orangi",'C',CAT,'judged'),
 'n5143276362':("Ephesus Church (Church of Pakistan), New Karachi",'A',COP,'name'),
 'ov:b871abe99116':("Assemblies of God Church, Saif-ul-Marrie Goth",'T',AOG,'name'),
 'n14435400422':("Church of the Nazarene, Surjani",'M',NAZ,'name'),
 'n14435400421':("Unity Methodist Church, Surjani",'M',UMC,'name'),
}
C={}
for c in json.load(open(W+'cands.json')):
    C[c['id']]=c
    if c['src']=='o': C['ov:'+c['id'][-12:]]=c
out=[]
for i,(n,g,net,how) in K.items():
    c=C[i];out.append(dict(n=n,g=g,net=net,how=how,la=c['la'],lo=c['lo'],ti=c['src'],ev=c['id'],w=c.get('w',''),ul=c['n'] if any('\u0600'<=ch<='\u06ff' for ch in c['n']) else ''))
print(len(out),collections.Counter(r['g'] for r in out),collections.Counter(r['how'] for r in out))
json.dump(out,open(W+'churches.json','w'),ensure_ascii=False,indent=0)
