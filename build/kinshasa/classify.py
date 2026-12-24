# Classify a Kinshasa church (French, Lingala or English name, OSM denomination tag, website) into a family. X* = leave out.
import re,unicodedata
def norm(s):
    s=unicodedata.normalize('NFKD',s or '').encode('ascii','ignore').decode().upper()
    s=s.replace('&',' ET ').replace("'",' ').replace('’',' ')
    s=re.sub(r'(?<=\b[A-Z])\.(?=\s?[A-Z]\b)','',s)      # C.A.D.C -> CADC
    s=re.sub(r'[^A-Z0-9 ]',' ',s);s=re.sub(r'\s+',' ',s).strip()
    for a in ('CADC','CBCO','CBFC','ECC','CEC','CEAC','CPK','ACK','ENA','CEPAC','FEPACO','ICC','CDCC'):
        s=re.sub(r'\b'+r' ?'.join(a)+r'\b',a,s)
    return s
# family code, English, French, colour
FAMS=[('C','Catholic','Catholique','#b23a3a'),
('E','Anglican','Anglicane','#7d3c98'),
('P','Presbyterian and Reformed (CPK and others)','Presbytérienne et réformée (CPK et autres)','#1f5f8b'),
('B','Baptist (CBCO, CBFC and others)','Baptiste (CBCO, CBFC et autres)','#d2691e'),
('W','Methodist','Méthodiste','#a05a2c'),
('L','Lutheran','Luthérienne','#2f6fb0'),
('M','Mennonite','Mennonite','#5b7fa6'),
('S','Salvation Army','Armée du Salut','#e0a020'),
('F','Other Protestant communities of the ECC (CEC, CEAC, Brethren…)','Autres communautés protestantes de l’ECC (CEC, CEAC, Frères…)','#2e8b57'),
('T','Pentecostal communities and networks (CADC, CEPAC, FEPACO, Cité Béthel…)','Communautés et réseaux pentecôtistes (CADC, CEPAC, FEPACO, Cité Béthel…)','#c2185b'),
('N','Independent revival churches (judged from the name)','Églises de réveil indépendantes (d’après le nom)','#ad5a8f'),
('I','African Instituted Churches (Mpeve ya Longo and others)','Églises indépendantes africaines (Mpeve ya Longo et autres)','#8c6d3f'),
('D','Seventh-day Adventist','Adventiste du septième jour','#5d7a1f'),
('O','Orthodox','Orthodoxe','#8a6d1f'),
('Y','New Apostolic Church','Église néo-apostolique','#6d6d9e'),
('V','Denomination not identified','Dénomination non identifiée','#6b7f8a')]
X_OTHER=r'\bMOSQUEE?\b|\bMOSQUE|\bMASJID|\bISLAM|\bMUSULMAN|\bHINDOU|\bHINDU|\bBOUDDH|\bBUDDH|\bBAHAI\b|\bBAHA I\b|\bKRISHNA|SYNAGOGUE|\bJUIF|\bBUNDU DIA|\bMAHIKARI|ECKANKAR|\bRAEL|ROSE ?CROIX|ROSICRUC|\bAMORC\b|\bFRANC MACON|\bLOGE\b|\bGNOSTIQUE|\bMATSOUAN|\bBOUDDHA'
X_NM=(r'JEHOVA|JEHOVAH|JOHOVA|\bSALLE (DU |DES |DE )?ROYAUME|\bTEMOINS? DE J|\bTEMOINS? J|DERNIERS? JOURS?\b|\bLATTER ?DAY|\bMORMON|SCIENTISTE|CHRISTIAN SCIENCE|\bUNITARI|CHRISTADELPH|\bBRANHAM|TEMPS DE LA FIN|TEMPS LA FIN|MESSAGE DE LA FIN|MESSAGE DU TEMPS|\bTHE MESSAGE\b|\bLE MESSAGE\b|BON NOUVEAU MESSAGE|\bTABERNACLES?\b|KIMBANGU|KIMBAGU|\bKINTUADI|\bKINTWADI|SHINCHEONJI|\bDIEU MERE|\bWMSCOG|\bMOON\b|\bUNIFICATION|\bORTHODOXE OCCIDENTALE|CATHOLIQUE ORTHODOXE|\bJESUS SEUL|UNITED PENTECOSTAL|\bVIEILLE CATHOLIQUE|\bOLD CATHOLIC|^MESSAGE$|^LES MESSAGE|MESSAGE H?A?BRANAM|\bKITAWALA|\bJOHREI|KIMBABUSTE|MBANZA NKAMBA|SAINT DENIER JOUR|SAINTS? DES? DERNIER')
NONCONG=(r'\bECOLES?\b|\bCOMPLEXE SCOLAIRE|\bC S\b|\bINSTITUT|\bLYCEE|\bCOLLEGE|\bUNIVERSITE|\bSEMINAIRE|\bSCOLASTICAT|\bNOVICIAT|\bPOSTULAT|\bHOPITAL|\bCLINIQUE|\bCENTRE DE SANTE|\bCENTRE MEDICAL|\bDISPENSAIRE|\bPHARMACIE|\bCOUVENT|\bCONVENT|\bSOEURS?\b|\bS(OE|E)URS\b|\bPERES\b|\bFRERES (DE|DES|MARISTES|DU)\b|\bPROCURE|\bMAISON (DE FORMATION|D ACCUEIL|GENERALICE|PROVINCIALE|DES PERES|DES SOEURS)|\bPROVINCIALAT|\bFOYER\b|\bORPHELINAT|\bCENTRE DE FORMATION|\bCENTRE D ACCUEIL|\bBUREAU|\bSIEGE\b|\bSECRETARIAT|\bLIBRAIRIE|\bRADIO\b|\bTELE\b|\bTV\b|\bTELEVISION|\bONG\b|\bASBL\b|\bFONDATION|\bASSOCIATION|\bRESTAURANT|\bHOTEL|\bGUEST|\bPROJET\b|\bCIMETIERE|\bECODIM|\bJEUNESSE\b|\bDEPARTEMENT|\bCHORALE|\bGROUPE\b|\bCELLULE\b|\bCLUB\b|\bPHILOSOPHIE|\bTHEOLOGIE|\bCENTRE CULTUREL|\bARCHEVECHE|\bARCHIDIOCESE|\bDIOCESE|\bNONCIATURE|\bCONFERENCE EPISCOPALE|\bCENCO\b|\bAUMONERIE|\bDOYENNE\b|\bPASTEUR\b|\bDOCTEUR\b|\bDR\b|\bPAPA\b|\bMAMAN\b|\bPROPHETE [A-Z]+ [A-Z]+$|\bERMITAGE|\bCAMPUS')
CONGW=r'\bEGLISE|\bPAROISSE|\bCATHEDRALE|\bCHAPELLE|\bASSEMBLEE|\bSANCTUAIRE|\bTEMPLE\b|\bAUTEL|\bCHURCH|\bCOMMUNAUTE|\bMINISTERE|\bCENTRE EVANGELIQUE|\bCENTRE MISSIONNAIRE|\bMISSION\b|\bCITE\b'
RULES=[
 ('O',r'\bORTHODOXE|\bORTHODOX\b|\bCOPTE'),
 ('Y',r'^NEO$|^EGLISE NEO$|NEO ?APOSTOL|\bENA\b|\bENAA\b|NEW APOSTOLIC'),
 ('D',r'ADVENTISTE|ADVENTIST|SEPTIEME JOUR|\bSDA\b'),
 ('S',r'ARMEE DU SALUT|ARMEE SALUT|SALVATION ARMY'),
 ('E',r'ANGLICAN|EPISCOPAL'),
 ('P',r'\bCPK\b|PRESBYTERI|PRESBYTERIAN|\bCPC\b|\bREFORMEE?\b|COMMUNAUTE PRESBYT'),
 ('M',r'MENNONITE|\bCEFMC\b|\bCMCO\b|\bCEM\b'),
 ('W',r'METHODISTE|METHODIST|\bCMCC\b|WESLEY'),
 ('L',r'LUTHERIENNE|LUTHERAN'),
 ('B',r'BAPTISTE|BAPTIST|\bCBCO\b|\bCBFC\b|\bCBFS\b|\bCBK\b|\bCBC\b|\bCBZO\b|\bCEBCE\b'),
 ('I',r'MPEVE|PEVALONGO|PEFELONGO|TA LONGO|YA NLONGO|\bNGUNZA|\bBANGUNZA|\bBIMA\b|\bDES NOIRS\b|SPIRITUELLE DES NOIRS|\bDMNA\b|\bHARRIS'),
 ('T',r'\bCADC|\bELIM\b|\bCHRISCO\b|PLEINE? EVANGILE|FULL GOSPEL|ASSEMBLEES? DE DIEU|\bADC\b|\bCEPAC\b|PENTECOT|\bFEPACO\b|NZAMBE MALAMU|CITE BETHEL|ARMEE DE L ETERNEL|\bACK\b|ASSEMBLEE CHRETIENNE DE KINSHASA|CHAPELLE DES VAINQUEURS|WINNERS|\bICC\b|IMPACT CENTRE CHRETIEN|COMBAT SPIRITUEL|\bMCS\b|\bLA BORNE\b|\bLABORNE\b|PHILADELPHI|\bRCCG\b|REDEEMED CHRISTIAN|CHRIST EMBASSY|FOURSQUARE|EVANGILE CARRE|FOI APOSTOLIQUE|APOSTOLIC FAITH|DEEPER LIFE|\bCEPCO\b|\bCELPA\b|\bCPCO\b|\bCPAC\b|UNIVERSELLE DU ROYAUME|\bEUR\b|\bCIELA\b|\bMIRADI\b|\bMIREDI\b|SARRASIN|\bCFFJ\b|LIGHTHOUSE CHAPEL|\bCOMMUNAUTE DES EGLISES DE PENTECOTE'),
 ('F',r'\bCEC\b|\bMORAVE|\b\d+ ?(I?EME|E|ER) COMMUNAUTE|COMMUNAUTE EVANGELIQUE DU CONGO|EGLISE EVANGELIQUE AU CONGO|\bCEAC\b|ALLIANCE AU CONGO|ALLIANCE DU CONGO|\bCDCC\b|DISCIPLES DU CHRIST|\bGARENGANZE|\bCFC\b|FRERES CHRETIENS|\bBRETHREN|\bECC\b|EGLISE DU CHRIST AU CONGO|CHRIST AU CONGO|\bCECCA\b|\bCECO\b|\bCEUM\b|\bCEEC\b|\bCE ?EC\b|PROTESTANTE?\b|\bPROTESTANT'),
 ('C',r'CATHOLIQUE|\bPAROISSE\b.*\b(ST|STE|SAINT|SAINTE)\b|CATHOLIC|\bPAROISSE (ST|STE|SAINT|SAINTE|NOTRE|CHRIST|SACRE|MARIE|IMMACULEE|SS|BIENHEUREUX|BX|BSE)\b|\bNOTRE DAME|\bCHRIST ROI\b|\bSACRE COEUR|\bIMMACULEE|\bASSOMPTION|\bSAINTE FAMILLE|\bSAINTE TRINITE|\bBASILIQUE|\bMARIE AUXILIATRICE|\bMARIE REINE|\bDON BOSCO|\bSALESIEN|\bFRANCISCAIN|\bCAPUCIN|\bCARMEL\b|\bCARMELIT|\bJESUITE|\bSCHEUT|\bPRECIEUX SANG|\bDIVINE MISERICORDE|\bNOTRE SEIGNEUR|\bBIENHEUREU|\bANUARITE|\bBAKANJA|\bKIZITO|\bLWANGA|\bMUKASA|\bGYAVIRA|\bKAGGWA|\bMAWAGALI|\bMARTYRS DE L OUGANDA'),
 ('F2',r'\bEVANGELIQUE\b|\bEVANGELIC|\bCOMMUNAUTE CHRETIENNE|\bBIBLIQUE\b|\bEGLISE LOCALE\b'),
 ('N',r'\bMINISTERE|\bESEMBLE|\bASSEMBLE\b|\bETERNEL|\bJESUS|\bCHRIST\b|\bDIEU\b|\bESPRIT\b|\bVIE\b|\bFOI\b|\bALLIANCE|\bISRAEL|\bMONT\b|\bMONTAGNE|\bSOURCE|\bPAIN\b|\bMANNE|\bBERGER|\bSEMENCE|\bARCHE\b|\bPROMISE|\bPIERRE|\bROCHER|\bMAISON\b|\bCHEMIN\b|\bAGNEAU|\bCROIX\b|\bCIEL\b|\bCELESTE|\bSEIGNEUR|\bEVANGILE|\bEVANGELISATION|\bLUMIERE|\bVERITE|\bAMOUR|\bPAIX\b|\bSALEM|\bGETHSEMANE|\bSINAI|\bOLIVIERS|\bAMBASSADE|\bREDEMPTION|\bRESURRECTION|\bRACHETES|\bELUS\b|\bSANCTIFICATION|\bREPENTANCE|\bRECONCILIATION|\bREVELATION|\bCOMPASSION|\bAGAPE|\bEBEN|\bPATMOS|\bZOROBABEL|\bMAHANAIM|\bBERAKA|\bSHEKINA|\bEL SCHADDAI|\bYAHWEH|\bABBA\b|\bTEMPLE\b|\bSANCTUAIRE|\bCHAPELLE|\bCOMMUNAUTE|\bMINISTRIES|\bMINISTRY|\bREVEIL|\bREVIVAL|\bCENTRE EVANGELIQUE|\bCENTRE MISSIONNAIRE|\bASSEMBLEE|\bCITE\b|\bGLOIRE|\bVAINQUEUR|\bVICTOIRE|\bPROPHETIQUE|\bPROPHET|\bMIRACLE|\bDELIVRANCE|\bRESTAURATION|\bROYAUME|\bAPOTRE|\bAPOSTOLIQUE|\bONCTION|\bFEU\b|\bPUISSANCE|\bLOUANGE|\bADORATION|\bINTERCESSION|\bCOMBAT|\bGRACE\b|\bMISERICORDE|\bSALUT\b|\bPAROLE|\bLILOBA|\bELIKYA|\bNZAMBE|\bMISSION\b|\bINTERNATIONAL|\bCHARISMATIQUE|\bSHEKINAH|\bREHOBOTH|\bBETHEL|\bBETHESDA|\bPENIEL|\bGOSHEN|\bSION\b|\bHOREB|\bCARMEL\b|\bSILOE|\bEL SHADDAI|\bELOHIM|\bEMMANUEL|\bHOSANNA|\bMARANATHA|\bRHEMA|\bSHALOM|\bSHALOOM|\bJERUSALEM|\bEGLISE (DE |DU |DES |LA |LE |L )|\bCHURCH\b')]
CR=[(k,re.compile(p)) for k,p in RULES]
TAG={'roman_catholic':'C','catholic':'C','orthodox':'O','greek_orthodox':'O','anglican':'E','lutheran':'L','presbyterian':'P','reformed':'P','methodist':'W','united_methodist':'W',
 'baptist':'B','salvation_army':'S','seventh_day_adventist':'D','assemblies_of_god':'T','pentecostal':'T','new_apostolic':'Y','neo-apostolique':'Y','mennonite':'M','brethren':'F','protestant':'F',
 'jehovahs_witness':'XN','latter_day_saints':'XN','mormon':'XN','christian_science':'XN','kimbanguist':'XN','Message du temps de la fin':'XN','reveil':'N','charismatic':'N','renouveau_charismatique':'C'}
WEB=[(r'churchofjesuschrist|lds\.org|jw\.org|kimbangu','XN'),(r'catholi|archikin|archidiocese','C'),(r'anglican','E'),(r'methodist','W'),(r'adventist','D'),(r'baptist|cbco|cbfc','B'),
 (r'citebethel|chapelledesvainqueurs|winners|impactcentrechretien|icc[a-z]*\.|rccg|christembassy|combatspirituel|laborne|cadc|cepac|fepaco','T'),(r'salvationarmy|armeedusalut','S'),(r'orthodox','O'),(r'newapostolic|neo-?apostolique|nak-','Y')]
def classify(name,tag='',web='',why=False):
    r=_cl(name,tag,web)
    return r if why else r[0]
def _cl(name,tag,web):
    t=norm(name);w=(web or '').lower();tag=(tag or '').split(';')[0]
    if tag in TAG and TAG[tag].startswith('X'): return TAG[tag],'tag'
    if re.search(X_OTHER,t): return 'XO','name'
    if re.search(X_NM,t) and not re.search(r'\bCADC\b|\bCBCO\b|\bCBFC\b|CATHOLIQUE|\bECC\b|ADVENTISTE|\bCEPAC\b|PENTECOT',t): return 'XN','name'
    for p,k in WEB:
        if k.startswith('X') and re.search(p,w): return k,'web'
    if re.search(NONCONG,t) and not re.search(r'\bEGLISE\b|\bPAROISSE\b|\bCHAPELLE\b|\bCATHEDRALE\b',t): return 'XA','name'
    if not re.sub(r'\b(EGLISE|LA|LE|DE|DU|DES|L|D)\b','',t).strip(): return '?',''
    for k,r in CR[:-3]:
        if r.search(t): return k,'name'
    for p,k in WEB:
        if re.search(p,w): return k,'web'
    if tag in TAG: return TAG[tag],'tag'
    if CR[-3][1].search(t): return 'C','name'
    if re.search(r'^(ST|STE|SAINT|SAINTE|STS|SS)\b',t) and len(t.split())<=4 and not re.search(r'ESPRIT|SAINTS? DES|SAINTETE',t): return 'C','name'
    if CR[-2][1].search(t): return 'F','name'
    if CR[-1][1].search(t): return 'N','name'
    if t: return 'V',''
    return '?',''
