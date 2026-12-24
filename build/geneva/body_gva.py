import sys,json
S='/tmp/gva/site/';O='/tmp/gva/site2/'
D=json.load(open('/tmp/gva/out/D.json'))
N=len(D['cong']);ND=sum(c['ti']=='d' for c in D['cong']);NS=N-ND;NU=len(D['nta']['features'])
def fmt(n,l): return f'{n:,}' if l=='en' else f'{n:,}'.replace(',','\u202f')
def run(l,R):
    s=open(S+f'body_{l}.html').read()
    for a,b in R:
        if s.count(a)!=1: sys.exit(f'[{l}] {s.count(a)}: {a[:90]}')
        s=s.replace(a,b)
    for w in ['Paris','IRIS','Sirene','Île-de','arrondissement']:
        if w in s: print(l,'LEFT',w,s[s.index(w)-60:s.index(w)+40])
    open(O+f'body_{l}.html','w').write(s)
i=open(S+'body_en.html').read()
ns_en=i[i.index('<noscript>'):i.index('</noscript>')+11]
run('en',[
 (ns_en,f'<noscript><div style="max-width:760px;margin:24px auto;padding:0 18px;font:16px/1.5 system-ui,sans-serif"><h1>Grand Genève Churches and Data</h1><p>A free, open map of {N} churches with a public source in Grand Genève, the cross-border Geneva area: the canton of Geneva, the district of Nyon (Vaud) and the French Genevois in Ain and Haute-Savoie. {ND} are listed in a church directory or register (Catholic Church in Geneva, Swiss Evangelical Network, INSEE Sirene, church websites) and {NS} come from OpenStreetMap only, across {NU} communes and City of Geneva sectors. Area colours show residents, need, growth, walking access to churches and a Church Presence Gap Index.</p><p>It is a sourced directory with stated gaps, not a census. The interactive map needs JavaScript. <a href="/geneva/fr/" hreflang="fr" lang="fr">Version française</a></p><p>Also: <a href="/london/">London church map</a> · <a href="/">Church Maps home</a>. Made by Freddy Law.</p></div></noscript>'),
 ('Paris Churches and <em>Paris Data</em>','Grand Genève Churches <em>and Data</em>'),
 (' · Paris and the inner ring · a sourced directory with stated gaps · 22 December 2026 · <a href="/paris/" hreflang="fr" lang="fr">Français</a></div>',' · Geneva, Nyon and the French Genevois · a sourced directory with stated gaps · 22 December 2026</div>'),
 ('<button type="button" class="uxcopy" id="uxcopy">Copy link</button>','<a class="uxcopy langsw" id="langsw" href="/geneva/fr/" hreflang="fr" lang="fr" title="Version française (same view)">Français</a><button type="button" class="uxcopy" id="uxcopy">Copy link</button>'),
 ('<span id="nd"></span> in the INSEE Sirene register of religious organisations and <span id="ns"></span> from OpenStreetMap only.','<span id="nd"></span> listed in a church directory or register and <span id="ns"></span> from OpenStreetMap only.'),
 ('Few dots in an area means "not collected", not "no church". France’s census has no religion question, so no religion figures are shown.','Few dots in an area means "not collected", not "no church". Neither Switzerland nor France publishes religion by commune, so no religion figures are shown.'),
 ('<option value="d">Sirene register</option>','<option value="d">Directory or register</option>'),
 ('<label class="lbl" for="fb">Commune</label>','<label class="lbl" for="fb">Area group</label>'),
 ('<option value="address">At the register address</option><option value="area">Neighbourhood centre (home address)</option>','<option value="address">At the directory or register address</option><option value="area">Commune centre (no public address)</option>'),
 ('<option value="b">Sort: commune</option><option value="nt">Sort: neighbourhood</option>','<option value="b">Sort: area group</option><option value="nt">Sort: commune or sector</option>'),
 ('On each row: the church, its family and neighbourhood, and the evidence for it (the Sirene register, or OpenStreetMap only).','On each row: the church, its family and commune, and the evidence for it (a directory or register, or OpenStreetMap only).'),
 ('<h2>Paris data: colour the neighbourhoods</h2>','<h2>Grand Genève data: colour the areas</h2>'),
 ('Colour the 2,683 residential neighbourhoods by','Colour the 224 communes and city sectors by'),
 ('Outlines the neighbourhoods in the highest quarter','Outlines the areas in the highest quarter'),
 ('<option value="nta">2,752 neighbourhoods (IRIS)</option><option value="bor">142 communes and arrondissements (residents-weighted)</option>','<option value="nta">224 communes and City of Geneva sectors</option><option value="bor">11 area groups: City of Geneva, other Geneva communes, Nyon district and 8 French intercommunalities (residents-weighted)</option>'),
 ('<span id="ncc"></span> neighbourhoods that stay','<span id="ncc"></span> areas that stay'),
 ('Point at a neighbourhood to see its name. Tap it for its numbers. The Church Presence Gap Index follows the London map with three parts of equal weight (poverty, residents per church within a 15-minute walk, growth); France counts no religion, so the London “not Christian” part is left out.','Point at an area to see its name. Tap it for its numbers. The Church Presence Gap Index follows the London map with three parts of equal weight (need, residents per church within a 15-minute walk, growth); neither country publishes religion by commune, so the London “not Christian” part is left out.'),
 ('Neighbourhood colours turn half see-through.','Area colours turn half see-through.'),
 ('Commune and arrondissement outlines','Area group outlines'),('Commune names (when zoomed in)','Area group names (when zoomed in)'),
 ('Fade neighbourhoods with few or no residents','Fade areas with few or no residents'),
 ('Métro, RER, tram and train lines','Train lines (Léman Express and others) and tram lines'),
 ('<option value="ada">Métro and RER only</option>','<option value="ada">Train stations only</option>'),
 ('<h2 style="margin-top:16px">Growth</h2>\n      <div class="fld"><label class="lbl" for="xnh">New stations</label>','<div hidden><div class="fld"><label class="lbl" for="xnh">New stations</label>'),
 ('<div hidden><select id="xsc">','</div><div hidden><select id="xsc">'),
 ('Point at a station for its name. New stations (mostly the Grand Paris Express): point at one for the number of churches on this map within 500 m. Sources: Île-de-France Mobilités (lines and stations); Région Île-de-France (stations in project, status “works”).','Point at a station for its name. Lines and stations: © OpenStreetMap contributors.'),
 ('aria-label="Map of Paris neighbourhoods and churches"','aria-label="Map of Grand Genève areas and churches"'),
 ('the selected church or neighbourhood','the selected church or area')])
i=open(S+'body_fr.html').read()
ns_fr=i[i.index('<noscript>'):i.index('</noscript>')+11]
F=lambda n:fmt(n,'fr')
run('fr',[
 (ns_fr,f'<noscript><div style="max-width:760px;margin:24px auto;padding:0 18px;font:16px/1.5 system-ui,sans-serif"><h1>Églises et données du Grand Genève</h1><p>Une carte libre et gratuite de {N} églises ayant une source publique dans le Grand Genève, l’agglomération transfrontalière : le canton de Genève, le district de Nyon (Vaud) et le Genevois français dans l’Ain et la Haute-Savoie. {ND} sont listées dans un annuaire ou un registre d’églises (Église catholique romaine à Genève, Réseau évangélique suisse, Sirene de l’INSEE, sites des églises) et {NS} viennent d’OpenStreetMap seulement, dans {NU} communes et secteurs de la Ville de Genève. Les couleurs montrent les habitants, le besoin, la croissance, l’accès à pied aux églises et un indice d’écart de présence d’églises.</p><p>C’est un répertoire sourcé aux lacunes déclarées, pas un recensement. La carte interactive nécessite JavaScript. <a href="/geneva/" hreflang="en" lang="en">English version</a></p><p>Voir aussi : <a href="/london/">carte des églises de Londres</a> · <a href="/">accueil Church Maps</a>. Réalisé par Freddy Law.</p></div></noscript>'),
 ('Églises de Paris et <em>données de Paris</em>','Églises et <em>données du Grand Genève</em>'),
 (' · Paris et petite couronne · un répertoire sourcé aux lacunes déclarées · 22 décembre 2026 · <a href="/paris/en/" hreflang="en" lang="en">English</a></div>',' · Genève, Nyon et Genevois français · un répertoire sourcé aux lacunes déclarées · 22 décembre 2026</div>'),
 ('<button type="button" class="uxcopy" id="uxcopy">Copier le lien</button>','<a class="uxcopy langsw" id="langsw" href="/geneva/" hreflang="en" lang="en" title="English version (same view)">English</a><button type="button" class="uxcopy" id="uxcopy">Copier le lien</button>'),
 ('<span id="nd"></span> inscrites au répertoire Sirene des organisations religieuses de l’INSEE et <span id="ns"></span> issues d’OpenStreetMap seulement.','<span id="nd"></span> listées dans un annuaire ou un registre d’églises et <span id="ns"></span> issues d’OpenStreetMap seulement.'),
 ('Le recensement français ne pose pas de question sur la religion : aucun chiffre religieux n’est affiché.','Ni la Suisse ni la France ne publient la religion par commune : aucun chiffre religieux n’est affiché.'),
 ('<option value="d">Répertoire Sirene</option>','<option value="d">Annuaire ou registre</option>'),
 ('<label class="lbl" for="fb">Commune</label>','<label class="lbl" for="fb">Regroupement</label>'),
 ('<option value="address">À l’adresse du répertoire</option><option value="area">Centre du quartier (adresse privée)</option>','<option value="address">À l’adresse de l’annuaire ou du registre</option><option value="area">Centre de la commune (pas d’adresse publique)</option>'),
 ('<option value="b">Tri : commune</option><option value="nt">Tri : quartier</option>','<option value="b">Tri : regroupement</option><option value="nt">Tri : commune ou secteur</option>'),
 ('l’église, sa famille et son quartier, et sa source (le répertoire Sirene, ou OpenStreetMap seulement).','l’église, sa famille et sa commune, et sa source (un annuaire ou registre, ou OpenStreetMap seulement).'),
 ('<h2>Données de Paris : colorer les quartiers</h2>','<h2>Données du Grand Genève : colorer les zones</h2>'),
 ('Colorer les 2 683 quartiers habités selon','Colorer les 224 communes et secteurs selon'),
 ('Entoure les quartiers dans','Entoure les zones dans'),
 ('<option value="nta">2 752 quartiers (IRIS)</option><option value="bor">142 communes et arrondissements (pondérés par les habitants)</option>','<option value="nta">224 communes et secteurs de la Ville de Genève</option><option value="bor">11 regroupements : Ville de Genève, autres communes genevoises, district de Nyon et 8 intercommunalités françaises (pondérés par les habitants)</option>'),
 ('<span id="ncc"></span> quartiers qui restent','<span id="ncc"></span> zones qui restent'),
 ('Survolez un quartier pour voir son nom. Touchez-le pour ses chiffres. L’indice d’écart de présence d’églises suit la carte de Londres avec trois composantes de même poids (pauvreté, habitants par église à 15 minutes à pied, croissance) ; la France ne compte pas la religion, la composante londonienne « non chrétiens » est donc omise.','Survolez une zone pour voir son nom. Touchez-la pour ses chiffres. L’indice d’écart de présence d’églises suit la carte de Londres avec trois composantes de même poids (besoin, habitants par église à 15 minutes à pied, croissance) ; aucun des deux pays ne publie la religion par commune, la composante londonienne « non chrétiens » est donc omise.'),
 ('Les couleurs des quartiers deviennent','Les couleurs des zones deviennent'),
 ('Limites des communes et arrondissements','Limites des regroupements'),('Noms des communes (en zoom rapproché)','Noms des regroupements (en zoom rapproché)'),
 ('Estomper les quartiers peu ou pas habités','Estomper les zones peu ou pas habitées'),
 ('Lignes de métro, RER, tramway et train','Lignes de train (Léman Express et autres) et de tram'),
 ('<option value="ada">Métro et RER seulement</option>','<option value="ada">Gares de train seulement</option>'),
 ('<h2 style="margin-top:16px">Croissance</h2>\n      <div class="fld"><label class="lbl" for="xnh">Nouvelles gares</label>','<div hidden><div class="fld"><label class="lbl" for="xnh">Nouvelles gares</label>'),
 ('<div hidden><select id="xsc">','</div><div hidden><select id="xsc">'),
 ('Survolez une gare pour son nom. Nouvelles gares (surtout le Grand Paris Express) : survolez-en une pour le nombre d’églises de cette carte à moins de 500 m. Sources : Île-de-France Mobilités (lignes et gares) ; Région Île-de-France (gares en projet, statut « Travaux »).','Survolez une gare pour son nom. Lignes et gares : © contributeurs OpenStreetMap.'),
 ('du quartier choisi','de la zone choisie'),('aria-label="Carte des quartiers et des églises de Paris"','aria-label="Carte des zones et des églises du Grand Genève"')])
print('ok')
