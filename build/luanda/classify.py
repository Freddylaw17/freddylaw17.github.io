# Classify a Luanda church (Portuguese or English name, OSM denomination tag, website) into a family. X* = leave out.
import re,unicodedata
def norm(s):
    s=unicodedata.normalize('NFKC',s or '')
    s=unicodedata.normalize('NFKD',s).encode('ascii','ignore').decode().upper()
    s=s.replace('&',' E ').replace("'",' ').replace('’',' ')
    s=re.sub(r'(?<=\b[A-Z])\.(?=\s?[A-Z]\b)','',s)      # A.D.P -> ADP
    s=re.sub(r'[^A-Z0-9 ]',' ',s);s=re.sub(r'\s+',' ',s).strip()
    for a in ('ADP','ADPM','IASD','IEBA','IECA','IERA','IEIA','IESA','IURD','IMPD','IEPA','MEPA','INSJC','CICA','IMU','IMUA','IEA','PIB','CBA','IBRA'):
        s=re.sub(r'\b'+r' ?'.join(a)+r'\b',a,s)
    return s
# family code, English, Portuguese, colour
FAMS=[('C','Catholic','Católica','#b23a3a'),
('E','Anglican','Anglicana','#7d3c98'),
('W','Methodist (United Methodist, African Methodist Episcopal)','Metodista (Metodista Unida, Metodista Episcopal Africana)','#a05a2c'),
('G','Congregational (IECA)','Congregacional (IECA)','#2e8b57'),
('B','Baptist (IEBA, Baptist Convention and others)','Baptista (IEBA, Convenção Baptista e outras)','#d2691e'),
('P','Reformed, Presbyterian and Synodal (IERA, IESA)','Reformada, presbiteriana e sinodal (IERA, IESA)','#1f5f8b'),
('L','Lutheran','Luterana','#2f6fb0'),
('H','Brethren and other Protestant churches (IEIA, Evangelical Alliance, Bom Deus…)','Irmãos e outras igrejas protestantes (IEIA, Aliança Evangélica, Bom Deus…)','#5b7fa6'),
('S','Salvation Army','Exército de Salvação','#e0a020'),
('T','Pentecostal churches and networks (Assembly of God Pentecostal, Universal, Mundial…)','Igrejas e redes pentecostais (Assembleia de Deus Pentecostal, Universal, Mundial…)','#c2185b'),
('N','Independent ministries and revival churches (judged from the name)','Ministérios e igrejas de avivamento independentes (pelo nome)','#ad5a8f'),
('D','Seventh-day Adventist','Adventista do Sétimo Dia','#5d7a1f'),
('O','Orthodox','Ortodoxa','#8a6d1f'),
('Y','New Apostolic Church','Igreja Nova Apostólica','#6d6d9e'),
('V','Denomination not identified','Denominação não identificada','#6b7f8a')]
X_OTHER=r'\bMESQUITA|\bMOSQUE|\bISLAM|\bMUCULMAN|\bHINDU|\bBUDIS|\bBUDDH|\bBAHAI\b|\bKRISHNA|SINAGOGA JUDAICA|\bJUDAICA\b|\bMESSIANICA|ESPIRITA|\bTEOSOFIC|SEICHO|\bMAHIKARI|ROSA ?CRUZ|ROSACRUZ|\bMACONARIA|\bLOJA MACONICA'
X_NM=(r'JEOVA\b.*\bTESTEMUNH|TESTEMUNH\w* DE JE|\bSALAO DO REINO|\bSALAO DE TESTEMUNH|ULTIMOS DIAS|\bLATTER ?DAY|\bMORMON|\bESTACA\b|CIENCIA CRISTA|CHRISTIAN SCIENCE|\bBRANHAM|MENSAGEM DO TEMPO|TEMPO DO FIM|KIMBANGU|\bTOCO\b|TOCOIS|\bSIMAO TOCO|\bINSJC\w*|NOSSO SENHOR JESUS CRISTO NO MUNDO|SHINCHEONJI|\bMOON\b|\bUNIFICACAO|PENTECOSTAL UNIDA|\bSO JESUS\b|JUDAICA NAZARENA|JESUS CRISTO DOS SANTOS')
NONCONG=(r'\bESCOLAS?\b|\bCOLEGIO|\bCOMPLEXO ESCOLAR|\bINSTITUTO|\bLICEU|\bUNIVERSIDADE|\bSEMINARIO|\bHOSPITAL (GERAL|MUNICIPAL|PROVINCIAL)|\bCLINICA|\bCENTRO DE SAUDE|\bCENTRO MEDICO|\bFARMACIA|\bCONVENTO\b(?!.*IGREJA)|\bIRMAS\b|\bMISSIONARIOS\b|\bLIVRARIA|\bRADIO\b|\bTV\b|\bNEWS\b|\bTELEVISAO|\bONG\b|\bFUNDACAO|\bASSOCIACAO|\bRESTAURANTE|\bHOTEL|\bPROJECTO\b|\bCEMITERIO|\bJUVENTUDE\b|\bJUVE\b|\bCORAL\b|\bCLUBE\b|\bAGRUPAMENTO|\bOBRA FEMININA|\bCONSELHO DE IGREJAS|\bCICA\b|\bUNIAO (NORDESTE|SUL|NORTE|DE ANGOLA|ANGOLANA)|\bMISSAO NORTE|\bREGIAO DE\b|\bPATRI\w*CADO|\bARQUIDIOCESE|\bDIOCESE\b|\bNUNCIATURA|\bCEAST\b|\bDASEP\b|FUTURAS INSTALACOES|\bINCUBADORA$|\bFUNDO DE FOMENTO|\bLDA\b|\bSERVICE\b|\bKIDS\b|\bCELULA\b|\bE ?B ?D\b|\bESCOLA BIBLICA|\bPAWS\b|\bTUDO ONLINE|\bCLASSE\b|\bGRUPO JOVEM')
RULES=[
 ('O',r'\bORTODOX|\bORTHODOX'),
 ('Y',r'NOVA APOSTOL|NEW APOSTOLIC|^NOVA APOSTILA$'),
 ('D',r'ADVENTIST|SETIMO DIA|\b7 ?[OA]? DIA\b|\bIASD\b|SEVENTH'),
 ('S',r'EXERCITO DE SALVACAO|SALVATION ARMY'),
 ('E',r'ANGLICAN|EPISCOPAL ANGLIC'),
 ('W',r'METODIST|METHODIST|\bIMU\b|\bIMUA\b|\bIMEAS?\b|EPISCOPAL AFRICANA|\bAME\b'),
 ('G',r'\bIECA\b|CONGREGACIONAL'),
 ('B',r'BAPTIST|BATISTA|\bIEBA\b|\bPIB\b|\bCBA\b|\bIBRA\b|CONVENCAO BAPTISTA'),
 ('P',r'PRESBITERIAN|PRESBYTERIAN|\bREFORMADA\b(?!.*BAPTIST)|\bIERA\b|\bIESA\b(?<!ESPIRITUAL SARCA ABRE IESA)|SINODAL'),
 ('L',r'LUTERAN|LUTHERAN'),
 ('H',r'\bBOM DEUS\b|IRMAOS EM ANGOLA|\bIEIA\b|\bIRMAOS\b|\bBRETHREN|ALIANCA EVANGELICA|\bIEA\b|IGREJA EVANGELICA DE ANGOLA|\bNAZARENO|IGREJA DE DEUS 7|IGREJA DE DEUS DO 7|IGREJA EVANGELICA UNIDA|FRATERNIDADE EVANGELICA|CONGREGACAO CRISTA EM ANGOLA|\bCMA\b|ALIANCA CRISTA E MISSIONARIA'),
 ('T',r'ASSEMBLEIA DE DEUS|MINISTERIO MACULUSSO|\bCGADP\b|ASSEMBLEIA DO DEUS|ASSEBLEIA DE DEUS|ASSEMBELEIA DE DEUS|\bADP\w*\b|\bA ?D ?P\b|\bA D\b|PENTECOST|\bUNIVERSAL\b|\bIURD\b|REINO DE DEUS \(IURD|JESUS CRISTO E O SENHOR|JESUS CHRISTO E O SENHOR|JESUS E O SENHOR|MUNDIAL DO PODER|PODER DE DEUS\b.*\bIMPD|\bIMPD\b|UNIVERSAL DO PODER DE DEUS|QUADRANGULAR|FOURSQUARE|DEUS E AMOR|\bJOSAFAT\b|\bMANA\b|CHRIST EMBASSY|SPIRIT EMBASSY|\bRCCG\b|REDEEMED CHRISTIAN|CIDADE BETHEL|\bBETHEL\b|CAPELA DOS VENCEDORES|WINNERS|\bLA BORNE|COMBATE ESPIRITUAL|HOSPITAL DA FE|HOSPITAL DE FE|\bIEPA\b|\bMEPA\b|\bIPBA\b|FE APOSTOLICA|APOSTOLIC FAITH|VERBO DA VIDA|VERBO VIVO|DIANTE DO TRONO|\bKAIROS\b|DEEPER LIFE|LIGHTHOUSE|\bCEUL\b|PLENITUDE|AVIVAMENTO BIBLICO|TABERNACULO DO AVIVAMENTO'),
 ('C',r'CATOLIC|CATHOLIC|\bPAROQUIA\b|\bSE CATEDRAL|\bNOSSA SENHORA|\bN ?SRA\b|\bCRISTO REI\b|\bSAGRADO CORACAO|\bIMACULADA|\bASSUNCAO|\bSAGRADA FAMILIA|\bSANTISSIM|\bBASILICA|\bDOM BOSCO|\bSALESIAN|\bFRANCISCAN|\bCAPUCHINH|\bCARMELO\b(?=.*CENTRO CARMELO)|\bJESUITA|\bDIVINA MISERICORDIA|\bDIVINA PROV|\bCONVENTUAL|\bMUXIMA|\bLWANGA|\bLWENGA|\bVIANNEY|\bOBRA DE MARIA'),
 ('F2',r'\bEVANGELIC|\bIGREJA CRISTA|\bCOMUNIDADE CRISTA|\bBIBLIC'),
 ('N',r'\bMINISTERI|\bMINISTRIES|\bMINISTRY|\bMINISTERY|\bCENTRO\b|\bCONGREGACAO|\bTABERNACULO|\bTEMPLO\b|\bCATEDRAL|\bSANTUARIO|\bCAPELA|\bASSEMBLEIA|\bMISSAO\b|\bCASA DE ORACAO|\bCASA DE ADORACAO|\bCOMUNIDADE|\bIGREJA\b|\bCHURCH\b|\bCHAPEL\b|\bEGLISE|\bJESUS|\bCRISTO\b|\bDEUS\b|\bESPIRITO|\bSENHOR\b|\bGLORIA|\bGRACA\b|\bALIANCA|\bAVIVAMENTO|\bPROFETIC|\bAPOSTOLIC|\bSIAO\b|\bSINAI\b|\bBETEL\b|\bBETESDA|\bEMANUEL|\bSHALOM|\bSHEKINAH?|\bJEOVA\b|\bJERUSALEM|\bGALILEIA|\bMONTE\b|\bREINO\b|\bUNCAO|\bLOUVOR|\bADORACAO|\bORACAO|\bFE\b|\bPALAVRA|\bEVANGELHO|\bRHEMA|\bMARANAT|\bHOSANA|\bELSHADDAI|\bEL SHADDAI|\bREHOBOTH|\bREOBOTE|\bPENIEL|\bEBENEZER|\bSILOE|\bTESSALON|\bCESAREIA|\bMETANOIA|\bOLEIRO|\bSARCA ARDENTE|\bTRONO|\bEMBASSY|\bEMBAIXADA|\bGOSPEL|\bFELLOWSHIP|\bJEOVA JIRE|\bYAHWEH|\bADONAI|\bELOHIM|\bAGUA VIVA')]
CR=[(k,re.compile(p)) for k,p in RULES]
TAG={'roman_catholic':'C','catholic':'C','orthodox':'O','anglican':'E','lutheran':'L','presbyterian':'P','reformed':'P','methodist':'W','united_methodist':'W',
 'baptist':'B','salvation_army':'S','seventh_day_adventist':'D','assemblies_of_god':'T','pentecostal':'T','neo-pentecostal':'T','new_apostolic':'Y','brethren':'H',
 'jehovahs_witness':'XN','latter_day_saints':'XN','mormon':'XN','christian_science':'XN','kimbanguist':'XN','charismatic':'N'}
WEB=[(r'churchofjesuschrist|lds\.org|jw\.org|kimbangu|tocois','XN'),(r'catholi|arquidiocese|diocese','C'),(r'anglican','E'),(r'methodist|metodista','W'),(r'adventist','D'),(r'baptist|batista|ieba','B'),
 (r'iurd|universal\.|christembassy|rccg|impd|bethel|quadrangular','T'),(r'ieca','G'),(r'salvationarmy','S'),(r'orthodox','O'),(r'newapostolic|novaapostolica|nak-','Y')]
def classify(name,tag='',web='',why=False):
    r=_cl(name,tag,web)
    return r if why else r[0]
def _cl(name,tag,web):
    t=norm(name);w=(web or '').lower();tag=(tag or '').split(';')[0]
    if tag in TAG and TAG[tag].startswith('X') and not re.search(r'ASSEMBLEIA DE DEUS|MINISTERIO MACULUSSO',t): return TAG[tag],'tag'
    if re.search(X_OTHER,t): return 'XO','name'
    if re.search(X_NM,t): return 'XN','name'
    for p,k in WEB:
        if k.startswith('X') and re.search(p,w): return k,'web'
    if re.search(r'FUTURAS INSTALACOES|^YES$|^PEDRO MUZIK$|^ESAGILDO',t): return 'XA','name'
    if re.search(NONCONG,t) and not re.search(r'^IGREJA\b|\bPAROQUIA\b|\bCAPELA\b|\bSE CATEDRAL',t): return 'XA','name'
    if re.search(r'[\u3040-\u9fff]',name or '') : return 'XA','name'
    if not re.sub(r'\b(IGREJA|A|O|DA|DO|DE|DAS|DOS|E|EM)\b','',t).strip(): return '?',''
    for k,r in CR[:-3]:
        if r.search(t): return k,'name'
    for p,k in WEB:
        if re.search(p,w): return k,'web'
    if tag in TAG and not TAG[tag].startswith('X'): return TAG[tag],'tag'
    if CR[-3][1].search(t) and not re.search(r'\bCATEDRAL (DA|DE|DO|INTERNACIONAL|TRONO)|\bMINISTERIO|\bADORACAO',t): return 'C','name'
    if re.search(r'^(IGREJA (DE |DA |DO )?)?(SAO|SANTO|SANTA|STO|STA|S)\b',t) and len(t.split())<=5 and not re.search(r'ESPIRITO|SANTOS DOS|SANTIDADE',t): return 'C','name'
    if CR[-2][1].search(t): return 'N','name'
    if CR[-1][1].search(t): return 'N','name'
    if t: return 'V',''
    return '?',''
