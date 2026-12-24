import pickle,json,re,unicodedata,shapely.wkb as W
S=pickle.load(open('/tmp/ist/ist_sel.pkl','rb'))
pop=json.load(open('/tmp/ist/mah_pop.json'))
def norm(s):
    s=s.replace('İ','i').replace('I','ı').lower()
    s=re.sub(r'\b(mahallesi|mahalesi|mahalle|mah\.?)\b','',s)
    s=unicodedata.normalize('NFKD',s); s=''.join(c for c in s if not unicodedata.combining(c))
    s=s.replace('ı','i')
    return re.sub(r'[^a-z0-9]','',s)
a6=[(a[1],W.loads(a[3])) for a in S['a6'] if a[1] and a[1]!='Ocaklı Ada']
DN={'Eyüpsultan (Eyüp)':'Eyüpsultan'}
IST={n for n,_ in a6}
P={}
for x in pop:
    if x['status'] in('District','Greater Area'):continue
    d=DN.get(x['district'],x['district'])
    if d not in IST: continue
    keys={norm(x['name']),norm(re.sub(r'\(.*?\)','',x['name']))}
    for m in re.findall(r'\((.*?)\)',x['name']): keys.add(norm(m))
    for k in keys: P.setdefault(d,{})[k]=x
ALIAS={('Bağcılar','100yil'):'100yilyuzyil',('Bağcılar','merkez'):'bagcilarmerkez',('Beyoğlu','mueyyedzade'):'mueyyetzade',('Beykoz','cumhuriyetkoy'):'cumhuriyet',('Beykoz','cavusbasiciftlik'):'ciftlik',('Esenyurt','akevler7sokak'):'akevler',('Esenler','atisalani'):'havaalani',('Esenyurt','merkez'):'baglarcesme',('Güngören','merkez'):'gungorenmerkez',('Sarıyer','merkez'):'sariyermerkez',('Şile','kizilcakoy'):'kizilca',('Silivri','cantabalaban'):'balaban',('Silivri','cantasancaktepe'):'sancaktepe',('Başakşehir','ikitelliosb'):'ikitelliorganizesanayibolgesi',('Ümraniye','dudulluosb'):'dudulluorganizesanayibolgesi'}
mah=[]
for a in S['a8']:
    g=W.loads(a[3]);c=g.representative_point()
    d=next((n for n,gg in a6 if gg.contains(c)),None)
    k=norm(a[1]);k=ALIAS.get((d,k),k)
    x=P.get(d,{}).get(k)
    if x is None and d:
        for dd,v in P.items():
            pass
    mah.append(dict(name=a[1],d=d,g=g,pop=x,tags=a[2]))
used={id(m['pop']) for m in mah if m['pop']}
left={}
for d,v in P.items():
    for x in v.values():
        if id(x) not in used: left[id(x)]=(d,x['name'],x['p22'])
if __name__=='__main__':
    print('unmatched osm',[(m['d'],m['name']) for m in mah if m['pop'] is None])
    print('unused pop',len(left),sum(l[2] or 0 for l in left.values()),list(left.values()))
    print('matched pop',sum(m['pop']['p22'] or 0 for m in mah if m['pop']))
    pickle.dump(dict(mah=[(m['name'],m['d'],m['g'].wkb,m['pop'],m['tags']) for m in mah],a6=[(n,g.wkb) for n,g in a6]),open('/tmp/ist/mah.pkl','wb'))
