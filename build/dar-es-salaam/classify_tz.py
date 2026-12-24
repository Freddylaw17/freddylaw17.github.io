# Classify a Dar es Salaam church (English/Kiswahili name, OSM denomination tag, website) into a family. X* = leave out.
import re,unicodedata
def norm(s):
    s=unicodedata.normalize('NFKD',s or '').encode('ascii','ignore').decode().upper()
    s=s.replace('&',' AND ').replace("'",'').replace('’','')
    s=re.sub(r'(?<=\b[A-Z])\.(?=\s?[A-Z]\b)','',s)      # A.C.K -> ACK, S.D.A -> SDA
    s=re.sub(r'[^A-Z0-9 ]',' ',s)
    s=re.sub(r'\s+',' ',s).strip()
    for a in ('SDA','AIC','AICT','PCEA','PEFA','TAG','EAGT','FPCT','KKKT','KKT','ACT','CAG','PHAM','PHM','KLPT','PCCT','GCTC','DMP','BCIC','RCCG','NAC','ELCT','AGT','PSAG','KMT','MCT'):
        s=re.sub(r'\b'+r' ?'.join(a)+r'\b',a,s)
    return s
# family code, English, Kiswahili, colour
FAMS=[('C','Catholic','Katoliki','#b23a3a'),
('E','Anglican (Anglican Church of Tanzania)','Anglikana (Kanisa Anglikana Tanzania)','#7d3c98'),
('L','Lutheran (KKKT / ELCT)','Kilutheri (KKKT)','#2f6fb0'),
('M','Moravian','Moravian','#4a7ab8'),
('A','Africa Inland Church Tanzania (AICT)','Africa Inland Church Tanzania (AICT)','#3f6fb5'),
('P','Presbyterian','Presbiteri','#1f5f8b'),
('W','Methodist and holiness (Methodist, Nazarene and others)','Methodisti na utakatifu (Methodisti, Nazarene na mengine)','#a05a2c'),
('B','Baptist','Kibaptisti','#d2691e'),
('S','Salvation Army','Jeshi la Wokovu','#e0a020'),
('T','Pentecostal denominations and networks (TAG, EAGT, FPCT, Efatha…)','Madhehebu na mitandao ya Kipentekoste (TAG, EAGT, FPCT, Efatha…)','#c2185b'),
('N','Independent Pentecostal and charismatic','Huduma huru za Kipentekoste na karismatiki','#ad5a8f'),
('F','Mennonite, Church of Christ and other Protestant','Mennonite, Church of Christ na Waprotestanti wengine','#2e8b57'),
('D','Seventh-day Adventist','Waadventista wa Sabato','#5d7a1f'),
('O','Orthodox','Orthodox','#8a6d1f'),
('Y','New Apostolic Church','New Apostolic Church','#6d6d9e'),
('V','Denomination not identified','Dhehebu halijatambuliwa','#6b7f8a')]
X_OTHER=r'\bMSIKITI|\bBOHORA|\bVEDIC|\bDARU?WESH|\bMOSQUE|\bMASJID|\bMUSALLA|\bISLAM|\bMUSLIM|\bJAMIA\b|\bHINDU|\bMANDIR\b|\bSWAMINARAYAN|\bBUDDH|\bSIKH|GURDWARA|\bBAHAI|\bBAHA I\b|\bISKCON|\bKRISHNA|\bJAIN\b|\bDERASAR|SYNAGOGUE|\bJEWISH|\bISMAILI|\bJAMATKHANA|\bJAMAT\b|\bARYA SAMAJ|\bSAI BABA|\bSATHYA|ECKANKAR|\bRASTAFAR|\bFREEMASON|ROSICRUC|\bAMORC\b|\bGNOSTIC|SOKA GAKKAI|\bSCIENTOLOG|\bMAHIKARI'
X_NM=(r'JEHOVAH?S? WITNESS|JUMBA LA YEHOVA|WATAKATIFU WA SIKU ZA MWISHO|CHURCH OF JESUS CHRIST\b.*\bBRANCH|KANISA HALISI LA MUNGU BABA|MASHAHIDI WA YEHOVA|JUMBA LA UFALME|JINA LA YESU|YESU PEKEE|UJUMBE WA SAA|\bKINGDOM HALL|\bLATTER ?DAY|\bLDS\b|\bMORMON|CHURCH OF JESUS CHRIST OF L|CHRISTIAN SCIENCE|\bUNITARIAN|CHRISTADELPH|\bBRANHAM|END ?TIME MESSAGE|\bTHE MESSAGE\b|MESSAGE BELIEVERS|\bJESUS ONLY|UNITED PENTECOSTAL|\bUPCK\b|\bLEGIO\b|DINI YA MSAMBWA|\bMSAMBWA|SHINCHEONJI|\bWMSCOG|MOTHER GOD|IGLESIA NI CRISTO|\bMANMIN\b|BIBLE STUDY FELLOWSHIP|\bBSF\b|\bUNIFICATION|FAMILY FEDERATION|\bWATCHTOWER|\bJW\b|\bOLD CATHOLIC|\bLIBERAL CATHOLIC')
NONCONG=(r'\bDAYOSIS|\bJIMBO KUU\b|\bTAFES\b|\bCASFETA|\bTMCS|\bTYCS|\bVIWAWA|\bKWAYA|\bUMOJA WA|\bSCOUTS?\b|UNION MISSION|\bTEC\b|\bCCT\b|\bMEDIA\b|\bTRAVEL|\bVIRTUAL|\bONLINE\b|\bSACCOS?\b|CREDIT COOPERATIVE|\bTANZANIA EPISCOPAL|\bSCHOOLS?\b|\bACADEMY|\bCOLLEGE|\bUNIVERSITY|\bSEMINARY|\bINSTITUTE|BOOK CENTRE|\bHOSPITAL|\bCLINIC|\bMEDICAL|\bHEALTH CENT|CHILDREN S HOME|\bORPHANAGE|RESCUE CENT|\bSISTERS\b|\bCONVENT|\bNOVITIATE|HOUSE OF STUDIES|\bSCHOLASTICATE|\bRETREAT|GUEST ?HOUSE|\bHOSTEL|SCRIPTURE UNION|\bBIBLICA\b|BIBLE SOCIETY|\bNCCK\b|\bFOCUS KENYA|CHRISTIAN UNION|\bSTUDIOS?\b|\bFOUNDATION|\bTRUST\b|\bWELFARE|PRAYER ROOM|\bCOMPASSION\b|WORLD VISION|\bPROJECT\b|\bCENT(RE|ER) FOR\b|\bMISSIONARIES OF|\bCONGREGATION OF\b|\bBROTHERS\b|\bFATHERS\b|\bSOCIETY OF\b|\bJESUIT|\bPROVINCIALATE|\bPROCURE|\bPOLYTECHNIC|\bTRAINING\b|\bSHOP\b|\bSTORE\b|\bPARKING|\bCEMETERY|\bGRAVEYARD|\bHALL\b|\bCOMPOUND\b|\bGATE\b|\bPLOT\b|\bMEN S FELLOWSHIP|\bWOMEN\b|\bNETWORK\b|\bASSOCIATION\b|\bCOUNCIL\b|\bALLIANCE\b|\bCONFERENCE\b|\bSECRETARY|\bREGION(AL)? OFFICE|\bPROVINCE\b|\bDIOCESE\b|\bARCHDIOCESE\b|\bCURIA\b|\bSYNOD\b')
CONGW=r'ASSEMBL|\bCHURCH|\bUSHARIKA|\bKIGANGO|\bHEMA\b|\bKANISA|\bPARISH|\bCATHEDRAL|\bCHAPEL|\bASSEMBLY|\bTABERNACLE|\bSANCTUARY|\bTEMPLE\b|\bALTAR|\bWORSHIP|\bFELLOWSHIP|\bMINISTR|\bCENT(RE|ER)\b|\bHOUSE OF\b|\bMISSION\b'
RULES=[
 ('O',r'ORTHODOX|\bCOPTIC|ARMENIAN'),
 ('Y',r'NEW APOSTOLIC|NEW APOLISTIC|\bNAC\b'),
 ('D',r'ADVENTIST|ADVERTIST|SEVENTH DAY|\bSDA(CHURCH)?\b|SABATO|SABATH|SABBATH|WASABATO'),
 ('E',r'ANG[AE]?[LR]I[CK]AN|ANGLIKANA|EPISCOPAL|\bACT\b|ST ALBANS'),
 ('M',r'MORAVIA|MOROVIA|\bKMT\b'),
 ('L',r'\bKKKT|\bKKT\b|LUTHERAN|LUTHERANI|KILUTHERI|\bELCT\b|AZANIA FRONT|\bDMP\b|\bUSHARIKA\b|\bUSHIRIKA\b'),
 ('A',r'\bAICT?\b|AFRICAN? INLAND'),
 ('P',r'PRESBYTERIAN|\bPCEA\b|REFORMED'),
 ('W',r'METHODIST|WESLEY|NAZARENE|PILGRIM HOLINESS'),
 ('S',r'SALVATION ARMY|JESHI LA WOKOVU'),
 ('F',r'MENN?ONITE|\bCHURCH OF CHRIST\b|\bBRETHREN|GOSPEL HALL|EVANGELICAL FREE|INTERNATIONAL CHRISTIAN FELLOWSHIP'),
 ('B',r'BA[BP]TIST|BAPTISTI'),
 ('T',r'\bTAG\b|\bEAGT\b|\bAGT\b|\bCAG\b|\bPSAG\b|ASS?EMB?L?I?E?S OF GOD|ASSEMBLY OF GOD|ASSEMBLES|ASSEMBIES|ASSEMBLIS|\bAGTAN\b|\bFPCT\b|\bFPST\b|FREE PENT|PENTECOSTE FREE|\bPHA?M\b|\bPHAMT\b|PENTECOST(AL|E)? HOL+INESS|HOLINESS MISSION|\bKLPT\b|\bPCCT\b|\bEFAT?HA\b|UFUFUO NA UZIMA|GLORY OF CHRIST|\bGCTC\b|MLIMA WA MOTO|CITY CHRISTIAN CENTRE|DAR ES SALAAM PENTECOSTAL|\bDPC\b|\bELIM\b|CHURCH OF GOD OF PROPHECY|\bCHURCH OF GOD\b|\bRCCG\b|REDEEMED CHRISTIAN|\bWINNERS\b|LIVING FAITH|CHRIST EMBASSY|MOUNTAIN OF FIRE|\bMFM\b|DEEPER LIFE|FULL GOSPEL|FOURSQUARE|APOSTOLIC FAITH|\bBCIC\b|CALVARY TEMPLE|PENTECOSTAL CHURCH OF|CHURCH OF PENTECOST|KANISA LA PENTEKOSTE|PENT[EO]?[CK]OST|\bPEFA\b|CHRISCO|PENTALCOST|\bAPOSTOLIC\b|LIGHTHOUSE CHAPEL|VICTORY CHRISTIAN CENT|\bAGAPE LIFE|KIKOSI CHA INJILI|\bWALOKOLE\b'),
 ('C',r'CATHO[LR]I[CK]|\bPARISH\b|KAROLI|LWANGA|VIN?CENT|\bBOSCO\b|XAVIER|MAMA TERES|KATOLIKI|KATHOLIKI|MKATOLIKI|\bOUR LADY|HOLY FAMILY|\bBASILICA|\bSHRINE\b|\bSACRED HEART|IMMACULATE|\bASSUMPTION\b|\bHOLY ROSARY|\bDIVINE MERCY|\bCHRIST THE KING|\bBLESSED\b|\bPAROKIA|\bKIGANGO|\bMTAKATIFU\b|\bMT\b|\bDON BOSCO|\bSALESIAN|\bFRANCISCAN|\bDOMINIC|\bCAPUCHIN|\bCARMEL|\bPALLOTTI|\bOPUS DEI|\bMARIA\b|\bMARY\b|\bBIKIRA|\bMWENYEHERI|DAMU TAKATIFU|\bMOTHER OF GOD|TERESA|\bMSIMBAZI CENT|\bRC\b'),
 ('F2',r'\bEVANGELICAL\b|\bINJILI\b|COMMUNITY CHURCH|\bCHRIST CHURCH\b|\bBIBLE CHURCH|\bBIBLE FELLOWSHIP|\bGOSPEL CHURCH\b|\bMISSION CHURCH|CHRISTIAN FELLOWSHIP'),
 ('N',r'\bMINISTR|\bWORSHIP CENT|\bPRAISE\b|\bPROPHETIC|\bPROPHET|\bMIRACLE|\bDELIVERANCE|\bREVIVAL|\bGLORY\b|\bFIRE\b|\bAPOSTLE|\bKINGDOM\b|\bOUTREACH\b|\bHARVEST\b|\bANOINT|\bVICTORY\b|\bOVERCOM|\bDOMINION\b|\bRESTORATION|\bBREAKTHROUGH|\bHOUSE OF\b|\bTABERNACLE\b|\bINTERNATIONAL\b|\bINTL\b|\bFAMILY CHURCH|\bWORD\b|\bFAITH\b|\bGRACE\b|\bMERCY\b|\bPOWER\b|\bSPIRIT\b|\bALTAR\b|\bHEALING\b|\bWINNING\b|\bSANCTUARY\b|\bEMBASSY\b|\bHUDUMA\b|\bUKOMBOZI\b|\bMAOMBEZI\b|\bUPAKO\b|\bNEEMA\b|\bUSHINDI\b|\bMAKIMBILIO\b|\bCHRISTIAN CENT|\bGOSPEL ASSEMBL|\bCENTRE?\b|\bTEMPLE\b|\bCHAPEL\b|\bMISSION\b|\bLIFE\b')]
CR=[(k,re.compile(p)) for k,p in RULES]
TAG={'moravian':'M','adventist':'D','pentecostal_holiness':'T','neo-pentecostal':'N','roman_catholic':'C','catholic':'C','orthodox':'O','greek_orthodox':'O','ethiopian_orthodox':'O','coptic_orthodox':'O','russian_orthodox':'O',
 'anglican':'E','lutheran':'L','evangelical_lutheran':'L','presbyterian':'P','reformed':'P','methodist':'W','nazarene':'W','baptist':'B','quaker':'Q','salvation_army':'S',
 'seventh_day_adventist':'D','assemblies_of_god':'T','new_apostolic':'Y','mennonite':'F','church_of_christ':'F','brethren':'F',
 'jehovahs_witness':'XN','latter_day_saints':'XN','mormon':'XN','christian_science':'XN','unitarian':'XN','old_catholic':'XN','iglesia_ni_cristo':'XN'}
WEB=[(r'churchofjesuschrist|lds\.org|jw\.org|manmin\.org|bsfinternational','XN'),(r'catholic|dsmarchdiocese|archdiocese','C'),(r'anglican','E'),(r'kkkt|elct|lutheran','L'),(r'moravian','M'),(r'aict','A'),(r'methodist','W'),(r'adventist|\bsda','D'),(r'\btag[a-z]*\.|eagt|fpct|efatha|gwajima|ufufuonauzima|rccg|winners|christembassy|mfm','T'),(r'mennonite','F'),(r'baptist','B'),(r'salvationarmy','S'),(r'orthodox','O'),(r'newapostolic|nak-?ea','Y')]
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
    if re.search(r'LAITY TRAINING|KIDS AND TEENS|CHURCH STORE|SHOPS? FRAME|MANDATE ?TV\b|TELECENT|UNION MISSION|\bVIRTUAL|ONLINE CHURCH|\bCHOIR|\bKWAYA|\bSACCOS?\b|\bVIJANA\b|\bTV\b|CREDIT COOPERATIVE|\bYOUTHS?\b|\bVIJANA\b|HEAD ?OFFICE|HEADQUARTERS?|\bHQ\b|\bOFFICES?\b|SECRETARIAT|\bWOMEN S GUILD|\bMOTHERS UNION|\bSACCO|\bBOOKSHOP|\bRADIO\b|\bTV\b',t): return 'XA','name'
    if re.search(r'^(BISHOP|PASTOR|PST|REV|REVEREND|APOSTLE|PROPHET|EVANGELIST|DR|MWALIMU|KUHANI|MTUME|NABII|ASKOFU|MCHUNGAJI|MZEE)\b',t) and not re.search(CONGW,t): return 'XA','name'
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
    if t: return 'V',''
    return '?',''
