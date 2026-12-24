# Read each independent church's own website and look for a stated denomination or network.
import re,sys,os,json,collections,html as H
sys.path.insert(0,'/tmp/li/build')
from churches import norm
D='/tmp/li/raw/web/'
P=[('ASAMBLEAS? DE DIOS','T','Assemblies of God of Peru'),('CUADRANGULAR','T','Foursquare Church (Iglesia del Evangelio Cuadrangular)'),('MOVIMIENTO MISIONERO MUNDIAL','T','Movimiento Misionero Mundial'),('IGLESIA DE DIOS DE LA PROFECIA','T','Church of God of Prophecy'),('IGLESIA DE DIOS DEL PERU','T','Church of God (Cleveland) in Peru'),('PENTECOSTES DEL PERU','T','Iglesia Cristiana Pentecostés del Perú'),('MISION CARISMATICA INTERNACIONAL','T','International Charismatic Mission (MCI)'),('VISION G ?12|\bG12\b','T','G12 network (MCI vision)'),('AGUA VIVA','T','Comunidad Cristiana Agua Viva'),('CAMINO DE VIDA','T','Camino de Vida'),
 ('ALIANZA CRISTIANA Y MISIONERA','V','Christian and Missionary Alliance (IACYM)'),('IGLESIA EVANGELICA PERUANA','V','Iglesia Evangélica Peruana (IEP)'),('CONVENCION EVANGELICA BAUTISTA','B','Evangelical Baptist Convention of Peru'),('BAUTISTA','B','Baptist (convention not stated)'),('NAZARENO','E','Church of the Nazarene'),('METODISTA','E','Methodist Church of Peru (IEMP)'),('PRESBITERIANA','P','Presbyterian Church'),('LUTERANA','P','Lutheran Church in Peru'),('REFORMADA','P','Reformed church'),('ANGLICAN|EPISCOPAL','E','Anglican Church of Peru'),('ADVENTISTA','A','Seventh-day Adventist Church'),('CONCILIO NACIONAL EVANGELICO|\bCONEP\b','V','Evangelical (CONEP member)'),('UNION DE IGLESIAS EVANGELICAS|\bUNICEP\b','V','Evangelical (UNICEP member)'),('UNICITARI|BAUTISMO EN EL NOMBRE DE JESUS|BAUTIZADOS EN EL NOMBRE DE JESUS|SOCIEDAD MISIONERA MUNDIAL|AHNSAHNGHONG','X','oneness or non-mainstream')]
res={}
for line in open(D+'map.txt'):
    h,u=line.split(None,1); u=u.strip(); f=D+h+'.html'
    if not os.path.exists(f): continue
    s=open(f,errors='ignore').read()
    t=norm(H.unescape(re.sub(r'<script.*?</script>|<style.*?</style>','',s,flags=re.S|re.I)))
    t=re.sub(r'<[^>]+>',' ',t)
    hits=[(len(re.findall(rx,t)),f,n) for rx,f,n in P if re.search(rx,t)]
    hits=[x for x in hits if x[0]>=2 or x[2]=='oneness']
    if hits: res[u]=sorted(hits,reverse=True)
json.dump(res,open('/tmp/li/work/webden.json','w'),ensure_ascii=False,indent=0)
for u,h in res.items(): print(u,h[:3])
