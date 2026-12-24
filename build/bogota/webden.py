# Read each independent church's own website and look for a stated denomination or network.
import re,sys,os,json,collections,html as H
sys.path.insert(0,'/tmp/bo/build')
from churches import norm
D='/tmp/bo/raw/web/'
P=[('ASAMBLEAS? DE DIOS','T','Assemblies of God of Colombia'),('CUADRANGULAR','T','Foursquare Church (Iglesia Cuadrangular)'),('IGLESIA DE DIOS PENTECOSTAL','T','Pentecostal Church of God'),('MISION CARISMATICA INTERNACIONAL','T','International Charismatic Mission (MCI)'),('VISION G ?12|\\bG12\\b','T','G12 network (MCI vision)'),('CRUZADA CRISTIANA','T','Iglesia Cruzada Cristiana'),('MOVIMIENTO MISIONERO MUNDIAL','T','Movimiento Misionero Mundial'),('CENTRO MISIONERO BETHESDA','T','Centro Misionero Bethesda'),('MANANTIAL DE VIDA ETERNA','T','Manantial de Vida Eterna'),('LUGAR DE SU PRESENCIA','T','El Lugar de Su Presencia'),('CASA SOBRE LA ROCA','T','Casa sobre la Roca'),('CENTRO MUNDIAL DE AVIVAMIENTO','T','Centro Mundial de Avivamiento'),('MISION PAZ A LAS NACIONES','T','Misión Paz a las Naciones'),('CONFRATERNIDAD CRISTIANA','T','Confraternidad Cristiana'),('IGLESIA DE DIOS DE LA PROFECIA','T','Church of God of Prophecy'),
   ('ALIANZA CRISTIANA Y MISIONERA','V','Christian and Missionary Alliance'),('INTERAMERICANA','V','Interamerican Evangelical Church (OMS)'),('MENONITA','V','Mennonite Church of Colombia'),('HERMANOS MENONITAS','V','Mennonite Brethren Church of Colombia'),('CONVENCION BAUTISTA','B','Colombian Baptist Convention'),('BAUTISTA','B','Baptist (convention not stated)'),('WESLEYANA','E','Wesleyan Church of Colombia'),('NAZARENO','E','Church of the Nazarene'),('METODISTA','E','Methodist Church of Colombia'),('PRESBITERIANA','P','Presbyterian Church of Colombia'),('LUTERANA','P','Lutheran Church'),('REFORMADA','P','Reformed church'),('ANGLICANA|EPISCOPAL','E','Anglican Episcopal Church of Colombia'),('ADVENTISTA','A','Seventh-day Adventist Church'),('CONSEJO EVANGELICO DE COLOMBIA|CEDECOL','V','Evangelical (CEDECOL member)'),('UNICITARI|BAUTISMO EN EL NOMBRE DE JESUS|BAUTIZADOS EN EL NOMBRE DE JESUS','X','oneness')]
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
json.dump(res,open('/tmp/bo/work/webden.json','w'),ensure_ascii=False,indent=0)
for u,h in res.items(): print(u,h[:3])
