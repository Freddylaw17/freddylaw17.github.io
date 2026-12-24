# French page /casablanca/fr/: translates the English page atom by atom (Brussels + Luxembourg + Kinshasa French dictionary, plus FRC for this template).
import re,json,sys
for p in ['/mnt/project-files/brussels-church-map/build','/mnt/project-files/luxembourg-church-map/build','/mnt/project-files/kinshasa-church-map/build','/tmp/cas/build']: sys.path.insert(0,p)
from fr_dict import FR as DICT
from fr_lux import FRL
from fr_kin import FRK
from fr_cas import FRC
DICT=dict(DICT);DICT.update(FRL);DICT.update(FRK);DICT.update(FRC)
R='/home/user/freddylaw17.github.io/'
src=open(R+'casablanca/index.html').read()
D=json.load(open('/tmp/cas/work/D.json'));N=len(D['cong']);NZ=len(D['nta']['features'])
def rep(a,b,n=1):
    global src
    c=src.count(a)
    if c!=n: sys.exit(f'fr match {c}: {a[:100]}')
    src=src.replace(a,b)
URL='https://churchmaps.org/casablanca/fr/'
desc=f"Carte gratuite des {N} églises officiellement reconnues du Grand Casablanca : catholiques, anglicane, protestante et orthodoxes, et {NZ} zones par habitants, croissance, richesse et distance."
descl=f"Carte gratuite des {N} églises officiellement reconnues, publiques et ouvertes du Grand Casablanca, catholiques, anglicane, protestante (EEAM) et orthodoxes, avec les {NZ} arrondissements et communes colorés selon les habitants du recensement 2024, la croissance, la richesse et la distance par la route à l’église la plus proche. Un répertoire sourcé aux lacunes déclarées."
H=src[:src.index('</script>',src.index('application/ld+json'))+9];rest=src[len(H):]
endesc=re.search(r'<meta name="description" content="([^"]+)">',H).group(1)
enlong=re.search(r'<meta property="og:description" content="([^"]+)">',H).group(1)
H=H.replace('<html lang="en">','<html lang="fr">').replace(enlong,descl).replace(endesc,desc)
H=H.replace('<link rel="canonical" href="https://churchmaps.org/casablanca/">',f'<link rel="canonical" href="{URL}">')
H=re.sub(r'<title>[^<]*</title>','<title>Carte des églises de Casablanca : églises reconnues et 33 zones | Church Maps</title>',H)
H=re.sub(r'<meta property="og:title" content="[^"]*">','<meta property="og:title" content="Carte des églises et des quartiers de Casablanca">',H)
H=H.replace('<meta property="og:url" content="https://churchmaps.org/casablanca/">',f'<meta property="og:url" content="{URL}">').replace('<meta property="og:locale" content="en_GB">','<meta property="og:locale" content="fr_FR">')
ld=json.loads(H[H.index('{"@context"'):H.rindex('</script>')])
g=ld['@graph'];g[1].update({'@id':URL,'url':URL,'name':'Carte des églises et des quartiers de Casablanca','inLanguage':'fr'})
g[2].update({'@id':URL+'#dataset','name':'Églises et données de Casablanca','url':URL,'description':descl,'inLanguage':'fr'});g[2]['spatialCoverage']['name']='Grand Casablanca (Casablanca, Mohammédia, Nouaceur, Médiouna), Maroc'
H=H[:H.index('{"@context"')]+json.dumps(ld,ensure_ascii=False)+'</script>'
src=H+rest
a_=src.index('const MEAS={');b_=src.index('const PCT=',a_)
src=src[:a_]+open('/tmp/cas/build/meas_fr.js').read().strip()+'\n'+src[b_:]
i=src.index('function findings(){');j=src.index('/* ---------- views, panels, controls */')
src=src[:i]+'\0FA\0'+src[j:]
rep('<a class="uxcopy" id="langsw" href="fr/" hreflang="fr" lang="fr" title="Version française" onclick="this.href=\'fr/\'+location.hash">Français</a>','<a class="uxcopy" id="langsw" href="../" hreflang="en" lang="en" title="English version" onclick="this.href=\'../\'+location.hash">English</a>')
EN_NS=re.search(r'<noscript><div[^>]*><h1>[^<]*</h1><p>([^<]+)</p>',src).group(1)
TOT=4750204
rep(EN_NS,f"Une carte libre et ouverte des {N} églises du Grand Casablanca officiellement reconnues, publiques et ouvertes : six églises catholiques de l’archidiocèse de Rabat (Notre-Dame de Lourdes, Saint-François, Anfa Maârif, Carmel Saint-Joseph, Notre-Dame de Guadalupe et Saint-Jacques à Mohammédia), l’église anglicane St John the Evangelist, le temple de l’Église Évangélique au Maroc (EEAM) et les églises orthodoxes russe et grecque. Les couleurs montrent les {NZ} arrondissements et communes de Casablanca, Mohammédia, Nouaceur et Médiouna (4 750 204 habitants, recensement 2024) selon les habitants, la croissance, la richesse des ménages et la distance par la route à l’église la plus proche. Les réunions privées ne sont jamais montrées.")
rep('<h1>Casablanca Churches and Casablanca Data</h1>','<h1>Églises et données de Casablanca</h1>')
rep('<p>The interactive map needs JavaScript. Data: ','<p>La carte interactive demande JavaScript. Données : ')
rep('<a href="/casablanca/fr/">Carte en français</a>','<a href="/casablanca/" hreflang="en" lang="en">English version</a>')
rep('Algiers church map</a> · <a href="/cairo/">Cairo church map</a> · <a href="/london/">London church map</a> · <a href="/">Church Maps home</a>. Made by Freddy Law.','Carte des églises d’Alger</a> · <a href="/cairo/">Carte des églises du Caire</a> · <a href="/london/">Carte des églises de Londres</a> · <a href="/">Accueil Church Maps</a>. Réalisé par Freddy Law.')
rep('Casablanca Churches and <em>Casablanca Data</em>','Églises et <em>données de Casablanca</em>')
rep("g.fillText('Casablanca Churches and Casablanca Data',","g.fillText('Églises et données de Casablanca',")
# data in D: families, traditions, notes, gap variants
FAMF={'Catholic':'Catholique','Anglican':'Anglicane','Protestant (EEAM)':'Protestante (EEAM)','Orthodox':'Orthodoxe'}
TRF={'Catholic: Archdiocese of Rabat (parish)':'Catholique : archidiocèse de Rabat (paroisse)','Catholic: Archdiocese of Rabat (monastery church)':'Catholique : archidiocèse de Rabat (église de monastère)',
 'Anglican: Church of England Diocese in Europe':'Anglicane : diocèse en Europe de l’Église d’Angleterre','Protestant: Église Évangélique au Maroc (EEAM)':'Protestante : Église Évangélique au Maroc (EEAM)',
 'Orthodox: Russian Orthodox Church (Moscow Patriarchate)':'Orthodoxe : Église orthodoxe russe (patriarcat de Moscou)','Orthodox: Greek Orthodox Patriarchate of Alexandria':'Orthodoxe : patriarcat grec-orthodoxe d’Alexandrie'}
NF={'Church of the Dormition':'Église de la Dormition','Church of the Annunciation':'Église de l’Annonciation','Evangelical Church in Morocco, Casablanca temple':'Temple de l’Église Évangélique au Maroc, Casablanca','Notre-Dame de Lourdes':'Notre-Dame de Lourdes'}
NOTEF={
 'CAS01':'La principale paroisse catholique de Casablanca, au rond-point d’Europe ; l’église en béton aux grands murs de vitraux a été construite en 1954.',
 'CAS02':'Paroisse catholique près du port, inscrite par l’archidiocèse de Rabat. Pas de point OpenStreetMap ; placée au code de localisation de GCatholic (8C5JH9VV+4Q), près de l’adresse de la rue d’Azilal.',
 'CAS03':'Paroisse catholique du quartier Maârif, inscrite par l’archidiocèse de Rabat.',
 'CAS04':'Église catholique du quartier de l’Oasis, inscrite par l’archidiocèse de Rabat.',
 'CAS05':'Église de monastère inscrite par l’archidiocèse de Rabat parmi ses églises de Casablanca ; la messe y est aussi dite en espagnol.',
 'CAS06':'La paroisse catholique de Mohammédia, inscrite par l’archidiocèse de Rabat.',
 'CAS07':'Église anglicane construite en 1906, la plus ancienne église de Casablanca encore utilisée pour le culte. Elle fait partie du diocèse en Europe de l’Église d’Angleterre ; les offices sont en anglais.',
 'CAS08':'L’EEAM, fondée en 1958, est l’une des deux Églises protestantes reconnues au Maroc (avec l’Église anglicane) ; son temple de Casablanca accueille aussi une communauté protestante internationale de langue anglaise.',
 'CAS09':'Construite par des émigrés russes et consacrée en 1958. Menacée par une vente contestée en 2012 ; un rapport du patriarcat de Moscou de 2026 la compte parmi les églises rouvertes par son prêtre de Rabat.',
 'CAS10':'Construite en 1929–1934 pour la communauté grecque de Casablanca et inaugurée en 2019 par le patriarche d’Alexandrie.'}
for c in D['cong']:
    c['fm']=FAMF[c['fm']];c['t']=TRF[c['t']];c['dn']=c['t'];c['n']=NF.get(c['n'],c['n']);c['note']=NOTEF[c['id']]
    if c['id']=='CAS02': c['p']='ov'
for f in D['nta']['features']: f['properties']['site']=NF.get(f['properties']['site'],f['properties']['site'])
D['fam']=[[k,FAMF[n],col] for k,n,col in D['fam']]
SNX={'Straight-line distance instead of road distance':'Distance à vol d’oiseau au lieu de la distance par la route','Residents in 2014 instead of 2024 (census)':'Habitants de 2014 au lieu de 2024 (recensement)','Add growth 2014–2024 as a third part':'Ajouter la croissance 2014–2024 comme troisième partie','Residents per km² instead of residents':'Habitants par km² au lieu des habitants'}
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
out=out.replace('\0FA\0',open('/tmp/cas/build/fa_cas_fr.js').read().strip()+'\n\n').replace('\0DATA\0',Dj)
import os;os.makedirs(R+'casablanca/fr',exist_ok=True)
out=out.replace('href="data/casablanca_','href="../data/casablanca_').replace('src="../vendor/track.js"','src="../../vendor/track.js"')
open(R+'casablanca/fr/index.html','w').write(out)
body=out[out.index('<body'):]
for a,b in LS: pass
EW=re.compile(r'\b(the|and|of|with|churches|church|residents|walk|Show|Hide|figures|area|areas|district|districts|Any|Sort|No|nearest|road|Copy|Export|Zoom|from|per|by)\b')
seen=set();n=0
for m in re.finditer(r"[^'\"<>`\0]+",body):
    t=m.group(0)
    if len(t)>2 and EW.search(t) and t not in seen and not re.search(r'[{}();=]|function|=>|\|\||&&',t) and 'Leaflet' not in t: seen.add(t);n+=1;print('EN?',repr(t[:200]))
print('fr ok',len(out),'leftover',n)
