# Keep the reviewed list, drop non-mainstream groups, merge duplicates (Overture and OSM, and repeats within Overture).
import pickle,re,collections,math,json
keep,rev=pickle.load(open('work/sel.pkl','rb'))
OKREV=r"^(คจ.แสงพระคุณ|Shelter City Worship|Grace City Bangkok|Kingdom Prophetic Ministries Thailand|Gospel City Bangkok|วัดพระวิสุทธิวงศ์|MCA Pwo Karen Fellowship|Greater Grace Bangkok|Bangna Christian Fellowship|สามัคคีธรรมแห่งพระคุณประเวศ.*|基督教曼谷真理堂|Power of grace|Christ Faith Fellowship Thailand|โบสถ์คาทอลิกเซนต์จอห์น|Mountain of Fire and Miracles Ministries Thailand|Calvary Myanmar BKK)$"
L=keep+[x for x in rev if re.match(OKREV,x['n'])]
NONMAIN=[('Latter-day Saints',r"วิสุทธิชนยุคสุดท้าย|latter.day|mormon"),('Jehovah\'s Witnesses',r"พยานพระยะโฮวา|jehovah|kingdom hall"),
 ('Local church (Witness Lee)',r"สถานที่ประชุมคริสตจักร|^the church in bangkok|church in bangkok$|คริสตจักรในกรุงเทพ$"),
 ('World Mission Society Church of God',r"คริสตจักรของพระเจ้าใน|สมาคมมิชชั่นโลก|world mission society|wmscog|church of god in bangkok"),
 ('Shincheonji',r"ซินชอนจี|shincheonji|ชินชอนจี"),('True Jesus Church',r"สัจจวาทะ|true jesus|真耶穌"),('Unification',r"unification|family federation|สหพันธ์ครอบครัว|統一"),
 ('Christian Science',r"christian science"),('Iglesia ni Cristo',r"iglesia ni cristo"),('United Pentecostal (Oneness)',r"united pentecostal|\bupc\b|เพนเทคอสต์สากล"),
 ('Manmin',r"manmin|มันมิน"),('Grace Road',r"grace road"),('Tattoo shop',r"tattoo"),('Not a church',r"news|ข่าวสาร|cctnews")]
excl=collections.Counter();M=[]
for x in L:
    n=x['n']+' '+' '.join(x['com'].values())
    hit=next((k for k,p in NONMAIN if re.search(p,n,re.I)),None)
    if not hit and x['src']=='osm' and (x['cat'] or '') in ('mormon','jehovahs_witness','latter_day_saints'): hit='osm denomination '+x['cat']
    if hit: excl[hit]+=1;continue
    if not x['n'].strip(): continue
    M.append(x)
print('excluded',excl)
def norm(s):
    s=s.lower();s=re.sub(r"กรุงเทพ(มหานคร|ฯ)?|bangkok|bkk|thailand|ประเทศไทย|คริสตจักร|คริสต์จักร|คริสจักร|church|the |of |\(.*?\)|[^\w\u0e00-\u0e7f\uac00-\ud7af\u4e00-\u9fff]",'',s);return s
def tri(s): return {s[i:i+3] for i in range(max(1,len(s)-2))}
def sim(a,b):
    A=set();B=set()
    for s in a: A|=tri(norm(s))
    for s in b: B|=tri(norm(s))
    if not A or not B: return 0
    return len(A&B)/min(len(A),len(B))
def names(x): return [x['n']]+[v for v in x['com'].values() if v]
def dist(a,b): return math.hypot((a['la']-b['la'])*110950,(a['lo']-b['lo'])*107900)
M.sort(key=lambda x:(x['src']!='osm',-(x['conf'] or 0)))
out=[]
for x in M:
    dup=None
    for y in out:
        d=dist(x,y)
        if d<400 and sim(names(x),names(y))>=0.6: dup=y;break
        if d<40 and sim(names(x),names(y))>=0.3: dup=y;break
    if dup:
        dup.setdefault('alt',[]).append(x['n']);dup['com'].update({k:v for k,v in x['com'].items() if k not in dup['com']})
        if not dup.get('w') and x.get('w'): dup['w']=x['w']
        if not dup.get('a') and x.get('a'): dup['a']=x['a']
        dup.setdefault('cats',set()).add(x['cat'] or '');dup['srcs'].add(x['src'])
    else:
        x['srcs']={x['src']};x.setdefault('cats',set()).add(x['cat'] or '');out.append(x)
print('kept',len(M),'after merge',len(out),collections.Counter(tuple(sorted(x['srcs'])) for x in out))
pickle.dump(out,open('work/merged.pkl','wb'));json.dump(dict(excl),open('work/excluded.json','w'))
