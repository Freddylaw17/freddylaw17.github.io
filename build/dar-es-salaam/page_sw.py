import re,json,sys
sys.path.insert(0,'/tmp/nb/build')
from sw_dict import SW
SITE='/home/user/site'
src=open(SITE+'/nairobi/index.html').read()
DD=json.load(open('/tmp/nb/out/D.json'));NN=len(DD['cong']);ND=sum(c['ti']=='d' for c in DD['cong']);NO=NN-ND
F=lambda n:f'{n:,}'
def rep(a,b,n=1):
    global src
    c=src.count(a); assert c==n,(c,a[:100]); src=src.replace(a,b)
U='https://churchmaps.org/nairobi/'
DESC=f"Ramani huria ya makanisa {F(NN)} jijini Nairobi kwa wadi, pamoja na wakazi wa sensa, utajiri linganishi, ukuaji na umbali wa kutembea hadi kanisa."
DESCL=f"Ramani huria ya makanisa {F(NN)} ya Kikristo katika Kaunti ya Jiji la Nairobi (wadi 85, maeneo bunge 17) kwa makanisa, madhehebu, vikundi vya misheni na watafiti wanaopanga wapi pa kuhudumu. Makanisa Katoliki ya Jimbo Kuu la Nairobi kutoka GCatholic.org, na makanisa ya Kianglikana, Kipresbiteri, Kipentekoste, Asilia ya Kiafrika, Kiadventista, Orthodox na mengine kutoka OpenStreetMap na Overture Maps, pamoja na wakazi, utajiri linganishi, ukuaji, umbali wa kutembea na Fahirisi ya Pengo la Uwepo wa Kanisa. Orodha yenye vyanzo na mapengo yaliyoelezwa."
hend=src.index('</script>',src.index('application/ld+json'))+9
H=src[:hend]
endesc=re.search(r'<meta name="description" content="([^"]+)">',H).group(1)
enlong=re.search(r'<meta property="og:description" content="([^"]+)">',H).group(1)
H=H.replace(enlong,DESCL).replace(endesc,DESC).replace('<html lang="en">','<html lang="sw">')
H=H.replace(f'<link rel="canonical" href="{U}">',f'<link rel="canonical" href="{U}sw/">')
T=f'Ramani ya makanisa ya Nairobi: makanisa {F(NN)} kwa wadi | Church Maps'
H=H.replace(f'<title>Nairobi church map: {F(NN)} churches by ward | Church Maps</title>',f'<title>{T}</title>')
OT=f'Ramani ya makanisa {F(NN)} jijini Nairobi, kwa wadi'
H=H.replace(f'content="Map of {F(NN)} churches in Nairobi, by ward"',f'content="{OT}"')
H=H.replace(f'<meta property="og:url" content="{U}">',f'<meta property="og:url" content="{U}sw/">').replace('content="en_KE"','content="sw_KE"')
ld=json.loads(H[H.index('{"@context"'):H.rindex('</script>')])
g=ld['@graph'];g[1].update({'@id':U+'sw/','url':U+'sw/','name':OT,'inLanguage':'sw'})
g[2].update({'name':'Makanisa na takwimu za Nairobi','url':U+'sw/','description':DESCL,'inLanguage':'sw'});g[2]['spatialCoverage']['name']='Kaunti ya Jiji la Nairobi, Kenya'
H=H[:H.index('{"@context"')]+json.dumps(ld,ensure_ascii=False)+'</script>'
assert 'Free map' not in H and 'Map of' not in H, 'head'
assert '<title>Ramani' in H
src=H+src[hend:]
i=src.index('function findings(){');j=src.index('/* ---------- views, panels, controls */')
FA=open('/tmp/nb/build/fa_sw.js').read()
src=src[:i]+'\0FA\0'+src[j:]
RT="const LOC='en-GB',LANG='sw';const TRSW={'Protestant and other':'Kiprotestanti na mengine','Catholic':'Katoliki','Orthodox':'Orthodox'},LBSW={'Not identified':'Halijatambuliwa','Listed in the Archdiocese of Nairobi pages of GCatholic.org':'Limeorodheshwa katika kurasa za Jimbo Kuu la Nairobi kwenye GCatholic.org','From the OpenStreetMap denomination tag':'Kutoka lebo ya dhehebu ya OpenStreetMap','Inferred from its name in Overture Maps':'Limekisiwa kutoka jina lake katika Overture Maps','Inferred from the church’s name':'Limekisiwa kutoka jina la kanisa','From the church’s website address':'Kutoka anwani ya tovuti ya kanisa'},LGSW={English:'Kiingereza',Swahili:'Kiswahili',Kikuyu:'Kikuyu',Luo:'Kijaluo',Luhya:'Kiluhya',Kamba:'Kikamba',Kalenjin:'Kikalenjin',Korean:'Kikorea',Chinese:'Kichina',French:'Kifaransa',Amharic:'Kiamhari',Oromo:'Kioromo',Somali:'Kisomali',Kisii:'Kikisii',Meru:'Kimeru',Maasai:'Kimaasai','Amharic or Tigrinya':'Kiamhari au Kitigrinya','Congolese (French, Lingala)':'Kikongo (Kifaransa, Kilingala)','South Sudanese':'Sudan Kusini'};D.cong.forEach(c=>{c.t=TRSW[c.t]||c.t;c.lt=(c.lt||[]).map(l=>LGSW[l]||l);c.lb=LBSW[c.lb]||c.lb});const DEN=Object.fromEntries(D.famfr.map(f=>[f[0],[f[1],f[2]]]));"
rep('<a class="uxcopy langsw" id="langsw" href="/nairobi/sw/" hreflang="sw" lang="sw" title="Toleo la Kiswahili (same view)">Kiswahili</a>','<a class="uxcopy langsw" id="langsw" href="/nairobi/" hreflang="en" lang="en" title="English version (same view)">English</a>')
rep('<script src="d.js"></script>','<script src="../d.js"></script>')
rep("const OTHER='/nairobi/sw/',OTHERL='Toleo la Kiswahili',DL='data/'","const OTHER='/nairobi/',OTHERL='English version',DL='../data/'")
rep("const LOC='en-GB',LANG='en';const DEN=Object.fromEntries(D.fam.map(f=>[f[0],[f[1],f[2]]]));",
 "\0RT\0")
rep("D.cong.forEach(c=>{c.L=c.lt||[]});","D.cong.forEach(c=>{c.L=c.lt||[];c.fm=c.ff;c.dn=c.dnf||c.dn});")
EN_NS=re.search(r'<noscript><div[^>]*><h1>[^<]*</h1><p>([^<]+)</p>',src).group(1)
rep(EN_NS,f'Ramani huria ya makanisa {F(NN)} yenye chanzo cha umma katika Kaunti ya Jiji la Nairobi, Kenya. Makanisa {ND} ni makanisa Katoliki yaliyoorodheshwa kwa Jimbo Kuu la Nairobi kwenye GCatholic.org, na {F(NO)} ni makanisa ya Kianglikana, Kipresbiteri, Kipentekoste, Asilia ya Kiafrika, Kiadventista, Orthodox na mengine kutoka OpenStreetMap na Overture Maps, katika wadi 85 za maeneo bunge 17. Rangi za maeneo zinaonyesha wakazi, utajiri linganishi, ukuaji, umbali wa kutembea hadi makanisa na Fahirisi ya Pengo la Uwepo wa Kanisa. ')
rep('<a href="/nairobi/sw/" hreflang="sw" lang="sw">Toleo la Kiswahili</a>','<a href="/nairobi/" hreflang="en" lang="en">English version</a>')
blocks=[(m.start(),m.end()) for m in re.finditer(r'<script\b[^>]*>.*?</script>',src,flags=re.S)]
lf=[b for b in blocks if 'Leaflet 1.9.4' in src[b[0]:b[0]+200]][0]
bstart=src.index('<body')
used=set()
def tr(seg):
    def f(m):
        t=m.group(0)
        if t in SW: used.add(t);return SW[t]
        return t
    return re.sub(r"[^'\"<>`\0]+",f,seg)
out=src[:bstart]+tr(src[bstart:lf[0]])+src[lf[0]:lf[1]]+tr(src[lf[1]:])
out=out.replace("'Yanaonyeshwa '+F.length.toLocaleString(LOC)+' makanisa · '","'Yanaonyeshwa makanisa '+F.length.toLocaleString(LOC)+' · '").replace("'Kuhusu orodha hii: '+D.cong.length.toLocaleString(LOC)+' makanisa yenye chanzo'","'Kuhusu orodha hii: makanisa '+D.cong.length.toLocaleString(LOC)+' yenye chanzo'").replace('\0RT\0',RT).replace("addAttribution('Data: KNBS (Census 2019), WorldPop, Meta RWI, GCatholic.org, Overture Maps, © OpenStreetMap contributors (ODbL)')","addAttribution('Takwimu: KNBS (Sensa 2019), WorldPop, Meta RWI, GCatholic.org, Overture Maps, © wachangiaji wa OpenStreetMap (ODbL)')").replace('\0FA\0',FA).replace('<h1>Nairobi Churches and Data</h1>','<h1>Makanisa na Takwimu za Nairobi</h1>')
out=out.replace('</head>','<style id="swnarrow">@media (max-width:389px){h1.title .pv{display:none}}</style></head>',1)
import os;os.makedirs(SITE+'/nairobi/sw',exist_ok=True)
open('/tmp/nb/site/sw.html','w').write(out)
open(SITE+'/nairobi/sw/index.html','w').write(out)
print('unused',[k for k in SW if k not in used])
