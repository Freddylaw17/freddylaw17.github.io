# Final Havana church records: names, dedupe of listing duplicates, Catholic jurisdiction, area, sources.
import pickle,re,collections,sys
sys.path.insert(0,'/tmp/hv/build')
from churches import *
from shapely.geometry import Point
from shapely.strtree import STRtree
W='/tmp/hv/work/'
M=pickle.load(open(W+'merged.pkl','rb')); A=pickle.load(open(W+'areas.pkl','rb')); areas=A['areas']
polys=[a['geom'] for a in areas]; T=STRtree(polys); DP=[d['g'] for d in A['dist']]; TD=STRtree(DP)
def which(la,lo):
    p=Point(lo,la)
    for i in T.query(p):
        if polys[i].contains(p): return i
    return None
def dist_of(la,lo):
    p=Point(lo,la)
    for i in TD.query(p):
        if DP[i].contains(p): return A['dist'][i]
    return A['dist'][int(TD.nearest(p))]
REN={'Catedral Espiscopal':'Catedral Episcopal de la Santísima Trinidad','San Migel del Padrón':'Iglesia de San Miguel del Padrón','Necrópolis Cristóbal Colón':'Capilla Central de la Necrópolis de Colón',
 'JNI Local de el Templo Nazareno Vida Nueva -La Lira':'Templo Nazareno Vida Nueva (La Lira)','Sinaí Iglesia Bautista Pagina Oficial':'Iglesia Bautista Sinaí','Iglesia Bautista •• El Buen Samaritano ••':'Iglesia Bautista El Buen Samaritano',
 'Iglesia Bautista Nueva Jerusalen Habana CUBA':'Iglesia Bautista Nueva Jerusalén','Iglesia Metodista  "Manantial De VIDA".':'Iglesia Metodista Manantial de Vida','La Catedral Episcopal de la Santisima Trinidad, Havana, Cuba':'Catedral Episcopal de la Santísima Trinidad',
 'Iglesia Bautista “Nueva Jerusalén” Los pinos.':'Iglesia Bautista Nueva Jerusalén (Los Pinos)','VIB "VillaNueva Iglesia Bautista"':'Iglesia Bautista Villanueva','VIB "Villanueva Iglesia Bautista"':'Iglesia Bautista Villanueva','Iglesia Delasmercedes':'Iglesia de las Mercedes',
 'Iglesia Bautista de Almendares - IBA':'Iglesia Bautista de Almendares','Iglesia Adventista del 7mo día de Playa':'Iglesia Adventista del Séptimo Día de Playa','Iglesia Adventista Del Séptimo Día':'Iglesia Adventista del Séptimo Día',
 'Храм Казанской иконы Божией Матери/Our Lady of Kazan Orthodox Cathedral':'Catedral Ortodoxa Nuestra Señora de Kazán','Iglesia de Dios-Templo Avivamiento-Cuba':'Iglesia de Dios Templo Avivamiento','Iglesia de Dios del Evangelio Completo- Templo Avivamiento':'Iglesia de Dios Templo Avivamiento',
 'Iglesia Cristiana Pentecostal de Cuba, Templo Monte Carmelo':'Iglesia Cristiana Pentecostal de Cuba, Templo Monte Carmelo','Iglesia de la Biblia Abierta en cuba Belen':'Iglesia de la Biblia Abierta Belén','Iglesia: Manantial de Vida. Asamblea de Dios':'Iglesia Asambleas de Dios Manantial de Vida',
 "IEP de Cuba 'Asambleas de Dios' \"Templo Salvación\"":'Iglesia Evangélica Pentecostal Asambleas de Dios, Templo Salvación','Iglesia Evangélica Pentecostal. Templo: Fuente de Vida':'Iglesia Evangélica Pentecostal Fuente de Vida','Iglesia Evangélica pentecostal: Aposento Alto':'Iglesia Evangélica Pentecostal Aposento Alto',
 'Iglesia de Dios-Lugar de Reunión':'Iglesia de Dios Lugar de Reunión','Iglesia de Dios - Pentecostal Santa Fe':'Iglesia de Dios Pentecostal Santa Fe','Primera Iglesia Bautista Alamar de Galilea':'Primera Iglesia Bautista de Alamar Galilea','Iglesia LEC Cerro':'Iglesia de la Liga Evangélica (Cerro)',
 'Iglesia Bautista M. N. McCall IBSS':'Iglesia Bautista M. N. McCall','Iglesia Católica luz y esperanza':'Iglesia Católica Luz y Esperanza','Iglesia Metodista Del Vedado 25 Y K':'Iglesia Metodista del Vedado','Iglesia metodista Deleite de Jehová':'Iglesia Metodista Deleite de Jehová','Iglesia metodista de la Güinera':'Iglesia Metodista de La Güinera',
 'Iglesia adventista de Párraga':'Iglesia Adventista de Párraga','Iglesia Santa Maria del Rosario':'Iglesia Santa María del Rosario','Iglesia Santo Angel Custodio':'Iglesia del Santo Ángel Custodio','Iglesia del Santo Angel Custodio':'Iglesia del Santo Ángel Custodio','Primera Iglesia Evangelica Los Pinos Nuevos':'Primera Iglesia Evangélica Los Pinos Nuevos'}
cong=[]
for o in M['cong']:
    nm=o['name']
    if o['src']=='G' and o.get('en') and nm==o['en']: pass
    nm=REN.get(nm,nm).strip().strip('"')
    if nm in('Iglesia','Capilla'): nm='Catholic church (no name on OpenStreetMap)' if o['f']=='C' else nm
    if o['f']=='C' and nm=='Capilla': nm='Catholic chapel (no name on OpenStreetMap)'
    nm=re.sub(r'\s+',' ',nm)
    o['n']=nm; cong.append(o)
# a listing-only record (Overture) is dropped when a church of the same family with a similar name is within 1.5 km
STOP={'PARROQUIA','IGLESIA','TEMPLO','CAPILLA','DE','LA','EL','LOS','LAS','DEL','Y','EN','HABANA','CUBA','CATEDRAL','HAVANA','NUESTRA','SENORA'}
def toks(n): return {t for t in norm(n).split() if t not in STOP and len(t)>1}
def sim(a,b):
    A_,B_=toks(a),toks(b)
    return len(A_&B_)/min(len(A_),len(B_)) if A_ and B_ else (1 if norm(a)==norm(b) else 0)
drop=collections.Counter(); keep=[]
order=sorted(cong,key=lambda o:(set(o['srcs'])=={'V'},-len(o['srcs'])))
GEN={'BAUTISTA','METODISTA','ADVENTISTA','SEPTIMO','DIA','IGLESIA','PRIMERA','EPISCOPAL','NAZARENO','EVANGELICA','PENTECOSTAL','DIOS','CRISTIANA','SANTA','SAN','SANTO'}
def dtok(n): return {('MERCED' if t=='MERCEDES' else t) for t in toks(n)}-GEN
for o in order:
    if set(o['srcs'])=={'V'} and dtok(o['n']) and any(k['f']==o['f'] and any(dtok(o['n'])<=dtok(x) for x in [k['n']]+k['names']) for k in keep):
        drop['listing duplicate of a church already shown (same name elsewhere)']+=1; continue
    if set(o['srcs'])=={'V'} and any(k['f']==o['f'] and dist(k['la'],k['lo'],o['la'],o['lo'])<1500 and max(sim(x,o['n']) for x in [k['n']]+k['names'])>=0.5 for k in keep):
        drop['listing duplicate of a church already shown']+=1; continue
    keep.append(o)
cong=keep
out=[]
for o in cong:
    srcs=list(dict.fromkeys(o['srcs'])); la,lo=o['la'],o['lo']
    if 'G' in srcs and o.get('bla'): la,lo=o['bla'],o['blo']   # GCatholic point -> church building on OSM when matched
    d=dist_of(la,lo)
    f,dn=o['f'],o['d']; ds='n' if dn else ''
    if f=='C':
        if not dn: dn='Archdiocese of San Cristóbal de La Habana'; ds='a' if 'G' in srcs else 't'
    p='building' if ('O' in srcs or 'W' in srcs) else ('address' if 'G' in srcs else 'listing')
    ti='a' if 'G' in srcs else ('s' if ({'O','W'}&set(srcs)) else 'v')
    web=''
    for w in [o.get('web') or '']:
        if w and not re.search(r'youtube|instagram|facebook|twitter|linktr|wa\.me|whatsapp|t\.me|tiktok|google\.|canva|wikipedia|gmail|cubava|now\.site',w): web=w
    chap=1 if re.match(r'(CAPILLA|ERMITA|CATHOLIC CHAPEL)\b',norm(o['n'])) else 0
    out.append(dict(n=o['n'],g=f,dn=dn,ds=ds,a='',la=la,lo=lo,p=p,ti=ti,srcs=''.join(sorted(set(srcs),key='GWOV'.index)),ai=which(la,lo),dist=d['n'],mun=d['mun'],w=web,ch=chap,lt=langs(o['n']+' '+' '.join(o['names']))))
print(drop,len(out),collections.Counter(c['g'] for c in out),collections.Counter(c['ti'] for c in out),collections.Counter(c['p'] for c in out),'no hex',sum(c['ai'] is None for c in out))
print(collections.Counter(c['dn'] for c in out).most_common())
print(collections.Counter(c['dist'] for c in out).most_common())
pickle.dump(out,open(W+'cong.pkl','wb'))
