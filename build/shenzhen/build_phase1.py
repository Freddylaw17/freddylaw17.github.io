import csv,sys,json
sys.path.insert(0,'.'); from phase1 import bdmc2wgs
D='../data/'
off=list(csv.DictReader(open(D+'venues_candidates_2026-11-26.csv')))
bd={r['uid']:r for r in csv.DictReader(open(D+'baidu_poi_2026-11-26.csv'))}
# official name -> (baidu uid, match confidence, note)
M={'基督教深圳堂':('15a9381017d029bd14c8f63b','high',''),'基督教香蜜湖堂':('b6f9c7cfb0a06bf89d9d6830','high',''),
'基督教和平堂':('bbf4e9c8ab158c7a2b11d1dc','high',''),'基督教沙头角堂':('e11e74c0a946ddea2fb90878','high','OSM point 238 m away; check'),
'基督教南山堂':('078142984b76a9d12fb96d79','high',''),'基督教美年堂':('dd53da7c199bb884df1e52e0','high','Baidu name 主丰盛教会(基督教美年堂)'),
'基督教白石洲堂':('31ddee26d70ad56df90cad6d','high',''),'基督教龙城堂':('a8d62060fa88dd1daecb66da','high',''),
'基督教布吉堂':('73c49afc48698a6507026fed','high',''),'基督教平湖堂':('b5830d4281f44fad32f71d47','high',''),
'基督教横岗堂':('2a9173ce848c9182a8f729a1','high',''),'基督教坑梓堂':('d991e1161355ea2b1e38949e','high',''),
'基督教坪山堂':('3164e449795e90fcbe4842a9','high',''),'基督教松岗堂':('3f9337d6764e08b3f6231098','high',''),
'基督教宝安堂':('d146b3888290cca374026972','high',''),'基督教黄麻布堂':('fcef3914c292076ff50e7792','high',''),
'基督教浪口堂':('38e480378b875d34373a7165','high',''),'基督教观澜堂':('24ef5bba4a0dae5fc42ba183','high',''),
'基督教葵涌堂':('bfaff7ea8eea8a303c9a5e87','high',''),'基督教大鹏堂':('8f5ec8919a95620090114cd2','high',''),
'基督教赤石堂':('f8b0d3b59844a9e5616858e5','low','position inferred from Baidu POIs that say they are next to 赤石基督教堂; ~100 m'),
'基督教罗湖堂':('507f5d661d70b654daeced6a','medium','address-level point: 国威路72号 (address from 2020 public notice)'),
'基督教龙岗堂':('b3295770a3ee235db21e3641','medium','assumed = 基督教龙岗新堂 回龙埔'),
'基督教鲘门堂':('13471a96eaa642d1e5e9652c','high','Shenshan, outside main city'),
'天主教深圳圣安多尼堂':('3810c87924a83a8b9c09f73b','high',''),'天主教圣家堂':('6de2a6f948960e6d902ca3a2','high',''),
'盐田区天主教活动处所':('7d6a3163da3465c8d72ce2b8','medium','assumed = 盐田天主之母堂'),
'天主教小德兰国际教堂':('c95d77d53bb135282cb17eee','high','Baidu name 圣小德兰天主教堂'),
'天主教坂田堂':('ad5ece0baaebdee5a20464cd','medium','assumed = 天主堂 坂田村老围8号'),
'天主教宝安堂':('12a50cc63e3923f22a11d1a4','medium','assumed = 宝安耶稣君王堂 留仙一路'),
}
used=set(); rows=[]
for i,o in enumerate(off,1):
    m=M.get(o['name_zh']); r=dict(id=f'SZ{i:03d}',**o)
    if m:
        b=bd[m[0]]; lng,lat=bdmc2wgs(float(b['x']),float(b['y'])); used.add(m[0])
        r.update(address_zh=b['addr'],lat=round(lat,6),lng=round(lng,6),coord_source='Baidu POI '+m[0]+' (BD-09 -> WGS-84)',match=m[1],note=m[2])
    else:
        r.update(address_zh='',lat='',lng='',coord_source='',match='none',note='no map point found yet')
    rows.append(r)
f=['id','religion','name_zh','district_zh','status_zh','address_zh','lat','lng','coord_source','match','note','source','source_date']
w=csv.DictWriter(open(D+'phase1_registered_venues.csv','w',newline='',encoding='utf-8-sig'),fieldnames=f); w.writeheader(); w.writerows(rows)
skip={'4c364ffd7623c90b22f017f4','06d2dffd0ef257f688f15d30','c45f6f0fd95e2ca9dbecedfb'}
diff=[]
for u,b in bd.items():
    if u in used or u in skip: continue
    lng,lat=bdmc2wgs(float(b['x']),float(b['y']))
    diff.append(dict(baidu_uid=u,name_zh=b['name'],district_zh=b['area'],address_zh=b['addr'],lat=round(lat,6),lng=round(lng,6),
      reason='no official or 两会 source found 26 Nov 2026',
      status='map_only: shown on public map (Baidu); kept per Freddy 26 Nov'))
w=csv.DictWriter(open(D+'phase1_map_only_venues.csv','w',newline='',encoding='utf-8-sig'),fieldnames=list(diff[0])); w.writeheader(); w.writerows(diff)
print('official',len(rows),'with coords',sum(1 for r in rows if r['lat']!=''),'difference',len(diff))
for r in rows:
    if r['lat']=='': print('  no coords:',r['name_zh'])
