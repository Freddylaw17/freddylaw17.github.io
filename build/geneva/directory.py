# Directory entries outside OpenStreetMap, each with its source. Addresses are church or office addresses
# from the source; entries whose only address is a private person's are kept at commune level (addr None).
import json,re
D=[]
def add(n,fam,addr,src,w='',lang=None,place=None,note=''):
    D.append(dict(n=n,fam=fam,addr=addr,src=src,w=w,lang=lang or [],place=place,note=note))
# 1. Swiss Evangelical Network (RES) church list, evangelique.ch/eglises (Grand Genève part)
RESFAM={'Armée du Salut':'S','Assemblée de Dieu':'T','EELG':'F','Réveil':'F','baptiste':'B','Action Biblique':'F','Apostolique':'T','Hillsong':'T','Audacious':'T','Gospel Center':'T','Charismatic':'T','Doxa':'T','Westlake':'F','Fraternelle':'F','Marronniers':'F','Arc-en-Ciel':'F','Plainpalais':'F','Renaissance':'F','Missionnaire Evangélique':'T','Monte de Sion':'T','Buenas Nuevas':'T','Restauration':'T','Plénitude':'T','Lumen':'F','Pélisserie':'F','Meyrin':'F','Grâce':'F','Espérance':'F','roumaine':'F','Nations':'T','Tower of Refuge':'T','Mission Vie':'T'}
LANG={'roumaine':['Romanian'],'Iglesia':['Spanish'],'Monte de Sion':['Spanish'],'Mission Vie':['Spanish'],'Hillsong':['English','French'],'Audacious':['English'],'Nations':['English','French'],'Doxa':['English','French'],'Westlake':['English'],'Tower of Refuge':['English'],'Charismatic':['English']}
for x in json.load(open('/tmp/gva/raw/res_list.json')):
    a=x['a']
    if not re.search(r'\b12\d\d\b|Gen[eè]v|Nyon|Gland|Rolle|Avanchets|Chêne|Lancy|Vernier|Meyrin|Onex|Grand-Saconnex',a) or 'Lausanne' in a: continue
    if x['n'].endswith('**'): pass
    fam=next((v for k,v in RESFAM.items() if k.lower() in x['n'].lower()),'F')
    lang=next((v for k,v in LANG.items() if k.lower() in x['n'].lower()),[])
    nm=re.sub(r'\s*\*+$','',x['n']).strip()
    w=x['w'].split('?')[0].replace('%20','').strip()
    add(nm,fam,a.replace(', Suisse',''),'res',w,lang)
# 2. Catholic Church in Geneva parish list (eglisecatholique-ge.ch); language communities and chaplaincies kept as communities
for p in json.load(open('/tmp/gva/raw/ecr_parishes.json')):
    t=p['title'].split(' | ')[0]
    if 'Œcuménique' in t or 'œcuménique' in t or 'Aumônerie' in t: continue
    a=p['addr']; addr=None
    if len(a)>=3 and re.search(r'\b12\d\d\b',a[2]): addr=a[1]+', '+re.sub(r'Case postale.*','',a[2]).strip()
    lang=[]
    for k,v in {'anglophone':['English'],'germanophone':['German'],'lusophone':['Portuguese'],'hispanophone':['Spanish'],'italophone':['Italian']}.items():
        if k in t: lang=v
    w=(p['web'] or [''])[0].strip()
    if 'diocese-lgf' in w: w=''
    add(t,'C',addr,'ecr',w,lang)
# extra address fixes from the same parish pages
for d in D:
    if d['n']=='Paroisse de Chêne-Thônex (Saint-François de Sales)': d['addr']='Avenue du Petit-Senn 16, 1225 Chêne-Bourg'
    if d['n']=='Communauté catholique hispanophone': d['addr']='Rue du Général-Dufour 18, 1204 Genève'
    if d['n']=='Paroisse de Sainte-Jeanne de Chantal': d['addr']='Avenue d\'Aïre 31, 1203 Genève'
    if d['n']=='Paroisse de Plan-les-Ouates': d['addr']='Route de Saint-Julien 141, 1228 Plan-les-Ouates'
# 3. English-language and other congregations (Angloinfo Geneva religion directory, kept only if the church's own website answers)
for n,fam,a,w,lang in [
 ('Holy Trinity Church (Anglican)','E','Rue du Mont-Blanc 14bis, 1201 Genève','https://holytrinitygeneva.org',['English']),
 ('Emmanuel Episcopal Church','E','Rue de Monthoux 3, 1201 Genève','https://www.emmanuelchurch.ch',['English']),
 ('Crossroads Church','F','Chemin de la Brunette, 01210 Ferney-Voltaire','https://www.crossroadschurch.fr',['English']),
 ('Church of the Living Saviour','F','Avenue Ernest-Pictet 20, 1203 Genève','https://www.clsgeneva.org',['English']),
 ('Redeemer Grace Church','F','Chemin Jean-Baptiste-Vandelle 8, 1290 Versoix','https://www.redeemer-grace.org',['English']),
 ('Lutheran Church of Geneva','L','Rue Verdaine 20, 1204 Genève','https://www.genevalutheran.ch',['English','German']),
 ('Church of Scotland Geneva (Auditoire de Calvin)','P','Place de la Taconnerie 1, 1204 Genève','https://www.churchofscotlandgeneva.com',['English']),
 ('Evangelical Baptist Church of Geneva','B','Rue Tabazan 7, 1204 Genève','https://www.ebcg.ch',['English']),
 ('La Côte Anglican Church','E',None,'https://www.lacotechurch.ch',['English']),
 ('ICF Genève','T',None,'https://www.icf-geneve.ch',['French']),
 ('Russian Orthodox Cathedral of the Exaltation of the Holy Cross','O','Rue Toepffer 9, 1206 Genève','https://www.diocesedegeneve.net',['Russian']),
]:
    add(n,fam,a,'web',w,lang,place=None if a else 'commune:Gingins' if 'Côte' in n else 'commune:Genève')
# 4. French register of associations (SIRENE, activity 94.91Z, active establishments): Christian congregations only, hand-checked
for n,fam,a,ins,lang in [
 ('Église évangélique Vie Nouvelle','F','688 Avenue de Bonnatrait, 74140 Sciez','74263',[]),
 ('Assemblée de Dieu des Alpes (Assemblée chrétienne du Léman)','T','3 Avenue du Léman, 74200 Thonon-les-Bains','74281',[]),
 ('Église évangélique E-Elim (Luso Vida)','T','14 Route de Tully, 74200 Thonon-les-Bains','74281',['Portuguese']),
 ('Centre missionnaire évangélique Roms international','T','8 Rue Vallon, 74200 Thonon-les-Bains','74281',[]),
 ('Assemblée de Dieu de Thonon','T','2 Impasse du Clos Brûlé, 74200 Thonon-les-Bains','74281',[]),
 ('Église évangélique baptiste de Thonon','B','24 Avenue d\'Évian, 74200 Thonon-les-Bains','74281',[]),
 ('Jardin d\'Éden, centre évangélique de prière','T','269 Rue Ingénieur Sansoube, 74800 La Roche-sur-Foron','74224',[]),
 ('Église réformée du Pays de Gex (Église protestante unie)','P','13 Rue de Gex, 01210 Ferney-Voltaire','01160',[]),
 ('Crossroads Christian Community (Thoiry)','F','9 Rue de l\'Artisanat, 01710 Thoiry','01419',['English']),
 ('Église évangélique de Réveil en Pays de Gex','F','400 Avenue des Alpes, 01170 Gex','01173',[]),
 ('Église évangélique protestante de Prévessin','F','384 Chemin des Pugins, 01280 Prévessin-Moëns','01313',[]),
 ('Église évangélique de Réveil de Thoiry','F',None,'01354',[]),
 ('Église évangélique mennonite','M','13 Rue de Lyon, 01630 Saint-Genis-Pouilly','01354',[]),
 ('Église évangélique Elim, Centre Vie et Foi','T','1 Chemin des Saules, 74100 Ambilly','74008',[]),
 ('Église protestante évangélique d\'Annemasse','F','21 Avenue Pasteur, 74100 Annemasse','74012',[]),
 ('Assemblée de Dieu d\'Annemasse','T','23 Avenue de la Gare, 74100 Annemasse','74012',[]),
 ('Église évangélique Source de Vie','T',None,'74012',['Portuguese']),
 ('Église protestante malgache (FPMA) Annemasse','P','8 Rue de l\'Émeraude, 74100 Annemasse','74012',['Malagasy']),
 ('Église protestante unie Genevois et Giffre','P','28 Avenue de la Gare, 74100 Annemasse','74012',[]),
 ('Église évangélique Action Biblique','F','19 Rue des Tournelles, 74100 Ville-la-Grand','74305',[]),
 ('Église Lumière','I','38 Route de la Marguerite, 74160 Beaumont','74031',[]),
 ('Église réformée de Bellegarde (Église protestante unie)','P','82 Rue de la République, 01200 Valserhône','01033',[]),
 ('Orthodox parish of Saint Justin of Ćelije','O','82 Rue du Grand Pré, 74800 Saint-Pierre-en-Faucigny','74250',['Serbian']),
]:
    add(n,fam,a,'sirene',lang=lang,place=None if a else 'insee:'+ins)
json.dump(D,open('/tmp/gva/raw/directory.json','w'),ensure_ascii=False,indent=0)
import collections; print(len(D),collections.Counter(d['src'] for d in D))
