import re,json,sys
lang=sys.argv[1]
sys.path.insert(0,'/tmp/bx/build');sys.path.insert(0,'/mnt/project-files/amsterdam-church-map/build')
if lang=='fr':
    from fr_dict import FR as DICT
else:
    from nl_dict import NL;from nl_new import NLB
    DICT=dict(NL);DICT.update(NLB)
D=json.load(open('/tmp/bx/out/D.json'));N=len(D['cong']);ND=sum(c['ti']=='d' for c in D['cong']);NS=N-ND
src=open('/tmp/bx/site/en.html').read()
def rep(a,b,n=1):
    global src
    c=src.count(a)
    if c!=n: sys.exit(f'{lang} match {c}: {a[:100]}')
    src=src.replace(a,b)
L={'fr':dict(loc='fr-BE',ogl='fr_BE',url='https://churchmaps.org/brussels/fr/',
  desc=f"Carte gratuite de {N} églises de la Région de Bruxelles-Capitale, pour les églises, paroisses, groupes missionnaires et chercheurs qui se demandent où servir. Églises avec une source publique (le répertoire officiel des lieux de culte protestants et évangéliques, l’Église catholique à Bruxelles et OpenStreetMap) dans les 145 quartiers du Monitoring des Quartiers et les 19 communes, avec habitants, besoin, croissance, accès à pied et un indice d’écart de présence d’églises. Un répertoire sourcé aux lacunes déclarées.",
  title=f"Carte des églises de Bruxelles : {N} églises par quartier | Church Maps",h=f"Carte de {N} églises à Bruxelles, par quartier",name='Églises et données de Bruxelles',place='Région de Bruxelles-Capitale, Belgique',
  ns=f"Une carte libre et ouverte de {N} églises avec une source publique dans la Région de Bruxelles-Capitale. {ND} sont répertoriées par une instance d’Église (le répertoire officiel des lieux de culte protestants et évangéliques tenu par le CACPE, ou l’Église catholique à Bruxelles) et {NS} viennent seulement d’OpenStreetMap, dans les 145 quartiers du Monitoring des Quartiers et les 19 communes. Les couleurs montrent les habitants, le besoin, la croissance, l’accès à pied aux églises et un indice d’écart de présence d’églises.",
  b1=('/brussels/','en','English version (same view)','EN'),b2=('/brussels/nl/','nl','Nederlandse versie (zelfde weergave)','NL'),o1=('/brussels/','English version'),o2=('/brussels/nl/','Nederlandse versie'),
  fam='famfr',ff='ff',dn='dnf',net='netf',nm='nf',bm='bf',
  tr={'Protestant and other':'Protestante et autres','Catholic':'Catholique','Orthodox':'Orthodoxe'},
  lg={'French':'français','English':'anglais','Portuguese':'portugais','Lingala':'lingala','Spanish':'espagnol','Russian':'russe','Dutch':'néerlandais','Kinyarwanda':'kinyarwanda','Romanian':'roumain','Italian':'italien','Arabic':'arabe','Armenian':'arménien','Hungarian':'hongrois','Polish':'polonais','Filipino':'filipino','Ukrainian':'ukrainien','Indonesian':'indonésien','Danish':'danois','German':'allemand','Turkish':'turc','Japanese':'japonais','Vietnamese':'vietnamien','Persian':'persan','Bulgarian':'bulgare','Swedish':'suédois','Swahili':'swahili','Korean':'coréen','Chinese':'chinois','Greek':'grec','Serbian':'serbe','Syriac':'syriaque','Tshiluba':'tshiluba','Kikongo':'kikongo','Kirundi':'kirundi','Twi':'twi','Amharic':'amharique','Tigrinya':'tigrigna'},
  lb={'Inferred from the church’s name':'Déduit du nom de l’église','Service languages listed in the CACPE register, plus any language the name shows':'Langues des cultes indiquées dans le répertoire du CACPE, plus toute langue citée dans le nom'},
  sens={'Walk limit 10 minutes (800 m)':'Limite de marche 10 minutes (800 m)','Walk limit 20 minutes (1,600 m)':'Limite de marche 20 minutes (1 600 m)','Without need':'Sans le besoin','Without residents per church':'Sans les habitants par église','Without growth':'Sans la croissance'}),
 'nl':dict(loc='nl-BE',ogl='nl_BE',url='https://churchmaps.org/brussels/nl/',
  desc=f"Gratis kaart van {N} kerken in het Brussels Hoofdstedelijk Gewest, voor kerken, parochies, zendingsgroepen en onderzoekers die nagaan waar ze kunnen dienen. Kerken met een openbare bron (het officiële register van protestantse en evangelische gebedshuizen, de Katholieke Kerk in Brussel en OpenStreetMap) in de 145 wijken van de Wijkmonitoring en de 19 gemeenten, met inwoners, behoefte, groei, bereikbaarheid te voet en een Kerkelijke Aanwezigheidskloof-index. Een overzicht met bronnen en benoemde lacunes.",
  title=f"Kerkenkaart Brussel: {N} kerken per wijk | Church Maps",h=f"Kaart van {N} kerken in Brussel, per wijk",name='Kerken en data Brussel',place='Brussels Hoofdstedelijk Gewest, België',
  ns=f"Een vrije, open kaart van {N} kerken met een openbare bron in het Brussels Hoofdstedelijk Gewest. {ND} worden genoemd door een kerkgenootschap (het officiële register van protestantse en evangelische gebedshuizen van de ACPEC, of de Katholieke Kerk in Brussel) en {NS} komen alleen van OpenStreetMap, verdeeld over de 145 wijken van de Wijkmonitoring in de 19 gemeenten. De kleuren tonen inwoners, behoefte, groei, bereikbaarheid van kerken te voet en een Kerkelijke Aanwezigheidskloof-index.",
  b1=('/brussels/','en','English version (same view)','EN'),b2=('/brussels/fr/','fr','Version française (même vue)','FR'),o1=('/brussels/','English version'),o2=('/brussels/fr/','Version française'),
  fam='famnl',ff='fn',dn='dnn',net='netn',nm='nn',bm='bn',
  tr={'Protestant and other':'Protestants en overig','Catholic':'Katholiek','Orthodox':'Orthodox'},
  lg={'French':'Frans','English':'Engels','Portuguese':'Portugees','Lingala':'Lingala','Spanish':'Spaans','Russian':'Russisch','Dutch':'Nederlands','Kinyarwanda':'Kinyarwanda','Romanian':'Roemeens','Italian':'Italiaans','Arabic':'Arabisch','Armenian':'Armeens','Hungarian':'Hongaars','Polish':'Pools','Filipino':'Filipijns','Ukrainian':'Oekraïens','Indonesian':'Indonesisch','Danish':'Deens','German':'Duits','Turkish':'Turks','Japanese':'Japans','Vietnamese':'Vietnamees','Persian':'Perzisch','Bulgarian':'Bulgaars','Swedish':'Zweeds','Swahili':'Swahili','Korean':'Koreaans','Chinese':'Chinees','Greek':'Grieks','Serbian':'Servisch','Syriac':'Syrisch','Tshiluba':'Tshiluba','Kikongo':'Kikongo','Kirundi':'Kirundi','Twi':'Twi','Amharic':'Amhaars','Tigrinya':'Tigrinya'},
  lb={'Inferred from the church’s name':'Afgeleid uit de naam van de kerk','Service languages listed in the CACPE register, plus any language the name shows':'Talen van de diensten in het ACPEC-register, plus een taal die de naam noemt'},
  sens={'Walk limit 10 minutes (800 m)':'Wandelgrens 10 minuten (800 m)','Walk limit 20 minutes (1,600 m)':'Wandelgrens 20 minuten (1.600 m)','Without need':'Zonder behoefte','Without residents per church':'Zonder inwoners per kerk','Without growth':'Zonder groei'})}[lang]
# ---- head
H=src[:src.index('</script>',src.index('application/ld+json'))+9];rest=src[len(H):]
endesc=re.search(r'<meta name="description" content="([^"]+)">',H).group(1)
H=H.replace('<html lang="en">',f'<html lang="{lang}">').replace(endesc,L['desc'])
H=H.replace('<link rel="canonical" href="https://churchmaps.org/brussels/">',f'<link rel="canonical" href="{L["url"]}">')
H=re.sub(r'<title>[^<]*</title>',f'<title>{L["title"]}</title>',H)
H=re.sub(r'<meta property="og:title" content="[^"]*">',f'<meta property="og:title" content="{L["h"]}">',H)
H=H.replace('<meta property="og:url" content="https://churchmaps.org/brussels/">',f'<meta property="og:url" content="{L["url"]}">').replace('<meta property="og:locale" content="en_GB"><meta property="og:locale:alternate" content="fr_BE"><meta property="og:locale:alternate" content="nl_BE">',f'<meta property="og:locale" content="{L["ogl"]}"><meta property="og:locale:alternate" content="en_GB">')
ld=json.loads(H[H.index('{"@context"'):H.rindex('</script>')])
g=ld['@graph'];g[1].update({'@id':L['url'],'url':L['url'],'name':L['h'],'inLanguage':lang})
g[2].update({'name':L['name'],'description':L['desc'],'inLanguage':lang});g[2]['spatialCoverage']['name']=L['place']
H=H[:H.index('{"@context"')]+json.dumps(ld,ensure_ascii=False)+'</script>'
assert 'Free map' not in H
src=H+rest
i=src.index('function findings(){');j=src.index('/* ---------- views, panels, controls */')
src=src[:i]+'\0FA\0'+src[j:]
# ---- explicit
b1,b2=L['b1'],L['b2']
rep('<a class="uxcopy langsw" id="langsw" href="/brussels/fr/" hreflang="fr" lang="fr" title="Version française (same view)">FR</a><a class="uxcopy langsw" id="langsw2" href="/brussels/nl/" hreflang="nl" lang="nl" title="Nederlandse versie (same view)">NL</a>',
    f'<a class="uxcopy langsw" id="langsw" href="{b1[0]}" hreflang="{b1[1]}" lang="{b1[1]}" title="{b1[2]}">{b1[3]}</a><a class="uxcopy langsw" id="langsw2" href="{b2[0]}" hreflang="{b2[1]}" lang="{b2[1]}" title="{b2[2]}">{b2[3]}</a>')
rep("const OTHER='/brussels/fr/',OTHERL='Version française',OTHER2='/brussels/nl/',OTHERL2='Nederlandse versie',DL='data/';",f"const OTHER='{L['o1'][0]}',OTHERL='{L['o1'][1]}',OTHER2='{L['o2'][0]}',OTHERL2='{L['o2'][1]}',DL='../data/';")
rep('<script src="d.js"></script>','<script src="../d.js"></script>')
pre=("const TRX="+json.dumps(L['tr'],ensure_ascii=False)+",LGX="+json.dumps(L['lg'],ensure_ascii=False)+",LBX="+json.dumps(L['lb'],ensure_ascii=False)+",SNX="+json.dumps(L['sens'],ensure_ascii=False)+";"
 "{const CB={};D.boro.forEach(b=>{CB[b.properties.n]=b.properties."+L['bm'].replace('b','n',1)+"||b.properties.n;b.properties.n=CB[b.properties.n]});"
 "const NN={};D.nta.features.forEach(f=>{const p=f.properties;p.n=p."+L['nm']+"||p.n;p.b=CB[p.b]||p.b;p.cm=p.b;NN[p.id]=p.n});"
 "D.cong.forEach(c=>{c.fm=c."+L['ff']+";c.dn=c."+L['dn']+";c.net=c."+L['net']+"||c.net;c.t=TRX[c.t]||c.t;c.lt=(c.lt||[]).map(l=>LGX[l]||l);c.lb=LBX[c.lb]||c.lb;c.b=CB[c.b]||c.b;c.cm=c.b;c.nt=NN[c.ni]||c.nt});"
 "for(const k of ['sens','drop']){const o={};Object.entries(D.gap[k]).forEach(([a,v])=>o[SNX[a]||a]=v);D.gap[k]=o}}")
rep("const LOC='en-GB',LANG='en';const DEN=Object.fromEntries(D.fam.map(",f"const LOC='{L['loc']}',LANG='{lang}';"+pre+"const DEN=Object.fromEntries(D."+L['fam']+".map(")
EN_NS=re.search(r'<noscript><div[^>]*><h1>[^<]*</h1><p>([^<]+)</p>',src).group(1)
rep(EN_NS,L['ns'])
rep('<a href="/brussels/fr/" hreflang="fr" lang="fr">Version française</a> · <a href="/brussels/nl/" hreflang="nl" lang="nl">Nederlandse versie</a>',f'<a href="/brussels/" hreflang="en" lang="en">English version</a> · <a href="{L["o2"][0]}" hreflang="{b2[1]}" lang="{b2[1]}">{L["o2"][1]}</a>')
rep("<div class=\"tag\">Neighbourhood · '+esc(n.b)+' · Brussels</div>",{'fr':"<div class=\"tag\">Quartier · '+esc(n.b)+' · Bruxelles</div>",'nl':"<div class=\"tag\">Wijk · '+esc(n.b)+' · Brussel</div>"}[lang])
# ---- atoms
blocks=[(m.start(),m.end()) for m in re.finditer(r'<script\b[^>]*>.*?</script>',src,flags=re.S)]
lf=[b for b in blocks if 'Leaflet 1.9.4' in src[b[0]:b[0]+200]][0]
bstart=src.index('<body')
skip={'Nederlandse versie','Nederlandse versie (same view)','Nederlands','Version française','English version','data/'} if lang=='nl' else {'data/'}
def tr(seg):
    def f(m):
        t=m.group(0)
        if t in DICT and t not in skip: return DICT[t]
        return t
    return re.sub(r"[^'\"<>`\0]+",f,seg)
out=src[:bstart]+tr(src[bstart:lf[0]])+src[lf[1]:lf[1]] +src[lf[0]:lf[1]]+tr(src[lf[1]:])
out=out.replace('\0FA\0',open(f'/tmp/bx/build/fa_{lang}.js').read())
open(f'/tmp/bx/site/{lang}.html','w').write(out)
# leftover English check
body=out[out.index('<body'):]
for w in ['Churches','neighbourhood','Residents','church list','Commune outlines','Show ','Hide ','listed by']:
    k=body.find(w)
    if k>=0: print('EN?',w,repr(body[k-60:k+60]))
print(lang,'ok',len(out))
