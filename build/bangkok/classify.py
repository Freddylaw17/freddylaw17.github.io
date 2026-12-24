# Final clean-up and family (denomination) for each church, with the evidence used.
import pickle,re,collections,math,json
O=pickle.load(open('work/merged.pkl','rb'))
BADCAT={'bar','luggage_storage','party_and_event_planning','performing_arts_venue','wedding_chapel','health_spa','bank','day_care_preschool','jehovahs_witness'}
DROP=r"^(LDS|Lds|Ldschurch)|Churchill|La Chapelle|Vows Chapelle|Krista Church Supplies|Radical - Luggage|คณะมิสซังต่างประเทศ|สมุทรสงคราม|Mubende|Assembleia|สถานศึกษาปฐมวัย|สหคริสตจักรแบ๊บติสต์ในประเทศไทย|Anglican Church in Thailand$|^Church of Thailand$|The Evangelical Lutheran Church in Thailand|ศิโยนของพระเจ้า|Zion of God|ZGB Church|ซอยโรมัน"
WHY={}
def dist(a,b): return math.hypot((a['la']-b['la'])*110950,(a['lo']-b['lo'])*107900)
def key(n): return re.sub(r"[^\w\u0e00-\u0e7f\uac00-\ud7af\u4e00-\u9fff]",'',n.lower())
out=[]
for x in O:
    if re.search(DROP,x['n']) : continue
    if x['src']=='ov' and (x['cats']&BADCAT) and 'christian_place_of_worship' not in x['cats']: continue
    if x['n']=='การอ้างอิงทางประวัติศาสตร์': x['n']=x['com'].get('en') or 'St. Nicholas Cathedral'
    d=next((y for y in out if key(y['n'])==key(x['n']) and dist(x,y)<5000),None)
    if d: d.setdefault('alt',[]).append(x['n']);d['cats']|=x['cats'];continue
    out.append(x)
FAM=[['C','Catholic','#b23a3a'],['O','Orthodox','#8a6d1f'],['A','Anglican','#7d3c98'],['L','Lutheran','#5b5ea6'],['K','Church of Christ in Thailand','#0f7c86'],['M','Methodist','#2e8b57'],['B','Baptist','#d2691e'],['S','Seventh-day Adventist','#6d4c41'],['P','Pentecostal and charismatic','#c2185b'],['E','Evangelical and other Protestant','#2f6fb0'],['I','Protestant, network not yet identified','#78838c']]
OVR=[(r'^ICA Church','P','Assemblies of God (pastors ordained AG, church website)'),(r'เมืองทองพัฒนาการ','B','Muang Thong Pattanakarn Baptist Church (church website)'),(r'^Bethel Bangkok Church','P','Every Nation (church website)'),(r'^คริสตจักรเมืองไทย$','E','Member of the Evangelical Fellowship of Thailand (church website)'),(r'^All Nations Church Bangkok','E','Linked to OMF International (church website)')]
R=[ # (family, pattern, network label, basis)
('C',r"^วัด|อาสนวิหาร|catholic|cathedral|our lady|perpetual help|holy redeemer|immaculate|sacred heart|st\.? ?joseph|saint theresa|st\.? michael|st\.? thomas|thomas aquinas|xavier|mary help|maria rosa|mary heaven|sangsawang|holy family|annunciation|assumption|french catholic|โบสถ์คาทอลิก|มิสซัง",'Archdiocese of Bangkok','name'),
('O',r"orthodox|coptic|st\.? nicholas|นิโคลัส",'','name'),
('S',r"adventist|แอดเวนตีส|แอ๊ดเวนตีส|เซเว่นธ์|เซเว่นเดย์|เซเวนเดย์|\bsda\b",'Seventh-day Adventist Church in Thailand','name'),
('A',r"anglican|^christ church|ไคร้สต์เชิช|ไครสต์เชิร์ช",'Anglican (Diocese of Singapore, Deanery of Thailand)','name'),
('L',r"lutheran|ลูเธอร์แรน|ลูเธอรัน|evang?lische kirche",'Evangelical Lutheran Church in Thailand','name'),
('M',r"methodist|เมโทดิสต์|เมโทดิสท์|เวสเล่ย์|wesley|nazarene",'','name'),
('B',r"baptist|แบ๊บติสต์|แบ๊บติสท์|แบปทิสต์|แบ๊พติส|แบ๊บตสต์|ไมตรีจิต|maitrichit",'','name'),
('K',r"คริสตจักรที่ ?1 ?สำเหร่|คริสตจักรที่สอง|second church|คริสตจักรที่ ?4|วัฒนา$|^คริสตจักรวัฒนา|สะพานเหลือง|sapanluang|saphan lueang|เก้าพระพร|^คริสตจักร เก้าพระพร|cvc bkk|คริสตจักรแห่งนิมิต",'Church of Christ in Thailand','name'),
('P',r"pentecost|full gospel|พระกิตติคุณสมบูรณ์|ใจสมาน|jaisamarn|hope bangkok|ความหวัง|hope of|กิจการของพระคริสต์|acts of christ|redeemed christian|mountain of fire|winners chapel|deeper life|rhema|เรมา|church of god|ของพระเจ้าพระ|vineyard|every nation|c3 |c3 church|hillsong|jesus is lord|kingdom prophetic|calvary chapel|อัครทูต|apostolic|bethel church|elim|four ?square|assembl|ชุมนุมพระเจ้า|มหาพร|mahapawn|nexus|สานสัมพันธ์|พันธสัญญา|church of covenant|new wine|น้ำองุ่นใหม่|นํ้าองุ่นใหม่|ยูนเอิน|云恩|grace city|greater grace|shelter city|gospel city",'','name'),
('E',r"alliance|พันธมิตร|christian fellowship church|church of christ$|คริสตจักรของพระคริสต์|presbyterian|長老|เพรสใบรทีเรียน|kainos|evangelical|อีแวนเจลิคอล|อีแอนแจลิสคอล|union church|ยูเนี่ยน|联合|한인연합|bible church|mca |karen|ม้ง|hmong|japanese|korean|교회|kachin",'','name'),
]
NET=[(r"ใจสมาน|jaisamarn",'Jaisamarn (Full Gospel)'),(r"hope bangkok|ความหวัง",'Hope of God International'),(r"กิจการของพระคริสต์|acts of christ",'Acts of Christ Church'),(r"every nation",'Every Nation'),(r"c3",'C3 Church Global'),(r"calvary chapel",'Calvary Chapel'),(r"vineyard",'Vineyard'),(r"redeemed christian",'Redeemed Christian Church of God'),(r"mountain of fire",'Mountain of Fire and Miracles'),(r"winners chapel",'Winners Chapel (Living Faith Church)'),(r"deeper life",'Deeper Life Bible Church'),(r"nazarene",'Church of the Nazarene'),(r"alliance|พันธมิตร",'Christian and Missionary Alliance'),(r"ไมตรีจิต|maitrichit",'Maitrichit Baptist churches'),(r"มหาพร|mahapawn",'Mahapawn churches'),(r"nexus|สานสัมพันธ์",'Nexus churches'),(r"พันธสัญญา|church of covenant",'Church of Covenant'),(r"ยูนเอิน|云恩",'Yun En churches'),(r"church of christ$|คริสตจักรของพระคริสต์",'Churches of Christ'),(r"coptic",'Coptic Orthodox Church'),(r"nicholas|นิโคลัส",'Russian Orthodox Church (Patriarchate of Moscow)'),(r"presbyterian|長老|เพรสใบรทีเรียน",'Presbyterian'),(r"new wine|องุ่นใหม่",'New Wine churches')]
CATF={'roman_catholic':'C','catholic':'C','baptist':'B','pentecostal':'P','methodist':'M','anglican_or_episcopal':'A','seventh_day_adventist':'S','church_of_christ':'E','evangelical':'E','protestant':'I'}
cnt=collections.Counter()
for x in out:
    n=' '.join([x['n']]+list(x['com'].values())+x.get('alt',[]))
    g=net=None;basis=''
    ov=next((o for o in OVR if re.search(o[0],x['n'])),None)
    if ov:
        x['g']=ov[1];x['net']=ov[2];x['basis']='website';cnt[ov[1]]+=1;continue
    for f,p,lab,b in R:
        if re.search(p,n,re.I): g=f;net=lab;basis='name';break
    if not g:
        for c in x['cats']:
            c2=(c or '').replace('_place_of_worship','')
            if CATF.get(c2) and CATF[c2]!='I': g=CATF[c2];basis='listing';break
    if not g: g='I';basis=''
    for p,lab in NET:
        if re.search(p,n,re.I): net=lab;break
    x['g']=g;x['net']=net or '';x['basis']=basis;cnt[g]+=1
FN={k:v for k,v,_ in FAM}
print(len(out),{FN[k]:v for k,v in cnt.most_common()})
print('unknown share',round(100*cnt['I']/len(out),1))
pickle.dump((out,FAM),open('work/classed.pkl','wb'))
