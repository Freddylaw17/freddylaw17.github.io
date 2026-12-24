# Kelurahan (267) figures for DKI Jakarta from Satu Data Jakarta (Dukcapil register) + Jakarta Satu boundaries.
import json,re,collections,difflib
from shapely.geometry import shape,mapping
DL='/tmp/jkt/dl/';W='/tmp/jkt/work/'
def nk(s): return re.sub(r'[^A-Z]','',(s or '').upper().replace('KEP.','').replace('PULAU','P').replace('KAB.','').replace('ADM.',''))
kel=json.load(open(DL+'kel.geojson'))['features']
KEY={}
for i,f in enumerate(kel):
    p=f['properties'];KEY[(nk(p['WADMKC']),nk(p['WADMKD']))]=i
KC=collections.defaultdict(dict)
for (c,d),i in KEY.items(): KC[c][d]=i
miss=collections.Counter()
FIX={'KEPULAUANSERIBUUTARA':'KEPULAUANSERIBUUTARA','KEPULAUANSERIBUSELATAN':'KEPULAUANSERIBUSELATAN'}
def find(kc,kd):
    c,d=nk(kc),nk(kd).replace('KAMPUNGTENGAH','TENGAH')
    if (c,d) in KEY: return KEY[(c,d)]
    cc=difflib.get_close_matches(c,list(KC),n=1,cutoff=0.75)
    pools=[KC[cc[0]]] if cc else []
    pools.append({dd:i for (c2,dd),i in KEY.items()})
    for pool in pools:
        if d in pool: return pool[d]
        m=difflib.get_close_matches(d,list(pool),n=1,cutoff=0.82)
        if m: return pool[m[0]]
    miss[(kc,kd)]+=1;return None
# religion x sex, Dukcapil register (semester data), 2023-2025
REL={'ISLAM':'isl','KRISTEN':'prot','KATHOLIK':'cath','HINDU':'hin','BUDHA':'bud','KHONGHUCU':'khc','KEPERCAYAAN':'kep'}
rel=collections.defaultdict(lambda:collections.defaultdict(float));sex=collections.defaultdict(lambda:collections.defaultdict(float))
for r in json.load(open(DL+'data-jumlah-penduduk-provinsi-dki-jakarta-berdasarkan-agama.json')):
    i=find(r['kecamatan'],r['kelurahan'])
    if i is None: continue
    y=r['periode_data'];n=float(r['jumlah'] or 0)
    rel[(i,y)][REL[r['agama']]]+=n
    sex[(i,y)]['f' if r['jenis_kelamin'].startswith('PEREMPUAN') else 'm']+=n
# education 2019 (Dukcapil)
edu=collections.defaultdict(lambda:collections.defaultdict(float))
for r in json.load(open(DL+'data-jumlah-penduduk-provinsi-dki-jakarta-berdasarkan-pendidikan-per-kelurahan.json')):
    if r['tahun']!='2019': continue
    i=find(r['nama_kecamatan'],r['nama_kelurahan'])
    if i is None: continue
    edu[i][r['pendidikan']]+=float(r['jumlah'] or 0)
# slum RWs 2023 (Dinas Perumahan Rakyat dan Kawasan Permukiman)
kum=collections.defaultdict(lambda:[0,0,0,0])
for r in json.load(open(DL+'data-rw-kumuh-di-wilayah-provinsi-dki-jakarta.json')):
    i=find(r['kecamatan'],r['kelurahan'])
    if i is None: continue
    for j,k in enumerate(('klasifikasi_berat','klasifikasi_sedang','klasifikasi_ringan','klasifikasi_sangat_ringan')): kum[i][j]+=int(r[k] or 0)
# RW counts from the RW boundary layer
rwn=collections.Counter()
for f in json.load(open(DL+'rw.geojson'))['features']:
    p=f['properties'];i=KEY.get((nk(p['WADMKC']),nk(p['WADMKD'])))
    if i is None: i=find(p['WADMKC'],p['WADMKD'])
    if i is not None: rwn[i]+=1
print('unmatched names',sum(miss.values()),list(miss.items())[:12])
feats=[]
LOW=('TIDAK/BELUM SEKOLAH','BELUM TAMAT SD/SEDERAJAT','TAMAT SD/SEDERAJAT')
HIGH=('DIPLOMA I/II','AKADEMI/DIPLOMA III/S. MUDA','DIPLOMA IV/STRATA I','STRATA II','STRATA III')
for i,f in enumerate(kel):
    p=f['properties'];g=shape(f['geometry'])
    km2=(p['LUASWH'] or 0)/100 if p['LUASWH'] else None   # LUASWH is hectares
    r25=rel.get((i,'2025'),{});r24=rel.get((i,'2024'),{});r23=rel.get((i,'2023'),{})
    pop=sum(r25.values()) or None;p24=sum(r24.values()) or None;p23=sum(r23.values()) or None
    m={}
    def put(k,v): m[k]=[None if v is None else round(v,2),None,True]
    put('pop',pop);put('pop24',p24);put('pop23',p23)
    put('chg',100*(pop-p24)/p24 if pop and p24 and p24>=1000 else None)
    if pop:
        for k in ('isl','prot','cath','hin','bud','khc','kep'): put(k,100*r25.get(k,0)/pop)
        put('chr',100*(r25.get('prot',0)+r25.get('cath',0))/pop)
        put('nchr',(r25.get('prot',0)+r25.get('cath',0)))
        s=sex[(i,'2025')];put('sexr',100*s['m']/s['f'] if s['f'] else None)
    else:
        for k in ('isl','prot','cath','hin','bud','khc','kep','chr','nchr','sexr'): put(k,None)
    put('dens',pop/km2 if pop and km2 else None)
    e=edu.get(i);te=sum(e.values()) if e else 0
    put('elow',100*sum(e.get(k,0) for k in LOW)/te if te else None)
    put('ehigh',100*sum(e.get(k,0) for k in HIGH)/te if te else None)
    k=kum.get(i,[0,0,0,0]);nrw=rwn.get(i,0)
    put('rw',nrw);put('kumn',sum(k));put('kum',100*sum(k)/nrw if nrw else None);put('kumb',k[0]+k[1])
    c=g.representative_point()
    feats.append({'type':'Feature','properties':{'id':p['KDEPUM'],'n':p['WADMKD'],'b':p['WADMKC'],'r':p['WADMKK'].replace('Kota Adm. ','').replace('Kab. Adm. ','').replace('Kab. ',''),'res':bool(pop and pop>=1000),'m':m,'c':[round(c.y,5),round(c.x,5)],'km2':km2},'geometry':f['geometry']})
json.dump({'type':'FeatureCollection','features':feats},open(W+'areas.json','w'))
tot=sum(f['properties']['m']['pop'][0] or 0 for f in feats)
chr_=sum(f['properties']['m']['nchr'][0] or 0 for f in feats)
print('kelurahan',len(feats),'with pop',sum(1 for f in feats if f['properties']['m']['pop'][0]),'residents 2025',int(tot),'Christian %',round(100*chr_/tot,2))
print('kumuh RWs',sum(f['properties']['m']['kumn'][0] for f in feats),'RWs',sum(rwn.values()))
