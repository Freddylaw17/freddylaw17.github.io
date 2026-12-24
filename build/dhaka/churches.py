# Dhaka churches, checked one by one (23 Dec 2026): OpenStreetMap, Overture Maps places and GCatholic, public church buildings only.
# Fields: name, Bengali name, family, denomination or network, lat, lon, placed (building/listed/gcatholic), source, note
# Left out on purpose (see Method): congregations whose listing gives a house, flat, floor or shop address; Latter-day Saints, Jehovah's Witnesses,
# International Churches of Christ; listings with a wrong position (address elsewhere); organisations, schools, choirs, youth groups, cemeteries.
import json
F={'C':['Catholic (Archdiocese of Dhaka)','#b23a3a'],'U':['Church of Bangladesh (Anglican and Presbyterian, united)','#7d3c98'],'A':['Armenian Apostolic','#6d4c41'],
   'B':['Baptist','#d2691e'],'E':['Other evangelical and revival churches','#1f63c6'],'T':['Pentecostal (Assemblies of God)','#c2185b'],'M':['Methodist','#0f7c86'],
   'S':['Seventh-day Adventist','#5d6d7e'],'I':['Church, denomination not identified','#9aa0aa']}
FAM=[[k,v[0],v[1]] for k,v in F.items()]
CH=[
 # Catholic
 ("St Mary's Cathedral, Ramna (Kakrail)","সেন্ট মেরিস ক্যাথিড্রাল, রমনা",'C','Archdiocese of Dhaka · cathedral',23.737062,90.405062,'gcatholic','g','Cathedral of the Archdiocese, 1 Kakrail Road (GCatholic 2665); also mapped on OpenStreetMap'),
 ("Holy Rosary Church, Tejgaon","জপমালা রাণী গির্জা, তেজগাঁও",'C','Archdiocese of Dhaka · parish',23.759062,90.392062,'gcatholic','g','Parish church (GCatholic 57166)'),
 ("Old Holy Rosary Church, Tejgaon (1677)","তেজগাঁও পুরাতন জপমালা রাণী গির্জা",'C','Archdiocese of Dhaka · historic church',23.759313,90.392188,'gcatholic','g','The oldest church building in Dhaka, beside the parish church (GCatholic 57165)'),
 ("Holy Cross Church, Lakshmibazar","পবিত্র ক্রুশ গির্জা, লক্ষ্মীবাজার",'C','Archdiocese of Dhaka',23.708687,90.413813,'gcatholic','g','GCatholic 139464; also mapped on OpenStreetMap'),
 ("St Christina's Church, Mohammadpur","সেন্ট খ্রিস্টিনা গির্জা, মোহাম্মদপুর",'C','Archdiocese of Dhaka',23.759937,90.371687,'gcatholic','g','GCatholic 57167, 92 Asad Avenue'),
 ("St Lawrence Church, Kafrul","সেন্ট লরেন্স গির্জা, কাফরুল",'C','Archdiocese of Dhaka',23.786312,90.385062,'gcatholic','g','GCatholic 139465'),
 ("Holy Spirit Church, Banani","পবিত্র আত্মা গির্জা, বনানী",'C','Archdiocese of Dhaka · church of the Holy Spirit Major Seminary',23.799437,90.405438,'gcatholic','g','GCatholic 57168 (seminary church, Road 27, Banani)'),
 ("St Eugene de Mazenod Church, Nayanagar","সেন্ট ইউজিন দ্য মাজেনড গির্জা, নয়ানগর",'C','Archdiocese of Dhaka · Oblates (OMI)',23.803062,90.422812,'gcatholic','g','GCatholic 139467, Pragati Sarani'),
 ("Divine Mercy Church","ঐশ করুণা গির্জা",'C','Archdiocese of Dhaka',23.799687,90.438063,'gcatholic','g','GCatholic 139466'),
 ("Our Lady of Lourdes Church, Mohakhali","লুর্দের রাণী মারীয়া গির্জা, মহাখালী",'C','Archdiocese of Dhaka',23.77371,90.40314,'listed','o','Two Overture listings agree (Bir Uttam A K Khandakar Road)'),
 ("Mary Queen of Apostles Church, Mirpur","প্রেরিতদের রাণী মারীয়া গির্জা, মিরপুর",'C','Archdiocese of Dhaka',23.80084,90.36118,'listed','o','Overture listing, 6/2 Borobag, Mirpur 2'),
 ("Don Bosco Catholic Mission, Moushair","ডন বস্কো ক্যাথলিক মিশন, মৌশাইর",'C','Archdiocese of Dhaka · Salesian mission (2022)',23.86749,90.41674,'listed','o','Overture listing; the archdiocese directory (UCA News) lists Don Bosco Catholic Mission, Shah Kabir Majar Road, Moushair'),
 # Church of Bangladesh
 ("St Thomas' Cathedral, Johnson Road","সেন্ট টমাস ক্যাথিড্রাল, জনসন রোড",'U','Church of Bangladesh, Diocese of Dhaka · cathedral',23.71019,90.41223,'building','s','Built 1819–21, consecrated 1824; cathedral since 1951 (OpenStreetMap, Wikidata Q7595551)'),
 ("St Andrew's Church, Mirpur 2","সেন্ট অ্যান্ড্রুজ গির্জা, মিরপুর ২",'U','Church of Bangladesh (judged from the listing’s Anglican category and Barobag address)',23.80228,90.36333,'listed','o','Overture lists it as Anglican or Episcopal; the Church of Bangladesh office was once at 54/1 Barobag, Mirpur 2'),
 ("St Augustine's Church, Mausaid (Uttar Khan)","সেন্ট অগাস্টিন গির্জা, মৌসাইদ",'U','Church of Bangladesh (judged from the name, not confirmed)',23.89534,90.43819,'listed','o','Overture listing "Canterbury St. Augustine Church, Mausaid"'),
 # Armenian
 ("Armenian Church of the Holy Resurrection, Armanitola","আর্মেনীয় গির্জা, আরমানিটোলা",'A','Armenian Apostolic Church',23.71248,90.4021,'building','s','Built 1781 (OpenStreetMap; armenianchurchbangladesh.com)'),
 # Baptist
 ("Dhaka Baptist Church, Sadarghat","ঢাকা ব্যাপ্টিস্ট চার্চ, সদরঘাট",'B','Baptist (oldest Baptist church in Dhaka)',23.70768,90.41123,'building','s','1 Liaquat Avenue; OpenStreetMap building, Overture agrees'),
 ("Bangladesh Baptist Church Sangha central church, Mirpur 10","বাংলাদেশ ব্যাপ্টিস্ট চার্চ সংঘ, মিরপুর ১০",'B','Bangladesh Baptist Church Sangha (BBCS)',23.80524,90.36718,'building','s','Baptist Mission Road, Senpara Parbata; OpenStreetMap church building'),
 ("Mirpur Baptist Church","মিরপুর ব্যাপ্টিস্ট চার্চ",'B','Baptist (union not confirmed)',23.80381,90.36738,'listed','o','Overture listing (confidence 0.97); 160 m from the BBCS church, may be the same congregation'),
 ("Kallyanpur Baptist Church","কল্যাণপুর ব্যাপ্টিস্ট চার্চ",'B','Baptist (union not confirmed)',23.77844,90.35926,'building','s','OpenStreetMap building, 2/1 Mirpur Road (the Overture point is misplaced)'),
 ("Immanuel Baptist Church, Green Road","ইমানুয়েল ব্যাপ্টিস্ট চার্চ, গ্রিন রোড",'B','Baptist (union not confirmed)',23.74566,90.38649,'listed','o','Overture listing, 7 Green Corner, Green Road'),
 ("Bangladesh Baptist Church, Indira Road","বাংলাদেশ ব্যাপ্টিস্ট চার্চ, ইন্দিরা রোড",'B','Baptist (union not confirmed)',23.75627,90.38353,'listed','o','Overture listing, Indira Road, Farmgate'),
 ("Mohakhali Baptist Church","মহাখালী ব্যাপ্টিস্ট চার্চ",'B','Baptist (union not confirmed)',23.77937,90.39978,'listed','o','Overture listing, Mohakhali Bazar Road'),
 ("Badda Baptist Church","বাড্ডা ব্যাপ্টিস্ট চার্চ",'B','Baptist (union not confirmed)',23.78408,90.42349,'listed','o','Overture listing'),
 ("Baridhara Baptist Church, Nurerchala","বারিধারা ব্যাপ্টিস্ট চার্চ, নূরেরচালা",'B','Baptist (union not confirmed)',23.79747,90.4306,'listed','o','Two Overture listings 500 m apart; the one nearer Nurerchala kept'),
 ("Golgotha Baptist Church (Telugu), Golapbagh","গলগথা ব্যাপ্টিস্ট চার্চ (তেলুগু), গোলাপবাগ",'B','Baptist · Telugu-speaking congregation',23.7152,90.42896,'listed','o','Overture listing, 11/A/1 Golapbagh, Jatrabari'),
 # Other evangelical
 ("Bangladesh Evangelical Revival Church, Mirpur 10","বাংলাদেশ ইভানজেলিক্যাল রিভাইভাল চার্চ, মিরপুর ১০",'E','Bangladesh Evangelical Revival Church (BERC)',23.80423,90.36734,'building','s','OpenStreetMap building, Senpara Parbata (revivalchurchbd.org)'),
 # Pentecostal
 ("Bethel Assembly of God Church, New Eskaton","বেথেল অ্যাসেম্বলি অব গড চার্চ, নিউ ইস্কাটন",'T','Bangladesh Assemblies of God',23.74729,90.39928,'listed','o','Overture listing, 401/1 New Eskaton Road, beside the A. G. Church School'),
 ("Mirpur Assembly of God Church","মিরপুর অ্যাসেম্বলি অব গড চার্চ",'T','Bangladesh Assemblies of God',23.80397,90.36798,'listed','o','Overture listing, Senpara Parbata Lane'),
 # Methodist
 ("Methodist Church, Mirpur 1","মেথডিস্ট চার্চ, মিরপুর ১",'M','Methodist (methodistbd.org)',23.79487,90.34942,'listed','o','Overture listing, Mazar Road'),
 # SDA
 ("Dhaka Seventh-day Adventist Church, Mirpur","ঢাকা সেভেন্থ-ডে অ্যাডভেন্টিস্ট চার্চ, মিরপুর",'S','Seventh-day Adventist Church, Bangladesh Union Mission',23.79566,90.35517,'listed','o','Overture listing, 149 Shah Ali Bagh, Mirpur 1 (a second listing 500 m away is the same church)'),
 # not identified (mapped church buildings)
 ("Church, Zindabahar Lane","গির্জা, জিন্দাবাহার লেন",'I','',23.71271,90.40515,'building','s','Four-storey church building recorded by the Open Cities Dhaka building survey on OpenStreetMap; name not recorded'),
 ("Church, Road 4 (postcode 1219)","গির্জা, রোড ৪",'I','',23.76386,90.42737,'building','s','OpenStreetMap church building named only "Christian Church"'),
]
out=[dict(n=n,nb=b,g=g,net=d,la=la,lo=lo,p=p,ti=t,ev=e) for n,b,g,d,la,lo,p,t,e in CH]
json.dump(out,open('/tmp/dha/work/churches.json','w'),ensure_ascii=False,indent=0);json.dump(FAM,open('/tmp/dha/work/fam.json','w'),ensure_ascii=False)
import collections;print(len(out),collections.Counter(c['g'] for c in out),collections.Counter(c['ti'] for c in out))
