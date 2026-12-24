# County Dublin: 322 CSO electoral divisions (2022 boundaries, generalised 20 m) with Census 2022 SAPS measures,
# 2016->2022 growth from small areas, Christian share estimated from the detailed religion table by local authority (F5051).
import json,csv,re,collections
R='/tmp/dub/raw/';W='/tmp/dub/work/'
ED=json.load(open(R+'ed.geojson'))
S={x['GUID']:x for x in csv.DictReader(open(R+'SAPS_2022_CSOED3270923.csv',encoding='latin-1'))}
LA={'DUBLIN CITY':'Dublin City','DUN LAOGHAIRE/RATHDOWN':'Dún Laoghaire–Rathdown','FINGAL':'Fingal','SOUTH DUBLIN':'South Dublin'}
# --- detailed religion by LA (2022): share of "other religion" that is Christian
F=json.load(open(R+'F5051.json'));dims=F['id'];sz=F['size'];val=F['value']
cat={k:list(v['category']['index']) if isinstance(v['category']['index'],list) else sorted(v['category']['index'],key=v['category']['index'].get) for k,v in F['dimension'].items()}
lab={k:v['category']['label'] for k,v in F['dimension'].items()}
def get(**sel):
    idx=0
    for d,n in zip(dims,sz):
        i=cat[d].index(sel[d]) if d in sel else 0
        idx=idx*n+i
    return val[idx] if isinstance(val,list) else val.get(str(idx))
rel={lab['C02712V03280'][c]:c for c in cat['C02712V03280']};cty={lab['C04104V04868'][c]:c for c in cat['C04104V04868']}
yr=[c for c in cat['TLIST(A1)'] if lab['TLIST(A1)'][c]=='2022'][0];both=cat['C02199V02655'][0]
XN=['Church of Ireland, England, Anglican, Episcopalian','Orthodox (Greek, Coptic, Russian)','Christian (Not Specified)','Presbyterian','Apostolic or Pentecostal','Evangelical','Methodist, Wesleyan','Lutheran','Protestant','Baptist','Born Again Christian']
NONX=['Islam','Hindu','Buddhist',"Jehovah's Witness",'Spiritualist','Pagan, Pantheist','Other stated religion (nec)']
LAREL={}
for la,cn in [('Dublin City','Dublin City'),('Dún Laoghaire–Rathdown','Dún Laoghaire-Rathdown'),('Fingal','Fingal'),('South Dublin','South Dublin')]:
    g=lambda r:get(**{'TLIST(A1)':yr,'C02199V02655':both,'C02712V03280':rel[r],'C04104V04868':cty[cn]})
    x={r:g(r) for r in rel}
    LAREL[la]=x
    other=sum(x[r] for r in XN+NONX)
    print(la,'all',x['All religions'],'RC',x['Roman Catholic'],'lapsed',x['Lapsed (Roman) Catholic'],'other(x+nonx)',other,'Christian share of other %.3f'%(sum(x[r] for r in XN)/other))
# --- 2016 small-area population to 2022 EDs
P16={x['GEOGID'].replace('SA2017_',''):int(x['T1_1AGETT']) for x in csv.DictReader(open(R+'SAPS2016_SA2017.csv',encoding='latin-1'))}
SA=json.load(open(R+'sa.geojson'))['features'];codes=collections.defaultdict(set)
for f in SA:
    p=f['properties']
    codes[p['ED_GUID']].add(str(p['SA_PUB2016']))
used=collections.Counter(c for v in codes.values() for c in v)
missing=[c for v in codes.values() for c in v if c not in P16];print('2016 codes missing',len(missing),missing[:5])
def n(x,k): return float(S[x][k] or 0)
def pct(a,b): return round(100*a/b,2) if b else None
feats=[];chk=collections.Counter()
for f in ED['features']:
    p=f['properties'];g=p['ED_GUID'];x=S[g];la=LA[p['COUNTY_ENGLISH']];L=LAREL[la]
    pop=n(g,'T1_1AGETT')
    ca,orr,nr,ns,rt=[n(g,'T2_4'+k) for k in ('CA','OR','NR','NS','T')]
    oth_tot=sum(L[r] for r in XN+NONX);xs=sum(L[r] for r in XN)/oth_tot
    stated=rt-ns
    m=dict(pop=pop,
      u15=pct(sum(n(g,'T1_1AGE%dT'%a) for a in range(15)),pop),o65=pct(sum(n(g,k) for k in ['T1_1AGE65_69T','T1_1AGE70_74T','T1_1AGE75_79T','T1_1AGE80_84T','T1_1AGEGE_85T']),pop),
      cath=pct(ca,rt),othr=pct(orr,rt),norel=pct(nr,rt),nsrel=pct(ns,rt),
      chr=pct(ca+orr*xs,rt),
      bornab=pct(n(g,'T2_1TBP')-n(g,'T2_1IEBP'),n(g,'T2_1TBP')),
      bpl=pct(n(g,'T2_1PLBP'),n(g,'T2_1TBP')),bin_=pct(n(g,'T2_1INBP'),n(g,'T2_1TBP')),buk=pct(n(g,'T2_1UKBP'),n(g,'T2_1TBP')),beu=pct(n(g,'T2_1EUBP'),n(g,'T2_1TBP')),brw=pct(n(g,'T2_1RWBP'),n(g,'T2_1TBP')),
      noncit=pct(n(g,'T2_1TC')-n(g,'T2_1IEC')-n(g,'T2_1NSC'),n(g,'T2_1TC')),
      ow=pct(n(g,'T2_2OW'),n(g,'T2_2T')),blk=pct(n(g,'T2_2BBI'),n(g,'T2_2T')),asn=pct(n(g,'T2_2AAI'),n(g,'T2_2T')),trav=pct(n(g,'T2_2WIT'),n(g,'T2_2T')),
      flang=pct(n(g,'T2_5T'),pop),lpl=pct(n(g,'T2_5PL'),pop),lfr=pct(n(g,'T2_5FR'),pop),les=pct(n(g,'T2_5ES'),pop),
      engpoor=pct(n(g,'T2_6NW')+n(g,'T2_6NAA'),pop),
      irdaily=pct(n(g,'T3_2DIDOT')+n(g,'T3_2DOEST'),n(g,'T3_1T')),
      unemp=pct(n(g,'T8_1_LFFJT')+n(g,'T8_1_STUT')+n(g,'T8_1_LTUT'),n(g,'T8_1_WT')+n(g,'T8_1_LFFJT')+n(g,'T8_1_STUT')+n(g,'T8_1_LTUT')),
      soc=pct(n(g,'T6_3_RLAH')+n(g,'T6_3_RVCHBH'),n(g,'T6_3_TH')-n(g,'T6_3_NSH')),
      prent=pct(n(g,'T6_3_RPLH'),n(g,'T6_3_TH')-n(g,'T6_3_NSH')),
      low=pct(n(g,'T9_1_SST')+n(g,'T9_1_UST'),n(g,'T9_1_TT')-n(g,'T9_1_OTHGEUT')),
      noterl=pct(n(g,'T10_4_NFT')+n(g,'T10_4_PT')+n(g,'T10_4_LST'),n(g,'T10_4_TT')-n(g,'T10_4_NST')),
      opar=pct(n(g,'T5_1OPFC_H')+n(g,'T5_1OPMC_H')+n(g,'T5_1OPFCO_H')+n(g,'T5_1OPMCO_H'),n(g,'T5_1T_H')),
      flat=pct(n(g,'T6_1_FA_H')+n(g,'T6_1_BS_H'),n(g,'T6_1_TH')),
      new16=pct(n(g,'T6_2_16LH'),n(g,'T6_2_TH')-n(g,'T6_2_NSH')),
      vac=pct(float(S[g].get('T6_8_VH') or 0),float(S[g].get('T6_8_TH') or 0)) if 'T6_8_VH' in x else None)
    p16=sum(P16.get(c,0) for c in codes[g]);
    if any(used[c]>1 for c in codes[g]): chk['shared 2016 SA']+=1
    m['p16']=p16;m['grow']=round(100*(pop-p16)/p16,2) if p16 else None
    m['dens']=None
    nm=p['ED_ENGLISH'].title().replace("'S","'s")
    nm=re.sub(r'\bA\b','A',nm)
    feats.append(dict(type='Feature',properties=dict(id=p['ED_ID_STR'],guid=g,n=nm,b=la,r=p['CSO_LEA'].title(),res=pop>=1000,m0=m),geometry=f['geometry']))
print(chk,len(feats),'pop',sum(f['properties']['m0']['pop'] for f in feats),'2016',sum(f['properties']['m0']['p16'] for f in feats),'<1000',sum(1 for f in feats if not f['properties']['res']))
json.dump(dict(type='FeatureCollection',features=feats),open(W+'areas.json','w'),ensure_ascii=False)
