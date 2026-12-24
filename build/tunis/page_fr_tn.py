# French page /tunis/fr/: translates the English page atom by atom (Brussels + Luxembourg + Kinshasa French dictionary, plus FRC for this template).
import re,json,sys
for p in ['/mnt/project-files/brussels-church-map/build','/mnt/project-files/luxembourg-church-map/build','/mnt/project-files/kinshasa-church-map/build','/tmp/tun/build']: sys.path.insert(0,p)
from fr_dict import FR as DICT
from fr_lux import FRL
from fr_kin import FRK
from fr_cas import FRC
from fr_tn import FRT
DICT=dict(DICT);DICT.update(FRL);DICT.update(FRK);DICT.update(FRC);DICT.update(FRT)
R='/home/user/freddylaw17.github.io/'
src=open(R+'tunis/index.html').read()
D=json.load(open('/tmp/tun/work/D.json'));N=len(D['cong']);NZ=len(D['nta']['features'])
def rep(a,b,n=1):
    global src
    c=src.count(a)
    if c!=n: sys.exit(f'fr match {c}: {a[:100]}')
    src=src.replace(a,b)
URL='https://churchmaps.org/tunis/fr/'
desc=f"Carte gratuite des {N} églises officiellement ouvertes du Grand Tunis (catholiques, anglicane, réformée, orthodoxes) et {NZ} zones par habitants, croissance, richesse et distance."
descl=f"Carte gratuite des {N} églises officiellement reconnues, publiques et ouvertes du Grand Tunis, catholiques, anglicane, réformée et orthodoxes, avec {NZ} zones (imadas) colorées selon les habitants, la croissance, la richesse et la distance par la route à l’église la plus proche. Un répertoire sourcé aux lacunes déclarées."
H=src[:src.index('</script>',src.index('application/ld+json'))+9];rest=src[len(H):]
endesc=re.search(r'<meta name="description" content="([^"]+)">',H).group(1)
enlong=re.search(r'<meta property="og:description" content="([^"]+)">',H).group(1)
H=H.replace('<html lang="en">','<html lang="fr">').replace(enlong,descl).replace(endesc,desc)
H=H.replace('<link rel="canonical" href="https://churchmaps.org/tunis/">',f'<link rel="canonical" href="{URL}">')
H=re.sub(r'<title>[^<]*</title>','<title>Carte des églises de Tunis : églises ouvertes et 332 zones | Church Maps</title>',H)
H=re.sub(r'<meta property="og:title" content="[^"]*">','<meta property="og:title" content="Carte des églises et des zones de Tunis">',H)
H=H.replace('<meta property="og:url" content="https://churchmaps.org/tunis/">',f'<meta property="og:url" content="{URL}">').replace('<meta property="og:locale" content="en_GB">','<meta property="og:locale" content="fr_FR">')
ld=json.loads(H[H.index('{"@context"'):H.rindex('</script>')])
g=ld['@graph'];g[1].update({'@id':URL,'url':URL,'name':'Carte des églises et des zones de Tunis','inLanguage':'fr'})
g[2].update({'@id':URL+'#dataset','name':'Églises et données de Tunis','url':URL,'description':descl,'inLanguage':'fr'});g[2]['spatialCoverage']['name']='Grand Tunis (gouvernorats de Tunis, de l’Ariana, de Ben Arous et de La Manouba), Tunisie'
H=H[:H.index('{"@context"')]+json.dumps(ld,ensure_ascii=False)+'</script>'
src=H+rest
a_=src.index('const MEAS={');b_=src.index('const PCT=',a_)
src=src[:a_]+open('/tmp/tun/build/meas_fr_tn.js').read().strip()+'\n'+src[b_:]
i=src.index('function findings(){');j=src.index('/* ---------- views, panels, controls */')
src=src[:i]+'\0FA\0'+src[j:]
rep('<a class="uxcopy" id="langsw" href="fr/" hreflang="fr" lang="fr" title="Version française" onclick="this.href=\'fr/\'+location.hash">Français</a>','<a class="uxcopy" id="langsw" href="../" hreflang="en" lang="en" title="English version" onclick="this.href=\'../\'+location.hash">English</a>')
EN_NS=re.search(r'<noscript><div[^>]*><h1>[^<]*</h1><p>([^<]+)</p>',src).group(1)
TOT=2995866
rep(EN_NS,f"Une carte libre et ouverte des {N} églises du Grand Tunis officiellement reconnues, publiques et ouvertes : la cathédrale catholique Saint-Vincent-de-Paul, Sainte-Jeanne-d’Arc, Saint-Augustin-et-Saint-Fidèle à La Goulette et la paroisse Saint-Cyprien à La Marsa, l’église anglicane Saint-Georges, l’Église réformée de Tunisie et les églises orthodoxes grecque et russe, chacune vérifiée à la main. Les couleurs montrent {NZ} zones (imadas) des gouvernorats de Tunis, de l’Ariana, de Ben Arous et de La Manouba (2 995 866 habitants, estimation WorldPop 2025) selon les habitants, la croissance, la richesse des ménages et la distance par la route à l’église la plus proche. Les anciennes églises affectées à d’autres usages et les réunions privées ne sont jamais montrées.")
rep('<h1>Tunis Churches and Tunis Data</h1>','<h1>Églises et données de Tunis</h1>')
rep('<p>The interactive map needs JavaScript. Data: ','<p>La carte interactive demande JavaScript. Données : ')
rep('<a href="/tunis/fr/">Carte en français</a>','<a href="/tunis/" hreflang="en" lang="en">English version</a>')
rep('Algiers church map</a> · <a href="/cairo/">Cairo church map</a> · <a href="/london/">London church map</a> · <a href="/">Church Maps home</a>. Made by Freddy Law.','Carte des églises d’Alger</a> · <a href="/cairo/">Carte des églises du Caire</a> · <a href="/london/">Carte des églises de Londres</a> · <a href="/">Accueil Church Maps</a>. Réalisé par Freddy Law.')
rep('Tunis Churches and <em>Tunis Data</em>','Églises et <em>données de Tunis</em>')
rep("g.fillText('Tunis Churches and Tunis Data',","g.fillText('Églises et données de Tunis',")
FAMF={'Catholic':'Catholique','Anglican':'Anglicane','Reformed (Protestant)':'Réformée (protestante)','Orthodox':'Orthodoxe'}
TRF={'Catholic: Archdiocese of Tunis (cathedral)':'Catholique : archidiocèse de Tunis (cathédrale)','Catholic: Archdiocese of Tunis (parish)':'Catholique : archidiocèse de Tunis (paroisse)',
 'Catholic: Archdiocese of Tunis (parish chapel)':'Catholique : archidiocèse de Tunis (chapelle paroissiale)','Anglican: Episcopal/Anglican Province of Alexandria':'Anglicane : province épiscopale/anglicane d’Alexandrie',
 'Reformed: Église réformée de Tunisie':'Réformée : Église réformée de Tunisie','Greek Orthodox: Patriarchate of Alexandria (Metropolis of Carthage)':'Orthodoxe grecque : patriarcat d’Alexandrie (métropole de Carthage)',
 'Russian Orthodox: Moscow Patriarchate':'Orthodoxe russe : patriarcat de Moscou'}
NF={'TUN01':'Cathédrale Saint-Vincent-de-Paul-et-Sainte-Olive','TUN02':'Église Sainte-Jeanne-d’Arc','TUN03':'Église Saint-Augustin-et-Saint-Fidèle, La Goulette','TUN04':'Paroisse Saint-Cyprien, La Marsa (Sidi Dhrif)',
 'TUN05':'Église anglicane Saint-Georges','TUN06':'Église réformée de Tunisie (temple du Christ-Rédempteur)','TUN07':'Église orthodoxe grecque Saint-Georges','TUN08':'Église orthodoxe russe de la Résurrection'}
NOTEF={
 'TUN01':'Cathédrale de l’archidiocèse de Tunis sur l’avenue Habib-Bourguiba, inaugurée à Noël 1897. L’archidiocèse y inscrit une messe chaque jour.',
 'TUN02':'Église paroissiale du centre de Tunis, près de la place Pasteur et du parc du Belvédère. L’archidiocèse y inscrit des messes en français et en italien.',
 'TUN03':'Église paroissiale de La Goulette, le port de Tunis, construite au XIXe siècle. L’archidiocèse l’inscrit comme paroisse ; la messe y est dite en français et en anglais.',
 'TUN04':'La paroisse catholique de la banlieue nord (La Marsa, Carthage, Sidi Bou Saïd) se réunit dans la chapelle de la villa de Sidi Dhrif à La Marsa. L’archidiocèse y inscrit une messe chaque jour sauf le jeudi.',
 'TUN05':'Église anglicane de la place Bab Carthagène, à côté de l’ancien cimetière protestant accordé à la communauté anglaise au XVIIe siècle ; l’église actuelle a été consacrée en 1901.',
 'TUN06':'Temple protestant au 36 rue Charles-de-Gaulle, dédié au Christ Rédempteur ; l’Église réformée est l’une des Églises reconnues des communautés étrangères en Tunisie.',
 'TUN07':'Église orthodoxe grecque fondée en 1901 rue de Rome, juste derrière la cathédrale catholique.',
 'TUN08':'Église orthodoxe russe de l’avenue Mohamed-V, consacrée le 10 juin 1956 ; elle a remplacé une chapelle de 1922 dans la médina.'}
ENN={}
for c in D['cong']:
    ENN[c['n']]=NF[c['id']]
    c['fm']=FAMF[c['fm']];c['t']=TRF[c['t']];c['dn']=c['t'];c['n']=NF[c['id']];c['note']=NOTEF[c['id']]
for f in D['nta']['features']: f['properties']['site']=ENN.get(f['properties']['site'],f['properties']['site'])
D['fam']=[[k,FAMF[n],col] for k,n,col in D['fam']]
SNX={'Straight-line distance instead of road distance':'Distance à vol d’oiseau au lieu de la distance par la route','Residents in 2020 instead of 2025':'Habitants de 2020 au lieu de 2025','Add growth 2020–2025 as a third part':'Ajouter la croissance 2020–2025 comme troisième partie','Residents per km² instead of residents':'Habitants par km² au lieu des habitants'}
D['gap']['sens']={SNX[k]:v for k,v in D['gap']['sens'].items()}
i=src.index('\nconst D=')+len('\nconst D=');j=src.index(';\n',i)
Dj=json.dumps(D,separators=(',',':'),ensure_ascii=False)
src=src[:i]+'\0DATA\0'+src[j:]
bstart=src.index('<body')
blocks=[(m.start(),m.end()) for m in re.finditer(r'<script\b[^>]*>.*?</script>',src,flags=re.S)]
lf=[b for b in blocks if 'Leaflet' in src[b[0]:b[0]+300] and 'L.version' not in src[b[0]:b[0]+50]]
skip={'data/','English version','English','../'}
def tr(seg):
    def f(m):
        t=m.group(0)
        if t in DICT and t not in skip: return DICT[t]
        return t
    return re.sub(r"[^'\"<>`\0]+",f,seg)
# leave the bundled Leaflet library untouched
LS=[(m.start(),m.end()) for m in re.finditer(r'<script\b[^>]*>.*?</script>',src,flags=re.S) if '/* @preserve' in src[m.start():m.start()+400] or 'Leaflet 1.9' in src[m.start():m.start()+400]]
out=src[:bstart];pos=bstart
for a,b in LS:
    if a<bstart: continue
    out+=tr(src[pos:a])+src[a:b];pos=b
out+=tr(src[pos:])
out=out.replace('\0FA\0',open('/tmp/tun/build/fa_tn_fr.js').read().strip()+'\n\n').replace('\0DATA\0',Dj)
REPL=[
('"Light rail",','"Métro léger",'),('"Railway",','"Train",'),
('"n":"Tunis light rail (Métro léger)"','"n":"Métro léger de Tunis"'),('"n":"Railway lines (SNCFT, TGM)"','"n":"Lignes de chemin de fer (SNCFT, TGM)"'),
("addAttribution('Data: WorldPop · Meta RWI (CC BY-NC) · Archdiocese of Tunis, Wikipedia, Wikidata · © OpenStreetMap contributors (ODbL)')","addAttribution('Données : WorldPop · Meta RWI (CC BY-NC) · Archidiocèse de Tunis, Wikipédia, Wikidata · © contributeurs OpenStreetMap (ODbL)')"),
('No figures on religion are published for Tunisia\\u2019s imadas, so none are shown or estimated. Residents are WorldPop model estimates; wealth is Meta\\u2019s Relative Wealth Index.','Aucun chiffre sur la religion n\\u2019est publié pour les imadas de Tunisie ; aucun n\\u2019est donc montré ni estimé. Les habitants sont des estimations du modèle WorldPop ; la richesse est l\\u2019indice de richesse relative de Meta.'),
('<option value="ada">Light rail stations only</option>','<option value="ada">Stations de métro léger seulement</option>'),
('Point at a station for its name. Tunis light rail (Métro léger), SNCFT suburban lines and the TGM, and their stations: OpenStreetMap.','Pointez une station pour voir son nom. Métro léger de Tunis, lignes de banlieue SNCFT et TGM, et leurs stations : OpenStreetMap.'),
('Point at a area to see its name. Tap it for its numbers.','Pointez une zone pour voir son nom. Touchez-la pour ses chiffres.'),
('Tunisia publishes no figures on religion, so the London Church Presence Gap Index cannot be built here; the distance gap takes its place.','La Tunisie ne publie aucun chiffre sur la religion : l’indice Church Presence Gap de Londres ne peut donc pas être calculé ici ; l’écart de distance le remplace.'),
("'Delegations: ':'Areas: '","'Délégations : ':'Zones : '"),
('Light rail or train station</span>','Station de métro léger ou gare</span>'),
("<div class=\"tag\">Area '+n.code+' · '+esc(n.b)+' delegation, '+esc(n.gv)+'</div>","<div class=\"tag\">Zone '+n.code+' · délégation '+esc(n.b)+', '+esc(n.gv)+'</div>"),
("['#fb','Delegation']","['#fb','Délégation']"),("['b','Delegation']","['b','Délégation']"),
]
REPL+=[
('<option value="nta">332 areas (imadas)</option><option value="bor">48 delegations (residents-weighted)</option>','<option value="nta">332 zones (imadas)</option><option value="bor">48 délégations (pondérées par les habitants)</option>'),
(' Delegation outlines</label>',' Contours des délégations</label>'),(' Delegation names (when zoomed in)</label>',' Noms des délégations (en zoomant)</label>'),
('areas in the top fifth of the distance gap under the main method and all four variants (Findings). A place to look, not proof that no one there is served.','zones dans le cinquième le plus haut de l’écart de distance selon la méthode principale et les quatre variantes (Constats). Un endroit où regarder, pas une preuve que personne n’y est desservi.'),
("' (too few residents)'","' (trop peu d’habitants)'"),
("esc(c.nt)+', '+esc(c.b)+' delegation'","esc(c.nt)+', délégation '+esc(c.b)"),
('<p>Few or no residents (fewer than 1,000 in 2025).</p>','<p>Peu ou pas d’habitants (moins de 1 000 en 2025).</p>'),
("+' stations (light rail, railway)'","+' stations (métro léger, train)'"),
("'Light rail stations only ('","'Stations de métro léger seulement ('"),
]
REPL+=[
('<label class="lbl" for="fb">Delegation</label>','<label class="lbl" for="fb">Délégation</label>'),
("+' delegations</button>","+' délégations</button>"),
('<dt>Residents, 2025 (estimate)</dt>','<dt>Habitants, 2025 (estimation)</dt>'),('<dt>Residents, 2020 (estimate)</dt>','<dt>Habitants, 2020 (estimation)</dt>'),
]
for a,b in REPL:
    c=out.count(a)
    if not c: print('MISS',a[:70])
    out=out.replace(a,b)
import os;os.makedirs(R+'tunis/fr',exist_ok=True)
out=out.replace('href="data/tunis_','href="../data/tunis_').replace('src="../vendor/track.js"','src="../../vendor/track.js"')
open(R+'tunis/fr/index.html','w').write(out)
body=out[out.index('<body'):]
for a,b in LS: pass
EW=re.compile(r'\b(the|and|of|with|churches|church|residents|walk|Show|Hide|figures|area|areas|district|districts|Any|Sort|No|nearest|road|Copy|Export|Zoom|from|per|by)\b')
seen=set();n=0
for m in re.finditer(r"[^'\"<>`\0]+",body):
    t=m.group(0)
    if len(t)>2 and EW.search(t) and t not in seen and not re.search(r'[{}();=]|function|=>|\|\||&&',t) and 'Leaflet' not in t: seen.add(t);n+=1;print('EN?',repr(t[:200]))
print('fr ok',len(out),'leftover',n)
