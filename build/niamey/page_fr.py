# French page /niamey/fr/: translates the English page atom by atom (Brussels + Luxembourg + Kinshasa French dictionaries,
# plus fr_nia.py), with French measures, findings/method (fa_fr.js) and French church data (fr_cong.py).
import re,json,sys,os
sys.path[:0]=['/mnt/project-files/brussels-church-map/build','/mnt/project-files/luxembourg-church-map/build','/mnt/project-files/kinshasa-church-map/build','/tmp/nia/build']
from fr_dict import FR as DICT
from fr_lux import FRL
from fr_kin import FRK
from fr_nia import FRN
from fr_cong import FAMFR,TFR,NFR
DICT=dict(DICT);DICT.update(FRL);DICT.update(FRK);DICT.update(FRN)
R='/home/user/freddylaw17.github.io/'
src=open(R+'niamey/index.html').read()
def rep(a,b,n=1):
    global src
    c=src.count(a);assert c==n,(c,a[:120]);src=src.replace(a,b)
def between(a,b,new):
    global src
    i=src.index(a);j=src.index(b,i);src=src[:i]+new+src[j:]
i=src.index('\nconst D=')+len('\nconst D=');j=src.index(';\n',i);D=json.loads(src[i:j])
N=len(D['cong']);NC=sum(c['g']=='C' for c in D['cong']);NZ=len(D['nta']['features'])
TOT=round(sum(f['properties']['m']['pop'][0] for f in D['nta']['features']))
F=lambda n:f'{n:,}'.replace(',','\u202f')
for c in D['cong']:
    c['n']=c['fr'];c['fm']=FAMFR[c['fm']];c['t']=TFR[c['t']];c['dn']=c['t'];c['note']=NFR[c['id']]
D['fam']=[[k,FAMFR[n],col] for k,n,col in D['fam']]
SN={'Straight-line distance instead of road distance':'Distance à vol d’oiseau au lieu de la distance par la route','Residents in 2020 instead of 2025':'Habitants de 2020 au lieu de 2025','Add growth 2020–2025 as a third part':'Ajouter la croissance 2020–2025 comme troisième partie','Residents per km² instead of residents':'Habitants par km² au lieu des habitants'}
D['gap']['sens']={SN[k]:v for k,v in D['gap']['sens'].items()}
src=src[:i]+json.dumps(D,separators=(',',':'),ensure_ascii=False)+src[j:]
# head
H=src[:src.index('</script>',src.index('application/ld+json'))+9];rest=src[len(H):]
desc=f"Carte libre de {N} églises citées publiquement à Niamey, catholiques et protestantes, avec {NZ} quartiers et villages colorés par habitants, croissance, richesse et distance à l’église."
endesc=re.search(r'<meta name="description" content="([^"]+)">',H).group(1);enog=re.search(r'<meta property="og:description" content="([^"]+)">',H).group(1)
H=H.replace('<html lang="en">','<html lang="fr">').replace(f'<meta name="description" content="{endesc}">',f'<meta name="description" content="{desc}">').replace(f'<meta property="og:description" content="{enog}">',f'<meta property="og:description" content="{desc}">')
H=H.replace('<link rel="canonical" href="https://churchmaps.org/niamey/">','<link rel="canonical" href="https://churchmaps.org/niamey/fr/">')
H=re.sub(r'<title>[^<]*</title>',f'<title>Carte des églises de Niamey : églises et {NZ} quartiers et villages | Church Maps</title>',H)
H=re.sub(r'<meta property="og:title" content="[^"]*">','<meta property="og:title" content="Carte des églises et des quartiers de Niamey">',H)
H=H.replace('<meta property="og:url" content="https://churchmaps.org/niamey/">','<meta property="og:url" content="https://churchmaps.org/niamey/fr/">').replace('<meta property="og:locale" content="en_GB">','<meta property="og:locale" content="fr_FR">')
ld=json.loads(H[H.index('{"@context"'):H.rindex('</script>')]);g=ld['@graph']
g[1].update({'@id':'https://churchmaps.org/niamey/fr/','url':'https://churchmaps.org/niamey/fr/','name':'Carte des églises et des quartiers de Niamey','inLanguage':'fr'})
g[2].update({'name':'Églises et données de Niamey','url':'https://churchmaps.org/niamey/fr/','description':desc,'inLanguage':'fr'});g[2]['spatialCoverage']['name']='District de Niamey, Niger'
for d in g[2].get('distribution',[]) or []: pass
H=H[:H.index('{"@context"')]+json.dumps(ld,ensure_ascii=False)+'</script>'
src=H+rest
# noscript
ns=re.search(r'<noscript><div[^>]*><h1>[^<]*</h1><p>([^<]+)</p>',src).group(1)
rep(ns,f"Une carte libre et ouverte de {N} lieux de culte cités publiquement à Niamey, capitale du Niger : les {NC} paroisses catholiques de la ville nommées par l’archidiocèse de Niamey, et des églises protestantes et évangéliques nommées sur OpenStreetMap, dont l’Église Évangélique de la République du Niger (EERN), des églises baptistes, des Assemblées de Dieu et adventistes. Chacune a été vérifiée à la main. Les couleurs montrent {NZ} quartiers et villages du District de Niamey ({F(TOT)} habitants, estimation WorldPop 2025) selon les habitants, la croissance, la richesse des ménages et la distance par la route jusqu’à l’église la plus proche. Les réunions privées ne sont jamais montrées.")
rep('<a href="/niamey/fr/" hreflang="fr" lang="fr">Version française</a>','<a href="/niamey/" hreflang="en" lang="en">English version</a>')
rep('<a class="uxcopy langsw" id="langsw" href="/niamey/fr/" hreflang="fr" lang="fr" title="Version française (same view)">Français</a>','<a class="uxcopy langsw" id="langsw" href="/niamey/" hreflang="en" lang="en" title="English version (same view)">English</a>')
rep("[['langsw','/niamey/fr/']]","[['langsw','/niamey/']]")
src=src.replace('href="data/niamey_','href="../data/niamey_')
rep('../vendor/track.js','../../vendor/track.js')
# measures in French
between('const MEAS={','const PCT=',r"""const MEAS={none:['Pas de couleur (carte simple)'],
 gap:['Écart de distance (0–100) : habitants loin d’une église','','Deux parties, classées chacune de 0 à 100 parmi les zones habitées, puis moyennées : les habitants et la distance par la route jusqu’à l’église montrée la plus proche. Plus haut = plus de personnes vivant loin. Touchez une zone pour sa fourchette de rang','Églises et accès'],
 road:['Distance par la route jusqu’à l’église montrée la plus proche, km','km','De chaque maille de population de 100 m jusqu’à l’église la plus proche de cette carte, par le réseau de routes et de pistes d’OpenStreetMap (sens uniques respectés), moyennée sur les habitants de la zone','Églises et accès'],
 chg20:['Habitants à plus de 3 km par la route d’une église montrée, %','%','Part des habitants de la zone (mailles WorldPop de 100 m) dont la distance par la route jusqu’à l’église la plus proche de cette carte dépasse 3 km','Églises et accès'],
 line:['Distance à vol d’oiseau jusqu’à l’église montrée la plus proche, km','km','En ligne droite depuis chaque maille de population de 100 m, moyennée sur les habitants de la zone','Églises et accès'],
 pop:['Habitants, 2025 (estimation)','','Estimations contraintes WorldPop 2025 à 100 m (R2025A), additionnées par zone. Le dernier recensement publié du Niger date de 2012','Population'],
 dens:['Habitants par km²','','Habitants WorldPop 2025 divisés par la superficie, champs, fleuve et aéroport compris','Population'],
 chg15:['Croissance de la population 2020–2025, %','%','Évolution des estimations WorldPop de 2020 à 2025','Population'],
 men:['Indice de richesse relative (plus haut = plus aisé)','','Indice de richesse relative de Meta (carreaux de 2,4 km, CC BY-NC 4.0), moyenné sur les habitants de la zone. Relatif au reste du Niger','Logement et besoin']};
""")
i=src.index('function findings(){');j=src.index('/* ---------- views, panels, controls */')
src=src[:i]+'\0FA\0'+src[j:]
i=src.index('\nconst D=')+len('\nconst D=');j=src.index(';\n',i);DJ=src[i:j];src=src[:i]+'\0DJ\0'+src[j:]
blocks=[(m.start(),m.end()) for m in re.finditer(r'<script\b[^>]*>.*?</script>',src,flags=re.S)]
lf=[b for b in blocks if 'Leaflet 1.9.4' in src[b[0]:b[0]+200]][0]
ld0=src.index('application/ld+json');bstart=src.index('<body')
skip={'English version','English version (same view)','English','Français','Version française','Version française (same view)'}
def tr(seg):
    def f(m):
        t=m.group(0)
        if t in DICT and t not in skip: return DICT[t]
        return t
    return re.sub(r"[^'\"<>`\0]+",f,seg)
out=src[:bstart]+tr(src[bstart:lf[0]])+src[lf[0]:lf[1]]+tr(src[lf[1]:])
out=out.replace('\0FA\0',open('/tmp/nia/build/fa_fr.js').read().strip()+'\n\n').replace('\0DJ\0',DJ)
os.makedirs(R+'niamey/fr',exist_ok=True);open(R+'niamey/fr/index.html','w').write(out)

POST=[("Point at an area to see its name. Tap it for its numbers. Niger publishes no figures on religion for the quartiers of Niamey, so the London Church Presence Gap Index cannot be built here; the distance gap takes its place. ","Pointez une zone pour voir son nom. Touchez-la pour ses chiffres. Le Niger ne publie aucun chiffre sur la religion par quartier de Niamey : l’indice de présence des églises de Londres ne peut donc pas être construit ici, et l’écart de distance le remplace. "),
("<dl><dt>Residents, 2025 (estimate)</dt>","<dl><dt>Habitants, 2025 (estimation)</dt>"),
("(1 = most residents furthest away)","(1 = le plus d’habitants le plus loin)"),
("?'building':'congregation')","?'bâtiment':'assemblée')"),
("No figures on religion are published for Niamey\\u2019s quartiers, so none are shown or estimated. Residents are WorldPop model estimates; wealth is Meta\\u2019s Relative Wealth Index.","Aucun chiffre sur la religion n\\u2019est publié pour les quartiers de Niamey : aucun n\\u2019est donc montré ni estimé. Les habitants sont des estimations du modèle WorldPop ; la richesse est l\\u2019indice de richesse relative de Meta."),
("Attendance and finances are not shown: they are not published, and this map does not estimate them. Service times change; check the church\\u2019s own website.","La fréquentation et les finances ne sont pas montrées : elles ne sont pas publiées et cette carte ne les estime pas. Les horaires des offices changent ; consultez le site de l\\u2019église."),
]
for a,b_ in POST:
    n=out.count(a)
    if n<1: print('POST miss',a[:50])
    out=out.replace(a,b_)
os.makedirs(R+'niamey/fr',exist_ok=True);open(R+'niamey/fr/index.html','w').write(out)
EW=re.compile(r'\b(the|and|of|with|churches|church|residents|Show|Hide|figures|area|areas|nearest|shown)\b')
body=out[out.index('<body'):];a=body.find('Leaflet 1.9.4');b=body.find('</script>',a);body=body[:a]+body[b:]
i=body.find('\nconst D=');j=body.find(';\n',i);body=body[:i]+body[j:]
seen=set()
for m in re.finditer(r"[^'\"<>`\0]+",body):
    t=m.group(0)
    if len(t)>3 and EW.search(t) and t not in seen and not re.search(r'[{}();=]|function|=>',t): seen.add(t);print('EN?',repr(t[:160]))
print('fr bytes',len(out))
