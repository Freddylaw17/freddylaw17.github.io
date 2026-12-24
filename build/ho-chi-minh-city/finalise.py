# Final list: safety rule for non-Catholic churches, Overture-only Catholic checks, denomination names. Writes churches.json.
import json,re,collections,unicodedata,math
W='/tmp/hcm/work/'
d=json.load(open(W+'merged.json'))
def fold(s):
    s=(s or '').replace('Đ','D').replace('đ','d');return unicodedata.normalize('NFKD',s).encode('ascii','ignore').decode()
def norm(s): return re.sub(r'\s+',' ',re.sub(r'[^A-Z0-9 ]',' ',fold(s).upper())).strip()
def dist(a,b): return math.hypot((a['la']-b['la'])*110950,(a['lo']-b['lo'])*109300)
OUTSIDE=r'DALAT|DA LAT|GO CONG|BIEN HOA|DONG NAI|LONG AN|TAY NINH|TIEN GIANG|BEN TRE|TRA VINH|CAN THO|VINH LONG|BINH PHUOC|PHAN THIET|NHA TRANG|HA NOI CATHEDRAL|PHAT DIEM|XUAN LOC|CAI MON|MY THO'
SOC=r'facebook\.com|youtube\.com|youtu\.be|blog\.naver|instagram|tiktok|zalo'
BRAND=r'LOI SU SONG|TOAN DIEN|CITY GATE|AGAPE|NGUON SONG|NGUON SANG|HAI DANG|AN DIEN(?! NAM PHUONG)|YOIDO|HY VONG|BETHEL|JIREH|SAMUEN|SHALOM|BINH AN|MO UOC|PHUOC HANH|CLC|LIGHTHOUSE|GRACE|VICTORY|NEW|HOPE|LIVING|DREAM|ZION|SION|HOSANNA|EMMANUEL|IMMANUEL|THIEN GIANG'
FAMS={'C':'Catholic','T':'Evangelical Church of Vietnam (South)','B':'Baptist','F':'Presbyterian, Mennonite, Methodist and Christian Fellowship','G':'Pentecostal','D':'Seventh-day Adventist','N':'International and Korean or Chinese-language congregations','O':'Orthodox','I':'Protestant, body not identified'}
gcnames=collections.Counter(norm(c.get('gcn') or c['n']) for c in d if c['src']=='gc')
out=[];drop=collections.Counter()
for c in d:
    t=norm(c['n']);g=c['g'];only_ov=c['srcs']==['ov'];bld=c.get('bld');w=c.get('w') or ''
    if g=='U':
        drop['English listing, family unclear']+=1;continue
    if re.search(OUTSIDE,t): drop['named for a place outside the city (misplaced listing)']+=1;continue
    if t.startswith('GAN ') : drop['"near" listing']+=1;continue
    if re.search(r'^(DAI|DUC ME|TUONG)\b|\bXU DOAN\b',t): drop['statue, shrine or parish group, not a church']+=1;continue
    if g=='C' and only_ov:
        if re.search(r'^(NOTRE DAME|VUNG TAU CATHOLIC|NHA THO$)',t) or t in('NHA THO','GIAO XU'): drop['Overture duplicate of a known church']+=1;continue
        if c.get('conf',1)<0.6: drop['low-confidence listing']+=1;continue
    dn=''
    if g=='C':
        dn=c.get('dn') or ''
    elif g=='T':
        if re.search(BRAND,t) and not re.search(r'VIET NAM|MIEN NAM|CHI HOI',t) and 'httlvn' not in w:
            if not bld: drop['Protestant listing, body not shown (safety rule)']+=1;continue
            g='I'
        else: dn='Evangelical Church of Vietnam (South)'
    elif g=='B':
        if re.search(r'AN DIEN|NAM PHUONG',t): dn='Grace Baptist Church of Vietnam (Ân Điển Nam Phương)'
        elif not bld: drop['Protestant listing, body not shown (safety rule)']+=1;continue
    elif g=='F':
        dn='Christian Fellowship Church of Vietnam' if re.search(r'LIEN HUU',t) else 'Mennonite Church of Vietnam' if re.search(r'MENNONITE|MEN NO NAI',t) else 'Methodist' if re.search(r'GIAM LY|METHODIST',t) else 'Presbyterian'
    elif g=='G':
        if re.search(r'NGU TUAN|ASSEMBL|\bAG\b',t): dn='Pentecostal / Assemblies of God'
        elif re.search(r'TOAN VEN|FULL GOSPEL',t): dn='Full Gospel Church of Vietnam'
        elif not bld: drop['Protestant listing, body not shown (safety rule)']+=1;continue
    elif g=='D': dn='Seventh-day Adventist Church'
    elif g=='O': dn='Russian Orthodox (Moscow Patriarchate)'
    elif g=='N':
        if not bld and (not w or re.search(SOC,w)) and not c['osm']: drop['international listing without own website']+=1;continue
        if re.search(r'HY VONG|MUON DAN|LIVING WAY',t) and not bld: drop['Protestant listing, body not shown (safety rule)']+=1;continue
        dn='Korean-language congregation' if re.search('[가-힣]',c['n']) else 'Chinese-language congregation' if re.search('[\u4e00-\u9fff]',c['n']) else 'English-language international congregation'
    elif g=='I':
        if not bld: drop['Protestant listing, body not shown (safety rule)']+=1;continue
    if re.search(SOC,w) or re.search(r'(gmail|yahoo|hotmail|outlook)\.',w): w=''
    c['w']=w
    if only_ov: c['a']=''
    c['g']=g;c['dn']=dn;out.append(c)
# Overture-only Catholic whose core name equals a GCatholic/OSM church elsewhere in the city = likely misplaced duplicate
GEN=r'\b(NHA THO|GIAO XU|GIAO HO|HO DAO|GX|NT|CHINH TOA)\b'
def core(s): return re.sub(r'\s+',' ',re.sub(GEN,' ',norm(s))).strip()
known={}
for c in out:
    if c['g']=='C' and c['srcs']!=['ov']: known.setdefault(core(c['n']),[]).append(c);known.setdefault(core(c.get('gcn','')),[]).append(c)
fin=[]
for c in out:
    if c['g']=='C' and c['srcs']==['ov']:
        k=core(c['n'])
        if len(k)>3 and k in known and not re.search(r'^(THANH|DUC ME|CHUA|GIUSE|PHERO|PHAOLO|MAN COI|FATIMA|LO DUC)',k) and min(dist(c,x) for x in known[k])>300:
            drop['Overture duplicate of a known church (same name elsewhere)']+=1;continue
    fin.append(c)
# place named in the listing must be near the point (catches listings pinned in the wrong district)
PLACE={'HOC MON':(10.886,106.593),'CU CHI':(10.973,106.493),'GO VAP':(10.838,106.665),'BINH THANH':(10.810,106.709),'THU DUC':(10.850,106.770),'XUYEN MOC':(10.560,107.400),'CAN GIO':(10.410,106.950),'DAU TIENG':(11.270,106.360),'LAI THIEU':(10.905,106.700),'THU DAU MOT':(10.980,106.650),'VUNG TAU':(10.350,107.090),'BA RIA':(10.500,107.170),'NHA BE':(10.690,106.740),'BINH CHANH':(10.740,106.600)}
fin2=[]
for c in fin:
    t=norm(c['n']);bad=False
    if c['srcs']==['ov']:
        for k,(la,lo) in PLACE.items():
            if re.search(r'\b'+k+r'\b',t) and dist(c,dict(la=la,lo=lo))>12000: bad=True
    if bad: drop['listing pinned far from the place in its name']+=1;continue
    fin2.append(c)
fin=fin2
# Overture-only Catholic: same core name as another church within 1,500 m, or an English name within 400 m of another Catholic church = duplicate
fin2=[]
for c in fin:
    if c['g']=='C' and c['srcs']==['ov']:
        k=core(c['n']);eng=not re.search(r'[^\x00-\x7f]',c['n'])
        others=[x for x in fin if x is not c and x['g']=='C']
        if any(core(x['n'])==k and (dist(c,x)<1500 or (x['srcs']==['ov'] and x.get('conf',0)>c.get('conf',0) and dist(c,x)<5000)) and (x['srcs']!=['ov'] or x.get('conf',0)>c.get('conf',0) or (x.get('conf',0)==c.get('conf',0) and id(x)<id(c))) for x in others) or (eng and any(dist(c,x)<1500 for x in others)):
            drop['Overture duplicate of a known church']+=1;continue
    fin2.append(c)
fin=fin2
print(len(fin),dict(drop));print(collections.Counter(c['g'] for c in fin));print(collections.Counter(c['dn'] for c in fin).most_common(20))
print(collections.Counter(tuple(c['srcs']) for c in fin))
json.dump(dict(ch=fin,fams=FAMS,drop=dict(drop)),open(W+'churches.json','w'),ensure_ascii=False)
