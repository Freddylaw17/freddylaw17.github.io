import pickle,re,collections
C=pickle.load(open('work/cands.pkl','rb'))
STRONG=r"คริสตจักร|คริสต์จักร|คริสจักร|church|chapel|cathedral|อาสนวิหาร|교회|教會|教会|chiesa|église|kirche|iglesia|igreja|วัดนักบุญ|วัดแม่พระ|วัดพระแม่|วัดพระคริสต|วัดพระหฤทัย|วัดพระเยซู|วัดพระจิต|วัดพระมหาไถ่|วัดอัครเทวดา|วัดเซนต์|วัดคอนเซ็ปชัญ|วัดซางตาครู้ส|วัดกาลหว่าร์|วัดศีลมหาสนิท|วัดดวงหทัย|วัดพระตรีเอกภาพ|วัดราชินี|วัดอัสสัมชัญ|วัดดอนบอสโก|วัดพระกุมาร|วัดเทวดา|สถานนมัสการ|โบสถ์คริสต์|catholic parish"
INST=r"มูลนิธิ|foundation|สำนักงาน|office|สภาคริสตจักร|council|conference|seminary|ศาสนศาสตร์|theolog|สถาบัน|institute|school|โรงเรียน|college|university|campus|ห้องสมุด|spa|tattoo|สุสาน|cemetery|อาราม|monastery|คณะกรรมการ|committee|news|ข่าว|สำนักมิสซัง|สำนักบริหาร|อาคาร|building|book|หนังสือ|association|สมาคม|wellness|hotel|condo|crusade|mission foundation|สวนหย่อม|park|bible society|ศูนย์|center|centre|camp|youth with|ywam|ministries$"
SHRINE=r"ศาล|สำนัก|อาจารย์|มณฑป|ตำหนัก|หลวงพ่อ|หลวงปู่|เจ้าแม่|เจ้าพ่อ|พระพรหม|ท้าวมหาพรหม|พิฆเนศ|shrine|muslim|mosque|มัสยิด|buddh|พุทธ|ร้าน|ตลาด"
keep=[];rev=[]
for x in C:
    n=x['n']+' '+' '.join(x['com'].values())
    st=re.search(STRONG,n,re.I);ins=re.search(INST,n,re.I);sh=re.search(SHRINE,n,re.I)
    if x['src']=='osm' and x.get('pow') and not ins: x['why']='osm';keep.append(x);continue
    if st and not ins: x['why']='strong';keep.append(x)
    elif not st and not sh and not ins and (x['cat'] or '').endswith('place_of_worship') and x['cat']!='place_of_worship': x['why']='cat';rev.append(x)
    else: x['why']='drop'
pickle.dump((keep,rev),open('work/sel.pkl','wb'))
print(len(keep),len(rev))
