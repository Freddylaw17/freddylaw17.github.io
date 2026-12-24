# Classify a church (European/Brazilian Portuguese name, OSM denomination tag, website) into a family. X* = leave out.
import re,unicodedata
def norm(s):
    s=unicodedata.normalize('NFKD',s or '').encode('ascii','ignore').decode().upper()
    s=re.sub(r'[^A-Z0-9 ]',' ',s);return re.sub(r'\s+',' ',s).strip()
FAMS=[('C','Catholic','Católica','#b23a3a'),('O','Orthodox and Eastern','Ortodoxa e oriental','#8a6d1f'),
('E','Anglican (incl. Lusitanian Church)','Anglicana (incl. Igreja Lusitana)','#7d3c98'),('L','Lutheran','Luterana','#2f6fb0'),
('P','Presbyterian and Reformed','Presbiteriana e reformada','#1f5f8b'),('W','Methodist and Nazarene','Metodista e do Nazareno','#a05a2c'),
('S','Salvation Army','Exército de Salvação','#e0a020'),('B','Baptist','Baptista','#d2691e'),('H','Brethren (Irmãos)','Irmãos','#0f7c86'),
('G','Assemblies of God','Assembleias de Deus','#6a1b9a'),('T','Pentecostal and charismatic','Pentecostal e carismática','#c2185b'),
('N','Neo-Pentecostal (incl. Universal Church, Maná)','Neopentecostal (incl. Igreja Universal, Maná)','#ad5a8f'),
('D','Seventh-day Adventist','Adventista do Sétimo Dia','#5d7a1f'),('F','Evangelical networks and other Protestant','Redes evangélicas e outras protestantes','#2e8b57'),
('V','Evangelical, network not identified','Evangélica, rede não identificada','#6b7f8a')]
X_OTHER=r'\bSINAGOGA|JUDAIC|ISRAELITA|\bMESQUITA|\bMASJID|\bISLAM|\bMUCULM|\bHINDU|\bBUDIS|\bBUDA\b|\bSIKH|GURDWARA|\bBAHAI|\bBAHA I\b|ESPIRITA|ESPIRITIS|UMBAND|CANDOMBL|TERREIRO|\bKRISHNA|\bISKCON|SEICHO|MESSIANICA|TENRIKYO|MACONIC|ROSA ?CRUZ|GNOSTIC|\bDAIME\b|\bTAOIS|\bISMAILI|\bJAMAT|\bMANDIR\b|\bTEMPLO RADHA'
X_NM=r'KIMBANGU|JEOVA|\bTESTEMUNH|TORRE DE VIGIA|SALAO DO REINO|SALAO DE ASSEMBLEIAS|KINGDOM HALL|JEHOVAH|SANTOS DOS ULT|ULTIMOS DIAS|\bMORMON|LATTER.?DAY|CIENCIA CRISTA|CHRISTIAN SCIENCE|\bUNITARI|CRISTADELF|\bBRANHAM|TABERNACULO DA FE|PENTECOSTAL UNIDA|\bIGREJA LOCAL\b|\bMAE DE DEUS\b IGREJA|\bWMSCOG|IGREJA DE DEUS SOCIEDADE MISSIONARIA|\bSHINCHEONJI|CATOLICA APOSTOLICA BRASILEIRA|IGREJA CATOLICA ORTODOXA|\bVETERO|CATOLICA LIBERAL|CATOLICA ANTIGA|\bPALMAR|IGREJA PORTUGUESA CATOLICA|\bCIENTOLOG|\bRAEL|NOVA ACROPOLE|SOKA GAKKAI|NOVA APOSTOLICA|NEW APOSTOLIC|IGREJA DE CRISTO CIENTISTA|LUZ DO MUNDO|TOCOIST|TOKOIST'
X_NA=r'^(FABRICA DA IGREJA|CATEQUESE|PROVINCIA|CAPELAS? MORTUARIA|CAPELAS DA RESSUR|CASA MORTUARIA|AGENCIA FUNERARIA|SEDE\b|PATRIARCADO|DIOCESE|CURIA|CENTRO DE ESTUDOS|CENTRO SOCIAL|CENTRO PAROQUIAL|CENTRO COMUNITARIO|CENTRO PASTORAL|CENTRO DIOCESANO|CENTRO DE ESPIRITUALIDADE|CENTRO UNIVERSITARIO|CASA PAROQUIAL|RESIDENCIA PAROQUIAL|SECRETARIA|CARTORIO|LIVRARIA|COLEGIO|ESCOLA|SEMINARIO|LAR\b|CRECHE|JARDIM|CEMITERIO|CRUZEIRO|ALMINHAS|NICHO|PADRAO|MUSEU|SALAO PAROQUIAL|ASSOCIACAO\b(?!.*IGREJA)|FEDERACAO|COMISSAO|CONFERENCIA|ALIANCA EVANGELICA|CONSELHO|UNIAO\b(?!.*IGREJA)|INSTITUTO|FUNDACAO|CONFRARIA|IRMANDADE|SANTA CASA|MISERICORDIA DE\b(?!.*IGREJA)|CONVENTO|MOSTEIRO|RUINAS|ANTIGA|ANTIGO|ESCUTEIROS|AGRUPAMENTO|CNE\b|JMV\b|EQUIPAS|MOVIMENTO|OBRA\b|CARITAS|CASA DE RETIRO|CASA DE FORMACAO)|\bRUINAS\b|\bDESATIVAD|\bFECHAD[OA]\b|\bCLUB\b|ACADEMIA|\bPOSTO\b|\bUF\b|FUTEBOL|\bSCHOOL\b|CASTLE|\bCASTELO\b|BEATIFICACAO|^LOCA DO|TEMPLO DOS ANJOS|FONTE BOA DOS NABOS|\bCLUBE\b|\bRESTAURANTE\b|\bCAFE\b|\bLDA\b|\bCOMPANHIA\b|\bHOTEL\b'
RULES=[('XO',X_OTHER),('XN',X_NM),('XA',X_NA),
 ('O',r'ORTODOX|ORTHODOX|\bCOPT|ARMENI|ANTIOQU|GEORGIAN|ORTOD'),
 ('E',r'ANGLICAN|EPISCOPAL|LUSITANA|ST GEORGE S CHURCH|ST PAUL S CHURCH|SAINT GEORGE|SAINT PAUL'),
 ('L',r'LUTERAN|LUTHERAN|EVANGELISCHE|DEUTSCHE EVANG|\bSKANDINAV|NORUEGUESA|SUECA|\bNORDIC'),
 ('P',r'PRESBIT|PRESBYTER|REFORMAD|REFORMED|SCOTS KIRK|IGREJA ESCOCESA|ST ANDREW'),
 ('S',r'EXERCITO DE SALVACAO|SALVATION ARMY'),
 ('W',r'METODIST|METHODIST|WESLEY|NAZARENO|NAZARENE'),
 ('D',r'ADVENTIST|SETIMO DIA|\bIASD\b|ADVENTISTA'),
 ('B',r'BAPTIST|BATIST|\bBAPT'),
 ('H',r'\bIRMAOS\b|BRETHREN|ASSEMBLEIA DOS IRMAOS|\bIGREJA EVANGELICA DE IRMAOS|\bCASA DE ORACAO\b'),
 ('N',r'CENTRO DE AJUDA|\bUNIVERSAL\b|REINO DE DEUS|\bIURD\b|\bMANA\b|IGREJA MUNDIAL|PODER DE DEUS|INTERNACIONAL DA GRACA|IGREJA DA GRACA|\bGRACA DE DEUS\b|\bRENASCER\b|SARA NOSSA TERRA|\bBOLA DE NEVE|FONTE DA VIDA|VERBO DA VIDA|\bVIDEIRA\b|LAGOINHA|\bHILLSONG\b|\bZOE\b|IGREJA NOVA VIDA|NOVA VIDA\b|IGREJA DE NOVA VIDA|PLENITUDE|\bIGREJA DO REINO\b|CASA DO OLEIRO|IGREJA APOSTOLICA RENASCER|COMUNIDADE DA GRACA|PALAVRA DA FE|\bVIDA PLENA\b|IGREJA PENTECOSTAL DEUS E AMOR NO'),
 ('G',r'ASSEMBLEIAS? DE DEUS|ASSEMBLY OF GOD|ASSEMBLIES OF GOD|^A ?D\b|\bAD [A-Z]|\bIEAD\b|\bADSM\b|\bADMP\b|\bCADP\b|\bADBR|MINISTERIO MADUREIRA|MINISTERIO BELEM|\bADVEC\b|\bAD BRAS'),
 ('T',r'PENTECOST|PETECOST|DEUS E AMOR|\bIPDA\b|QUADRANGULAR|FOURSQUARE|EVANGELHO QUADRANGULAR|MARANATA|CONGREGACAO CRISTA|IGREJA DE DEUS DA PROFECIA|IGREJA DE DEUS EM PORTUGAL|CHURCH OF GOD|EVANGELHO PLENO|AVIVAMENTO|CARISMATIC|CHARISMATIC|APOSTOLIC FAITH|REDEEMED CHRISTIAN|\bRCCG\b|WINNERS|LIVING FAITH|DEEPER LIFE|CHRIST EMBASSY|\bVIDA ABUNDANTE\b|COMUNIDADE CRISTA VIDA ABUNDANTE|IGREJA DO EVANGELHO|TABERNACULO|\bFILADELFIA\b|EVANGELICA FILADELFIA|\bCIGANA|\bCIGANOS|\bLIFE ?CHURCH|LIFECHURCH|\bMONTE SANTO\b|CASA DO LEAO'),
 ('C',r'\bIGLESIA\b|NUESTRA SENORA|\bS (PEDRO|JOAO|JOSE|PAULO|TIAGO|SEBASTIAO|MIGUEL|VICENTE|ROQUE|BRAS|JULIAO|DOMINGOS|MAMEDE|LOURENCO|MARTINHO|FRANCISCO|BENTO|ANTONIO|SIMAO|JORGE|ROMAO|SILVESTRE|BARTOLOMEU|MARCOS|LUCAS|MATEUS|NICOLAU|CRISTOVAO|GONCALO|QUINTINO|SATURNINO|LEONARDO|ESTEVAO|ISIDORO|FELIX|ANDRE)\b|\bSTA [A-Z]|\bSTO [A-Z]|CATOLIC|CATHOLIC|PAROQUIA|PAROQUIAL|\bMATRIZ\b|\bSANTUARIO\b|\bSE PATRIARCAL|\bSE CATEDRAL|\bCATEDRAL\b|\bBASILICA\b|\bDIOCES|PATRIARCADO|\bCAPELA\b|\bERMIDA\b|NOSSA SENHORA|\bN SRA\b|\bNA SRA\b|\bNS DA\b|\bSAO [A-Z]|\bSANTO [A-Z]|\bSANTA [A-Z]|\bSANTOS [A-Z]|SAGRAD[OA] CORACAO|IMACULAD|CORACAO DE (JESUS|MARIA)|ESPIRITO SANTO$|DIVINO ESPIRITO|BOM JESUS|SENHOR JESUS DOS|SENHOR DOS PASSOS|SENHOR DA|CRISTO REI|\bMISERICORDIA\b|MENINO DEUS|\bMADRE DE DEUS|\bCONCEICAO\b|\bENCARNACAO\b|\bASSUNCAO\b|\bANUNCIACAO\b|\bFATIMA\b|\bLORETO\b|\bSANTISSIM|SANTISSIMA TRINDADE|\bSE\b$|^IGREJA D[AEO]S? [A-Z]'),
 ('F',r'EVANGEL|PROTESTANT|\bCRIST[AO]\b|\bCHRISTIAN\b|COMUNIDADE|MINISTERIO|MINISTRIES|MISSAO\b|MISSIONARI|\bJESUS\b|\bCRISTO\b|\bDEUS\b|BIBLIC|\bBETEL\b|\bBETHEL\b|\bSIAO\b|\bEBENEZER\b|\bALIANCA\b|\bCHURCH\b|FELLOWSHIP|\bIGREJA\b')]
CR=[(k,re.compile(p)) for k,p in RULES]
TAG={'roman_catholic':'C','catholic':'C','orthodox':'O','romanian_orthodox':'O','russian_orthodox':'O','greek_orthodox':'O','ukrainian_orthodox':'O','serbian_orthodox':'O','georgian_orthodox':'O','coptic_orthodox':'O',
 'anglican':'E','evangelical_lutheran':'L','lutheran':'L','presbyterian':'P','reformed':'P','methodist':'W','nazarene':'W','baptist':'B','seventh_day_adventist':'D','pentecostal':'T','assemblies_of_god':'G','brethren':'H','salvation_army':'S',
 'jehovahs_witness':'XN','latter_day_saints':'XN','mormon':'XN','old_catholic':'XN','new_apostolic':'XN','christian_science':'XN','testemunhas_de_jeová':'XN'}
GENERIC=re.compile(r'^(IGREJA|IGREJA EVANGELICA|IGREJA CRISTA|IGREJA CRISTA EVANGELICA|IGREJA EVANGELICA CRISTA|COMUNIDADE CRISTA|COMUNIDADE EVANGELICA|IGREJA PROTESTANTE|EVANGELICA|MINISTERIO|IGREJA EVANGELICA [A-Z ]{0,25}|IGREJA EVANGELICA (DE|DA|DO|DOS) [A-Z ]+|CENTRO CRISTAO|CENTRO EVANGELICO)$')
WEB=[(r'igrejauniversal|\biurd','N'),(r'adventist','D'),(r'ipda|deuseamor','T'),(r'assembleiadedeus|\badlisboa|\bad[a-z]+\.(org|pt)|cadp\.pt|admp|adsm','G'),(r'baptist|batist','B'),(r'metodist','W'),(r'presbiter','P'),(r'lusitana','E'),(r'anglican|stgeorge','E'),(r'maranata','T'),(r'igrejamana|\bmana\.','N'),(r'irmaos','H'),(r'vidaabundante|ccva\.org','T'),(r'lagoinha','N'),(r'quadrangular','T'),(r'ortodox|orthodox|obispadoortodoxo','O'),(r'paroquia|patriarcado|diocese|salesianos','C')]
def classify(name,tag='',web=''):
    t=norm(name)
    if tag in TAG and TAG[tag].startswith('X'): return TAG[tag]
    for k,r in CR[:2]:
        if r.search(t): return k
    if CR[3][1].search(t): return 'O'
    if CR[2][1].search(t): return 'XA'
    if re.search(r'JOAO BAPTISTA|JOAO BATISTA|BAPTISTA DE (SAO|S) ',t) and not re.search(r'IGREJA (EVANGELICA )?BAPTISTA|IGREJA BATISTA',t): return 'C'
    if re.search(r'^IGREJA DE DEUS\b',t): return 'T'
    if re.search(r'CRISTO REI|JOAO EVANGELISTA|SAINT CATHERINE|SANTA CATARINA',t): return 'C'
    if re.search(r'^ADALMADA',t): return 'G'
    if re.search(r'ACCAO BIBLICA|ACAO BIBLICA',t): return 'F'
    if re.search(r'^IGREJA DE CRISTO\b|^IGREJA DE JESUS CRISTO\b',t): return 'F'
    for k,r in CR[3:-2]:
        if r.search(t): return k
    if re.search(r'EVANGEL|PROTESTANT',t): return 'V' if GENERIC.match(t) else 'F'
    w=(web or '').lower()
    for p,k in WEB:
        if re.search(p,w): return k
    if tag in TAG: return TAG[tag]
    if CR[-2][1].search(t) and tag not in ('evangelical','protestant'): return 'C'
    if tag in ('evangelical','protestant','nondenominational','apostolic','christian'): return 'V' if GENERIC.match(t) or not t else 'F'
    if CR[-1][1].search(t): return 'V' if GENERIC.match(t) else 'F'
    return '?'
