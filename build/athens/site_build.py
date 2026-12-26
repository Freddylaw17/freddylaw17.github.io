# Build churchmaps.org/athens (English) and /athens/el/ (Greek) from the live Frankfurt English page (same layout and app),
# following the Bucharest build. Greek: the five card/findings/method functions are written in Greek in site_text.py,
# the remaining interface atoms are translated by el_dict.py in el_atoms().
import json,re,sys,os,csv,math
W='/tmp/at/';SITE='/home/user/site/'
VERSION='1.0';DATE='23 December 2026';DATE_EL='23 Δεκεμβρίου 2026';ISO='2026-12-23'
B=json.load(open(W+'D_base.json'))
FAM=[('O','Church of Greece (Orthodox)','Εκκλησία της Ελλάδος (Ορθόδοξη)','#b23a3a'),('Q','Old Calendarist Orthodox','Παλαιοημερολογίτες Ορθόδοξοι','#a0522d'),
 ('E','Other Orthodox churches','Άλλες ορθόδοξες εκκλησίες','#8a6d1f'),('R','Oriental Orthodox','Αρχαίες ανατολικές εκκλησίες','#c98b2b'),('C','Catholic','Καθολικοί','#7d3c98'),
 ('A','Anglican','Αγγλικανοί','#5c6bc0'),('L','Reformed and Lutheran','Μεταρρυθμισμένοι και Λουθηρανοί','#2f6fb0'),('P','Baptist','Βαπτιστές','#d2691e'),
 ('T','Pentecostal and charismatic','Πεντηκοστιανοί και χαρισματικοί','#c2185b'),('V','Other evangelical','Άλλοι ευαγγελικοί','#6b8e23'),('D','Seventh-day Adventist','Αντβεντιστές της Έβδομης Ημέρας','#2e8b57')]
SRC_EN={'osm':'OpenStreetMap','ov':'Overture Maps places','wd':'Wikidata'}
SRC_EL={'osm':'OpenStreetMap','ov':'Σημεία Overture Maps','wd':'Wikidata'}
EV_EL={'OpenStreetMap denomination tag':'ετικέτα ομολογίας του OpenStreetMap','name or dedication':'όνομα ή αφιέρωση','name':'όνομα','name or listing':'όνομα ή καταχώριση',
 'name or tag':'όνομα ή ετικέτα','name or OpenStreetMap tag':'όνομα ή ετικέτα του OpenStreetMap','':''}
# denomination fixes found by checking the labels (23 Dec 2026)
DEN_FIX={'Καθολική Εκκλησία Αγίου Παύλου':('Catholic Church (Archdiocese of Athens)','Καθολική Εκκλησία (Αρχιεπισκοπή Αθηνών)'),
 'Ελληνική Χριστιανική Εκκλησία':('Hellenic Christian Church','Ελληνική Χριστιανική Εκκλησία'),
 'Rhema Greece':('Rhema (Word of Faith) church','Εκκλησία Rhema (Word of Faith)'),
 'Gbi Sehati Athena':('Gereja Bethel Indonesia (GBI, Pentecostal)','Gereja Bethel Indonesia (GBI, πεντηκοστιανή)')}
# removed after checking every name not in Greek script (23 Dec 2026): person names, an organisation, a children's home, a duplicate and a misplaced listing
DROP={'osmn8172092050','osmn1166228134','osmw459402017','ov0f6a91442dfe48f1ae8595','ov2a78797d63c04c0f9175d3','ovc24a88c626fa4e7cae2cbb','osmn12519035242','ovf3fe7bea370d4cfd981ce6','ovdfbcd332f7234c07bed5fd'}
DEN_TAG={'church_of_christ':('Churches of Christ','Εκκλησίες του Χριστού')}
DEN_EL_FIX={'Independent Pentecostal or charismatic church':'Ανεξάρτητη πεντηκοστιανή ή χαρισματική εκκλησία','Independent evangelical church':'Ανεξάρτητη ευαγγελική εκκλησία'}
LANGS=[('English',r'international|english|anglican|fellowship|\bchurch\b|ministr|chapel|center|outreach|temple|lighthouse|embassy|redeemed',0),
 ('Arabic or Coptic',r'arab|αραβ|copt|κοπτ',1),('Armenian',r'armen|αρμεν',1),('Russian',r'russian|ρωσ[ιί]κ|ρώσων',1),('Romanian',r'romanian|rom[aâ]n[aă]|biserica|ρουμαν',1),
 ('Georgian',r'georgian|γεωργιαν',1),('Bulgarian',r'bulgar|βουλγαρ',1),('Ethiopian',r'ethiop|αιθιοπ',1),('German',r'german|deutsch|γερμαν',1),
 ('Swedish',r'sweden|swedish|σουηδ',1),('Korean',r'korea',1),('French',r'[ée]glise',1),('Albanian',r'albanian|αλβαν',1),('Indonesian',r'\bgbi\b|indonesia',1),
 ('Polish',r'polsk|polish|πολων',1),('Italian',r'italian|parrocchia|ιταλ',1),('Filipino',r'filipino|φιλιππιν',1),('African (English-speaking)',r'redeemed christian church of god|christ embassy|deeper life',1)]
LANG_EL={'English':'αγγλικά','Arabic or Coptic':'αραβικά ή κοπτικά','Armenian':'αρμενικά','Russian':'ρωσικά','Romanian':'ρουμανικά','Georgian':'γεωργιανά','Bulgarian':'βουλγαρικά',
 'Ethiopian':'αιθιοπική κοινότητα','German':'γερμανικά','Swedish':'σουηδικά','Korean':'κορεατικά','French':'γαλλικά','Albanian':'αλβανικά','Indonesian':'ινδονησιακά','Polish':'πολωνικά','Italian':'ιταλικά',
 'Filipino':'φιλιππινέζικα','African (English-speaking)':'αφρικανική κοινότητα (αγγλόφωνη)'}
def langs(c):
    out=[]
    for l,rx,anyfam in LANGS:
        txt=(c['n'] or '') if not anyfam else (c['n'] or '')+' '+(c.get('den_en') or '')
        if not anyfam and c['g'] in 'OQERC': continue
        if re.search(rx,txt,re.I) and l not in out: out.append(l)
    if 'African (English-speaking)' in out and 'English' in out: out.remove('English')
    return out
FLAT=re.compile(r'\b(διαμ|γραφ|όροφ|οροφ|apt|flat|floor)\.?\s*\d',re.I)
def clean_addr(a):
    a=(a or '').strip(' ,')
    if FLAT.search(a): a=re.split(FLAT,a)[0].strip(' ,')
    if re.search(r'τηλ|tel|e-?mail|@|\d{3}[ .]\d{3}[ .]\d{4}',a,re.I): return ''
    return a
def make_D(lang):
    el=lang=='el'
    fam=[[k,(r if el else e),c] for k,e,r,c in FAM];FN={f[0]:f[1] for f in fam}
    feats=json.loads(json.dumps(B['feats']));boro=json.loads(json.dumps(B['boro']))
    for f in feats:
        p=f['properties']
        if el: p['n'],p['b']=p['nr'],p['br']
        del p['nr'],p['br']
    for f in boro:
        if el: f['properties']['n']=f['properties']['nr']
        del f['properties']['nr']
    names={f['properties']['id']:f['properties']['n'] for f in feats};okr={f['properties']['id']:f['properties']['b'] for f in feats}
    cong=[]
    for c in B['cong']:
        if c['uid'] is None or re.sub(r'[^A-Za-z0-9]','',c['ids'][0])[:24] in DROP: continue
        u=str(c['uid']);S=SRC_EL if el else SRC_EN
        srcs=c['srcs'];two=len(srcs)>=2
        dn='; '.join(S[s]+(' '+c['wd'] if s=='wd' and c.get('wd') else '') for s in srcs)
        de,dg=c.get('den_en') or '',c.get('den_el') or ''
        if c['n'] in DEN_FIX: de,dg=DEN_FIX[c['n']]
        elif (c.get('den') or '') in DEN_TAG: de,dg=DEN_TAG[c['den']]
        dg=DEN_EL_FIX.get(de,dg) if not dg or dg==de else dg
        t=(dg if el else de) or FN[c['g']]
        a=clean_addr(c.get('a') or '') if 'osm' in srcs else ''
        nm=c['n']
        if not nm: nm='Ναός (χωρίς όνομα στο OpenStreetMap)' if el else 'Church (no name on OpenStreetMap)'
        nm=re.sub(r'\s+',' ',nm).strip()
        en=c.get('en') or ''
        lt=langs(c);lt=[LANG_EL[l] for l in lt] if el else lt
        w=c.get('w') or ''
        if w.startswith('mailto') or re.search(r'gmail|yahoo|hotmail|outlook\.|facebook\.com/(profile|people)|wordpress\.com/?$',w,re.I): w=''
        ev=c.get('ev') or ''
        cong.append(dict(id=re.sub(r'[^A-Za-z0-9]','',c['ids'][0])[:24],n=nm,ne=en,g=c['g'],fm=FN[c['g']],dn=dn,a=a,z='',b=okr[u],nt=names[u],ui=u,la=round(c['la'],6),lo=round(c['lo'],6),
            p='building' if 'osm' in srcs else 'listing',w=w,t=t,tb='tag',ti='d' if two else 's',ev=(EV_EL.get(ev,ev) if el else ev),lt=lt,ch='',sv=''))
    ids=set()
    for c in cong:
        while c['id'] in ids: c['id']+='x'
        ids.add(c['id'])
    lines=json.loads(json.dumps(B['lines']))
    for L in lines:
        if el: L['n']=L['nr']
        del L['nr']
    return dict(nta=dict(type='FeatureCollection',features=feats),boro=boro,fam=fam,cong=cong,lay=dict(lines=lines,st=B['st'],hs=[],sch=[]),gap=B['gap'])
exec(open(W+'s/site_text.py').read());exec(open(W+'s/facts.py').read())
OPENCONG={l:_oc(l) for l in ('en','el')};REFLINE={l:_rl(l) for l in ('en','el')};OPENNTA={l:_on(l) for l in ('en','el')};FINDINGS={l:_fi(l) for l in ('en','el')};ABOUT={l:_ab(l) for l in ('en','el')}
def build(lang):
    el=lang=='el';t=lambda en,r: r if el else en
    src=open(W+'fr_en_nodata.html').read()
    D=make_D(lang)
    N=len(D['cong']);ND=sum(1 for c in D['cong'] if c['ti']=='d')
    NA=len(D['nta']['features']);NRES=sum(1 for f in D['nta']['features'] if f['properties']['res']);NR=D['gap']['n']
    POP=sum(f['properties']['m']['pop'][0] or 0 for f in D['nta']['features'])
    RATE=N/POP*1e4
    fN=lambda x:(f'{x:,}'.replace(',','.') if el else f'{x:,}')
    def sub(s,old,new,cnt=1):
        n=s.count(old)
        if n!=cnt: sys.exit(f'{lang}: {n}x {old[:100]!r}')
        return s.replace(old,new)
    def cutf(s,a,b,new):
        i=s.index(a);j=s.index(b,i)+len(b);return s[:i]+new+s[j:]
    me='/athens/el/' if el else '/athens/'
    TITLE=t('Athens church map: %s churches by area'%fN(N),'Χάρτης εκκλησιών της Αθήνας: %s εκκλησίες ανά περιοχή'%fN(N))
    DESC=t(f'Free map of {N:,} Christian churches in Athens and mainland Attica, for churches, mission groups and researchers planning where to serve. 102 municipalities, municipal units and city districts with 2021 census residents, growth since 2011, walking access to churches and a Church Presence Gap Index. A sourced directory with stated gaps.',
           f'Δωρεάν χάρτης {fN(N)} χριστιανικών εκκλησιών στην Αθήνα και την ηπειρωτική Αττική, για εκκλησίες, ιεραποστολικές ομάδες και ερευνητές που σχεδιάζουν πού θα διακονήσουν. 102 δήμοι, δημοτικές ενότητες και κοινότητες με τους κατοίκους της απογραφής 2021, την αύξηση από το 2011, την πρόσβαση με τα πόδια σε εκκλησίες και έναν Δείκτη Κενού Εκκλησιαστικής Παρουσίας. Κατάλογος με πηγές και δηλωμένα κενά.')
    DS=t('Athens Churches and City Data','Εκκλησίες και δεδομένα πόλης της Αθήνας')
    ld={"@context":"https://schema.org","@graph":[{"@type":"WebSite","@id":"https://churchmaps.org/#site","name":"ChurchMaps","url":"https://churchmaps.org/"},
        {"@type":"WebPage","@id":"https://churchmaps.org"+me,"url":"https://churchmaps.org"+me,"name":TITLE,"inLanguage":lang,"dateModified":ISO,"isPartOf":{"@id":"https://churchmaps.org/#site"}},
        {"@type":"Dataset","@id":"https://churchmaps.org"+me+"#dataset","name":DS,"url":"https://churchmaps.org"+me,"description":DESC,"version":VERSION,"dateModified":ISO,"datePublished":ISO,"inLanguage":lang,"isAccessibleForFree":True,
         "license":"https://opendatacommons.org/licenses/odbl/1-0/","creator":{"@type":"Person","name":"Freddy Law","url":"https://linktr.ee/freddylaw"},"spatialCoverage":{"@type":"Place","name":"Αθήνα και Αττική / Athens and Attica, Greece"},"temporalCoverage":"2011/2021",
         "distribution":[{"@type":"DataDownload","name":"athens_areas.csv","encodingFormat":"text/csv","contentUrl":"https://churchmaps.org/athens/data/athens_areas.csv"},{"@type":"DataDownload","name":"athens_churches.csv","encodingFormat":"text/csv","contentUrl":"https://churchmaps.org/athens/data/athens_churches.csv"},{"@type":"DataDownload","name":"athens_churches.geojson","encodingFormat":"application/geo+json","contentUrl":"https://churchmaps.org/athens/data/athens_churches.geojson"}],
         "subjectOf":{"@type":"WebPage","url":"https://churchmaps.org"+me+"facts/"},"keywords":["churches","church map","εκκλησίες Αθήνα","ενορίες","Attica","church planting","mission","open data"]}]}
    head=('<meta name="description" content="'+DESC[:157].rsplit(' ',1)[0]+'…">\n<link rel="canonical" href="https://churchmaps.org'+me+'">\n'
      '<link rel="alternate" hreflang="el" href="https://churchmaps.org/athens/el/">\n<link rel="alternate" hreflang="en" href="https://churchmaps.org/athens/">\n<link rel="alternate" hreflang="x-default" href="https://churchmaps.org/athens/">\n')
    i=src.index('<meta name="description"');j=src.index('<link rel="preconnect"');src=src[:i]+head+src[j:]
    src=re.sub(r'<title>.*?</title>','<title>'+TITLE+' | ChurchMaps</title>',src,1)
    src=re.sub(r'<meta property="og:title" content="[^"]*">','<meta property="og:title" content="'+TITLE+'">',src,1)
    src=re.sub(r'<meta property="og:description" content="[^"]*">','<meta property="og:description" content="'+DESC+'">',src,1)
    src=re.sub(r'<meta property="og:url" content="[^"]*"><meta property="og:image" content="[^"]*">','<meta property="og:url" content="https://churchmaps.org'+me+'"><meta property="og:image" content="https://churchmaps.org/previews/athens.png">',src,1)
    src=re.sub(r'<script type="application/ld\+json">.*?</script>','<script type="application/ld+json">'+json.dumps(ld,ensure_ascii=False)+'</script>',src,1,flags=re.S)
    if el:
        src=src.replace('<html lang="en">','<html lang="el">',1)
        src=re.sub(r'<meta property="og:locale" content="[^"]*">','<meta property="og:locale" content="el_GR">',src,1)
    i=src.index('<body>')+6;j=src.index('<div class="app" id="app">')
    PM=f'{POP/1e6:.2f}'
    body_top=('\n<noscript><div style="max-width:760px;margin:24px auto;padding:0 18px;font:16px/1.5 system-ui,sans-serif"><h1>'+DS+'</h1><p>'+
      t(f'A free, open map of {N:,} Christian churches in Athens and mainland Attica, Greece: the seven regional units of Central, North, West and South Athens, Piraeus, East Attica and West Attica, shown as 102 municipalities, municipal units and city districts, with {PM} million residents at the 2021 census. Area colours show residents, density, population change 2011–2021, recent movers, children and older people, residents without Greek citizenship, education, residents not in work, walking access to churches and a three-part Church Presence Gap Index.',
        f'Ένας δωρεάν, ανοιχτός χάρτης {fN(N)} χριστιανικών εκκλησιών στην Αθήνα και την ηπειρωτική Αττική: οι επτά περιφερειακές ενότητες Κεντρικού, Βόρειου, Δυτικού και Νότιου Τομέα Αθηνών, Πειραιώς, Ανατολικής και Δυτικής Αττικής, σε 102 δήμους, δημοτικές ενότητες και κοινότητες, με {PM.replace(".",",")} εκατομμύρια κατοίκους στην απογραφή 2021. Τα χρώματα των περιοχών δείχνουν κατοίκους, πυκνότητα, μεταβολή πληθυσμού 2011–2021, πρόσφατες μετακομίσεις, παιδιά και ηλικιωμένους, κατοίκους χωρίς ελληνική ιθαγένεια, εκπαίδευση, κατοίκους εκτός απασχόλησης, πρόσβαση με τα πόδια σε εκκλησίες και έναν Δείκτη Κενού Εκκλησιαστικής Παρουσίας τριών σκελών.')+
      '</p><p>'+t('It is a sourced directory with stated gaps, not a census. The interactive map needs JavaScript.','Είναι κατάλογος με πηγές και δηλωμένα κενά, όχι απογραφή. Ο διαδραστικός χάρτης χρειάζεται JavaScript.')+
      '</p><p>'+t('Also: <a href="/athens/el/">Ελληνική έκδοση</a> · <a href="/london/">London church map</a> · <a href="/">ChurchMaps home</a>. Made by Freddy Law.','Επίσης: <a href="/athens/">English version</a> · <a href="/london/">χάρτης εκκλησιών του Λονδίνου</a> · <a href="/">ChurchMaps</a>. Δημιουργός: Freddy Law.')+'</p></div></noscript>\n'
      '<div class="shell" id="shell">\n<header class="topbar">\n  <div class="brand"><h1 class="title">'+t('Athens Churches and <em>City Data</em>','Εκκλησίες και <em>δεδομένα πόλης</em> της Αθήνας')+' <span class="pv">'+t('Version','Έκδοση')+' '+VERSION+'</span></h1>\n'
      '  <div class="byline">'+t('Made by <a href="https://linktr.ee/freddylaw" target="_blank" rel="noopener">Freddy Law</a> · a sourced directory with stated gaps · '+DATE+' · <a href="/athens/el/" hreflang="el" lang="el">Ελληνικά</a>',
        'Δημιουργός: <a href="https://linktr.ee/freddylaw" target="_blank" rel="noopener">Freddy Law</a> · κατάλογος με πηγές και δηλωμένα κενά · '+DATE_EL+' · <a href="/athens/" hreflang="en" lang="en">English</a>')+'</div></div>\n'
      '  <div class="uxhdr">\n    <nav class="views" aria-label="'+t('View','Προβολή')+'">\n      '+
      t('<button data-v="map" aria-pressed="true">Map</button><button data-v="find" aria-pressed="false">Findings</button>\n      <button data-v="table" aria-pressed="false">Compare<span class="lg"> table</span></button><button data-v="about" aria-pressed="false">Method<span class="lg"> and sources</span></button>',
        '<button data-v="map" aria-pressed="true">Χάρτης</button><button data-v="find" aria-pressed="false">Ευρήματα</button>\n      <button data-v="table" aria-pressed="false">Πίνακας</button><button data-v="about" aria-pressed="false">Μέθοδος<span class="lg"> και πηγές</span></button>')+'\n    </nav>\n'
      '    '+t('<a class="uxcopy uxlang" id="uxlang" href="/athens/el/" hreflang="el" lang="el" title="Αυτός ο χάρτης στα ελληνικά">Ελληνικά</a>','<a class="uxcopy uxlang" id="uxlang" href="/athens/" hreflang="en" lang="en" title="This map in English">English</a>')+
      re.search(r'(<button type="button" class="uxcopy" id="uxcopy">[^<]*</button>)',src).group(1)+'\n  </div>\n</header>\n'
      '<div class="notice" role="note"><b>'+t('A sourced directory, not a census.','Κατάλογος με πηγές, όχι απογραφή.')+'</b> '+
      t('<span id="ntot"></span> churches are shown: <span id="nd"></span> confirmed by two sources (OpenStreetMap, Overture Maps or Wikidata) and <span id="ns"></span> from one source only. Small chapels in cemeteries, hospitals and the countryside are left out. Orthodox parish churches are close to complete; evangelical, Pentecostal and migrant churches, many of which meet in rented halls, are the most often missing. Few dots in an area means “not collected”, not “no church”. The Greek census asks no question about religion.',
        'Εμφανίζονται <span id="ntot"></span> εκκλησίες: <span id="nd"></span> επιβεβαιωμένες από δύο πηγές (OpenStreetMap, Overture Maps ή Wikidata) και <span id="ns"></span> από μία μόνο πηγή. Τα μικρά παρεκκλήσια σε κοιμητήρια, νοσοκομεία και στην ύπαιθρο δεν περιλαμβάνονται. Οι ορθόδοξοι ενοριακοί ναοί είναι σχεδόν πλήρεις· οι ευαγγελικές, πεντηκοστιανές εκκλησίες και οι εκκλησίες μεταναστών, πολλές σε ενοικιαζόμενες αίθουσες, λείπουν συχνότερα. Λίγα σημεία σε μια περιοχή σημαίνει «δεν συγκεντρώθηκαν», όχι «δεν υπάρχει εκκλησία». Η ελληνική απογραφή δεν ρωτά για θρήσκευμα.')+'</div>\n\n')
    src=src[:i]+body_top+src[j:]
    s=src
    s=sub(s,'<option value="d">Two sources</option><option value="s">OpenStreetMap only</option>','<option value="d">Two sources</option><option value="s">One source</option>')
    s=cutf(s,'<select id="fp">','</select>','<select id="fp"><option value="">Any</option><option value="building">At the church building (OpenStreetMap)</option><option value="listing">At the map listing (Overture Maps)</option></select>')
    s=cutf(s,'<span class="listkey">','</span>','<span class="listkey">On each row: the church, its family and area, and the evidence for it (two sources, or one). There is no ranking: attendance and finances are not published.</span>')
    s=sub(s,'<h2>Regional data: colour the areas</h2>','<h2>City data: colour the areas</h2>')
    s=re.sub(r'<label class="lbl" for="wm">[^<]*</label>','<label class="lbl" for="wm">Colour the '+str(NRES)+' areas by</label>',s,1)
    s=cutf(s,'<select id="wunit">','</select>',f'<select id="wunit"><option value="nta">{NA} areas (municipalities, municipal units and city districts)</option><option value="bor">7 regional units (residents-weighted)</option></select>')
    i=s.index('<label class="chk"><input type="checkbox" id="wcc">');j=s.index('</div>',s.index('<div class="hint">',i))+6
    s=s[:i]+'<label class="chk"><input type="checkbox" id="wcc"> <span>Outline the <span id="ncc"></span> areas that stay in the top fifth of the Gap Index under almost every weighting</span></label><div class="hint">'+\
      t('Point at an area to see its name. Tap it for its numbers. The Church Presence Gap Index follows the London map with three parts of equal weight (residents per church within a 15-minute walk, residents aged 15–64 not in work, and growth). The Greek census asks no question about religion, so London’s part “not Christian” cannot be used; other faiths are never counted as need. <a href="#" data-go="about">How the data is built</a>',
        'Δείξτε μια περιοχή για να δείτε το όνομά της. Πατήστε την για τα στοιχεία της. Ο Δείκτης Κενού Εκκλησιαστικής Παρουσίας ακολουθεί τον χάρτη του Λονδίνου με τρία σκέλη ίσου βάρους (κάτοικοι ανά εκκλησία σε 15 λεπτά με τα πόδια, κάτοικοι 15–64 ετών εκτός απασχόλησης και αύξηση). Η ελληνική απογραφή δεν ρωτά για θρήσκευμα, οπότε το σκέλος «μη χριστιανοί» του Λονδίνου δεν χρησιμοποιείται· οι άλλες θρησκείες δεν λογίζονται ποτέ ως ανάγκη. <a href="#" data-go="about">Πώς δημιουργούνται τα δεδομένα</a>')+'</div>'+s[j:]
    i=s.index('<div class="pane" id="pane-x" hidden>');j=s.index('</aside>',i)
    s=s[:i]+'<div class="pane" id="pane-x" hidden><div class="pad" style="overflow:auto">\n      <h2>Map layers</h2>\n      <div class="fld"><label class="lbl" for="xbase">Base map</label><select id="xbase"><option value="plain">Plain</option><option value="sat">Satellite photo</option></select><div class="hint">Satellite: Esri World Imagery (Maxar, Earthstar Geographics). Area colours turn half see-through.</div></div>\n'+\
      '      <label class="chk"><input type="checkbox" id="xbor" checked> Regional unit outlines</label>\n      <label class="chk"><input type="checkbox" id="xlab" checked> Regional unit names (when zoomed in)</label>\n      <label class="chk"><input type="checkbox" id="xnp"> Fade areas with few or no residents</label>\n'+\
      '      <h2 style="margin-top:16px">Transport</h2>\n      <label class="chk"><input type="checkbox" id="xsub"> Metro, tram and Proastiakos lines</label>\n      <div class="fld"><label class="lbl" for="xst">Stations</label><select id="xst"><option value="none">Hide stations</option><option value="all">All rail, tram and Metro stations</option><option value="ada">Metro stations only</option></select></div>\n'+\
      '      <select id="xnh" hidden><option value=""></option><option value="b"></option></select><select id="xsc" hidden><option value=""></option></select>\n'+\
      '      <div class="hint">Point at a station for its name and lines. Lines and stations: OpenStreetMap route relations, with the official line colours.</div>\n    </div></div>\n  '+s[j:]
    s=sub(s,'<label class="lbl" for="fb">District or city</label>','<label class="lbl" for="fb">Regional unit</label>')
    s=re.sub(r'aria-label="Map of FrankfurtRheinMain areas and churches"','aria-label="Map of Athens areas and churches"',s,1)
    s=s.replace('data-map="Frankfurt"','data-map="Athens"')
    if el: s=s.replace('data-map="Athens"','data-map="Athens EL"')
    k=s.index('const D=__D__');s=s.replace('const D=__D__','const D='+json.dumps(D,ensure_ascii=False,separators=(',',':')),1)
    a0=s.index('const MV=',k);a1=s.index('</script>',a0);app=s[a0:a1]
    def ra(old,new,cnt=1):
        nonlocal app
        n=app.count(old)
        if n!=cnt: sys.exit(f'app {lang}: {n}x {old[:120]!r}')
        app=app.replace(old,new)
    def rf(name,new):
        nonlocal app
        i=app.index('function '+name+'(');j={'about':lambda:app.index('\n\n',i),'openNta':lambda:app.index("\n$('#card').addEventListener",i)}.get(name,lambda:app.index('\nfunction',i+5))()
        app=app[:i]+new+app[j:]
    i=app.index('const MEAS={');j=app.index('const PCT=')
    RS=t('ELSTAT 2021 census by municipal unit; city districts from the Eurostat 1 km census grid placed on buildings and scaled to the ELSTAT total','Απογραφή 2021 της ΕΛΣΤΑΤ ανά δημοτική ενότητα· οι κοινότητες από το απογραφικό κάνναβο 1 km της Eurostat, κατανεμημένο στα κτίρια και προσαρμοσμένο στο σύνολο της ΕΛΣΤΑΤ')
    GRID=t('2021 census 1 km grid (Eurostat), placed on buildings','Απογραφικό κάνναβο 1 km του 2021 (Eurostat), κατανεμημένο στα κτίρια')
    CA=t('Churches and access','Εκκλησίες και πρόσβαση');PE=t('People','Πληθυσμός');WK=t('Work and education','Εργασία και εκπαίδευση');GR=t('Growth','Αύξηση')
    M=[('none',t('No colour (plain map)','Χωρίς χρώμα (απλός χάρτης)'),'','',''),
     ('gap',t('Church Presence Gap Index (0–100)','Δείκτης Κενού Εκκλησιαστικής Παρουσίας (0–100)'),'',t(f"Three parts, each ranked 0–100 across the {NR} areas with 1,000 or more residents, then averaged: residents per church within a 15-minute walk, residents aged 15–64 not in work, and growth 2011–2021. Higher = a larger gap. Tap an area for its rank range",f"Τρία σκέλη, το καθένα κατατασσόμενο 0–100 ανάμεσα στις {NR} περιοχές με τουλάχιστον 1.000 κατοίκους, με μέσο όρο: κάτοικοι ανά εκκλησία σε 15 λεπτά με τα πόδια, κάτοικοι 15–64 ετών εκτός απασχόλησης και αύξηση 2011–2021. Υψηλότερο = μεγαλύτερο κενό. Πατήστε μια περιοχή για το εύρος κατάταξης"),'Church Presence Gap Index'),
     ('ppc',t('Residents per church within a 15-minute walk','Κάτοικοι ανά εκκλησία σε 15 λεπτά με τα πόδια'),'',t('Two-step floating catchment on the Overture Maps street and path network, 1,200 m, from residents placed on their buildings. Above 50,000 means few residents can reach any church','Μέθοδος κινητής λεκάνης δύο βημάτων (2SFCA) στο δίκτυο δρόμων και μονοπατιών του Overture Maps, 1.200 m, από κατοίκους τοποθετημένους στα κτίριά τους. Πάνω από 50.000 σημαίνει ότι λίγοι κάτοικοι φτάνουν σε κάποια εκκλησία'),CA),
     ('beyond',t('Residents with no listed church within a 15-minute walk, %','Κάτοικοι χωρίς εκκλησία αυτού του χάρτη σε 15 λεπτά με τα πόδια, %'),'%',t('1,200 m on the street and path network from homes to churches on this map','1.200 m στο δίκτυο δρόμων και μονοπατιών από τις κατοικίες έως τις εκκλησίες του χάρτη'),CA),
     ('walk',t('Average walk to the nearest church, metres','Μέση απόσταση έως την πλησιέστερη εκκλησία, μέτρα'),'',t('Residents-weighted mean of the network distance from homes, capped at 5 km','Μέσος όρος της απόστασης στο δίκτυο από τις κατοικίες, σταθμισμένος με τους κατοίκους, έως 5 km'),CA),
     ('ch',t('Churches on this map per 10,000 residents','Εκκλησίες του χάρτη ανά 10.000 κατοίκους'),'',t('Churches placed in the area, residents at the 2021 census','Εκκλησίες της περιοχής, κάτοικοι της απογραφής 2021'),CA),
     ('pop',t('Residents (2021 census)','Κάτοικοι (απογραφή 2021)'),'',RS,PE),
     ('dens',t('Residents per km²','Κάτοικοι ανά km²'),'',RS+t('; area from the boundary','· έκταση από τα όρια'),PE),
     ('kid',t('Children aged 0–14, %','Παιδιά 0–14 ετών, %'),'%',GRID,PE),
     ('old',t('Residents aged 65 and over, %','Κάτοικοι 65 ετών και άνω, %'),'%',GRID,PE),
     ('fore',t('Residents without Greek citizenship, %','Κάτοικοι χωρίς ελληνική ιθαγένεια, %'),'%',t('Citizens of other EU countries and of countries outside the EU. ','Πολίτες άλλων χωρών της ΕΕ και χωρών εκτός ΕΕ. ')+GRID,PE),
     ('deg',t('University degree, %','Πτυχίο ανώτατης εκπαίδευσης, %'),'%',t('Residents with a university degree or higher, as a share of residents born before 2016. ELSTAT 2021 census by municipal unit; no figure for the districts of Athens and Piraeus','Κάτοικοι με πτυχίο πανεπιστημίου ή ανώτερο, ως μερίδιο των κατοίκων που γεννήθηκαν πριν από το 2016. Απογραφή 2021 της ΕΛΣΤΑΤ ανά δημοτική ενότητα· δεν υπάρχει τιμή για τις κοινότητες Αθηνών και Πειραιώς'),WK),
     ('nojob',t('Aged 15–64 and not in work, %','15–64 ετών εκτός απασχόλησης, %'),'%',t('1 minus employed persons as a share of residents aged 15–64 (approximate: it includes students, carers and the unemployed). ','1 μείον οι απασχολούμενοι ως μερίδιο των κατοίκων 15–64 ετών (κατά προσέγγιση: περιλαμβάνει φοιτητές, όσους φροντίζουν οικογένεια και ανέργους). ')+GRID,WK),
     ('chg',t('Residents, change 2011–2021','Μεταβολή κατοίκων, 2011–2021'),'%',t('2011 and 2021 census 1 km grids (Eurostat) placed on buildings. Blank where fewer than 1,000 lived there in 2011','Απογραφικά κάνναβα 1 km 2011 και 2021 (Eurostat), κατανεμημένα στα κτίρια. Κενό όπου ζούσαν λιγότεροι από 1.000 το 2011'),GR),
     ('chg21',t('Moved in during the year before the 2021 census, %','Μετακόμισαν τον χρόνο πριν από την απογραφή 2021, %'),'%',t('Share of residents whose usual residence one year before the census was elsewhere in Greece or abroad. ','Μερίδιο κατοίκων των οποίων η συνήθης κατοικία ένα χρόνο πριν από την απογραφή ήταν αλλού στην Ελλάδα ή στο εξωτερικό. ')+GRID,GR)]
    app=app[:i]+'const MEAS={'+',\n '.join(k+':'+json.dumps([a_,u,s_,g] if k!='none' else [a_],ensure_ascii=False) for k,a_,u,s_,g in M)+'};\n'+app[j:]
    app=re.sub(r"const PCT=new Set\(\[[^\]]*\]\)","const PCT=new Set(['beyond','chg','chg21','kid','old','fore','deg','nojob'])",app,1)
    app=app.replace("k=='chg'?(v>0?'+':'')+nf(v,1)+' %'","k=='chg'?(v>0?'+':'')+nf(v,1)+'%'")
    ra("const SGB=[[49.39,7.66],[50.84,10.08]];","const SGB=[[37.64,23.10],[38.34,24.12]];")
    ra("minZoom:8,maxZoom:18,zoomSnap:.25,attributionControl:true,maxBounds:[[48.9,6.9],[51.3,10.9]]","minZoom:8,maxZoom:18,zoomSnap:.25,attributionControl:true,maxBounds:[[37.2,22.6],[38.8,24.6]]")
    app=re.sub(r"map\.attributionControl\.addAttribution\('[^']*'\)","map.attributionControl.addAttribution('"+t('Data: ELSTAT 2021 census, Eurostat census grid, Overture Maps, Wikidata','Δεδομένα: απογραφή 2021 ΕΛΣΤΑΤ, απογραφικό κάνναβο Eurostat, Overture Maps, Wikidata')+", © OpenStreetMap contributors (ODbL)')",app,1)
    i=app.index('const PLACED={');j=app.index('};',i)+2
    app=app[:i]+'const PLACED='+json.dumps({'building':t('at the church, as mapped on OpenStreetMap.','στον ναό, όπως είναι χαρτογραφημένος στο OpenStreetMap.'),
        'listing':t('at the place listed on Overture Maps (from Meta and Microsoft listings); no address is shown because the listing gives none that was checked.','στο σημείο της καταχώρισης του Overture Maps (από καταχωρίσεις Meta και Microsoft)· δεν εμφανίζεται διεύθυνση, γιατί δεν ελέγχθηκε.'),
        'none':t('not placed on the map.','δεν τοποθετήθηκε στον χάρτη.')},ensure_ascii=False)+';'+app[j:]
    _stl="esc(s[3]=='Railway station'?'"+t('Railway station','Σιδηροδρομικός σταθμός')+"':s[3].replace(/\\bM(\\d)/g,'"+t('Metro ','Μετρό ')+"M$1').replace(/\\bP\\b/g,'"+t('Proastiakos','Προαστιακός')+"').replace(/\\bT\\b/g,'"+t('Tram','Τραμ')+"'))"
    app,nn=re.subn(r"esc\(s\[3\]=='Regionalbahnhof'\?'[^']*':s\[3\]\)",lambda m:_stl,app,count=1)
    if nn!=1: sys.exit('station label')
    app=re.sub(r"g\.fillText\('[^']*',x0\+10,y0\+20\)","g.fillText('"+DS+"',x0+10,y0+20)",app,1)
    app=re.sub(r"'churchmaps\.org/frankfurt · ","'churchmaps.org/athens"+('/el' if el else '')+" · ",app,1)
    app=re.sub(r"a\.download='frankfurt_rhein_main_[a-z_]*\.png'","a.download='athens_"+t('church_map','chartis_ekklision')+".png'",app,1)
    app=re.sub(r"\(c\.ti=='d'\?'two sources':'OpenStreetMap'\)","(c.ti=='d'?'"+t('two sources','δύο πηγές')+"':'"+t('one source','μία πηγή')+"')",app)
    app=re.sub(r"'<span><i style=\"background:#fff;border-color:#17192a\"></i>[^<]*</span>'","'<span><i style=\"background:#fff;border-color:#17192a\"></i>"+t('station','σταθμός')+"</span>'",app,1)
    app=app.replace('of its four parts',t('of its three parts','των τριών σκελών του'))
    app=app.replace("encodeURIComponent('Frankfurt Rhine-Main')","encodeURIComponent('Athens')")
    app=re.sub(r"k=='ti'\?\(c\.ti=='d'\?'[^']*':'[^']*'\):k=='p'\?\(c\.p=='building'\?'[^']*':'[^']*'\)","k=='ti'?(c.ti=='d'?'"+t('two sources','δύο πηγές')+"':'"+t('one source','μία πηγή')+"'):k=='p'?(c.p=='building'?'"+t('OpenStreetMap','OpenStreetMap')+"':'"+t('map listing','καταχώριση')+"')",app,1)
    app=re.sub(r"c\.ti=='d'\?'two sources':'OpenStreetMap only'","c.ti=='d'?'"+t('two sources','δύο πηγές')+"':'"+t('one source','μία πηγή')+"'",app)
    app=re.sub(r"const CHM=new Set\(\[[^\]]*\]\)","const CHM=new Set(['ch','ppc','beyond','walk','gap'])",app,count=1)
    ra("(o.lo-c.lo)*71500)","(o.lo-c.lo)*87700)")
    ra("(ks||['chr','space','beyond','ppc'])","(ks||['dens','chg','beyond','ppc'])")
    ra("k=='pop'?Math.round(v).toLocaleString(LOC)","(k=='pop'||k=='dens')?Math.round(v).toLocaleString(LOC)")
    app=app.replace("PCT.has(k)?nf(v,1)+(LOC=='de-DE'?' %':'%')","PCT.has(k)?nf(v,1)+'%'")
    if el: app=app.replace("const LOC='en-GB'","const LOC='el-GR'")
    app=app.replace("'S-Bahn and U-Bahn stations only ('","'"+t('Metro stations only (','Μόνο σταθμοί Μετρό (')+"'")
    app=app.replace("+' stations';","+' "+t('stations','σταθμοί')+"';")
    if not el: app=app.replace("BORO.length+' districts</button>","BORO.length+' regional units</button>")
    app=app.replace("a.download='frankfurt_rhein_main_churches.csv'","a.download='athens_churches.csv'")
    rf('openCong',OPENCONG[lang]);rf('refLine',REFLINE[lang]);rf('openNta',OPENNTA[lang]);rf('findings',FINDINGS[lang]);rf('about',ABOUT[lang].replace('__N__',fN(N)))
    s=s[:a0]+app+s[a1:]
    return s,D,N,POP,RATE
exec(open(W+'s/el_dict.py').read())
def el_atoms(s):
    s=s.replace('<script src="../vendor/track.js"','<script src="../../vendor/track.js"')
    b0=s.index('<body')
    lf=[m for m in re.finditer(r'<script\b[^>]*>.*?</script>',s,flags=re.S) if 'Leaflet 1.9.4' in s[m.start():m.start()+200]][0]
    di=s.index('const D=')+8;_,de=json.JSONDecoder().raw_decode(s[di:]);de+=di
    rep=lambda seg: re.sub(r"[^'\"<>`]+",lambda m: EL.get(m.group(0),m.group(0)),seg)
    s=s[:b0]+rep(s[b0:lf.start()])+s[lf.start():de]+rep(s[de:])
    for a,b in EL_FIX:
        if a not in s: print('EL_FIX missing',a)
        s=s.replace(a,b)
    return s
def downloads(D):
    P=SITE+'athens/data/';os.makedirs(P,exist_ok=True)
    with open(P+'athens_churches.csv','w',newline='') as f:
        w=csv.writer(f);w.writerow(['id','name','name_en','family','tradition','sources','address','regional_unit','area','placed','evidence','denomination_evidence','website','latitude','longitude'])
        for c in D['cong']: w.writerow([c['id'],c['n'],c['ne'],c['fm'],c['t'],c['dn'],c['a'],c['b'],c['nt'],c['p'],'two sources' if c['ti']=='d' else 'one source',c['ev'],c['w'],c['la'],c['lo']])
    json.dump({'type':'FeatureCollection','features':[{'type':'Feature','geometry':{'type':'Point','coordinates':[c['lo'],c['la']]},'properties':{k:c[k] for k in ('id','n','ne','fm','t','dn','a','b','nt','w')}} for c in D['cong']]},open(P+'athens_churches.geojson','w'),ensure_ascii=False)
    KEYS=list(D['nta']['features'][0]['properties']['m'].keys())
    with open(P+'athens_areas.csv','w',newline='') as f:
        w=csv.writer(f);w.writerow(['area_id','area','regional_unit']+KEYS+['gap_rank','gap_rank_p5','gap_rank_p95'])
        for ft in D['nta']['features']:
            p=ft['properties'];g=p.get('gr') or ['','','']
            w.writerow([p['id'],p['n'],p['b']]+[p['m'][k][0] if p['m'][k][0] is not None else '' for k in KEYS]+list(g[:3]))
if __name__=='__main__':
    out={}
    for lang in ('en','el'):
        s,D,N,POP,RATE=build(lang)
        if lang=='el': s=el_atoms(s)
        open(W+'page_%s.html'%lang,'w').write(s);out[lang]=D
        path=SITE+('athens/el/' if lang=='el' else 'athens/');os.makedirs(path,exist_ok=True)
        open(path+'index.html','w').write(s)
        print(lang,len(s),'churches',N,'pop',POP,'rate %.4f'%RATE)
    json.dump(out['en'],open(W+'D_en.json','w'),ensure_ascii=False)
    downloads(out['en'])
