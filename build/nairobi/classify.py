# Classify a Nairobi church (English/Kiswahili name, OSM denomination tag, website) into a family. X* = leave out.
import re,unicodedata
def norm(s):
    s=unicodedata.normalize('NFKD',s or '').encode('ascii','ignore').decode().upper()
    s=s.replace('&',' AND ').replace("'",'').replace('’','')
    s=re.sub(r'(?<=\b[A-Z])\.(?=\s?[A-Z]\b)','',s)      # A.C.K -> ACK, S.D.A -> SDA
    s=re.sub(r'[^A-Z0-9 ]',' ',s)
    s=re.sub(r'\s+',' ',s).strip()
    for a in ('ACK','SDA','AIC','PCEA','PEFA','KAG','PAG','FGCK','RGC','AIPCA','JCC','MCK','AGC','NAC'):
        s=re.sub(r'\b'+r' ?'.join(a)+r'\b',a,s)
    return s
# family code, English, Kiswahili, colour
FAMS=[('C','Catholic','Katoliki','#b23a3a'),
('E','Anglican (ACK)','Anglikana (ACK)','#7d3c98'),
('P','Presbyterian (PCEA and others)','Presbiteri (PCEA na mengine)','#1f5f8b'),
('A','Africa Inland Church (AIC)','Africa Inland Church (AIC)','#3f6fb5'),
('W','Methodist and holiness (MCK, AGC and others)','Methodisti na utakatifu (MCK, AGC na mengine)','#a05a2c'),
('L','Lutheran','Kilutheri','#2f6fb0'),
('B','Baptist','Kibaptisti','#d2691e'),
('Q','Friends (Quaker)','Marafiki (Quaker)','#5b7fa6'),
('S','Salvation Army','Jeshi la Wokovu','#e0a020'),
('T','Pentecostal denominations (KAG, PEFA, CITAM…)','Madhehebu ya Kipentekoste (KAG, PEFA, CITAM…)','#c2185b'),
('N','Independent Pentecostal and charismatic','Huduma huru za Kipentekoste na karismatiki','#ad5a8f'),
('I','African Instituted Churches (AIPCA, Akorino…)','Makanisa Asilia ya Kiafrika (AIPCA, Akorino…)','#8c6d3f'),
('F','Evangelical networks and other Protestant','Mitandao ya kiinjili na Waprotestanti wengine','#2e8b57'),
('D','Seventh-day Adventist','Waadventista wa Sabato','#5d7a1f'),
('O','Orthodox and Oriental','Orthodox na Mashariki','#8a6d1f'),
('Y','New Apostolic Church','New Apostolic Church','#6d6d9e'),
('V','Denomination not identified','Dhehebu halijatambuliwa','#6b7f8a')]
X_OTHER=r'\bMOSQUE|\bMASJID|\bMUSALLA|\bISLAM|\bMUSLIM|\bJAMIA\b|\bHINDU|\bMANDIR\b|\bSWAMINARAYAN|\bBUDDH|\bSIKH|GURDWARA|\bBAHAI|\bBAHA I\b|\bISKCON|\bKRISHNA|\bJAIN\b|\bDERASAR|SYNAGOGUE|\bJEWISH|\bISMAILI|\bJAMATKHANA|\bJAMAT\b|\bARYA SAMAJ|\bSAI BABA|\bSATHYA|ECKANKAR|\bRASTAFAR|\bFREEMASON|ROSICRUC|\bAMORC\b|\bGNOSTIC|SOKA GAKKAI|\bSCIENTOLOG|\bMAHIKARI'
X_NM=(r'JEHOVAH|\bKINGDOM HALL|\bLATTER ?DAY|\bLDS\b|\bMORMON|CHURCH OF JESUS CHRIST OF L|CHRISTIAN SCIENCE|\bUNITARIAN|CHRISTADELPH|\bBRANHAM|END ?TIME MESSAGE|\bTHE MESSAGE\b|MESSAGE BELIEVERS|\bJESUS ONLY|UNITED PENTECOSTAL|\bUPCK\b|\bLEGIO\b|DINI YA MSAMBWA|\bMSAMBWA|SHINCHEONJI|\bWMSCOG|MOTHER GOD|IGLESIA NI CRISTO|\bMANMIN\b|BIBLE STUDY FELLOWSHIP|\bBSF\b|\bUNIFICATION|FAMILY FEDERATION|\bWATCHTOWER|\bJW\b|\bOLD CATHOLIC|\bLIBERAL CATHOLIC')
NONCONG=(r'\bSCHOOLS?\b|\bACADEMY|\bCOLLEGE|\bUNIVERSITY|\bSEMINARY|\bINSTITUTE|BOOK CENTRE|\bHOSPITAL|\bCLINIC|\bMEDICAL|\bHEALTH CENT|CHILDREN S HOME|\bORPHANAGE|RESCUE CENT|\bSISTERS\b|\bCONVENT|\bNOVITIATE|HOUSE OF STUDIES|\bSCHOLASTICATE|\bRETREAT|GUEST ?HOUSE|\bHOSTEL|SCRIPTURE UNION|\bBIBLICA\b|BIBLE SOCIETY|\bNCCK\b|\bFOCUS KENYA|CHRISTIAN UNION|\bSTUDIOS?\b|\bFOUNDATION|\bTRUST\b|\bWELFARE|PRAYER ROOM|\bCOMPASSION\b|WORLD VISION|\bPROJECT\b|\bCENT(RE|ER) FOR\b|\bMISSIONARIES OF|\bCONGREGATION OF\b|\bBROTHERS\b|\bFATHERS\b|\bSOCIETY OF\b|\bJESUIT|\bPROVINCIALATE|\bPROCURE|\bPOLYTECHNIC|\bTRAINING\b|\bSHOP\b|\bSTORE\b|\bPARKING|\bCEMETERY|\bGRAVEYARD|\bHALL\b|\bCOMPOUND\b|\bGATE\b|\bPLOT\b|\bMEN S FELLOWSHIP|\bWOMEN\b|\bNETWORK\b|\bASSOCIATION\b|\bCOUNCIL\b|\bALLIANCE\b|\bCONFERENCE\b|\bSECRETARY|\bREGION(AL)? OFFICE|\bPROVINCE\b|\bDIOCESE\b|\bARCHDIOCESE\b|\bCURIA\b|\bSYNOD\b')
CONGW=r'\bCHURCH|\bKANISA|\bPARISH|\bCATHEDRAL|\bCHAPEL|\bASSEMBLY|\bTABERNACLE|\bSANCTUARY|\bTEMPLE\b|\bALTAR|\bWORSHIP|\bFELLOWSHIP|\bMINISTR|\bCENT(RE|ER)\b|\bHOUSE OF\b|\bMISSION\b'
RULES=[
 ('O',r'ORTHODOX|\bCOPTIC|ARMENIAN|\bTEWAHEDO|MAKARIOS'),
 ('Y',r'NEW APOSTOLIC|\bNAC\b'),
 ('D',r'ADVENTIST|SEVENTH DAY|\bSDA\b|SABATO'),
 ('E',r'\bACK\b|ANGLICAN|EPISCOPAL|ALL SAINTS CATHEDRAL|ANGLIKANA|CHURCH OF THE PROVINCE OF KENYA|\bCPK\b'),
 ('P',r'\bPCEA\b|PRESBYTERIAN|\bRPCEA\b|REFORMED|\bKIRK\b|ST ANDREWS? CHURCH'),
 ('A',r'\bAIC\b|AFRICA INLAND'),
 ('I',r'\bAIPCA\b|\bABC\b|\bAIPCEA\b|\bADC\b|\bISRAEL\b(?!.*(PCEA|ACK|SDA|BAPTIST))|KENYA FOUNDATION OF THE PROPHET|AFRICAN INDEPENDENT PENTECOSTAL|\bAKORINO|\bAKURINU|\bAKURINO|HOLY GHOST CHURCH OF|\bROHO\b|AFRICAN BROTHERHOOD|AFRICAN ISRAEL|\bNINEVEH|CHURCH OF CHRIST IN AFRICA|\bNOMIYA|AFRICAN DIVINE|\bACC AND S\b|AFRICAN CHRISTIAN CHURCHES AND SCHOOLS|HOLY SPIRIT CHURCH OF EAST AFRICA|FOUNDATION OF THE PROPHETS|\bZAYUNI\b|GOD S LAST APPEAL|\bJERUSALEM CHURCH|AFRICAN CHURCH OF (THE )?HOLY SPIRIT|MUSANDA|CHURCH OF THE HOLY SPIRIT'),
 ('W',r'METHODIST|\bMCK\b|WESLEY|NAZARENE|\bAGC\b|AFRICA GOSPEL CHURCH|AFRICAN GOSPEL CHURCH|EVANGELICAL CHURCH OF AFRICA|CHURCH OF GOD IN EAST AFRICA|PILGRIM HOLINESS'),
 ('L',r'LUTHERAN|\bELCK\b|\bKELC\b|LUTHERANI'),
 ('Q',r'\bFRIENDS CHURCH|\bQUAKER|\bFRIENDS MEETING|EVANGELICAL FRIENDS|FRIENDS INTERNATIONAL CENT'),
 ('S',r'SALVATION ARMY|JESHI LA WOKOVU'),
 ('F',r'NAIROBI CHAPEL|\bVINEYARD\b|\bMAVUNO|MAMLAKA HILL|CALVARY CHAPEL|MENNONITE|NAIROBI BAPTIST CHURCH|\bCHURCH OF CHRIST\b|\bBRETHREN|GOSPEL HALL|CHRISTIAN MISSIONARY FELLOWSHIP|EVANGELICAL FREE|FELLOWSHIP BIBLE CHURCH|INTERNATIONAL CHRISTIAN CHURCH|\bCHRISTIAN REFORMED|\bRIVERSEDGE|\bCAPSTONE|CITY HARVEST|\bINTERDENOMINATIONAL|\bNON DENOMINATIONAL|LIFE MINISTRY'),
 ('B',r'BAPTIST|BAPTISTI|\bBCK\b'),
 ('T',r'\bKAG\b|\bCFF\b|CHRISTIAN FOUNDATION FELLOWSHIP|\bMARANATHA\b|LIGHTHOUSE CHAPEL INTERNATIONAL|\bCHRISCO\b|CHRISTIAN CHURCHES? OUTREACH|\bFPFK\b|\bFPKF\b|FREE PENTECOSTAL|\bRGC|\bPAG\b|\bMARANATHA FAITH|PRAYER PALACE|\bGPT\b|GOSPEL PROPAGATION|ASSEMBLIES OF GOD|ASSEMBLY OF GOD|\bPEFA\b|PENTECOSTAL EVANGELISTIC|\bPAG\b|PENTECOSTAL ASSEMBLIES|\bFGCK\b|FULL GOSPEL|^(THE )?DELIVERANCE CHURCH|\bATG DELIVERANCE|^DC\b|\bRGC\b|REDEEMED GOSPEL|\bCITAM\b|CHRIST IS THE ANSWER|NAIROBI PENTECOSTAL|\bELIM\b|APOSTOLIC FAITH|CHURCH OF GOD\b|FOURSQUARE|GOSPEL OUTREACH|EAST AFRICA PENTECOSTAL|\bEAPC\b|EVANGELICAL PENTECOSTAL|PENTECOSTAL HOLINESS|CHURCH OF PENTECOST|GLORIOUS PENTECOST|\bJIL\b|JESUS IS LORD|MAXIMUM MIRACLE|HOUSE OF GRACE|\bRCCG\b|REDEEMED CHRISTIAN CHURCH OF GOD|\bWINNERS\b|LIVING FAITH|DEEPER LIFE|DEEPER CHRISTIAN LIFE|CHRIST EMBASSY|\bJCC\b|JUBILEE CHRISTIAN|JESUS CELEBRATION|JESUS WINNER|NENO EVANGELISM|\bGAF\b|GOSPEL ASSEMBLIES|\bGKC\b|GOSPEL KINGDOM|HOUSE OF TRANSFORMATION|CHRISTIAN CHURCH INTERNATIONAL|REPENTANCE AND HOLINESS|BIBLE TRUTH REVIVAL|\bAPOSTOLIC\b|PENTECOSTAL|PENTEKOSTE'),
 ('C',r'CATHOLIC|KATOLIKI|\bOUR LADY|HOLY FAMILY|\bBASILICA|\bSHRINE\b|CONSOLATA|\bSACRED HEART|IMMACULATE|\bASSUMPTION\b|\bHOLY ROSARY|\bQUASI PARISH|\bDIVINE MERCY|\bCHRIST THE KING|\bBLESSED\b|\bPAROKIA|\bDON BOSCO|\bSALESIAN|\bFRANCISCAN|\bDOMINICAN|\bCAPUCHIN|\bCARMEL|\bPALLOTTI|\bPALOTTI|\bOPUS DEI|\bMARIA\b|\bMARY\b|\bMOTHER OF GOD|TERESA OF CALCUTTA|MADRE TERESA'),
 ('F2',r'\bEVANGELICAL\b|\bINJILI\b|COMMUNITY CHURCH|\bCHRIST CHURCH\b|\bBIBLE CHURCH|\bBIBLE FELLOWSHIP|\bGOSPEL CHURCH\b|\bMISSION CHURCH|CHRISTIAN FELLOWSHIP'),
 ('N',r'\bMINISTR|\bWORSHIP CENT|\bPRAISE\b|\bPROPHETIC|\bPROPHET|\bMIRACLE|\bDELIVERANCE|\bREVIVAL|\bGLORY\b|\bFIRE\b|\bAPOSTLE|\bKINGDOM\b|\bOUTREACH\b|\bHARVEST\b|\bANOINT|\bVICTORY\b|\bOVERCOM|\bDOMINION\b|\bRESTORATION|\bBREAKTHROUGH|\bHOUSE OF\b|\bTABERNACLE\b|\bINTERNATIONAL\b|\bINTL\b|\bFAMILY CHURCH|\bWORD\b|\bFAITH\b|\bGRACE\b|\bMERCY\b|\bPOWER\b|\bSPIRIT\b|\bALTAR\b|\bHEALING\b|\bWINNING\b|\bSANCTUARY\b|\bEMBASSY\b')]
CR=[(k,re.compile(p)) for k,p in RULES]
TAG={'roman_catholic':'C','catholic':'C','orthodox':'O','greek_orthodox':'O','ethiopian_orthodox':'O','coptic_orthodox':'O','russian_orthodox':'O',
 'anglican':'E','lutheran':'L','evangelical_lutheran':'L','presbyterian':'P','reformed':'P','methodist':'W','nazarene':'W','baptist':'B','quaker':'Q','salvation_army':'S',
 'seventh_day_adventist':'D','assemblies_of_god':'T','new_apostolic':'Y','mennonite':'F','church_of_christ':'F','brethren':'F',
 'jehovahs_witness':'XN','latter_day_saints':'XN','mormon':'XN','christian_science':'XN','unitarian':'XN','old_catholic':'XN','iglesia_ni_cristo':'XN'}
WEB=[(r'churchofjesuschrist|lds\.org|jw\.org|manmin\.org|bsfinternational','XN'),(r'daghewardmills|iphc\.org|gptkenya|jcceastlands','T'),(r'nairobiicc|iccimara|\bicc[a-z]*\.','F'),(r'catholic|archdioceseofnairobi|consolata','C'),(r'ackenya|anglican|allsaintscathedral|ackdiocese|\back[a-z]*\.','E'),(r'pcea','P'),(r'aickenya|\baic[a-z]*\.','A'),(r'methodist','W'),(r'lutheran|elck|kelc','L'),(r'adventist|\bsda','D'),(r'citam|deliverancechurch|\bdc[a-z]+\.|redeemedgospel|\brgc[a-z]*\.|\bkag[a-z]*\.|pefa|fgck|fullgospel|jcc\.|jubileechristian|houseofgrace|winners|rccg|christembassy|repentance|houseoftransformation','T'),(r'nairobichapel|mavuno|mamlaka|calvary|mennonite','F'),(r'baptist','B'),(r'salvationarmy','S'),(r'orthodox','O'),(r'newapostolic|nak-?ea','Y')]
WHY={'name':'name','tag':'OpenStreetMap denomination tag','web':'website address'}
def classify(name,tag='',web='',why=False):
    r=_cl(name,tag,web)
    return r if why else r[0]
def _cl(name,tag,web):
    t=norm(name);w=(web or '').lower()
    tag=(tag or '').split(';')[0]
    if tag in TAG and TAG[tag].startswith('X') and not re.search(r'SALVATION ARMY|\bACK\b|\bPCEA\b|\bAIC\b|CATHOLIC|\bSDA\b|ADVENTIST',t): return TAG[tag],'tag'
    if re.search(X_OTHER,t): return 'XO','name'
    if re.search(X_NM,t): return 'XN','name'
    for p,k in WEB:
        if k.startswith('X') and re.search(p,w): return k,'web'
    if re.search(r'\bCHOIR|\bYOUTHS?\b|\bVIJANA\b|HEAD ?OFFICE|HEADQUARTERS?|\bHQ\b|\bOFFICES?\b|SECRETARIAT|\bWOMEN S GUILD|\bMOTHERS UNION|\bSACCO|\bBOOKSHOP|\bRADIO\b|\bTV\b',t): return 'XA','name'
    if re.search(r'^(BISHOP|PASTOR|PST|REV|REVEREND|APOSTLE|PROPHET|EVANGELIST|DR)\b',t) and not re.search(CONGW,t): return 'XA','name'
    if re.search(r'\b(PST|PASTOR)$|CONFERENCE OF CHURCHES|COUNCIL OF CHURCHES|EVANGELISM FELLOWSHIP|\bCU\b|\bTEAM\b|\bSOLUTIONS?\b|\bPUBLICATIONS?\b|\bFORUM\b|\bSUMMIT\b',t): return 'XA','name'
    if re.search(r'KENYA FOUNDATION OF THE PROPHET',t): return 'I','name'
    if re.search(r'HOUSE OF STUDIES|SCHOLASTICATE',t): return 'XA','name'
    if re.search(NONCONG,t) and not re.search(CONGW,t): return 'XA','name'
    if re.search(r'\b(SCHOOL|ACADEMY|COLLEGE|UNIVERSITY|SEMINARY|HOSPITAL|CLINIC|CONVENT|NOVITIATE|RETREAT|DIOCESE|ARCHDIOCESE)\b',t) and not re.search(r'\bCHURCH\b|\bPARISH\b|\bCHAPEL\b|\bKANISA\b|\bCATHEDRAL\b',t): return 'XA','name'
    for k,r in CR[:-3]:
        if r.search(t): return k,'name'
    for p,k in WEB:
        if re.search(p,w): return k,'web'
    if tag in TAG: return TAG[tag],'tag'
    if CR[-3][1].search(t): return 'C','name'
    if re.search(r'\b(ST|SAINT|STS)\b.*\b(PARISH|MISSION)\b',t): return 'C','name'
    if CR[-2][1].search(t): return 'F','name'
    if CR[-1][1].search(t) or tag=='pentecostal': return 'N','name' if CR[-1][1].search(t) else 'tag'
    if t: return 'V',''
    return '?',''
