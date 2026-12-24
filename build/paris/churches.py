import json,re,math,unicodedata,collections,csv
R='/tmp/pa/raw/'; W='/tmp/pa/'
D4=('75','92','93','94')
def norm(s):
    s=unicodedata.normalize('NFKD',s or '').encode('ascii','ignore').decode().upper()
    return re.sub(r'[^A-Z0-9 ]+',' ',s)
def dist(a,b,c,d): return math.hypot((b-d)*111320*math.cos(math.radians(48.86)),(a-c)*110540)
# ---------- exclusions (non-mainstream), same test as Singapore + France-specific bodies
EXCL=re.compile(r"JEHOVAH|TEMOINS DE J|DERNIERS JOURS|MORMON|SCIENTOLOG|SCIENCE CHRETIENNE|CHRISTIAN SCIENCE|UNIFICATION|MOON|SHINCHEONJI|SOCIETE DE LA MISSION MONDIALE|MISSION MONDIALE EGLISE DE DIEU|WORLD MISSION SOCIETY|WITNESS LEE|EGLISE LOCALE|BRANHAM|MESSAGE DU TEMPS DE LA FIN|TEMPS DE LA FIN|PENTECOTISTE UNIE|PENTECOTE UNIE|JESUS SEUL|IGLESIA NI CRISTO|NEO APOSTOLIQUE|NEOAPOSTOLIQUE|ANTOINIS|COMMUNAUTE DES CHRETIENS|CATHOLIQUE LIBERALE|MARIAVIT|CHRISTIANISME CELESTE|CELESTE|RAELIEN|GNOSTIQUE|ROSICRUC|SPIRIT|THEOSOPH|SWEDENBORG|CHRISTADELPH|UNITARI|VIEILLE CATHOLI|PETITE EGLISE|ORTHODOXE CELTIQUE|GALLICANE|CHRETIENS UNIVERSELS|CHRIST SCIENTIST|^L? ?EGLISE A [A-Z]+$|^ASSOC(IATION)? L? ?EGLISE A [A-Z]+$|EGLISE DE JESUS A PARIS")
OSM_EXCL_DEN={'jehovahs_witness','latter_day_saints','mormon','iglesia_ni_cristo','christian_community','liberal_catholic','mariavite','new_apostolic','christian_science','unification','antoinist','spiritist','christ_scientist'}
# ---------- families
FAM=[('C','Catholic','Catholique','#b23a3a'),('O','Orthodox and Eastern','Orthodoxe et orientale','#8a6d1f'),('P','Reformed and Lutheran','Réformée et luthérienne','#0f7c86'),('E','Anglican and Methodist','Anglicane et méthodiste','#7d3c98'),('B','Baptist','Baptiste','#d2691e'),('V','Evangelical','Évangélique','#2f6fb0'),('T','Pentecostal and Charismatic','Pentecôtiste et charismatique','#c2185b'),('R','Brethren','Frères','#8d6e63'),('A','Adventist','Adventiste','#5d7a1f'),('I','Independent and other','Indépendante et autre','#455a64')]
def family(n,den=''):
    s=norm(n)+' '+norm(den.replace('_',' '))
    if re.search(r'ORTHODOX|ARMENIEN|ARMENIAN APOSTOLIC|COPTE|COPTIC|SYRIAQUE|SYRO|CHALDEEN|MARONIT|MELKITE|GREEK CATHOLIC|GRECQUE|ETHIOPI|ERYTHRE|ASSYRIEN|MAR THOMA|UKRAINIENNE GRECO',s) and not re.search(r'EVANGEL|PROTESTANT|BAPTIST',s): return 'O'
    if re.search(r'PRESBYTER|REFORME|LUTHER|PROTESTANT|EVANGEL|BAPTIST|PENTECOT|ASSEMBLEE',s): pass
    elif re.search(r'^(ASS |ASSOCIATION )?(DE LA )?(PAROISSE |EGLISE |BASILIQUE )?(ST|SAINT|SAINTE|STE|NOTRE|N D|SACRE|IMMACULEE|CATHEDRALE)\b|\b(ST|SAINT|SAINTE|STE) [A-Z]+ EGLISE$|EGLISE DE LA MADELEINE|EGLISE (DE LA )?(TRINITE|MADELEINE|SAINT)',s): return 'C'
    if re.search(r'\bCATHOLIC|\bCATHOLIQUE|ROMAN CATHOLIC|PAROISS|BASILIQUE|CATHEDRALE NOTRE|DIOCES',s) and not re.search(r'EVANGEL|PROTESTANT|PRESBYTER|REFORME|LUTHER|BAPTIST|PENTECOT|ASSEMBLEE|METHODIST|ANGLICAN|ADVENTIST',s): return 'C'
    if re.search(r'ANGLICAN|EPISCOPAL|METHODIST|SAINT GEORGE S|ST GEORGE S|ST MICHAEL S|ARMEE DU SALUT|SALVATION ARMY|NAZAREEN',s): return 'E'
    if re.search(r'ADVENTIST',s): return 'A'
    if re.search(r'BAPTIST',s): return 'B'
    if re.search(r'ASSEMBLEE?S? DE DIEU|ASSEMBLEE DIEU|ASSEMBLEIA DE DEUS|IGREJA PENTECOSTAL|PENTECOT|PLEIN EVANGILE|FULL GOSPEL|CHARISMAT|REVEIL|APOSTOLIQUE|PROPHETIQUE|RACHETE|VASE D HONNEUR|IMPACT|HILLSONG|ICC|IMPACT CENTRE|CENTRE CHRETIEN|MINISTERE|MINISTRIES|MINISTRY|GLOIRE|VICTOIRE|FEU|ONCTION|MIRACLE|DELIVRANCE|PUISSANCE|RHEMA|ZOE|UNIVERSELLE DU ROYAUME|KIMBANGU|PENTECOSTAL',s): return 'T'
    if re.search(r'REFORME|REFORMED|LUTHER|PROTESTANTE UNIE|EPUDF|PRESBYTER|CONSISTOIRE|CALVIN|HUGUENOT|PROTESTANT',s) and not re.search(r'EVANGEL',s): return 'P'
    if re.search(r'FRERES|BRETHREN|ASSEMBLEE CHRETIENNE|ASSEMBLEE EVANGELIQUE DE FRERES|SALLE EVANGELIQUE',s): return 'R'
    if re.search(r'EVANGEL|MENNONIT|LIBRE|NAZARENE|ALLIANCE|CHRETIENNE|CHRISTIAN|CHURCH|JESUS|CHRIST|BIBLE|GRACE|EVANGILE',s): return 'V'
    return 'I'
LANGS=[('Chinese','Chinois',r'CHINOIS|CHINESE|CHINE\b|MANDARIN|CANTON|TEOCHEW|WENZHOU'),('Korean','Coréen',r'COREEN|COREE|KOREAN|HANIN|MOK YANG|PRESBYTERIENNE DE [A-Z]+ YANG'),('Tamil','Tamoul',r'TAMOUL|TAMIL'),('Portuguese','Portugais',r'PORTUGAIS|BRESIL|LUSO|LUSOPHONE|BRASIL|IGREJA'),('Spanish','Espagnol',r'ESPAGNOL|HISPAN|IGLESIA|LATINO|AMERICA LATINA'),('English','Anglais',r'ENGLISH|ANGLOPHONE|INTERNATIONAL CHURCH|\bCHURCH\b'),('Malagasy','Malgache',r'MALGACHE|MALAGASY|FJKM|FIANGONANA'),('Haitian','Haïtien',r'HAITI'),('Armenian','Arménien',r'ARMENIEN'),('Romanian','Roumain',r'ROUMAIN'),('Russian','Russe',r'RUSSE'),('Ukrainian','Ukrainien',r'UKRAIN'),('Polish','Polonais',r'POLONAIS|POLSKA'),('Vietnamese','Vietnamien',r'VIETNAM'),('Ethiopian / Eritrean','Éthiopien / érythréen',r'ETHIOPI|ERYTHRE'),('Greek','Grec',r'GRECQUE|GREEK|GREC\b'),('Serbian','Serbe',r'SERBE'),('Arabic','Arabe',r'ARABE|MAGHREB|COPTE|MAR'),('Filipino','Philippin',r'PHILIPPIN|FILIPINO'),('Japanese','Japonais',r'JAPON'),('German','Allemand',r'ALLEMAND|DEUTSCH'),('Swedish / Nordic','Suédois / nordique',r'SUEDOIS|NORVEG|DANOIS|FINLAND|SCANDINAV'),('Iranian','Iranien',r'IRANIEN|PERSAN|FARSI'),('Indian','Indien',r'INDIEN|MALAYALAM|TELUGU|HINDI'),('Congolese','Congolais',r'CONGO'),('Cameroonian','Camerounais',r'CAMEROUN'),('Ivorian','Ivoirien',r'IVOIR'),('Hungarian','Hongrois',r'HONGROIS')]
def langs(n):
    s=norm(n); return [l for l,_,rx in LANGS if re.search(rx,s)]
# ---------- Sirene: a congregation must have a church-like name
CONG=re.compile(r"\bEGL(ISE|IS|)\b|\bEGLISE|PAROISS|ASSEMBLEE ?S? (DE )?DIEU|\bASSEMBLEE (CHRETIENNE|EVANGELIQUE|DE FRERES|BIBLIQUE)|\bTEMPLE (PROTESTANT|EVANGELIQUE|DE )|\bCHAPELLE\b|COMMUNAUTE (CHRETIENNE|EVANGELIQUE|PROTESTANTE)|CENTRE (EVANGELIQUE|CHRETIEN)|MISSION EVANGELIQUE|\bCHURCH\b|\bIGLESIA\b|\bIGREJA\b|\bTABERNACLE\b|\bFIANGONANA\b|ASS(OCIATION)? CULT(UELLE|U|) (DE L )?(EGLISE|REFORMEE|ORTHODOXE|PROTESTANT|EVANGEL|BAPTIST|LUTHER|ARMENIENNE|COPTE|ANGLICANE)|CULTUELLE (ORTHODOXE|PROTESTANTE|EVANGELIQUE|REFORMEE|LUTHERIENNE|ARMENIENNE|COPTE|CATHOLIQUE)|PAROISSE|ADVENTISTE|\bMINISTERES? (EVANGELIQUES?|CHRETIEN)")
NOTCONG=re.compile(r"CONGREG|SOEURS?\b|RELIGIEU|ABBAYE|COUVENT|MONAST|PROVINCE|AUMONER|FEDERATION|\bUNION\b|CONSEIL|INSTITUT|\bECOLE|LYCEE|COLLEGE|CHORALE|JEUNESSE|\bAMIS\b|HISTOIRE|RECHERCHE|PROCURE|DIOCESAINE|FONDATION|SOLIDARITE|HUMANITAIRE|EDITION|RADIO|TELE|MEDIA|FORMATION|SEMINAIRE|FACULTE|AIDE|ENTRAIDE|CHORAL|MUSIQUE|PATRIMOINE|RESTAURATION|SAUVEGARDE|SECOURS|GROUPE? PARENT|ASSOCIATION DES PARENTS|CAMP|COLONIE|HOPITAL|CLINIQUE|EHPAD|MAISON DE RETRAITE|ORPHELIN|CANTINE|SPORT|DEFENSE|COMITE|CLUB|CERCLE|AMICALE|OEUVRE|OEUVRES|GESTION|IMMOBILI|SCI\b|FONDS|BIBLIOTH|MUSEE|LIBRAIRIE|SERVICE|BUREAU|SECRETARIAT|MISSIONS? ETRANGERES|PERES|FRERES DES ECOLES|PETITS? FRERES|COMMISSION|SYNODE|REGION|NATIONALE?\b|DE FRANCE$|EN FRANCE$|FRANCE\)?$")
def sirene_sites():
    st=json.load(open(R+'sirene_9491.json'))['out']
    keep=[];drop=collections.Counter()
    for u in st.values():
        if u['nature_juridique']=='1000': drop['individual']+=1; continue
        n=u['nom_complet']; s=norm(n)
        if EXCL.search(s): drop['non-mainstream']+=1; continue
        weak=False
        if not CONG.search(s):
            if re.search(r'ORTHODOX|\bCULTE\b|EPARCHI|PAROIS|MAISON DE PRIERE|NOUVELLE VIE|MINISTERE|MINISTRIES|MISSION CHRETIENNE|EVANGELI|CHRETIEN|ARMENIEN|COPTE|\bTEMPLE\b',s) and not re.search(r'CONGREG|SOEURS|AUMONER|ABBAYE|COUVENT|FEDERATION|CONSEIL|ECOLE|LYCEE|JEUNES|ETUDIANT|MEDIA|RADIO|PARENT',s): weak=True
            else: drop['not a congregation name']+=1; continue
        if NOTCONG.search(s) and not re.search(r'\bEGLISE|PAROISS|\bCHURCH|IGLESIA|IGREJA|ASSEMBLEE',s): drop['body, not a congregation']+=1; continue
        if re.search(r'AIDE AUX|ACTIVITES CULTURELLES|SOCIALES|SOLIDARITE|ENTRAIDE|DIACONALE|NOUS SOMMES AUSSI|CONGREG|SOEURS|ABBAYE|COUVENT|AUMONER|DIOCESAINE|FEDERATION|\bUNION DES|CONSEIL|CHORALE|JEUNESSE|\bAMIS\b|PATRIMOINE|SAUVEGARDE|RESTAURATION',s): drop['body, not a congregation']+=1; continue
        ets=[e for e in (u.get('matching_etablissements') or []) if e.get('etat_administratif')=='A' and (e.get('commune') or '')[:2] in D4]
        if not ets: drop['no open site in area']+=1; continue
        seen=set()
        for e in ets:
            a=e.get('adresse') or ''
            if a in seen: continue
            seen.add(a)
            keep.append(dict(siren=u['siren'],siret=e.get('siret'),n=n,a=a,cp=e.get('code_postal'),com=e.get('commune'),la=float(e['latitude']) if e.get('latitude') else None,lo=float(e['longitude']) if e.get('longitude') else None,comp=e.get('complement_adresse') or '',weak=weak,nj=u['nature_juridique'],created=(u.get('date_creation') or '')[:4]))
    return keep,drop
if __name__=='__main__':
    k,d=sirene_sites(); print(len(k),d)
    fam=collections.Counter(family(x['n']) for x in k); print(fam)
    import random;random.seed(3)
    for x in random.sample(k,60): print(family(x['n']),x['n'][:60],'|',x['a'][:50],'|',x['comp'])
