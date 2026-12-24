# Classify a Greater Accra church (English/Ga/Twi name, OSM denomination tag, website) into a family. X* = leave out.
import re,unicodedata
def norm(s):
    s=unicodedata.normalize('NFKD',s or '').encode('ascii','ignore').decode().upper()
    s=s.replace('&',' AND ').replace("'",'').replace('’','')
    s=re.sub(r'(?<=\b[A-Z])\.(?=\s?[A-Z]\b)','',s)      # E.P. -> EP, S.D.A -> SDA
    s=re.sub(r'[^A-Z0-9 ]',' ',s)
    s=re.sub(r'\s+',' ',s).strip()
    for a in ('COP','SDA','PCG','EPC','ICGC','TAC','CAC','LCI','AG','GEC','ARS','MDCC','RCCG','MFM','PIWC','TDHC','WMCI','VBCI','AME','CCC'):
        s=re.sub(r'\b'+r' ?'.join(a)+r'\b',a,s)
    return s
# family code, English name, short name, colour
FAMS=[('C','Catholic','Catholic','#b23a3a'),
('E','Anglican','Anglican','#7d3c98'),
('O','Orthodox (Coptic, Greek and others)','Orthodox','#8a6d1f'),
('P','Presbyterian and Reformed (PCG, E.P. Church, Global Evangelical)','Presbyterian and Reformed','#1f5f8b'),
('W','Methodist (Methodist Church Ghana, AME Zion)','Methodist','#a05a2c'),
('L','Lutheran','Lutheran','#2f6fb0'),
('B','Baptist','Baptist','#d2691e'),
('S','Salvation Army','Salvation Army','#e0a020'),
('T','Classical Pentecostal (Church of Pentecost, Assemblies of God, Apostolic, Christ Apostolic…)','Classical Pentecostal','#c2185b'),
('K','Charismatic churches and networks (ICGC, Lighthouse, Action Chapel, Royalhouse, Perez…)','Charismatic networks','#e05a8a'),
('A','African independent (spiritual) churches (Musama Disco Christo, Twelve Apostles, Divine Healers…)','African independent','#7a5c3a'),
('N','Independent Pentecostal and charismatic (judged from name)','Independent Pentecostal/charismatic','#ad5a8f'),
('F','Evangelical and other Protestant','Evangelical and other Protestant','#2e8b57'),
('D','Seventh-day Adventist','Seventh-day Adventist','#5d7a1f'),
('Y','New Apostolic Church','New Apostolic Church','#6d6d9e'),
('V','Denomination not identified','Denomination not identified','#6b7f8a')]
X_OTHER=r'\bMOSQUE|\bMASJID|\bMASJEED|\bJAMAAT|\bAHMADI|\bISLAM|\bMUSLIM|\bJAMIA\b|\bZAWIYA|\bTIJANI|\bHINDU|\bMANDIR\b|\bBUDDH|\bSIKH|GURDWARA|\bBAHAI|\bBAHA I\b|\bISKCON|\bKRISHNA|\bECKANKAR|\bGRAIL\b|\bAETHERIUS|\bAFRIKANIA|\bRASTAFAR|\bFREEMASON|ROSICRUC|\bAMORC\b|\bSOKA GAKKAI|\bNICHIREN|\bSCIENTOLOG|\bMAHIKARI|\bGURU\b|\bSHRINE\b(?!.*(CATHOLIC|OUR LADY|MARY|MARIAN))|\bFETISH|\bTRADITIONAL PRIEST|\bOKOMFO|\bSYNAGOGUE\b(?!.*CHURCH)|\bKABBALAH|\bSPIRITUAL SCIENCE'
X_NM=(r'JEHOVAH ?S WITNESS|JEHOVAH WITNESS|NEWSROOM|\bWAILING BANSHEE|\bILLUMINATI|\bILLIMINATI|\bKINGDOM HALL|\bLATTER ?DAY|\bLATER ?DAY|\bLDS\b|\bMORMON|CHURCH OF JESUS CHRIST OF L|CHRISTIAN SCIENCE|\bUNITARIAN|CHRISTADELPH|\bBRANHAM|END ?TIME MESSAGE|MESSAGE BELIEVERS|\bJESUS ONLY|UNITED PENTECOSTAL|LITTLE FLOCK|\bTHE LOCAL CHURCH\b|SHINCHEONJI|\bWMSCOG|MOTHER GOD|WORLD MISSION SOCIETY|IGLESIA NI CRISTO|SYNAGOGUE CHURCH OF ALL NATIONS|\bSCOAN\b|\bMESSIANIC|\bHEBREW ISRAELITE|\bUNIFICATION|FAMILY FEDERATION|\bWATCHTOWER|\bJW\b|\bOLD CATHOLIC|\bLIBERAL CATHOLIC|\bLECTORIUM|\bGODIAN|\bNYAME DUA|\bANCIENT MYSTIC')
NONCONG=(r'\bSCHOOLS?\b|\bACADEMY|\bCOLLEGE|\bUNIVERSITY|\bSEMINARY|\bINSTITUTE|\bBOOKSHOP|\bBOOK CENTRE|\bHOSPITAL|\bCLINIC|\bMEDICAL|\bHEALTH CENT|\bMATERNITY|CHILDREN S HOME|\bORPHANAGE|\bSISTERS\b|\bCONVENT|\bNOVITIATE|HOUSE OF STUDIES|\bRETREAT|GUEST ?HOUSE|\bHOSTEL|SCRIPTURE UNION|BIBLE SOCIETY|CHRISTIAN COUNCIL|\bCARITAS|\bSTUDENTS?\b|\bGHAMSU\b|\bEPSU\b|\bPENSA\b|\bPENSSAG|\bNUPS\b|\bKNUST\b|\bSTUDIOS?\b|\bFOUNDATION|\bTRUST\b|\bWELFARE|\bNGO\b|\bCOMPASSION\b|WORLD VISION|\bPROJECT\b|\bMISSIONARIES OF|\bCONGREGATION OF\b|\bBROTHERS\b|\bSOCIETY OF\b|\bJESUIT|\bPROVINCIALATE|\bTRAINING\b|\bSHOP\b|\bSTORE\b|\bENTERPRISE|\bVENTURES|\bLIMITED\b|\bLTD\b|\bPARKING|\bCEMETERY|\bGRAVEYARD|\bFUNERAL|\bCOMPOUND\b|\bWOMEN\b|\bNETWORK\b|\bASSOCIATION\b|\bCOUNCIL\b|\bALLIANCE\b|\bCONFERENCE\b|\bSECRETARIAT|\bREGION(AL)? OFFICE|\bDIOCESE\b|\bARCHDIOCESE\b|\bSYNOD\b|\bPRESBYTERY\b|\bCHOIR|\bSINGERS|\bBAND\b|\bMUSIC\b|\bRECORDS\b|\bTV\b|\bRADIO\b|\bFM\b|\bPRINT|\bPUBLISH|\bBUREAU\b|\bLODGE\b|\bHOTEL\b|\bRESTAURANT|\bEVENTS? CENT')
CONGW=r'CHURCH|\bCHUCH\b|\bASAFO\b|\bGEMEINDE\b|\bEGLISE\b|\bIGREJA\b|\bIGLESIA\b|\bCH\b|\bPARISH|\bCATHEDRAL|\bCHAPEL|\bASSEMBLY|\bTABERNACLE|\bSANCTUARY|\bTEMPLE\b|\bALTAR|\bWORSHIP|\bFELLOWSHIP|\bMINISTR|\bCENT(RE|ER)\b|\bHOUSE OF\b|\bMISSION\b|\bSOCIETY\b|\bCONGREGATION\b|\bCITADEL|\bCATHEDRAL|\bPIWC\b|\bCOP\b|\bICGC\b|\bSDA\b|\bPCG\b|\bAG\b'
RULES=[
 ('O',r'ORTHODOX|\bCOPTIC|ARMENIAN|\bTEWAHEDO|\bERITREAN ORTH|\bETHIOPIAN ORTH'),
 ('Y',r'NEW APOSTOLIC|\bNAC\b'),
 ('D',r'ADVENTIST|SEVENTH ?DAY|\bSDA\b'),
 ('S',r'SALVATION ARMY'),
 ('E',r'ANGLICAN|EPISCOPAL|HOLY TRINITY CATHEDRAL|\bCHURCH OF ENGLAND|DIOCESE OF ACCRA ANGLICAN|\bCPWA\b|\bST BARNABAS ANGLICAN'),
 ('P',r'PRES[BP]{1,2}[YIE]T[EA]?R|\bEPCG\b|\bE P CH|\bPRESBY\b|\bPCG\b|\bEP CHURCH|\bEPC\b|\bE P CHURCH|\bEVANGELICAL PRESB|GLOBAL EVANGELICAL|\bGEC\b|REFORMED|\bKIRK\b|\bBASEL\b'),
 ('W',r'METHODIST|WESLEY|\bAME ZION|\bAME\b|A M E ZION|\bAMEZ\b|NAZARENE|HOLINESS|\bWESLEYAN'),
 ('L',r'LUTHERAN|EVANGELISCHE GEMEINDE'),
 ('B',r'BAPTIST|\bGBC\b'),
 ('A',r'MUSAMA|DISCO CHRISTO|\bMDCC\b|TWELVE APOSTLES|\b12 APOSTLES|APOSTLES REVELATION|\bARS\b|DIVINE HEALER|\bTDHC\b|CHERUBIM|SERAPHIM|CELESTIAL CHURCH|CHURCH OF THE LORD|ALADURA|SAVIOUR CHURCH|NAZARENE HEALING|F\w*AITH TABERNACLE|AFRICAN FAITH|\bAPOSTOLIC REFORMED|\bSPIRITUAL CHURCH|\bMOSES CHURCH|\bPRAYER CAMP\b'),
 ('T',r'\bCOP\b|CHURCH OF PENTECOST|\bPENTEC?OA?ST\b|CHURCH OF THE PENTECOST|\bPIWC\b|PENTECOST INTERNATIONAL WORSHIP|ASSEMBLIES OF GOD|ASSEMBLY OF GOD|\bAG\b|\bTAC\b|TAC GH|THE APOSTOLIC CHURCH|APOSTOLIC CHURCH GHANA|APOSTOLIC CHURCH OF GHANA|CHRIST APOSTOLIC|\bCAC\b|\bELIM\b|FOURSQUARE|DEEPER ?LIFE|DEEPER CHRISTIAN LIFE|\bRCCG\b|REDEEMED CHRISTIAN CHURCH OF GOD|MOUNTAIN OF FIRE|\bMFM\b|APOSTOLIC FAITH|CHURCH OF GOD OF PROPHECY|\bCHURCH OF GOD\b(?! IN CHRIST)|\bCOGIC\b|CHURCH OF GOD IN CHRIST|FULL GOSPEL|GOSPEL FAITH MISSION|\bGFMI\b|PENTECOSTAL ASSEMBL|PENTECOSTAL HOLINESS|\bIPHC\b|BIBLE FAITH CHURCH|\bFAITH GOSPEL'),
 ('K',r'\bICGC\b|INTERNATIONAL CENTRAL GOSPEL|CENTRAL GOSPEL CHURCH|LIGHTHOUSE CHAPEL|LIGHT HOUSE CHAPEL|\bLCI\b|\bQODESH|\bQUODESH|ACTION CHAPEL|CHRISTIAN ACTION FAITH|ROYAL ?HOUSE CHAPEL|ROYALHOUSE|PEREZ CHAPEL|\bPEREZ\b|FOUNTAIN ?GATE|\bFGC\b|CALVARY CHARISMATIC|CHRIST EMBASSY|\bLOVEWORLD|WINNERS CHAPEL|\bWINNERS\b|LIVING FAITH CHURCH|HARVEST CHAPEL|GLOBAL REVIVAL|VICTORY BIBLE CHURCH|\bVBCI\b|WORD MIRACLE|\bWMCI\b|GLORIOUS WORD POWER|ALIVE CHAPEL|HOUSE OF FAITH MINISTR|POWER CHAPEL WORLDWIDE|SOUL CLINIC|\bKICC\b|DESTINY TEMPLE|LIGHT HOUSE GROUP|DUNAMIS|CHRISTIAN FAITH CHURCH|EAST LEGON GOSPEL|CHRISTIAN PRAISE INTERNATIONAL|\bPERFECT WORD|EMPOWERMENT WORSHIP|RESURRECTION POWER|\bLOVE ECONOMY|HEAVENS GATE|HEAVEN S GATE|ANAGKAZO|FIRST LOVE CHURCH|\bFLC\b|DAG HEWARD|\bUD OC\b|\bUDOC\b|\bOLGC\b|\bUD OLGC|LOVE CHAPEL|BELIEVERS LOVEWORLD|\bGREATER GRACE|WORD CHURCH|\bDREAM CENTRE|SPRINGHOUSE|SPRING HOUSE|\bWATERED GARDEN|GRACE OUTPOURING|EAST GATE CHAPEL|EASTGATE CHAPEL|TEMPLE OF PRAISE|\bHFCI\b|POWER CHAPEL|\bWAKA\b|GOD S LOVE MINISTRY|GLORIOUS LIFE CHURCH|CHRIST TEMPLE|KINGS CHAPEL|KINGDOM FULL TABERNACLE|CHRIST LIFE CHURCH|FAMILY CHAPEL INTERNATIONAL|CHARISMATIC EVANGELISTIC|GRACE GOSPEL CHURCH|LIVING STREAMS|LIBERTY TEMPLE|RIVERS OF LIFE|\bTIP\b'),
 ('F',r'\bVINEYARD\b|CALVARY CHAPEL|MENNONITE|\bCHURCH OF CHRIST\b|\bCHURCHES OF CHRIST\b|\bBRETHREN|GOSPEL HALL|EVANGELICAL CHURCH OF GHANA|EVANGELICAL CHURCH OF WEST AFRICA|\bECWA\b|\bSIM\b|INTERNATIONAL CHRISTIAN|\bINTERDENOMINATIONAL|\bNON DENOMINATIONAL|\bBIBLE CHURCH\b|CHRISTIAN MISSIONARY FELLOWSHIP|\bCMF\b|\bMISSIONARY CHURCH|KOREAN|\bEVANGELICAL\b|\bCOMMUNITY CHURCH|\bCHRISTIAN REFORMED|EVANGELICAL FREE|\bUNITED CHURCH|\bCHRIST CHURCH\b|NEW TESTAMENT CHURCH|\bFREE CHURCH|\bINDEPENDENT BIBLE|\bBIBLE BELIEVERS|\bGRACE BIBLE'),
 ('C',r'CATHOLIC|\bROMAN CHURCH|\bMARONITE|\bST MAROUN|\bOUR LADY|HOLY FAMILY|\bBASILICA|\bSACRED HEART|IMMACULATE|\bASSUMPTION\b|\bHOLY ROSARY|\bQUASI PARISH|\bDIVINE MERCY|\bCHRIST THE KING\b|\bBLESSED\b|\bSALESIAN|\bFRANCISCAN|\bDOMINICAN|\bCAPUCHIN|\bCARMEL|\bOPUS DEI|\bMARIA\b|\bMARY\b|\bMOTHER OF GOD|\bPADRE PIO|\bTHOMAS AQUIN|\bHOLY SPIRIT CATHEDRAL|\bHOLY GHOST CATHEDRAL|\bST KIZITO|\bCHRIST THE KING PARISH|\bSVD\b|\bDIVINE WORD|\bSPIRITAN|\bST JOHN PAUL|\bPOPE\b|\bMARTYRS OF UGANDA|\bCORPUS CHRISTI|\bHOLY CROSS PARISH|\bQUEEN OF|\bVIRGIN\b|\bAVE MARIA'),
 ('F2',r'\bEVANGELICAL\b|COMMUNITY CHURCH|\bBIBLE FELLOWSHIP|\bGOSPEL CHURCH\b|\bMISSION CHURCH|CHRISTIAN FELLOWSHIP|\bBORN AGAIN\b'),
 ('N',r'\bMINISTR|\bWORSHIP CENT|\bPRAISE\b|\bPROPHETIC|\bPROPHET|\bMIRACLE|\bDELIVERANCE|\bREVIVAL|\bGLORY\b|\bFIRE\b|\bAPOSTLE|\bKINGDOM\b|\bOUTREACH\b|\bHARVEST\b|\bANOINT|\bVICTORY\b|\bOVERCOM|\bDOMINION\b|\bRESTORATION|\bBREAKTHROUGH|\bHOUSE OF\b|\bTABERNACLE\b|\bINTERNATIONAL\b|\bINTL\b|\bINT\b|\bFAMILY CHURCH|\bWORD\b|\bFAITH\b|\bGRACE\b|\bMERCY\b|\bPOWER\b|\bSPIRIT\b|\bALTAR\b|\bHEALING\b|\bWINNING\b|\bSANCTUARY\b|\bEMBASSY\b|\bPENTECOSTAL\b|\bAPOSTOLIC\b|\bCHARISMATIC\b|\bFELLOWSHIP\b|\bCENT(RE|ER)\b|\bCATHEDRAL\b|\bCHAPEL\b|\bASSEMBLY\b|\bCITADEL\b|\bTEMPLE\b|\bGOSPEL\b|\bPRAYER\b|\bLIFE\b|\bWORLDWIDE\b|\bGLOBAL\b')]
CR=[(k,re.compile(p)) for k,p in RULES]
TAG={'roman_catholic':'C','catholic':'C','orthodox':'O','greek_orthodox':'O','coptic_orthodox':'O','coptic':'O','russian_orthodox':'O',
 'anglican':'E','lutheran':'L','evangelical_lutheran':'L','presbyterian':'P','reformed':'P','global_evangelical':'P','methodist':'W','methodist_presbyterian':'F','nazarene':'W','baptist':'B','salvation_army':'S',
 'seventh_day_adventist':'D','assemblies_of_god':'T','church_of_pentecost':'T','christ_apostolic':'T','icgc':'K','charismatic':'N','charimatic':'N','christmatic':'N','pentecostal':'N','apostolic':'N','evangelical':'F','protestant':'F','nondenominational':'F','interdenominational':'F','united':'F','new_apostolic':'Y','mennonite':'F','church_of_christ':'F','brethren':'F',
 'jehovahs_witness':'XN','latter_day_saints':'XN','mormon':'XN','christian_science':'XN','unitarian':'XN','old_catholic':'XN','iglesia_ni_cristo':'XN'}
WEB=[(r'churchofjesuschrist|lds\.org|jw\.org','XN'),(r'thecophq|churchofpentecost|piwc|\bag-ghana|assembliesofgod|apostolicchurch|tacgh|cacinternational|deeperlife|rccg','T'),
 (r'centralgospel|icgc|lighthouse|qodesh|actionchapel|royalhouse|perezchapel|fountaingate|calvarycharismatic|christembassy|loveworld|winners|harvestchapel|globalrevival','K'),
 (r'catholic|accraarchdiocese','C'),(r'anglican','E'),(r'presbyterian|pcg|epchurch|globalevangelical','P'),(r'methodist','W'),(r'lutheran','L'),(r'adventist|\bsda','D'),(r'baptist','B'),(r'salvationarmy','S'),(r'orthodox|coptic','O'),(r'newapostolic','Y'),(r'musama|mdcc','A')]
def classify(name,tag='',web='',why=False):
    r=_cl(name,tag,web)
    return r if why else r[0]
def _cl(name,tag,web):
    t=norm(name);w=(web or '').lower()
    tag=(tag or '').split(';')[0]
    if tag in TAG and TAG[tag].startswith('X') and not re.search(r'SALVATION ARMY|CATHOLIC|\bSDA\b|ADVENTIST|PENTECOST|PRESBY|METHODIST',t): return TAG[tag],'tag'
    if re.search(X_OTHER,t): return 'XO','name'
    if re.search(X_NM,t): return 'XN','name'
    for p,k in WEB:
        if k.startswith('X') and re.search(p,w): return k,'web'
    if re.search(r'\bYOUTHS?\b|\bYPG\b|\bY P G\b|\bYAF\b|\bMYF\b|\bAYPA\b|\bPYM\b|\bGUILD\b|\bKNIGHTS? OF|\bCAMPUS MINISTRY|\bWORSHIP TEAM\b|\bPRAISE TEAM\b|HEAD ?OFFICE|HEADQUART|\bHQ\b|\bOFFICES?\b|\bADMINISTRATION\b|\bMISSION HOUSE\b|\bMANSE\b|\bPASTORS? RESIDENCE|\bWOMEN S FELLOWSHIP|\bMEN S FELLOWSHIP|\bWOMEN S MINISTRY|\bCHILDREN S SERVICE|\bSUNDAY SCHOOL|\bSACCO|\bCREDIT UNION|\bMICROFINANCE|\bAREA OFFICE|\bDISTRICT OFFICE|\bNATIONAL OFFICE',t): return 'XA','name'
    if re.search(r'^(BISHOP|PASTOR|PST|REV|REVEREND|APOSTLE|PROPHET|PROPHETESS|EVANGELIST|DR|ARCHBISHOP|OSOFO|MAAME)\b',t) and not re.search(CONGW,t): return 'XA','name'
    if re.search(r'\b(PST|PASTOR)$|COUNCIL OF CHURCHES|\bTEAM\b|\bPUBLICATIONS?\b|\bFORUM\b|\bSUMMIT\b|\bCRUSADE GROUND',t): return 'XA','name'
    if re.search(NONCONG,t) and not re.search(r'\bCHURCH\b|\bPARISH\b|\bCHAPEL\b|\bCATHEDRAL\b|\bASSEMBLY\b|\bCONGREGATION\b',t): return 'XA','name'
    for k,r in CR[:-3]:
        if r.search(t): return k,'name'
    for p,k in WEB:
        if re.search(p,w): return k,'web'
    if tag in TAG: return TAG[tag],'tag'
    if CR[-3][1].search(t): return 'C','name'
    if re.search(r'\b(ST|SAINT|STS)\b.*\b(PARISH|MISSION)\b',t): return 'C','name'
    if CR[-2][1].search(t): return 'F','name'
    if CR[-1][1].search(t): return 'N','name'
    if t and not re.search(CONGW+r'|\bST\b|\bSAINT\b',t): return 'XA','name'
    if t: return 'V',''
    return '?',''
