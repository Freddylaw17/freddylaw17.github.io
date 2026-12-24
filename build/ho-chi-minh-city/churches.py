# Ho Chi Minh City churches. Catholic: GCatholic lists (Archdiocese of Hồ Chí Minh City, dioceses of Phú Cường and Bà Rịa)
# + OpenStreetMap + Overture Maps (2026-12-16) Catholic church buildings. Protestant: only churches of a state-recognised
# Protestant body (named so) or a church building drawn on OpenStreetMap; home gatherings never shown.
import re,json,unicodedata,collections,math
import numpy as np,duckdb
from shapely.geometry import shape,Point
from shapely.ops import unary_union
from scipy.spatial import cKDTree
W='/tmp/hcm/work/';R='/tmp/hcm/raw/'
A=json.load(open(W+'areas.json'))['features'];CITY=unary_union([shape(f['geometry']) for f in A]);CB=CITY.buffer(0.0005)
def fold(s):
    s=(s or '').replace('Đ','D').replace('đ','d')
    return unicodedata.normalize('NFKD',s).encode('ascii','ignore').decode()
def norm(s): return re.sub(r'\s+',' ',re.sub(r'[^A-Z0-9 ]',' ',fold(s).upper())).strip()
# ---------- GCatholic
def v(t,e):
    i=ord(t[e]);return (i+205)>>2 if i<48 else i-48-(i>64)*7-(i>96)*6
def dec(t): return ((v(t,0)<<18)+(v(t,1)<<12)+(v(t,2)<<6)+v(t,3))/4e4-90,((v(t,4)<<18)+(v(t,5)<<12)+(v(t,6)<<6)+v(t,7))/4e4-180
DIO={'than0':('Archdiocese of Hồ Chí Minh City','gct_than0.html'),'phuc0':('Diocese of Phú Cường','gct_phuc0.html'),'bari2':('Diocese of Bà Rịa','gc_bari2.html'),'xuan0':('Diocese of Xuân Lộc','gc_xuan0.html')}
gc=[];seen=set()
for k,(dn,fn) in DIO.items():
    s=open(R+fn,encoding='utf-8',errors='ignore').read()
    for code,typ,url,name,place in re.findall(r"\['([^']{8,10})','(c[^']*)','([^']*)','([^']*)','([^']*)'\]",s):
        if url in seen or not typ.startswith('c1'): continue
        seen.add(url);la,lo=dec(code)
        if not CB.contains(Point(lo,la)): continue
        parts=[re.sub(r'<[^>]+>','',p).strip() for p in name.split('<br>')]
        vi=[p for p in parts if re.search(r'[ăâđêôơưàáảãạèéẻẽẹìíỉĩịòóỏõọùúủũụỳýỷỹỵ]|Nhà [Tt]hờ|Giáo [Xx]ứ',p)];en=[p for p in parts if p not in vi]
        nm=vi[0] if vi else parts[0]
        gc.append(dict(n=nm,sub=' · '.join(en if vi else parts[1:]),g='C',dn=dn,typ='Cathedral' if 'a' in typ[2:] else 'Parish church',la=la,lo=lo,p='area' if code.endswith('.') else 'building',w='https://gcatholic.org'+url,src='gc',osm='',ov='',a=''))
print('GCatholic in city',len(gc),collections.Counter(c['dn'] for c in gc),'approx',sum(c['p']=='area' for c in gc))
# ---------- classification
NONCH=r'\bCHUA\b|\bTINH XA\b|\bTINH THAT\b|THIEN VIEN|\bMIEU\b|\bMIEU\b|\bDINH\b|\bAM\b|\bDEN THO (?!DUC ME|THANH)|\bTO DINH\b|PHAT|NIEM PHAT|CAO DAI|THANH THAT|THANH DUONG HOI GIAO|HOI GIAO|MASJID|MOSQUE|\bHINDU|AN GIAO|MARIAMMAN|BAHA ?I|\bTU\b(?= )|NI TU|QUOC TU|\bLANG\b|LIET SI|TUONG NIEM|DI TICH|NHA TO\b|TU DUONG|NHA THO (HO|TOC|TO)\b(?! DAO)|\bHO [A-Z]+ TOC\b|TOC [A-Z]+\b.*NHA THO|NHA THO [A-Z]+ TOC|BUI TOC|THICH '
XFAM=r'NHAN CHUNG|GIE HO VA|JEHOVAH|KINGDOM HALL|THANH HUU NGAY SAU|LATTER.?DAY|MORMON|DUC CHUA TROI ME|HOI TRUYEN GIAO TIN LANH THE GIOI|WORLD MISSION SOCIETY|WMSCOG|HOI THANH (CUA )?DUC CHUA TROI\b|CHURCH OF GOD\b|SHINCHEONJI|TAN THIEN DIA|TOAN NANG|ALMIGHTY GOD|UNIFICATION|CHRISTIAN SCIENCE|KHOA HOC CO DOC|DUONG SONG|WITNESS LEE|LOCAL CHURCH|TRUE JESUS|CHAN JESUS|CHUA GIE SU THAT|BAN THO DUC CHUA MA|HA MON|DAO DUA'
NOTCH=r'THIEU NHI|GIOI TRE|BAN LE SINH|\bTNTT\b|CA DOAN|\bHOI DONG\b|NHA SACH|SACH\b|\bTRUNG TAM\b|HOC VIEN|CHUNG VIEN|SEMINAR|\bDONG\b(?! (VINH|TRUNG|HOA|THANH|HUNG|AN|LAN|NAI|BA|PHU|LONG|NHUT|XUAN))|TU VIEN|NU TU|DAN VIEN|CAT MINH|CARMEL|HOI DONG|\bNHA DONG\b|NHA HUU|DUONG LAO|\bMAI AM\b|CO NHI|TRUONG\b|MAU GIAO|MAM NON|KINDER|SCHOOL|ACADEMY|VAN PHONG|TOA GIAM MUC|TOA TONG GIAM MUC|NHA HUU TRI|TRUYEN THONG|GIAO KHU|GIAO DIEM|BAN THANH|BAN THANH TRANG|BAN PHU NU|THANH NIEN|THANH TRANG|MUC VU|NGHIA TRANG|NGHIA DIA|CEMETERY|NHA TANG|TANG LE|CHAP|SHOP|CUA HANG|CONG TY|\bCTY\b|HIEP HOI|\bQUAN\b \d|COFFEE|CAFE|QUAN AN|NHA HANG|HOTEL|KHACH SAN|TRAM CHUA LANH|CHUA LANH|\bMISSON\b|(?<!CHURCH )\bHOUSE\b(?!.*CHURCH)|NHA CHUNG|TINH THUONG|TU THIEN|CARITAS|BAC AI|PHONG KHAM|SUA CHUA|\bTHICH\b|NHA KHO|MISSION HOUSE|FOUNDATION'
def fam(name,tag='',web=''):
    t=norm(name);w=(web or '').lower();raw=name or ''
    if '교회' in raw: return 'N'
    if not t or len(t)<5: return 'XA'
    if re.search(r'LOGISTIC|CORPORATION|\bCO LTD\b',t): return 'XA'
    if re.search(XFAM,t) or re.search(r'HOI THANH THONG NHAT',t) or tag in('jehovahs_witness','mormon','latter_day_saints') or re.search(r'jw\.org|churchofjesuschrist|lds\.org|wmscog|watv',w): return 'X'
    if re.search(r'HOI GIAO|MASJID|MOSQUE|\bDO THO\b|^DAI |^TUONG |\bTUONG DAI\b|^DUC ME |^LINH DIA DUC ME|^HANG DUC ME|^NUI DUC ME',t): return 'XA'
    if re.search(r'^(CHUA|TINH XA|MIEU|DINH|AM|TU|THIEN VIEN|TO DINH|DEN THO (?!DUC ME))\b',t): return 'XA'
    if re.search(r'DIEM NHOM|\bTU THAT\b|BAN THANH NIEN|^BTN\b|\bTU GIA\b|\bNHOM\b|BAN DAI DIEN|VAN PHONG|TONG LIEN HOI|LIEN DOAN|\bHOI DONG\b',t): return 'XA'
    if re.search(r'NHA THO (HO|TOC)\b(?! DAO)|NHA THO TO\b|NHA THO [A-Z]+ TOC\b|BUI TOC',t): return 'XA'
    prot=None
    if re.search(r'CHINH THONG|ORTHODOX|THEOTOKOS',t) or tag in('russian_orthodox','orthodox'): return 'O'
    if re.search(r'PHUC LAM|ADVENTIST|\bSDA\b',t) or 'phuclam' in w or 'adventist' in w or tag=='seventh_day_adventist': prot='D'
    elif re.search(r'BAP ?TIT|BAPTIST|BAPTIS',t) or tag=='baptist': prot='B'
    elif re.search(r'LIEN HUU CO DOC|CHRISTIAN FELLOWSHIP CHURCH|MENNONITE|MEN NO NAI|TRUONG LAO|PRESBYTERIAN|GIAM LY|METHODIST|TRUYEN GIAO CO DOC|CHRISTIAN MISSION|LIEN HIEP TRUYEN GIAO|UNITED GOSPEL',t) or tag in('presbyterian','methodist','mennonite'): prot='F'
    elif re.search(r'NGU TUAN|PENTECOST|PHUC AM TOAN VEN|FULL GOSPEL|ASSEMBL(Y|IES) OF GOD|\bAG CHURCH\b',t) or tag=='pentecostal': prot='G'
    elif re.search(r'TIN LANH|\bHTTL\b|\bCHI HOI\b|EVANGELICAL CHURCH|PROTESTANT CHURCH OF VIET',t) or tag=='evangelical': prot='T'
    elif re.search(r'INTERNATIONAL|FELLOWSHIP|ONNURI|NEWSONG|RIVER CHURCH|THE WELL|LIVING WAY|NEW LIFE|COVENANT|ALL NATIONS|MUON DAN|HOPE (CHURCH|MISSION)|HY VONG|SAIGON MISSION',t) or '교회' in raw or '堂' in raw or '宣道' in raw: prot='N'
    if re.search(r'^(NHA THO |GIAO XU|GIAO HO|HO DAO)',t) and prot=='N' and not re.search(r'INTERNATIONAL|THE WELL',t): prot=None
    if prot: return prot
    if re.search(r'^(NHA THO|GIAO XU|GIAO HO|HO DAO|NHA NGUYEN|DEN THANH|DEN DUC ME|THANH DUONG|GX|NT|TRUNG TAM HANH HUONG|LINH DIA)\b',t): return 'C'
    if re.search(r'\bPARISH\b|CATHEDRAL|BASILICA|CONG GIAO|CATHOLIC',t) or tag in('roman_catholic','catholic'):
        return 'XA' if re.search(NOTCH,t) else 'C'
    if re.search(NONCH,t) or re.search(NOTCH,t): return 'XA'
    if re.search(r'HOI THANH',t): return 'I'
    if re.search(r'\bCHURCH\b',t): return 'U'
    if re.search(r'NHA THO|GIAO XU|GIAO HO|HO DAO|\bGX\b|NHA NGUYEN|DEN THANH|DUC ME|THANH DUONG|CHINH TOA|\bCHAPEL\b',t): return 'C'
    return 'XA'
# ---------- OSM
cand=[]
for e in json.load(open(R+'osm_pow.json'))['elements']:
    t=e['tags'];rel=t.get('religion')
    if rel and rel!='christian': continue
    nm=t.get('name') or t.get('name:vi') or t.get('name:en') or ''
    la,lo=(e['lat'],e['lon']) if e['type']=='node' else (e['center']['lat'],e['center']['lon'])
    if not nm or not CITY.contains(Point(lo,la)): continue
    w=t.get('website') or t.get('contact:website') or ''
    f=fam(nm,t.get('denomination',''),w)
    if not rel and f in('XA',): continue
    if rel=='christian' and f=='XA' and not re.search(NOTCH+'|'+NONCH,norm(nm)) and t.get('denomination') in('roman_catholic','catholic'): f='C'
    addr=' '.join(x for x in [t.get('addr:housenumber'),t.get('addr:street')] if x)
    cand.append(dict(n=nm,en=t.get('name:en',''),g=f,tag=t.get('denomination',''),la=la,lo=lo,w=w,a=addr,src='osm',osm='%s%d'%(e['type'][0],e['id']),ov='',bld=e['type']!='node'))
print('osm cand',len(cand),collections.Counter(c['g'] for c in cand))
# ---------- Overture
ov=duckdb.sql("select id,name,cat,confidence,websites[1] w,addresses[1].freeform a,la,lo,operating_status st from '/tmp/hcm/raw/ov.parquet'").df()
for _,r in ov.iterrows():
    nm=r['name'] or ''
    if not isinstance(nm,str) or not nm or (isinstance(r.st,str) and r.st!='open'): continue
    if not CITY.contains(Point(r.lo,r.la)): continue
    if r['cat']=='christian_place_of_worship':
        if r.confidence<0.5: continue
    elif r.confidence<0.6: continue
    w=r.w if isinstance(r.w,str) else ''
    f=fam(nm,'',w)
    if f=='XA': continue
    nm=re.sub(r'\s*[,-]\s*(Xã|Phường|Huyện|Quận|Tp\.?|TP|Thành phố|Bình Chánh|Hạt|GP\.?|Giáo phận|Thị xã)\b.*$','',nm).strip()
    cand.append(dict(n=nm,en='',g=f,tag='',la=r.la,lo=r.lo,w=w,a='',src='ov',osm='',ov=r.id,bld=False,conf=float(r.confidence)))
print('all cand',len(cand),collections.Counter(c['g'] for c in cand))
json.dump(dict(gc=gc,cand=cand),open(W+'cand.json','w'),ensure_ascii=False)
