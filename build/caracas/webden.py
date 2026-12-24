# Read each independent church's own website and look for a stated denomination or network.
import re,sys,os,json,collections,html as H
sys.path.insert(0,'/tmp/ca/build')
from churches import norm
D='/tmp/ca/raw/web/'
P=[('CONVENCION NACIONAL BAUTISTA','B','National Baptist Convention of Venezuela'),('UNION EVANGELICA PENTECOSTAL','T','Unión Evangélica Pentecostal Venezolana (UEPV)'),('ASAMBLEAS? DE DIOS','T','Assemblies of God of Venezuela'),('PENTECOSTAL UNIDA','X','oneness or non-mainstream'),('ASAMBLEAS? DE DIOS','T','Assemblies of God of Venezuela'),('CUADRANGULAR','T','Foursquare Church (Iglesia del Evangelio Cuadrangular)'),('MOVIMIENTO MISIONERO MUNDIAL','T','Movimiento Misionero Mundial'),('IGLESIA DE DIOS DE LA PROFECIA','T','Church of God of Prophecy'),('IGLESIA DE DIOS (DE )?VENEZUELA','T','Church of God (Cleveland) in Venezuela'),('MISION CARISMATICA INTERNACIONAL','T','International Charismatic Mission (MCI)'),('VISION G ?12|\bG12\b','T','G12 network (MCI vision)'),('AGUA VIVA','T','Comunidad Cristiana Agua Viva'),('CAMINO DE VIDA','T','Camino de Vida'),
 ('ALIANZA CRISTIANA Y MISIONERA','V','Christian and Missionary Alliance of Venezuela (ACyMV)'),('BAUTISTA','B','Baptist (convention not stated)'),('NAZARENO','E','Church of the Nazarene'),('METODISTA','E','Methodist church'),('PRESBITERIANA','P','Presbyterian Church of Venezuela'),('LUTERANA','P','Evangelical Lutheran Church in Venezuela'),('REFORMADA','P','Reformed church'),('ANGLICAN|EPISCOPAL','E','Anglican Diocese of Venezuela (Episcopal Church)'),('ADVENTISTA','A','Seventh-day Adventist Church'),('CONSEJO EVANGELICO DE VENEZUELA|\bCEV\b','V','Evangelical (Consejo Evangélico de Venezuela member)'),('UNICITARI|BAUTISMO EN EL NOMBRE DE JESUS|BAUTIZADOS EN EL NOMBRE DE JESUS|SOCIEDAD MISIONERA MUNDIAL|AHNSAHNGHONG','X','oneness or non-mainstream')]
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
json.dump(res,open('/tmp/ca/work/webden.json','w'),ensure_ascii=False,indent=0)
for u,h in res.items(): print(u,h[:3])
