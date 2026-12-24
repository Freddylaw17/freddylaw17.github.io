# Collect candidate churches in the BMA from Overture Places (2026-12-16) and OpenStreetMap; name tests decide what is a church.
import duckdb,pickle,json,re
from shapely.geometry import shape,Point
from shapely.ops import unary_union
from shapely.prepared import prep
A=json.load(open('/tmp/bkk/work/bkk_adm3.geojson'))['features']
bma=prep(unary_union([shape(f['geometry']) for f in A]).buffer(0.0005))
c=duckdb.connect()
rows=c.execute("""select id,name,common,cat,basic_category,confidence,websites,addresses,lo,la,operating_status,[s.dataset for s in sources] ds from '/tmp/bkk/raw/ov_bkk.parquet'
 where basic_category in ('christian_place_of_worship','religious_organization','place_of_worship','religious_school') or cat ilike '%church%' or regexp_matches(lower(coalesce(name,'')),'church|คริสตจักร|chapel|cathedral|อาสนวิหาร|교회|教會|教会|堂')""").fetchall()
POS=r"คริสตจักร|คริสต์จักร|คริสจักร|church|chapel|cathedral|อาสนวิหาร|교회|教會|教会|基督|chiesa|église|kirche|iglesia|igreja|fellowship|ministr|gospel|พระกิตติคุณ|catholic|คาทอลิก|คาทอลิค|parish|โบสถ์คริสต์|เซเว่นธ์|แอดเวนตีส|adventist|baptist|แบ๊บติสต์|แบปติสต์|เมโทดิสต์|methodist|lutheran|ลูเธอรัน|presbyterian|วัดนักบุญ|วัดแม่พระ|วัดพระแม่|วัดพระคริสต|วัดพระหฤทัย|วัดพระเยซู|วัดพระจิต|วัดพระมหาไถ่|วัดพระวิสุทธิวงศ์|วัดอัครเทวดา|วัดเซนต์|วัดคอนเซ็ปชัญ|วัดซางตาครู้ส|วัดกาลหว่าร์|วัดศีลมหาสนิท|วัดดวงหทัย|วัดนักบุญ|วัดพระตรีเอกภาพ|วัดราชินีแห่งสันติสุข|วัดพระคริสตกษัตริย์|วัดอัสสัมชัญ|วัดดอนบอสโก|วัดพระกุมาร|วัดแม่พระ|วัดเทวดา|สถานนมัสการ|ศาสนจักร|worship|jesus|เยซู|christ|คริสต์|reformed|assembl|ชุมนุมพระเจ้า|calvary|grace|bethel|เบธเอล|emmanuel|อิมมานูเอล|hope of|โฮป|vineyard|hillsong|c3 |nexus|life church|ไลฟ์|abundant|zion|ซีโอน|ร่มเกล้า|ร่มพระพร|พระพร|พระคุณ"
NEG=r"ศาล|สำนัก|อาจารย์|มณฑป|ตำหนัก|หลวงพ่อ|หลวงปู่|เจ้าแม่|เจ้าพ่อ|พระพรหม|พระพิฆ|เทพ|shrine|muslim|mosque|มัสยิด|buddh|พุทธ|ธรรม|ร้าน|ตลาด|โรงเรียน|school|college|university|มหาวิทยาลัย|วิทยาลัย|foundation|มูลนิธิ|สำนักงาน|office|สภาคริสตจักร|สมาคม|association|bible society|สมาคมพระคริสตธรรม|seminary|ศาสนศาสตร์|theolog|bookstore|ร้านหนังสือ|cafe|คาเฟ่|hotel|hospital|โรงพยาบาล|clinic|condo|คอนโด|apartment|tattoo|สักยันต์|kindergarten|อนุบาล|camp|ค่าย|ห้องเรียน|อาราม|monastery|convent|สามเณราลัย|บ้านพัก|บ้านเณร|cemetery|สุสาน|ป่าช้า|กุฏิ|นักบวช|soup|coffee|shop|store|studio|spa|gym|ฟิตเนส|resort|สนาม|park|สวน|museum|พิพิธภัณฑ์|คณะกรรมการ|committee|ฝ่าย|แผนก|สถาบัน|institute|center$|centre$"
def clean(s): return (s or '').strip()
C=[]
for r in rows:
    id_,nm,com,cat,bc,conf,web,adr,lo,la,ops,ds=r;nm=clean(nm)
    if not nm or ops in ('permanently_closed','closed'): continue
    if not bma.contains(Point(lo,la)): continue
    alln=nm+' '+' '.join((com or {}).values())
    pos=re.search(POS,alln,re.I) is not None
    neg=re.search(NEG,alln,re.I) is not None
    if not pos: continue
    C.append(dict(src='ov',id=id_,n=nm,com=com or {},cat=cat,conf=conf,w=(web or [None])[0],a=(adr[0]['freeform'] if adr else '') or '',la=la,lo=lo,neg=neg))
o=pickle.load(open('/tmp/bkk/work/osm.pkl','rb'))
for typ,i,la,lo,t in o['pow']+o['bchurch']:
    if la is None: continue
    nm=t.get('name') or t.get('name:en') or ''
    if not bma.contains(Point(lo,la)): continue
    C.append(dict(src='osm',id=typ+str(i),n=nm,com={k[5:]:v for k,v in t.items() if k.startswith('name:')},cat=t.get('denomination') or '',conf=1,w=t.get('website') or t.get('contact:website'),a=' '.join(x for x in [t.get('addr:housenumber'),t.get('addr:street')] if x),la=la,lo=lo,neg=False,pow=t.get('amenity')=='place_of_worship'))
pickle.dump(C,open('/tmp/bkk/work/cands.pkl','wb'))
import collections;print(len(C),collections.Counter((x['src'],x['neg']) for x in C))
