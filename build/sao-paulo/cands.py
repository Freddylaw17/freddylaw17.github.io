# CNEFE 2022 religious establishments + Overture places (2026-12-16) inside the municipality of São Paulo.
import duckdb,json,pickle,csv,re,sys,collections
sys.path.insert(0,'/tmp/sp/build');from classify import classify,norm
import geopandas as gpd
from shapely.geometry import Point
from shapely.prepared import prep
D=gpd.read_file('raw/SP_distritos.gpkg');D=D[D.CD_MUN=='3550308']
city=prep(D.union_all().buffer(0.0003))
# CNEFE
R=list(csv.DictReader(open('raw/cnefe_relig.csv')))
cn=[]
for r in R:
    k=classify(r['DSC_ESTABELECIMENTO'])
    num=r['NUM_ENDERECO'];num='' if num in ('0','') else num
    street=' '.join(x for x in [r['NOM_TIPO_SEGLOGR'],r['NOM_TITULO_SEGLOGR'],r['NOM_SEGLOGR']] if x)
    cn.append(dict(src='cnefe',id=r['COD_UNICO_ENDERECO'],desc=r['DSC_ESTABELECIMENTO'],k=k,la=float(r['LATITUDE']),lo=float(r['LONGITUDE']),geo=r['NV_GEO_COORD'],
      street=street,num=num,mod=r['DSC_MODIFICADOR'],cep=r['CEP'],bairro=r['DSC_LOCALIDADE'],dist=r['COD_DISTRITO'],setor=r['COD_SETOR']))
# Overture
c=duckdb.connect()
rows=c.execute("""select id,name,common,cat,basic_category,confidence,websites,addresses,lo,la,operating_status,ds from 'raw/ov_sp.parquet'
 where basic_category in ('christian_place_of_worship','religious_organization','place_of_worship','religious_school','church_cathedral')
 or cat ilike '%church%' or cat ilike '%religious%' or cat ilike '%worship%'
 or regexp_matches(lower(coalesce(name,'')),'igreja|church|par[oó]quia|capela|catedral|bas[ií]lica|santu[aá]rio|assembl[eé]ia de deus|congrega[cç][aã]o crist|minist[eé]rio|comunidade evang|batista|presbiterian|metodista|luterana|adventista|pentecost|evang[eé]lic')""").fetchall()
ov=[]
for id_,nm,com,cat,bc,conf,web,adr,lo,la,ops,ds in rows:
    if not nm or ops in ('permanently_closed','closed','temporarily_closed'): continue
    if not city.contains(Point(lo,la)): continue
    ov.append(dict(src='ov',id=id_,name=nm.strip(),k=classify(nm),cat=cat,bc=bc,conf=conf or 0,w=(web or [None])[0],a=(adr[0]['freeform'] if adr else '') or '',pc=(adr[0]['postcode'] if adr else '') or '',la=la,lo=lo,ds=ds))
pickle.dump(dict(cn=cn,ov=ov),open('work/cands.pkl','wb'))
print(len(cn),len(ov))
print(collections.Counter(x['k'] for x in ov).most_common())
print(collections.Counter(x['bc'] for x in ov).most_common(12))
print(collections.Counter(tuple(x['ds']) for x in ov).most_common(8))
