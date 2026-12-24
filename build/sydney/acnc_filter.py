# Pick local congregations out of the ACNC register for Greater Sydney.
import csv,re,pickle,json,collections
SAL=pickle.load(open('/tmp/syd/work/sal_gsyd.pkl','rb'))
rows=list(csv.DictReader(open('/tmp/syd/raw/acnc.csv',encoding='utf-8-sig')))
INC=re.compile(r"\bacpt\b|church|parish|chapel|cathedral|congregation|assembly|assemblies|tabernacle|gospel hall|\bacpt\b|basilica|sanctuary|\bc3\b|hillsong|life centre|christian centre|christian fellowship|community of christ",re.I)
EXC=re.compile(r"property trust|church property|ordinance|variation of trust|land sale|school|college|education|kindergarten|pre-?school|child ?care|early learning|foundation|\bfund\b|building fund|endowment|scholarship|diocese|archdiocese|eparchy|metropolis|synod|conference|union of|association|council|division|federation|ministries|ministry|welfare|aged care|retirement|village|nursing|hospital|homes?\b|housing|cemeter|crematori|camp\b|camps\b|bookshop|radio|media|missions\b|mission society|missionary society|society|services\b|op shop|opportunity shop|choir|benevolent|charitable trust|relief|outreach inc|chaplain|employees|staff|superannuation|investment|holdings|insurance|savings|credit|archives|historical|museum|heritage|cultural|youth club|sport|football|soccer|cricket|band\b|orchestra|scouts|guides|playgroup|women|men's|ladies|auxiliary|committee|cathedral choir|national|australia(n)? (christian churches|baptist ministries)|baptist churches of|presbyterian church of australia in the state|uniting church in australia property|general trustees|corporate trustees|property|centre for|institute|seminary|theolog|bible college|training|counselling|food|pantry|refuge|shelter|baptist world aid|nurses christian|congregation of (the )?(st|sisters|brothers|holy|mission|our|christian)|sisters of|brothers of|order of|friars|monaster|convent|abbey|province|religious institute",re.I)
BAD=re.compile(r"jehovah|latter[- ]day|mormon|christadelphian|christian science|church of christ,? scientist|new apostolic|unitarian|spiritualist|plymouth brethren|gospel hall trust|universal medicine|unification|scientolog|iglesia ni cristo|true jesus|shincheonji|church of god world mission|local church|church in sydney\b|oneness|united pentecostal|apostolic church of jesus|swedenborg|theosoph|christian israelite|two by two",re.I)
def loc_from_name(n):
    m=re.search(r"(?:trustee for (?:the )?)?(.+?) parish\b.*acpt",n,re.I) or re.search(r"acpt\s*-\s*(.+?) trust\b",n,re.I)
    if m:
        l=m.group(1).strip()
        if re.search(r"grant|media|cathedral|fund|bequest|estate|centre|ministry|college|school",l,re.I): return None
        return l
    return None
keep=[];why=collections.Counter()
for r in rows:
    if r['State']!='NSW' or r['Advancing_Religion']!='Y': continue
    nm=r['Charity_Legal_Name'];alt=r['Other_Organisation_Names'];full=nm+' | '+alt
    if BAD.search(full): why['nonmainstream']+=1; continue
    if not INC.search(nm): continue
    acpt=bool(re.search(r'\bacpt\b',nm,re.I))
    if not acpt and EXC.search(nm): why['excluded word']+=1; continue
    town=r['Town_City'].upper().strip()
    a1=(r['Address_Line_1']+' '+r['Address_Line_2']).strip()
    office=bool(re.search(r"st andrew'?s house|locked bag|po box|p\.?o\.? box|gpo box|private bag",a1,re.I))
    loc=None
    if acpt:
        l=loc_from_name(nm)
        if not l: why['acpt no loc']+=1; continue
        l=re.sub(r"^the trustee for (the )?","",l,flags=re.I)
        loc=l; office=True
        # parish named after a place: must be a Greater Sydney suburb
        first=re.split(r'\s*(?:,|&| and | with |-)\s*',l)[0].upper().strip()
        if first not in SAL: why['acpt outside']+=1; continue
        town=first
    elif town not in SAL: continue
    keep.append(dict(abn=r['ABN'],name=nm,alt=alt,a=a1,town=town,pc=r['Postcode'],web=r['Charity_Website'],size=r['Charity_Size'],est=r['Date_Organisation_Established'],office=office,acpt=acpt))
print(len(keep),why)
json.dump(keep,open('/tmp/syd/work/acnc_cong.json','w'),indent=0)
import random;random.seed(3)
for k in random.sample(keep,50): print(k['name'],'|',k['a'],'|',k['town'],k['office'])
