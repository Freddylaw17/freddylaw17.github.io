# City of Toronto: 158 neighbourhoods (2022 model), 2021 Census neighbourhood profiles, former-city districts, pipeline growth.
import geopandas as gpd,openpyxl,json,re,numpy as np,csv
R='/tmp/tor/raw/';W='/tmp/tor/work/'
nb=gpd.read_file(R+'nbhd.geojson').to_crs(2952)
fm=gpd.read_file(R+'former.geojson').to_crs(2952)
ov=gpd.overlay(nb[['AREA_LONG_CODE','geometry']],fm[['AREA_NAME','geometry']],how='intersection',keep_geom_type=True)
ov['a']=ov.area;best=ov.sort_values('a').groupby('AREA_LONG_CODE').tail(1).set_index('AREA_LONG_CODE')['AREA_NAME']
NICE={'TORONTO':'Old Toronto','EAST YORK':'East York','YORK':'York','NORTH YORK':'North York','ETOBICOKE':'Etobicoke','SCARBOROUGH':'Scarborough'}
nb['dist']=nb.AREA_LONG_CODE.map(best).map(NICE)
rows=list(openpyxl.load_workbook(R+'prof.xlsx',read_only=True).worksheets[0].iter_rows(values_only=True))
num={int(v):j for j,v in enumerate(rows[1]) if j and v is not None}
lab=[str(r[0]) for r in rows]
def sec(head):
    i=next(k for k,t in enumerate(lab) if t.startswith(head));j=next(k for k in range(i+1,len(lab)) if lab[k].startswith('Total'))
    return i,j
def row(head,name,occ=0):
    i,j=sec(head);hits=[k for k in range(i,j) if lab[k].strip()==name]
    if not hits: raise SystemExit('missing %s / %s'%(head,name))
    return hits[occ]
REL='Total - Religion';LAN='Total - Language spoken most often at home';AGE='Total - Age groups'
I=dict(pop=sec(AGE)[0],u15=row(AGE,'0 to 14 years'),o65=row(AGE,'65 years and over'),
 relT=sec(REL)[0],chr=row(REL,'Christian'),cath=row(REL,'Catholic'),ang=row(REL,'Anglican'),orth=row(REL,'Christian Orthodox'),jw=row(REL,"Jehovah's Witness"),lds=row(REL,'Latter Day Saints'),
 pent=row(REL,'Pentecostal and other Charismatic'),bap=row(REL,'Baptist'),pres=row(REL,'Presbyterian'),unit=row(REL,'United Church'),cnos=row(REL,'Christian, n.o.s.'),
 norel=row(REL,'No religion and secular perspectives'),isl=row(REL,'Muslim'),hin=row(REL,'Hindu'),bud=row(REL,'Buddhist'),sik=row(REL,'Sikh'),jud=row(REL,'Jewish'),
 lanT=sec(LAN)[0],eng=row(LAN,'English'),fre=row(LAN,'French'),
 lim=next(k for k,t in enumerate(lab) if t.startswith('Prevalence of low income based on the Low-income measure, after tax (LIM-AT) (%)')),
 inc=row('Total - Income statistics for private households','Median total income of household in 2020 ($)'),
 hhT=sec('Total - Private households by tenure')[0],rent=row('Total - Private households by tenure','Renter'),
 subs=row('Total - Tenant households in non-farm','% of tenant households in subsidized housing'),tenT=sec('Total - Tenant households in non-farm')[0],
 dwT=sec('Total - Occupied private dwellings by structural type')[0],hi=row('Total - Occupied private dwellings by structural type','Apartment in a building that has five or more storeys'),
 sdet=row('Total - Occupied private dwellings by structural type','Single-detached house'),
 imm=row('Total - Immigrant status and period of immigration','Immigrants'),immT=sec('Total - Immigrant status and period of immigration')[0],
 rec=row('Total - Immigrant status and period of immigration','2016 to 2021'),
 vmT=sec('Total - Visible minority')[0],vm=row('Total - Visible minority','Total visible minority population'),blk=row('Total - Visible minority','Black'),
 indT=sec('Total - Indigenous identity')[0],ind=row('Total - Indigenous identity','Indigenous identity'))
LANGS=[('man','Mandarin'),('can','Yue (Cantonese)'),('tag','Tagalog (Pilipino, Filipino)'),('tam','Tamil'),('pun','Punjabi (Panjabi)'),('per','Persian languages'),('spa','Spanish'),('por','Portuguese'),('ita','Italian'),('kor','Korean'),('rus','Russian'),('urd','Urdu'),('ara','Arabic'),('ben','Bengali'),('guj','Gujarati'),('vie','Vietnamese'),('som','Somali'),('gre','Greek'),('pol','Polish'),('ukr','Ukrainian')]
for k,n in LANGS: I[k]=row(LAN,n)
print({k:lab[v][:40] for k,v in I.items()})
# pipeline units by address -> later geocoded in churches step; here only profile measures
F={}
for _,r in nb.iterrows():
    code=int(r.AREA_LONG_CODE);j=num[code];g=lambda k:rows[I[k]][j] or 0
    P=g('pop');RT=g('relT');LT=g('lanT');pc=lambda v,d:round(100*v/d,2) if d else None
    m=dict(pop=P,u15=pc(g('u15'),P),o65=pc(g('o65'),P),chr=pc(g('chr'),RT),cath=pc(g('cath'),RT),ang=pc(g('ang'),RT),orth=pc(g('orth'),RT),
      prot=pc(g('chr')-g('cath')-g('ang')-g('orth')-g('jw')-g('lds')-g('cnos'),RT),cnos=pc(g('cnos'),RT),pent=pc(g('pent'),RT),bap=pc(g('bap'),RT),pres=pc(g('pres'),RT),unit=pc(g('unit'),RT),
      norel=pc(g('norel'),RT),isl=pc(g('isl'),RT),hin=pc(g('hin'),RT),bud=pc(g('bud'),RT),sik=pc(g('sik'),RT),jud=pc(g('jud'),RT),
      olang=pc(LT-g('eng')-g('fre')-rows[I['lanT']+0][j]*0-(rows[row(LAN,'English and French')][j] or 0),LT),
      lim=g('lim'),inc=g('inc'),rent=pc(g('rent'),g('hhT')),soc=round(g('subs')*g('tenT')/g('hhT'),2) if g('hhT') else None,
      hi=pc(g('hi'),g('dwT')),sdet=pc(g('sdet'),g('dwT')),imm=pc(g('imm'),g('immT')),rec=pc(g('rec'),g('immT')),vm=pc(g('vm'),g('vmT')),blk=pc(g('blk'),g('vmT')),indg=pc(g('ind'),g('indT')))
    for k,_ in LANGS: m[k]=pc(g(k),LT)
    F[code]=m
nb['res']=[F[int(c)]['pop']>=1000 for c in nb.AREA_LONG_CODE]
geo=nb.to_crs(4326);geo['geometry']=geo.geometry.simplify(0.00012,preserve_topology=True)
out=[]
for _,r in geo.iterrows():
    c=int(r.AREA_LONG_CODE)
    out.append({'type':'Feature','properties':{'id':str(c),'n':r.AREA_NAME,'b':r.dist,'r':{'NIA':'Neighbourhood Improvement Area','EN':'Emerging Neighbourhood'}.get(r.CLASSIFICATION_CODE,''),'res':bool(r.res),'m0':F[c]},
      'geometry':json.loads(gpd.GeoSeries([r.geometry]).to_json())['features'][0]['geometry']})
json.dump({'type':'FeatureCollection','features':out},open(W+'areas.json','w'))
f4=fm.to_crs(4326);f4['geometry']=f4.geometry.simplify(0.0003,preserve_topology=True)
bo=[{'type':'Feature','properties':{'n':NICE[n],'c':[round(g.representative_point().y,4),round(g.representative_point().x,4)]},'geometry':json.loads(gpd.GeoSeries([g]).to_json())['features'][0]['geometry']} for n,g in zip(f4.AREA_NAME,f4.geometry)]
json.dump(bo,open(W+'boro.json','w'))
print(len(out),'res',int(nb.res.sum()),'pop',sum(F[c]['pop'] for c in F),nb.groupby('dist').size().to_dict())
print('city Christian %',round(100*sum(F[c]['chr']*F[c]['pop'] for c in F)/sum(F[c]['pop'] for c in F)/100,1))
