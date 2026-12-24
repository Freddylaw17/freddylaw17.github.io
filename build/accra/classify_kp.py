# Classify a Nairobi church (English/Kiswahili name, OSM denomination tag, website) into a family. X* = leave out.
import re,unicodedata
def norm(s):
    s=unicodedata.normalize('NFKD',s or '').encode('ascii','ignore').decode().upper()
    s=s.replace('&',' AND ').replace("'",'').replace('’','')
    s=re.sub(r'(?<=\b[A-Z])\.(?=\s?[A-Z]\b)','',s)      # A.C.K -> ACK, S.D.A -> SDA
    s=re.sub(r'[^A-Z0-9 ]',' ',s)
    s=re.sub(r'\s+',' ',s).strip()
    for a in ('COU','SDA','PAG','NAC','PCU','BCCA','VCC','TRW','KPC','CHC','NCF'):
        s=re.sub(r'\b'+r' ?'.join(a)+r'\b',a,s)
    return s
# family code, English, Kiswahili, colour
FAMS=[('C','Catholic','Catholic','#b23a3a'),
('E','Anglican (Church of Uganda)','Anglican (Church of Uganda)','#7d3c98'),
('O','Orthodox (Uganda Orthodox Church and others)','Orthodox','#8a6d1f'),
('P','Presbyterian and Reformed','Presbyterian and Reformed','#1f5f8b'),
('W','Methodist and holiness','Methodist and holiness','#a05a2c'),
('L','Lutheran','Lutheran','#2f6fb0'),
('B','Baptist','Baptist','#d2691e'),
('S','Salvation Army','Salvation Army','#e0a020'),
('T','Pentecostal denominations (PAG, Elim, Full Gospel, Deliverance, Watoto…)','Pentecostal denominations','#c2185b'),
('N','Independent Pentecostal and charismatic','Independent Pentecostal and charismatic','#ad5a8f'),
('F','Evangelical networks and other Protestant','Evangelical networks and other Protestant','#2e8b57'),
('D','Seventh-day Adventist','Seventh-day Adventist','#5d7a1f'),
('Y','New Apostolic Church','New Apostolic Church','#6d6d9e'),
('V','Denomination not identified','Denomination not identified','#6b7f8a')]
X_OTHER=r'\bMOSQUE|\bMASJID|\bMASIJID|HAPPY SCIENCE|\bUMSC\b|\bJAMAAT|\bGURUDWARA|\bMUSALLA|\bISLAM|\bMUSLIM|\bJAMIA\b|\bHINDU|\bMANDIR\b|\bSWAMINARAYAN|\bBUDDH|\bSIKH|GURDWARA|\bBAHAI|\bBAHA I\b|\bISKCON|\bKRISHNA|\bJAIN\b|\bDERASAR|SYNAGOGUE|\bJEWISH|\bISMAILI|\bJAMATKHANA|\bJAMAT\b|\bARYA SAMAJ|\bSAI BABA|\bSATHYA|ECKANKAR|\bRASTAFAR|\bFREEMASON|ROSICRUC|\bAMORC\b|\bGNOSTIC|SOKA GAKKAI|\bSCIENTOLOG|\bMAHIKARI'
X_NM=(r'JEHOVAH|\bKINGDOM HALL|\bLATTER ?DAY|\bLATER ?SAINTS|LITTLE FLOCK|\bLOCAL CHURCH\b|\bLDS\b|\bMORMON|CHURCH OF JESUS CHRIST OF L|CHRISTIAN SCIENCE|\bUNITARIAN|CHRISTADELPH|\bBRANHAM|END ?TIME MESSAGE|\bTHE MESSAGE\b|MESSAGE BELIEVERS|\bJESUS ONLY|UNITED PENTECOSTAL|\bUPCK\b|\bLEGIO\b|DINI YA MSAMBWA|\bMSAMBWA|SHINCHEONJI|\bWMSCOG|MOTHER GOD|IGLESIA NI CRISTO|BISAKA|FAITH OF UNITY|\\bOWOBUSOBOZI|SYNAGOGUE CHURCH OF ALL NATIONS|\\bSCOAN\\b|\\bJWTV\\b|LORD S KINGDOM|\\bMESSIANIC|\\bHEBREW ISRAELITE|\\bABAYUDAYA|\bMANMIN\b|BIBLE STUDY FELLOWSHIP|\bBSF\b|\bUNIFICATION|FAMILY FEDERATION|\bWATCHTOWER|\bJW\b|\bOLD CATHOLIC|\bLIBERAL CATHOLIC')
NONCONG=(r'\bSCHOOLS?\b|\bACADEMY|\bCOLLEGE|\bUNIVERSITY|\bSEMINARY|\bINSTITUTE|BOOK CENTRE|\bHOSPITAL|\bCLINIC|\bMEDICAL|\bHEALTH CENT|CHILDREN S HOME|\bORPHANAGE|RESCUE CENT|\bSISTERS\b|\bCONVENT|\bNOVITIATE|HOUSE OF STUDIES|\bSCHOLASTICATE|\bRETREAT|GUEST ?HOUSE|\bHOSTEL|SCRIPTURE UNION|\bBIBLICA\b|BIBLE SOCIETY|\bUJCC\b|\bIRCU\b|EPISCOPAL CONFERENCE|CATHOLIC RELIEF|\bCARITAS|CHRISTIAN UNION|\bSTUDIOS?\b|\bFOUNDATION|\bTRUST\b|\bWELFARE|PRAYER ROOM|\bCOMPASSION\b|WORLD VISION|\bPROJECT\b|\bCENT(RE|ER) FOR\b|\bMISSIONARIES OF|\bCONGREGATION OF\b|\bBROTHERS\b|\bFATHERS\b|\bSOCIETY OF\b|\bJESUIT|\bPROVINCIALATE|\bPROCURE|\bPOLYTECHNIC|\bTRAINING\b|\bSHOP\b|\bSTORE\b|\bPARKING|\bCEMETERY|\bGRAVEYARD|\bHALL\b|\bCOMPOUND\b|\bGATE\b|\bPLOT\b|\bMEN S FELLOWSHIP|\bWOMEN\b|\bNETWORK\b|\bASSOCIATION\b|\bCOUNCIL\b|\bALLIANCE\b|\bCONFERENCE\b|\bSECRETARY|\bREGION(AL)? OFFICE|\bPROVINCE\b|\bDIOCESE\b|\bARCHDIOCESE\b|\bCURIA\b|\bSYNOD\b')
CONGW=r'\bCHURCH|\bKANISA|\bPARISH|\bCATHEDRAL|\bCHAPEL|\bASSEMBLY|\bTABERNACLE|\bSANCTUARY|\bTEMPLE\b|\bALTAR|\bWORSHIP|\bFELLOWSHIP|\bMINISTR|\bCENT(RE|ER)\b|\bHOUSE OF\b|\bMISSION\b'
RULES=[
 ('O',r'ORTHODOX|\bCOPTIC|ARMENIAN|\bTEWAHEDO|\bERITREAN|\bETHIOPIAN CHURCH'),
 ('Y',r'NEW APOSTOLIC|\bNAC\b'),
 ('D',r'ADVENTIST|BUGEMA UNIVERSITY CHURCH|SEVENTH ?DAY|\bSDA\b|\bSDC\b'),
 ('E',r'\bCOU\b|MACKAY (MEMORIAL )?CHURCH|ST FRANCIS CHAPEL MAKERERE|CHURCH OF UGANDA|ANGLICAN|EPISCOPAL|NAMIREMBE CATHEDRAL|ALL SAINTS CATHEDRAL|ALL SAINTS CHURCH NAKASERO|\bKKOLOGI\b|DIOCESE OF KAMPALA|NAMIREMBE DIOCESE|\bEKKANISA LYA UGANDA'),
 ('P',r'PRESB[YI]TER|\bPCU\b|REFORMED|\bKIRK\b'),
 ('W',r'METHODIST|WESLEY|NAZARENE|HOLINESS|FREE METHODIST|CHURCH OF GOD \(ANDERSON|\bAGC\b|AFRICA GOSPEL CHURCH|\bAIM\b|AFRICA INLAND'),
 ('L',r'LUTHERAN'),
 ('S',r'SALVATION ARMY'),
 ('F',r'\bVINEYARD\b|CALVARY CHAPEL|MENNONITE|\bCHURCH OF CHRIST\b|\bBRETHREN|GOSPEL HALL|EVANGELICAL FREE|FELLOWSHIP BIBLE CHURCH|INTERNATIONAL CHRISTIAN|\bCHRISTIAN REFORMED|\bINTERDENOMINATIONAL|\bNON DENOMINATIONAL|LIFE MINISTRY|\bNAVIGATORS|\bCRU\b|\bOPEN BIBLE|\bBIBLE CHURCH\b|\bCHRISTIAN MISSIONARY|\bMISSIONARY CHURCH|\bCHRIST CHURCH\b|\bEVANGELICAL\b|BCCA|\bCHRISTIAN BRETHREN|KAMPALA INTERNATIONAL CHURCH|\bKICC\b|\bICC\b'),
 ('B',r'BAPTIST|\bBUC\b'),
 ('T',r'\bPAG\b|\bPENTACOST|\bCEPAC\b|\bC3\b|PENTECOSTAL ASSEMBL|ASSEMBLIES OF GOD|ASSEMBLY OF GOD|\bELIM\b|FULL GOSPEL|\bFGCU\b|DELIVERANCE CHURCH|\bWATOTO\b|KAMPALA PENTECOSTAL|\bKPC\b|PRAYER PALACE|\bCHRISCO\b|\bRCCG\b|REDEEMED CHRISTIAN CHURCH OF GOD|\bWINNERS\b|LIVING FAITH|DEEPER ?LIFE|DEEPER CHRISTIAN LIFE|CHRIST EMBASSY|\bLOVEWORLD|CHURCH OF PENTECOST|LIGHTHOUSE CHAPEL INTERNATIONAL|FOURSQUARE|APOSTOLIC FAITH|GOSPEL OUTREACH|\bMARANATHA\b|CHRISTIAN LIFE CHURCH|\bCHURCH OF GOD\b|\bIPHC\b|INTERNATIONAL PENTECOSTAL HOLINESS|HOUSE OF PRAYER MINISTRIES|MIRACLE CENT(RE|ER) CATHEDRAL|RUBAGA MIRACLE|\bKAYANJA\b|\bNAMIREMBE CHRISTIAN FELLOWSHIP|\bNCF\b|WORSHIP HARVEST|CHRIST S HEART CHURCH|\bCHC\b|VICTORY CITY CHURCH|\bVCC\b|NEW BIRTH FELLOWSHIP|\bPHANEROO|LIBERTY WORSHIP|\bMOUNT ZION|\bGLC\b|GLORIOUS LIFE CHURCH|\bFRESH FIRE|DOMINION CHURCHES|HIGHER LIFE|\bEXCELLERS|CITY HARVEST|\bVCCI|\bTRW\b|THE REDEEMED WORD|CHRISTIAN FELLOWSHIP UGANDA|\bLIVING WORD ASSEMBL|MAVUNO|HOUSE OF GRACE|GREAT COMMISSION|\bCOGIC\b|CHURCH OF GOD IN CHRIST'),
 ('C',r'CATHOLIC|\bOUR LADY|HOLY FAMILY|\bBASILICA|\bSHRINE\b|\bSACRED HEART|IMMACULATE|\bASSUMPTION\b|\bHOLY ROSARY|\bQUASI PARISH|\bDIVINE MERCY|\bCHRIST THE KING|\bBLESSED\b|\bSALESIAN|\bFRANCISCAN|\bDOMINICAN|\bCAPUCHIN|\bCARMEL|\bPALLOTTI|\bOPUS DEI|\bMARIA\b|\bMARY\b|\bMOTHER OF GOD|\bKAROLI LWANGA|\bKALOLI LWANGA|\bCHARLES LWANGA|\bMATIA MULUMBA|\bMATHIAS MULUMBA|\bYUSUFU|\bGYAVIIRA|\bKIZITO|\bMUKASA|\bLUBAGA CATHEDRAL|\bRUBAGA CATHEDRAL|\bPADRE PIO|\bKIWANUKA|\bNSAMBYA PARISH|\bMUNYONYO MARTYRS|\bKATIKIRO|\bBRUNO SSERUNKUUMA|\bTHOMAS AQUIN|\bANDREA KAGGWA|\bDENIS SSEBUGWAWO|\bNOA MAWAGGALI|\bDANIEL COMBONI|\bCOMBONI|\bJOSEPH MUKASA'),
 ('F2',r'\bEVANGELICAL\b|COMMUNITY CHURCH|\bBIBLE FELLOWSHIP|\bGOSPEL CHURCH\b|\bMISSION CHURCH|CHRISTIAN FELLOWSHIP|\bBORN AGAIN\b'),
 ('N',r'\bMINISTR|\bWORSHIP CENT|\bPRAISE\b|\bPROPHETIC|\bPROPHET|\bMIRACLE|\bDELIVERANCE|\bREVIVAL|\bGLORY\b|\bFIRE\b|\bAPOSTLE|\bKINGDOM\b|\bOUTREACH\b|\bHARVEST\b|\bANOINT|\bVICTORY\b|\bOVERCOM|\bDOMINION\b|\bRESTORATION|\bBREAKTHROUGH|\bHOUSE OF\b|\bTABERNACLE\b|\bINTERNATIONAL\b|\bINTL\b|\bFAMILY CHURCH|\bWORD\b|\bFAITH\b|\bGRACE\b|\bMERCY\b|\bPOWER\b|\bSPIRIT\b|\bALTAR\b|\bHEALING\b|\bWINNING\b|\bSANCTUARY\b|\bEMBASSY\b|\bPENTECOSTAL\b|\bAPOSTOLIC\b|\bFELLOWSHIP\b|\bCENT(RE|ER)\b|\bCATHEDRAL\b|\bCHAPEL\b|\bASSEMBLY\b')]
CR=[(k,re.compile(p)) for k,p in RULES]
TAG={'roman_catholic':'C','catholic':'C','orthodox':'O','greek_orthodox':'O','ethiopian_orthodox':'O','coptic_orthodox':'O','russian_orthodox':'O',
 'anglican':'E','lutheran':'L','evangelical_lutheran':'L','presbyterian':'P','reformed':'P','methodist':'W','nazarene':'W','baptist':'B','quaker':'Q','salvation_army':'S',
 'seventh_day_adventist':'D','assemblies_of_god':'T','church_of_uganda':'E','born_again':'N','evangelical':'F','protestant':'F','new_apostolic':'Y','mennonite':'F','church_of_christ':'F','brethren':'F',
 'jehovahs_witness':'XN','latter_day_saints':'XN','mormon':'XN','christian_science':'XN','unitarian':'XN','old_catholic':'XN','iglesia_ni_cristo':'XN'}
WEB=[(r'churchofjesuschrist|lds\.org|jw\.org|manmin\.org|bsfinternational','XN'),(r'watoto|miraclecentre|deliverancechurch|fullgospel|pag\.|elim|prayerpalace|rccg|winners|christembassy|deeperlife|houseofprayer|worshipharvest|christsheart|victorycity','T'),(r'catholic|kampalaarchdiocese|klarchdiocese','C'),(r'churchofuganda|anglican|namirembe|allsaintskampala|kampaladiocese','E'),(r'presbyterian','P'),(r'methodist','W'),(r'lutheran','L'),(r'adventist|\bsda','D'),(r'baptist','B'),(r'salvationarmy','S'),(r'orthodox','O'),(r'newapostolic','Y'),(r'vineyard|calvary|kampalainternationalchurch|kicc|icc','F')]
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
    if re.search(r'\bCHOIR|\bYOUTHS?\b|\bWORSHIP TEAM\b|\bPRAISE TEAM\b|HEAD ?OFFICE|HEADQUARTERS?|\bHQ\b|\bOFFICES?\b|SECRETARIAT|\bWOMEN S GUILD|\bMOTHERS UNION|\bSACCO|\bBOOKSHOP|\bRADIO\b|\bTV\b',t): return 'XA','name'
    if re.search(r'^(BISHOP|PASTOR|PST|REV|REVEREND|APOSTLE|PROPHET|EVANGELIST|DR)\b',t) and not re.search(CONGW,t): return 'XA','name'
    if re.search(r'\b(PST|PASTOR)$|CONFERENCE OF CHURCHES|COUNCIL OF CHURCHES|EVANGELISM FELLOWSHIP|\bCU\b|\bTEAM\b|\bSOLUTIONS?\b|\bPUBLICATIONS?\b|\bFORUM\b|\bSUMMIT\b',t): return 'XA','name'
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
    if t and not re.search(CONGW+r'|\bST\b|\bSAINT\b',t): return 'XA','name'
    if t: return 'V',''
    return '?',''
