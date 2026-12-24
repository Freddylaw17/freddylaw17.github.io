# Final church records for the map.
import pickle,sys,re,collections,json,math
sys.path.insert(0,'/tmp/sp/build');from classify import norm
import geopandas as gpd
from shapely.geometry import Point
F=pickle.load(open('work/final.pkl','rb'))
Dg=gpd.read_file('raw/SP_distritos.gpkg');Dg=Dg[Dg.CD_MUN=='3550308'].reset_index(drop=True)
from shapely import STRtree
tree=STRtree(list(Dg.geometry))
def dist_of(la,lo):
    p=Point(lo,la);h=tree.query(p,predicate='within')
    if len(h): return Dg.CD_DIST[h[0]]
    j=tree.nearest(p);return Dg.CD_DIST[j]
NET=[('G',r'BELEM','Ministry of Belém'),('G',r'MADUREIRA','Madureira'),('G',r'\bBRAS\b|ADBRAS|A ?D BRAS','Ministry of Brás'),('G',r'PERUS','Ministry of Perus'),('G',r'IPIRANGA','Ministry of Ipiranga'),('G',r'VITORIA EM CRISTO|ADVEC','Vitória em Cristo (ADVEC)'),('G',r'\bADSA\b|SANTO AMARO','Ministry of Santo Amaro'),('G',r'\bADCEM|CEM\b','ADCEM'),('G',r'PAULISTANA','Paulistana'),('G',r'AGAPE','Ágape'),('G',r'FERREIRA','Ministry of Ferreira'),
 ('N',r'UNIVERSAL DO REINO|\bUNIVERSAL\b|TEMPLO DE SALOMAO|IURD','Universal Church of the Kingdom of God'),('N',r'INTERNACIONAL DA GRACA|IGREJA DA GRACA|GRACA DE DEUS|R ?R ?SOARES','International Church of the Grace of God'),('N',r'MUNDIAL|PODER DE DEUS','World Church of the Power of God'),('N',r'RENASCER','Renascer em Cristo'),('N',r'SARA NOSSA TERRA|\bSARA\b','Sara Nossa Terra'),('N',r'BOLA DE NEVE','Bola de Neve'),('N',r'FONTE DA VIDA','Apostolic Church Fonte da Vida'),('N',r'PAZ E VIDA','Paz e Vida'),('N',r'VERBO DA VIDA','Verbo da Vida'),('N',r'VIDEIRA','Videira'),('N',r'LAGOINHA','Lagoinha'),('N',r'NOVA VIDA','Nova Vida'),('N',r'PLENITUDE DO TRONO','Plenitude do Trono de Deus'),('N',r'COMUNIDADE DA GRACA','Comunidade da Graça'),('N',r'CASA DO OLEIRO','Casa do Oleiro'),('N',r'ZOE\b','Zoe'),('N',r'HILLSONG','Hillsong'),
 ('T',r'QUADRANG','Foursquare Gospel (Quadrangular)'),('T',r'DEUS E AMOR','Deus é Amor'),('T',r'BRASIL PARA CRISTO','O Brasil para Cristo'),('T',r'MARANATA','Christian Church Maranata'),('T',r'AVIVAMENTO BIBLICO','Avivamento Bíblico'),('T',r'CASA DA BENCAO|TABERNACULO EVANGELICO','Casa da Bênção'),('T',r'PROFECIA','Church of God of Prophecy'),('T',r'IGREJA DE DEUS NO BRASIL','Church of God in Brazil'),('T',r'SINOS DE BELEM','Sinos de Belém'),('T',r'DEUS E FIEL','Deus é Fiel'),('T',r'NOVO TEMPO','Novo Tempo'),
 ('B',r'CONVENCAO BATISTA BRASILEIRA|PRIMEIRA IGREJA BATISTA|\bPIB\b','First Baptist / Brazilian Baptist Convention'),('B',r'BATISTA NACIONAL','National Baptist Convention'),('B',r'RENOVADA','Renewed Baptist'),('B',r'INDEPENDENTE','Independent Baptist'),('B',r'REGULAR','Regular Baptist'),('B',r'BIBLICA','Bible Baptist'),('B',r'LAGOINHA','Lagoinha'),
 ('P',r'PRESBITERIANA DO BRASIL|\bIPB\b','Presbyterian Church of Brazil'),('P',r'PRESBITERIANA INDEPENDENTE|\bIPI\b','Independent Presbyterian Church'),('P',r'PRESBITERIANA RENOVADA|\bIPR\b','Renewed Presbyterian Church'),('P',r'CONSERVADORA','Conservative Presbyterian Church'),('P',r'CONGREGACIONAL','Congregational'),
 ('W',r'WESLEY','Wesleyan Methodist'),('W',r'METODISTA LIVRE','Free Methodist'),('W',r'NAZARENO','Church of the Nazarene'),('W',r'EXERCITO DE SALVACAO','Salvation Army'),('W',r'METODISTA','Methodist Church in Brazil'),
 ('D',r'PROMESSA','Adventist Church of Promise'),('D',r'SETIMO|7|ADVENTIST','Seventh-day Adventist'),
 ('L',r'CONFISSAO LUTERANA|IECLB','Evangelical Church of the Lutheran Confession in Brazil (IECLB)'),('L',r'IELB|LUTERANA DO BRASIL','Evangelical Lutheran Church of Brazil (IELB)'),
 ('E',r'.','Episcopal Anglican Church of Brazil'),('K',r'.','Christian Congregation in Brazil')]
NETR=[(k,re.compile(p),l) for k,p,l in NET]
def network(k,*names):
    t=' | '.join(norm(x) for x in names if x)
    for kk,r,l in NETR:
        if kk==k and r.search(t): return l
    return ''
SMALL=set('de da do das dos e em a o na no para com sem ou'.split())
def title(s):
    w=s.lower().split();o=[]
    for i,x in enumerate(w): o.append(x if (i and x in SMALL) else x[:1].upper()+x[1:])
    return ' '.join(o)
GENERIC=re.compile(r'^(IGREJA|IGREJA EVANGELICA|EVANGELICA|TEMPLO|IGREJA CRISTA|CASA DE ORACAO|IGREJA SEM NOME|IGREJA CATOLICA)$')
out=[]
for c in F['m']:
    k=c['k'];o=c.get('ov');s=c.get('osm')
    nm=''
    if s and s['name']: nm=s['name']
    elif o and (o['tk']>=1 or GENERIC.search(norm(c['desc'])) or o['k']==k) and o['conf']>=0.5: nm=o['name']
    if not nm: nm=title(c['desc'])
    addr=(title(c['st'])+(', '+c['num'] if c['num'] else '')).strip()
    ev='c'
    out.append(dict(n=nm.strip(),g=k,cen=title(c['desc']),a=addr,cep=c['cep'],la=round(c['la'],6),lo=round(c['lo'],6),geo=c['geo'],ti='c',
      w=(s and s['w']) or (o and o['w']) or '',ov=bool(o),osm=s['id'] if s else '',kby=c.get('kby') or ('ov' if (o and c['k0']!=k and c.get('kby') is None) else ''),k0=c['k0'],dist=c['dist'],na=c['n_addr']))
for s in F['osm_only']:
    k='I' if s['k']=='?' else s['k']
    out.append(dict(n=s['name'] or 'Church (no name on OpenStreetMap)',g=k,cen='',a='',cep='',la=round(s['la'],6),lo=round(s['lo'],6),geo='',ti='o',w=s['w'],ov=False,osm=s['id'],kby='',k0=k,dist=dist_of(s['la'],s['lo']),na=0))
for o in F['ov_only']:
    out.append(dict(n=o['name'],g=o['k'],cen='',a=re.sub(r'\s+',' ',o['a'] or '').strip(),cep=o['pc'],la=round(o['la'],6),lo=round(o['lo'],6),geo='',ti='v',w=o['w'] or '',ov=True,osm='',kby='',k0=o['k'],dist=dist_of(o['la'],o['lo']),na=0))
for c in out: c['net']=network(c['g'],c['n'],c['cen'])
print(len(out),collections.Counter(c['ti'] for c in out),collections.Counter(c['g'] for c in out).most_common())
print('with network',sum(1 for c in out if c['net']),collections.Counter((c['g'],c['net']) for c in out).most_common(25))
pickle.dump(out,open('work/sp_churches.pkl','wb'))
