# Turn the Paris app (EN and FR) into the Grand Genève app
import sys,re
S='/tmp/gva/site/';O='/tmp/gva/site2/'
def make(lang):
    src=open(S+f'app_{lang}.js').read()
    def rep(old,new,count=1):
        nonlocal src
        n=src.count(old)
        if n!=count: sys.exit(f'[{lang}] match {n} (want {count}): {old[:120]}')
        src=src.replace(old,new)
    i=src.index('const MEAS={');j=src.index('const PCT=')
    if lang=='en':
        src=src[:i]+r"""const MEAS={none:['No colour (plain map)'],
 gap:['Church Presence Gap Index (0–100)','','Three parts, each ranked 0–100 across the '+D.gap.n.toLocaleString(LOC)+' areas with 1,000 or more residents, then averaged: need (social assistance rate in Switzerland, poverty rate in France, each ranked within its own country), residents per church within a 15-minute walk, and population growth. Higher = a larger gap. Neither country counts religion by commune, so there is no “not Christian” part. Tap an area for its rank range','Church Presence Gap Index'],
 ppc:['Residents per church within a 15-minute walk','','Two-step floating catchment on the OpenStreetMap path network: 1,200 m on foot from homes to churches on this map. Blank where no resident can reach any church in 15 minutes','Churches and access'],
 beyond:['Residents with no listed church within a 15-minute walk, %','%','1,200 m on foot along OpenStreetMap streets and paths, from residents placed on their residential buildings, to churches on this map','Churches and access'],
 ch:['Churches on this map per 10,000 residents','','Churches placed in the area, latest residents. The list is incomplete: read it with the walk measures','Churches and access'],
 pop:['Residents (Switzerland 2025, France 2022)','','Swiss Federal Statistical Office STATPOP and OCSTAT Geneva (end of 2025); INSEE census 2022','People'],
 u15:['Aged under 15','%','STATPOP / OCSTAT 2025; INSEE census 2022','People'],o65:['Aged 65 or over','%','STATPOP / OCSTAT 2025; INSEE census 2022','People'],
 etr:['Foreign nationals (Swiss side only)','%','STATPOP / OCSTAT 2025. Not shown for French communes. Shown to help churches serve newcomers; not a measure of religion or of need','People'],
 sa:['Social assistance rate (Swiss side)','%','Swiss Federal Statistical Office, regional portraits (rate for 2019). The City of Geneva rate is not published by sector, so all city sectors carry the city figure; small communes without a figure carry their district or canton average (marked)','Need'],
 pov:['Poverty rate (French side, 60% of median income)','%','INSEE Filosofi 2021. Where INSEE withholds the figure for a small commune, the average of its intercommunality is used and marked','Need'],
 med:['Median disposable income per consumption unit, per year (French side)','€','INSEE Filosofi 2021','Need'],
 chg:['Residents, average change per year','%','Switzerland 2015–2025 (STATPOP, OCSTAT); France 2011–2022 (INSEE censuses). Average yearly change, compounded','Growth']};
"""+src[j:]
        rep("const PCT=new Set(['beyond','u15','o65','imm','etr','pov','hlm','own','chg'])","const PCT=new Set(['beyond','u15','o65','etr','sa','pov','chg'])")
        rep("map.attributionControl.addAttribution('Data: INSEE (census 2022, Filosofi 2021, Sirene), IGN, Île-de-France Mobilités, Région Île-de-France (Licence Ouverte), © OpenStreetMap contributors (ODbL)');","map.attributionControl.addAttribution('Data: Swiss Federal Statistical Office, OCSTAT Geneva, swisstopo, INSEE (census 2022, Filosofi 2021, Sirene), IGN, © OpenStreetMap contributors (ODbL)');")
        rep("const PLACED={building:'at the church building, as mapped on OpenStreetMap.',address:'at the address of its registered site in Sirene, as geocoded by INSEE. It may be an office rather than the hall where the church meets.',area:'at the centre of its neighbourhood, because the registered address is a private home or flat and is not shown.',none:'not placed on the map.'};",
            "const PLACED={building:'at the church building, as mapped on OpenStreetMap.',address:'at the address given by its directory, register or website, geocoded with the Swiss (swisstopo) or French (Base Adresse Nationale) address service. It may be an office rather than the hall where the church meets.',area:'at the centre of its commune, because no public meeting address was found or the registered address is a private home, which is not shown.',none:'not placed on the map.'};")
        rep("const PLN={building:'church building',address:'register address',area:'neighbourhood centre (home address withheld)',none:'not placed'},TITLE='Paris Churches and Paris Data';","const PLN={building:'church building',address:'directory or register address',area:'commune centre (no public address)',none:'not placed'},TITLE='Grand Genève Churches and Data';")
        rep("'churchmaps.org/paris · data '","'churchmaps.org/geneva · data '");rep("a.download='paris_church_map.png'","a.download='grand_geneve_church_map.png'")
        rep("(c.ti=='d'?'Sirene':'OpenStreetMap')","(c.ti=='d'?'Directory':'OpenStreetMap')")
        rep("+' neighbourhoods</button><button data-u=\"bor\" aria-pressed=\"'+(S.unit=='bor')+'\">'+BORO.length+' communes</button>","+' areas</button><button data-u=\"bor\" aria-pressed=\"'+(S.unit=='bor')+'\">'+BORO.length+' groups</button>")
        rep("(ks||['pov','hlm','beyond','ppc'])","(ks||['sa','pov','beyond','ppc'])")
        rep("(a[3]=='c'?' (commune average: withheld for this neighbourhood)':'')","(a[3]=='c'?' (group average: not published for this commune)':a[3]=='v'?' (City of Geneva figure: not published by sector)':'')")
        rep("esc(c.dn||'not found in the Sirene register of religious organisations under this name')","esc(c.dn||'not found under this name in the church directories and registers read for this map')")
        rep("<dt>Register</dt>","<dt>Directory or register</dt>")
        rep("(c.p=='area'?'not shown: the registered address is a home':'not given in the records')","(c.p=='area'?'not shown: no public meeting address, or the registered address is a home':'not given in the records')")
        rep("(c.nt?esc(c.nt)+' neighbourhood, '+esc(c.b):'not placed')","(c.nt?esc(c.nt)+(c.nt!=c.cm?', '+esc(c.cm):'')+' ('+esc(c.b)+')':'not placed')")
        rep("""(c.ti=='d'?'a religious association in the INSEE Sirene register (activity 94.91Z, religious organisations), active in December 2026'+(c.p=='building'?', matched to the church building on OpenStreetMap':'')+'; not checked on the street':'not found in the Sirene register under this name. Shown because OpenStreetMap maps it as a Christian place of worship.'+(c.g=='C'?' Catholic parishes outside Paris belong to their diocese\\'s association and are not registered one by one.':' It may belong to a registered church under another name, or have moved or closed'))""",
            """(c.ti=='d'?'listed by '+esc(c.dn.split(' · ')[0])+', read in December 2026'+(c.p=='building'?', matched to the church building on OpenStreetMap':'')+'; not checked on the street':'not found under this name in the church directories and registers read for this map. Shown because OpenStreetMap maps it as a Christian place of worship.'+(c.g=='C'?' Catholic parishes in Vaud and France publish no open list that could be matched, so most of their churches are OpenStreetMap only.':' It may belong to a listed church under another name, or have moved or closed'))""")
        rep("encodeURIComponent('Paris')","encodeURIComponent('Grand Genève')")
        rep("Neighbourhood (IRIS '+esc(n.id)+') · '+esc(n.b)+'</div>","'+(n.id.startsWith('GVA')?'City of Geneva sector':'Commune')+' · '+esc(n.b)+' · '+esc(n.r)+'</div>")
        rep("'<dl><dt>Residents, 2022 census</dt><dd>'+fmt('pop',n.m.pop[0])+'</dd>'+ntaRows(n,['chg','u15','o65','imm','etr','pov','med','hlm','own'])","'<dl><dt>Residents, '+(n.cy=='CH'?'end of 2025':'2022 census')+'</dt><dd>'+fmt('pop',n.m.pop[0])+'</dd>'+ntaRows(n,['chg','u15','o65','etr','sa','pov','med'])")
        rep("<dt>Parts (0–100)</dt><dd>poverty '","<dt>Parts (0–100)</dt><dd>need '")
        rep("Zoom to this neighbourhood","Zoom to this area")
        rep("+' in the Sirene register, '+","+' in a directory or register, '+")
        rep("""'<div class="ednote">France\\u2019s census asks no question on religion, so this map shows no share of Christians. The neighbourhood is an IRIS, INSEE\\u2019s unit of about 2,000 residents.</div>':'<p>Few or no residents (fewer than 100 at the 2022 census): parks, woods, business or industrial land.</p>'""",
            """'<div class="ednote">No official table gives religion by commune on either side of the border, so this map shows no share of Christians.</div>':'<p>Few or no residents (fewer than 100).</p>'""")
        rep("['b','Commune'],['nt','Neighbourhood']","['b','Area group'],['nt','Commune or sector']")
        rep("c.ti=='d'?'Sirene register':'OpenStreetMap only'","c.ti=='d'?'Directory or register':'OpenStreetMap only'",2)
        rep("const h=['name','family','register','tradition','address','postcode','commune','neighbourhood','iris','languages','placed','evidence','website','latitude','longitude']","const h=['name','family','directory','tradition','address','postcode','area_group','commune_or_sector','unit_id','languages','placed','evidence','website','latitude','longitude']")
        rep("a.download='paris_churches.csv'","a.download='grand_geneve_churches.csv'")
        rep("'Métro and RER only ('","'Train stations only ('")
    else:
        src=src[:i]+r"""const MEAS={none:['Pas de couleur (carte simple)'],
 gap:['Indice d’écart de présence d’églises (0–100)','','Trois composantes, chacune classée de 0 à 100 parmi les '+D.gap.n.toLocaleString(LOC)+' zones de 1 000 habitants ou plus, puis moyennées : besoin (taux d’aide sociale en Suisse, taux de pauvreté en France, chacun classé dans son pays), habitants par église à 15 minutes à pied, et croissance de la population. Plus haut = écart plus grand. Aucun des deux pays ne publie la religion par commune : il n’y a donc pas de composante « non chrétiens ». Touchez une zone pour sa fourchette de rang','Indice d’écart de présence d’églises'],
 ppc:['Habitants par église à 15 minutes à pied','','Méthode des aires flottantes en deux étapes sur le réseau de chemins d’OpenStreetMap : 1 200 m à pied des logements aux églises de cette carte. Vide quand aucun habitant n’atteint d’église en 15 minutes','Églises et accès'],
 beyond:['Habitants sans église de cette carte à 15 minutes à pied, %','%','1 200 m à pied par les rues et chemins d’OpenStreetMap, depuis les habitants placés sur leurs bâtiments d’habitation, vers les églises de cette carte','Églises et accès'],
 ch:['Églises de cette carte pour 10 000 habitants','','Églises placées dans la zone, derniers chiffres d’habitants. La liste est incomplète : à lire avec les mesures d’accès à pied','Églises et accès'],
 pop:['Habitants (Suisse 2025, France 2022)','','Office fédéral de la statistique STATPOP et OCSTAT Genève (fin 2025) ; INSEE, recensement 2022','Population'],
 u15:['Moins de 15 ans','%','STATPOP / OCSTAT 2025 ; INSEE, recensement 2022','Population'],o65:['65 ans ou plus','%','STATPOP / OCSTAT 2025 ; INSEE, recensement 2022','Population'],
 etr:['Étrangers (côté suisse seulement)','%','STATPOP / OCSTAT 2025. Non affiché pour les communes françaises. Affiché pour aider les églises à accueillir les nouveaux arrivants ; ce n’est une mesure ni de religion ni de besoin','Population'],
 sa:['Taux d’aide sociale (côté suisse)','%','Office fédéral de la statistique, portraits régionaux (taux 2019). La Ville de Genève ne publie pas ce taux par secteur : tous les secteurs portent le chiffre de la ville ; les petites communes sans chiffre portent la moyenne de leur district ou canton (signalé)','Besoin'],
 pov:['Taux de pauvreté (côté français, seuil à 60 % du revenu médian)','%','INSEE Filosofi 2021. Quand l’INSEE ne diffuse pas le chiffre d’une petite commune, la moyenne de son intercommunalité est utilisée et signalée','Besoin'],
 med:['Revenu disponible médian par unité de consommation, par an (côté français)','€','INSEE Filosofi 2021','Besoin'],
 chg:['Habitants, évolution moyenne par an','%','Suisse 2015–2025 (STATPOP, OCSTAT) ; France 2011–2022 (recensements INSEE). Évolution annuelle moyenne','Croissance']};
"""+src[j:]
        rep("const PCT=new Set(['beyond','u15','o65','imm','etr','pov','hlm','own','chg'])","const PCT=new Set(['beyond','u15','o65','etr','sa','pov','chg'])")
        rep("map.attributionControl.addAttribution('Données : INSEE (recensement 2022, Filosofi 2021, Sirene), IGN, Île-de-France Mobilités, Région Île-de-France (Licence Ouverte), © contributeurs OpenStreetMap (ODbL)');","map.attributionControl.addAttribution('Données : Office fédéral de la statistique, OCSTAT Genève, swisstopo, INSEE (recensement 2022, Filosofi 2021, Sirene), IGN, © contributeurs OpenStreetMap (ODbL)');")
        rep("address:'à l’adresse de son établissement enregistré dans Sirene, géocodée par l’INSEE. Il peut s’agir d’un bureau plutôt que de la salle où l’église se réunit.',area:'au centre de son quartier, car l’adresse enregistrée est un domicile privé et n’est pas affichée.'",
            "address:'à l’adresse donnée par son annuaire, son registre ou son site, géocodée avec le service d’adresses suisse (swisstopo) ou français (Base Adresse Nationale). Il peut s’agir d’un bureau plutôt que de la salle où l’église se réunit.',area:'au centre de sa commune, faute d’adresse publique de culte ou parce que l’adresse enregistrée est un domicile privé, qui n’est pas affiché.'")
        rep("address:'adresse du répertoire',area:'centre du quartier (adresse privée masquée)',none:'non placée'},TITLE='Églises de Paris et données de Paris';","address:'adresse de l’annuaire ou du registre',area:'centre de la commune (pas d’adresse publique)',none:'non placée'},TITLE='Églises et données du Grand Genève';")
        rep("churchmaps.org/paris · données","churchmaps.org/geneva/fr · données");rep("a.download='carte_eglises_paris.png'","a.download='carte_eglises_grand_geneve.png'")
        rep("(c.ti=='d'?'Sirene':'OpenStreetMap')","(c.ti=='d'?'Annuaire':'OpenStreetMap')")
        rep("data-u=\"bor\" aria-pressed=\"'+(S.unit=='bor')+'\">'+BORO.length+' communes</button>","data-u=\"bor\" aria-pressed=\"'+(S.unit=='bor')+'\">'+BORO.length+' regroupements</button>")
        rep("(ks||['pov','hlm','beyond','ppc'])","(ks||['sa','pov','beyond','ppc'])")
        rep("(a[3]=='c'?' (moyenne de la commune : non diffusé pour ce quartier)':'')","(a[3]=='c'?' (moyenne du regroupement : non diffusé pour cette commune)':a[3]=='v'?' (chiffre de la Ville de Genève : non publié par secteur)':'')")
        rep("esc(c.dn||'introuvable sous ce nom dans le répertoire Sirene des organisations religieuses')","esc(c.dn||'introuvable sous ce nom dans les annuaires et registres d’églises lus pour cette carte')")
        rep("(c.p=='area'?'non affichée : l’adresse enregistrée est un domicile':'non indiquée dans les sources')","(c.p=='area'?'non affichée : pas d’adresse publique de culte, ou l’adresse enregistrée est un domicile':'non indiquée dans les sources')")
        rep("(c.nt?'quartier '+esc(c.nt)+', '+esc(c.b):'non placée')","(c.nt?esc(c.nt)+(c.nt!=c.cm?', '+esc(c.cm):'')+' ('+esc(c.b)+')':'non placée')")
        rep("D’après le nom de l’église.","D’après l’église, son annuaire ou son site.")
        rep("""(c.ti=='d'?'association religieuse inscrite au répertoire Sirene de l’INSEE (activité 94.91Z, organisations religieuses), active en décembre 2026'+(c.p=='building'?', rapprochée du bâtiment de l’église sur OpenStreetMap':'')+' ; non vérifiée sur place':'introuvable sous ce nom dans le répertoire Sirene. Affichée parce qu’OpenStreetMap la cartographie comme lieu de culte chrétien.'+(c.g=='C'?' Hors de Paris, les paroisses catholiques relèvent de l’association diocésaine et ne sont pas inscrites une à une.':' Elle peut relever d’une église inscrite sous un autre nom, ou avoir déménagé ou fermé.'))""",
            """(c.ti=='d'?'listée par : '+esc(c.dn.split(' · ')[0])+', lu en décembre 2026'+(c.p=='building'?', rapprochée du bâtiment de l’église sur OpenStreetMap':'')+' ; non vérifiée sur place':'introuvable sous ce nom dans les annuaires et registres lus pour cette carte. Affichée parce qu’OpenStreetMap la cartographie comme lieu de culte chrétien.'+(c.g=='C'?' Les paroisses catholiques de Vaud et de France ne publient pas de liste ouverte qui puisse être rapprochée : la plupart de leurs églises sont donc « OpenStreetMap seulement ».':' Elle peut relever d’une église listée sous un autre nom, ou avoir déménagé ou fermé.'))""")
        rep("encodeURIComponent('Paris')","encodeURIComponent('Grand Genève')")
        rep("Quartier (IRIS '+esc(n.id)+') · '+esc(n.b)+'</div>","'+(n.id.startsWith('GVA')?'Secteur de la Ville de Genève':'Commune')+' · '+esc(n.b)+' · '+esc(n.r)+'</div>")
        rep("'<dl><dt>Habitants, recensement 2022</dt><dd>'+fmt('pop',n.m.pop[0])+'</dd>'+ntaRows(n,['chg','u15','o65','imm','etr','pov','med','hlm','own'])","'<dl><dt>Habitants, '+(n.cy=='CH'?'fin 2025':'recensement 2022')+'</dt><dd>'+fmt('pop',n.m.pop[0])+'</dd>'+ntaRows(n,['chg','u15','o65','etr','sa','pov','med'])")
        rep("<dt>Composantes (0–100)</dt><dd>pauvreté '","<dt>Composantes (0–100)</dt><dd>besoin '")
        rep("Zoomer sur ce quartier","Zoomer sur cette zone")
        rep("+' au répertoire Sirene, '+","+' dans un annuaire ou registre, '+")
        rep("""'<div class="ednote">Le recensement français ne pose aucune question sur la religion : cette carte n’affiche donc aucune part de chrétiens. Le quartier est un IRIS, l’unité de l’INSEE d’environ 2 000 habitants.</div>':'<p>Peu ou pas d’habitants (moins de 100 au recensement 2022) : parcs, bois, zones d’activité ou industrielles.</p>'""",
            """'<div class="ednote">Aucune statistique officielle ne donne la religion par commune, d’un côté comme de l’autre de la frontière : cette carte n’affiche donc aucune part de chrétiens.</div>':'<p>Peu ou pas d’habitants (moins de 100).</p>'""")
        rep("c.ti=='d'?'Répertoire Sirene':'OpenStreetMap seulement'","c.ti=='d'?'Annuaire ou registre':'OpenStreetMap seulement'",2)
        rep("const h=['nom','famille','repertoire','tradition','adresse','code_postal','commune','quartier','iris','langues'","const h=['nom','famille','annuaire','tradition','adresse','code_postal','regroupement','commune_ou_secteur','id_zone','langues'")
        rep("a.download='eglises_paris.csv'","a.download='eglises_grand_geneve.csv'")
        rep("'Métro et RER seulement ('","'Gares de train seulement ('")
        rep("'Les '+LY.st.length+' gares et stations'","'Les '+LY.st.length+' gares et arrêts de tram'")
        rep("D.cong.forEach(c=>{c.L=c.lt||[]});","D.cong.forEach(c=>{c.L=c.lt||[];c.fm=c.ff;c.dn=c.dnf||c.dn});")
        rep("<dt>Répertoire</dt>","<dt>Annuaire ou registre</dt>")
    if lang=='en':
        for a,b in [("'Communes: ':'Neighbourhoods: '","'Groups: ':'Areas: '"),("Commune figures are residents-weighted means of their neighbourhoods","Group figures are residents-weighted means of their areas"),("Its neighbourhood:","Its area:"),("middle neighbourhood","middle area"),("Each dot is a neighbourhood","Each dot is an area"),("neighbourhoods","areas")]:
            src=src.replace(a,b)
    else:
        for a,b in [("'Communes : ':'Quartiers : '","'Regroupements : ':'Zones : '"),("Les chiffres des communes sont des moyennes de leurs quartiers","Les chiffres des regroupements sont des moyennes de leurs zones"),("Son quartier :","Sa zone :"),("dans le quartier médian","dans la zone médiane"),("Chaque point est un quartier","Chaque point est une zone"),("['b','Commune'],['nt','Quartier']","['b','Regroupement'],['nt','Commune ou secteur']"),("quartiers","zones")]:
            src=src.replace(a,b)
    # common
    rep("const SGB=[[48.70,2.17],[49.01,2.60]];","const SGB=[[45.97,5.80],[46.50,6.55]];")
    rep("maxBounds:[[48.45,1.8],[49.25,2.95]]","maxBounds:[[45.70,5.30],[46.80,7.05]],minZoom:9")
    src=src.replace("minZoom:10,maxZoom:18","maxZoom:18",1)
    left=[m.start() for m in re.finditer(r'Paris|paris|Sirene|IRIS|INSEE\\u2019s',src)]
    for k in left: print(lang,'LEFT',repr(src[k-60:k+40]))
    open(O+f'app_{lang}.js','w').write(src)
make('en');make('fr');print('ok')
