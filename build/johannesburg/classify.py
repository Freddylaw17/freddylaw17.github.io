# Classify a Johannesburg church (English, Afrikaans, Nguni/Sotho names; OSM denomination tag; website) into a family and,
# where the name or tag shows it, a named denomination or network. Family codes starting with X = left out.
import re,unicodedata
def norm(s):
    s=unicodedata.normalize('NFKD',s or '').encode('ascii','ignore').decode().upper()
    s=re.sub(r'[^A-Z0-9 ]',' ',s);return re.sub(r'\s+',' ',s).strip()
FAM=[('C','Catholic','#b23a3a'),('O','Orthodox and Eastern','#8a6d1f'),('E','Anglican','#7d3c98'),
('W','Methodist and Wesleyan','#a05a2c'),('R','Reformed and Presbyterian (incl. Dutch Reformed)','#1f5f8b'),('L','Lutheran','#2f6fb0'),
('B','Baptist','#d2691e'),('T','Classical Pentecostal (incl. AFM, Assemblies of God, Full Gospel)','#c2185b'),
('K','Charismatic and neo-Pentecostal networks (incl. Universal Church)','#ad5a8f'),('Z','African Initiated (Zionist and Apostolic, incl. ZCC)','#6a1b9a'),
('D','Seventh-day Adventist','#5d7a1f'),('S','Salvation Army','#e0a020'),('H','Brethren','#0f7c86'),
('V','Other Protestant and evangelical','#2e8b57'),('J','Independent Pentecostal and charismatic (no network found)','#8e7cc3'),('I','Network not identified','#6b7f8a')]
# (regex on normalised name, family, network name)
NET=[
 (r'\bZION CHRISTIAN CHURCH\b|\bZCC\b','Z','Zion Christian Church'),
 (r'\bST JOHN( S)? APOSTOLIC|\bST JOHNS? FAITH MISSION|SAINT JOHN APOSTOLIC','Z','St John Apostolic Faith Mission'),
 (r'INTERNATIONAL PENTECOST HOLINESS|\bIPHC\b','Z','International Pentecost Holiness Church'),
 (r'\bZION(IST)?\b|\bZIONIST\b','Z','Zionist churches'),
 (r'TWELVE APOSTLES|12 APOSTLES|\bAPOSTOLIC CHURCH IN ZION|ETHIOPIAN CATHOLIC|ETHIOPIAN EPISCOPAL|AFRICAN CATHOLIC CHURCH|\bBANTU\b|AFRICAN CHURCH\b|AFRICA GOSPEL CHURCH|AFRICAN GOSPEL CHURCH|CHRISTIAN CATHOLIC APOSTOLIC','Z','African Initiated churches'),
 (r'\bAFM\b|APOSTOLIC FAITH MISSION|APOSTOLIESE GELOOFSENDING|\bAGS\b','T','Apostolic Faith Mission of South Africa'),
 (r'FULL GOSPEL CHURCH OF GOD|\bFGCOG\b|\bVOLLE EVANGELIE','T','Full Gospel Church of God'),
 (r'\bIAG\b|INTERNATIONAL ASSEMBLIES OF GOD','T','International Assemblies of God'),
 (r'ASSEMBL(Y|IES) OF GOD|\bAOG\b','T','Assemblies of God'),
 (r'CHURCH OF PENTECOST','T','Church of Pentecost'),(r'\bELIM\b','T','Elim'),
 (r'REDEEMED CHRISTIAN CHURCH|\bRCCG\b','T','Redeemed Christian Church of God'),(r'DEEPER (CHRISTIAN )?LIFE','T','Deeper Christian Life Ministry'),
 (r'MOUNTAIN OF FIRE|\bMFM\b','T','Mountain of Fire and Miracles Ministries'),(r'CHRIST APOSTOLIC CHURCH','T','Christ Apostolic Church'),
 (r'CELESTIAL CHURCH|\bCCC\b','Z','Celestial Church of Christ'),(r'CHERUBIM AND SERAPHIM','Z','Cherubim and Seraphim'),
 (r'\bWINNERS\b|LIVING FAITH','K','Living Faith Church (Winners Chapel)'),
 (r'UNIVERSAL CHURCH|\bUCKG\b|\bIURD\b','K','Universal Church of the Kingdom of God'),
 (r'CHRIST EMBASSY|LOVEWORLD','K','Christ Embassy (Believers\u2019 LoveWorld)'),
 (r'\bRHEMA\b','K','Rhema Bible Church'),(r'\bCRC\b|CHRISTIAN REVIVAL CHURCH','K','CRC (Christian Revival Church)'),
 (r'GRACE BIBLE CHURCH','K','Grace Bible Church'),(r'\bHILLSONG\b','K','Hillsong'),(r'EVERY NATION','K','Every Nation'),(r'\bHIS PEOPLE\b','K','Every Nation'),
 (r'DOXA DEO','K','Doxa Deo'),(r'\bC3\b','K','C3 Church Global'),(r'\bVINEYARD\b','K','Vineyard Churches'),
 (r'ENLIGHTENED CHRISTIAN GATHERING|\bECG\b','K','Enlightened Christian Gathering'),(r'DOMINION CITY','K','Dominion City'),
 (r'\bNEWDAY\b|NEW DAY CHURCH','K','Newday Church'),(r'\bTHE BAY\b|\bJOSHUA GENERATION\b','K','Joshua Generation'),
 (r'\bNEWFRONTIERS\b|\bJUBILEE\b','K','Newfrontiers'),(r'\bHATFIELD\b','K','Hatfield Christian Church'),
 (r'\bBET?HEL\b.*\bPENTECOST|\bPENTECOSTAL PROTESTANT|\bPPC\b','T','Pentecostal Protestant Church'),
 (r'\bWESLEYAN\b|\bWESLEY\b','W','Wesleyan Church'),(r'AFRICAN METHODIST EPISCOPAL|\bAME\b','W','African Methodist Episcopal Church'),
 (r'FREE METHODIST','W','Free Methodist Church'),(r'\bNAZARENE\b','W','Church of the Nazarene'),
 (r'\bMETHODIST\b|\bMETODIST','W','Methodist Church of Southern Africa'),
 (r'CHURCH OF ENGLAND IN SOUTH AFRICA|\bCESA\b|\bREACH SA\b|REACH SOUTH AFRICA','E','REACH South Africa (Church of England in South Africa)'),
 (r'\bANGLICAN\b|\bCPSA\b|\bACSA\b','E','Anglican Church of Southern Africa'),
 (r'\bNG\b|\bNGK\b|\bNG KERK|NEDERDUITS GEREFORMEERDE|DUTCH REFORMED|\bNG GEMEENTE','R','Dutch Reformed Church (NG Kerk)'),
 (r'HERVORMDE','R','Netherdutch Reformed Church (Hervormde Kerk)'),
 (r'GEREFORMEERDE|\bGKSA\b|REFORMED CHURCHES IN SOUTH AFRICA','R','Reformed Churches in South Africa (GKSA)'),
 (r'UNITING REFORMED|\bURCSA\b|\bVGK\b|VERENIGENDE GEREFORMEERDE','R','Uniting Reformed Church in Southern Africa'),
 (r'UNITING PRESBYTERIAN|\bUPCSA\b','R','Uniting Presbyterian Church in Southern Africa'),
 (r'EVANGELICAL PRESBYTERIAN|\bEPCSA\b','R','Evangelical Presbyterian Church in South Africa'),
 (r'\bPRESBYTERIAN\b|\bPRESBITER','R','Presbyterian'),(r'CONGREGATIONAL|\bUCCSA\b','R','United Congregational Church of Southern Africa'),
 (r'\bAFRIKAANSE PROTESTANTSE|\bAPK\b','R','Afrikaanse Protestantse Kerk'),(r'\bREFORMED\b','R','Reformed'),
 (r'\bLUTHERAN|\bLUTHER|\bLUTHERSE|\bELCSA\b','L','Lutheran'),(r'\bMORAVIAN','V','Moravian Church'),
 (r'\bBAPTIST\b|\bBAPTIS\b|\bBATISTA\b','B','Baptist'),(r'SALVATION ARMY','S','Salvation Army'),
 (r'ADVENTIST|\bSDA\b|SEVENTH DAY|7TH DAY','D','Seventh-day Adventist Church'),
 (r'\bBRETHREN\b|GOSPEL HALL','H','Brethren (assembly)'),
 (r'GREEK ORTHODOX|HELLENIC','O','Greek Orthodox Archdiocese of Johannesburg and Pretoria'),(r'RUSSIAN ORTHODOX','O','Russian Orthodox Church'),
 (r'SERBIAN ORTHODOX','O','Serbian Orthodox Church'),(r'COPTIC','O','Coptic Orthodox Church'),(r'ETHIOPIAN ORTHODOX|TEWAHEDO','O','Ethiopian Orthodox Tewahedo Church'),
 (r'ERITREAN ORTHODOX','O','Eritrean Orthodox Tewahedo Church'),(r'ARMENIAN','O','Armenian Apostolic Church'),(r'\bORTHODOX\b','O','Orthodox'),
 (r'MARONITE','C','Maronite Catholic Church'),(r'\bMELKITE','C','Melkite Greek Catholic Church'),(r'UKRAINIAN CATHOLIC','C','Ukrainian Greek Catholic Church'),
 (r'BIBLE CHURCH|\bEVANGELICAL BIBLE','V','Bible church'),(r'\bCHURCH OF CHRIST\b(?! (APOSTOLIC|MISSION|IN ZION))','V','Churches of Christ'),(r'LIVING WATERS CHURCH','K','Living Waters Church International'),(r'GRACE FAMILY CHURCH','K','Grace Family Church'),(r'ACTS 29','V','Acts 29 Network'),(r'CHURCH OF GOD MISSION','T','Church of God Mission International'),(r'ETHIOPIAN CHURCH','Z','African Initiated churches'),(r'\bIGREJA\b','I',''),(r'\bCALVARY CHAPEL','V','Calvary Chapel'),
]
NETC=[(re.compile(p),f,n) for p,f,n in NET]
X=re.compile(r"JEHOVA|KINGDOM HALL|LATTER ?DAY|\bLDS\b|MORMON|CHRISTIAN SCIENCE|CHRIST SCIENTIST|UNITARIAN|CHRISTADELPHIAN|NEW APOSTOLIC|\bNAC\b|NUWE APOSTOLIESE|OLD APOSTOLIC|OU APOSTOLIESE|\bOAC\b|NEW CHURCH OF SOUTHERN AFRICA|NEW JERUSALEM|SWEDENBORG|NAZARETH BAPTIST|SHEMBE|AMANAZARETHA|IBANDLA LAMANAZARETHA|IGLESIA NI CRISTO|SHINCHEONJI|WORLD MISSION SOCIETY|CHURCH OF GOD WORLD MISSION|BRANHAM|UNITED PENTECOSTAL|JESUS NAME|ONENESS|SCIENTOLOG|UNIFICATION|\bISKCON\b|KRISHNA|MOSQUE|MASJID|ISLAM|MUSLIM|\bHINDU|TEMPLE OF|MANDIR|\bSIKH|GURDWARA|BUDDH|SYNAGOGUE|JEWISH|SHUL\b|HEBREW|BAHA I|BAHAI|SANGOMA|ANCESTOR|NOSTRADAMUS|BABA VANGA|TRADITIONAL HEAL|HERBAL|ROSICRUC|FREEMASON|MASONIC|THEOSOPH|SPIRITUALIS|ECKANKAR|GRAIL MOVEMENT|\bGRAIL\b|BRAHMA KUMARIS|SATHYA SAI|HARE KRISHNA|RASTAFAR|\bYAHWEH BEN|HEBREW ISRAELITE|BLACK HEBREW|LIVING STREAM|\bTHE LOCAL CHURCH\b|ZION CHURCH OF (THE )?BLACK|INTERNATIONAL CHURCH OF CHRIST\b(?! APOSTOLIC)|CHURCH OF GOD AND SAINTS OF CHRIST|ASSEMBLY HALL|\bKOREAN CHURCH ASSOCIATION",re.I)
NOTCONG=re.compile(r"\b(SCHOOL|COLLEGE|ACADEMY|CRECHE|DAY CARE|DAYCARE|PRE ?SCHOOL|NURSERY|HOSPITAL|CLINIC|HOSPICE|CEMETERY|CEMETARY|FUNERAL|MORTUARY|BOOKSHOP|BOOK SHOP|BOOKSTORE|SHOP|STORE|BOUTIQUE|TV|TELEVISION|RADIO|FM\b|MEDIA|STUDIO|PRODUCTIONS|RECORDS|MUSIC|CHOIR|FOUNDATION|TRUST\b|NPO|NPC|\bNGO\b|CHARITY|CHARITABLE|SOCIETY\b|ASSOCIATION|COUNCIL|SYNOD|DIOCESE|DIOCESAN|ARCHDIOCESE|PRESBYTERY|HEAD ?OFFICE|OFFICES?|ADMINISTRAT|SECRETARIAT|HOUSE OF STUDIES|SEMINARY|THEOLOGICAL|BIBLE SCHOOL|BIBLE COLLEGE|INSTITUTE|UNIVERSITY|CENTRE FOR|CENTER FOR|RETREAT|CONFERENCE|CONVENT|MONASTERY|NOVITIATE|FORMATION|SISTERS OF|BROTHERS OF|FATHERS\b|MISSIONARIES OF|SOCIETY OF|ORDER OF|YOUTH|KIDS|CHILDREN|WOMEN|MEN S |MENS |LADIES|GIRLS|BOYS|STUDENT|CAMPUS|UNIVERSITY|PRAYER LINE|PRAYER LINE|PRAYER GROUP|PRAYER WARRIORS|INTERCESSORS|OUTREACH|CRUSADE|REVIVAL MEETING|EVENTS?\b|FESTIVAL|CAMP\b|ORPHANAGE|CHILDREN S HOME|OLD AGE|RETIREMENT|FRAIL CARE|COUNSELLING|COUNSELING|REHAB|SOUP KITCHEN|FEEDING|SHELTER|CARE CENTRE|PTY|LTD|\(PTY\)|CONSULT|TRAVEL|TOURS|CATERING|PRINTING|DESIGN|CLOTHING|APPAREL|FASHION|BAKERY|CAFE|RESTAURANT|SALON|SPA\b|GYM|FITNESS|HOTEL|LODGE|GUEST HOUSE|B ?B\b|VENUE|HALL HIRE|SECURITY|TRANSPORT|TAXI|AUTO|MOTORS|PROPERT|ESTATE AGENT|LAW|ATTORNEY|ACCOUNT|INSURANCE|FINANCIAL|BANK|INVESTMENT|ENTERPRISE|TRADING|HOLDINGS|SOLUTIONS|SERVICES|NETWORK OF|FELLOWSHIP OF CHURCHES|ALLIANCE|MOVEMENT|FORUM|PODCAST|BLOG|MAGAZINE|NEWS|JOURNAL|PUBLISHING|PUBLICATIONS|APP\b|ONLINE|VIRTUAL|LIVE STREAM|DEVOTION|QUOTES|SCRIPTURE|VERSES|WORSHIP TEAM|BAND\b|GOSPEL SINGER|SINGERS|DANCE|DRAMA|ARTS\b|ART\b|PROPHET [A-Z]+ [A-Z]+$|PASTOR [A-Z]+ [A-Z]+$|APOSTLE [A-Z]+ [A-Z]+$|BISHOP [A-Z]+ [A-Z]+$|EVANGELIST|REV [A-Z]+ [A-Z]+$|\bDR [A-Z]+ [A-Z]+$|RELIEF SOCIETY|MOTHERS UNION|MANYANO|WOMEN S MANYANO|GUILD)\b")
CHURCHWORD=re.compile(r"\b(CHURCH|CHURCHES|KERK|GEMEENTE|CATHEDRAL|CHAPEL|KAPEL|PARISH|PAROCHIE|ASSEMBLY|ASSEMBLIES|TABERNACLE|SANCTUARY|BASILICA|SHRINE|CONGREGATION|AFM|ZCC|AGS|IAG|RCCG|CHRIST EMBASSY|UNIVERSAL CHURCH|RHEMA|CRC|MISSION CHURCH|BANDLA|IBANDLA|KEREKE|MOTSE|TEMPLE)\b")
CATH=re.compile(r"\bCATHOLIC\b|\bST\b|\bSTS\b|\bSAINT\b|OUR LADY|HOLY (CROSS|FAMILY|TRINITY|NAME|ROSARY|REDEEMER|SPIRIT|ANGELS)|IMMACULATE|SACRED HEART|BLESSED SACRAMENT|CHRIST THE KING|CORPUS CHRISTI|ASSUMPTION|ANNUNCIATION|DIVINE MERCY|REGINA|MATER\b|MARIA\b|QUEEN OF|NOSSA SENHORA|SANTA\b|SANTO\b")
TAG={'roman_catholic':'C','catholic':'C','maronite':'C','anglican':'E','methodist':'W','presbyterian':'R','reformed':'R','dutch_reformed':'R','NG_Kerk':'R','lutheran':'L','baptist':'B','seventh_day_adventist':'D','salvation_army':'S','brethren':'H',
 'pentecostal':'T','full_gospel':'T','assemblies_of_god':'T','charismatic':'K','greek_orthodox':'O','russian_orthodox':'O','orthodox':'O','coptic_orthodox':'O','serbian_orthodox':'O','ethiopian_orthodox':'O',
 'jehovahs_witness':'XN','mormon':'XN','latter_day_saints':'XN','new_apostolic':'XN','old_apostolic':'XN','christian_science':'XN','unitarian':'XN','The_New_Church_of_Southern_Africa':'XN','General_Church_of_the_New_Jerusalem':'XN','swedenborgian':'XN',
 'african_gospel_church':'Z','zionist':'Z','zion_christian_church':'Z','protestant':'V','evangelical':'V','nondenominational':'I','none':'I'}
TAGN={'roman_catholic':'Catholic Archdiocese of Johannesburg','catholic':'Catholic Archdiocese of Johannesburg','anglican':'Anglican Church of Southern Africa','methodist':'Methodist Church of Southern Africa','dutch_reformed':'Dutch Reformed Church (NG Kerk)','NG_Kerk':'Dutch Reformed Church (NG Kerk)','seventh_day_adventist':'Seventh-day Adventist Church','salvation_army':'Salvation Army','full_gospel':'Full Gospel Church of God','assemblies_of_god':'Assemblies of God','greek_orthodox':'Greek Orthodox Archdiocese of Johannesburg and Pretoria','russian_orthodox':'Russian Orthodox Church','african_gospel_church':'African Gospel Church','lutheran':'Lutheran'}
WEB=[(r'catholicjhb|catholic','C','Catholic Archdiocese of Johannesburg'),(r'afm-ags|\bafm','T','Apostolic Faith Mission of South Africa'),(r'methodist','W','Methodist Church of Southern Africa'),(r'anglican','E','Anglican Church of Southern Africa'),
 (r'ngkerk|ngk\.|\bng[a-z]+\.co\.za','R','Dutch Reformed Church (NG Kerk)'),(r'gksa|gereform','R','Reformed Churches in South Africa (GKSA)'),(r'hervorm|nhk','R','Netherdutch Reformed Church (Hervormde Kerk)'),
 (r'rhema','K','Rhema Bible Church'),(r'crc(church)?\.','K','CRC (Christian Revival Church)'),(r'gracebible|gbc','K','Grace Bible Church'),(r'hillsong','K','Hillsong'),(r'christembassy|loveworld','K','Christ Embassy (Believers\u2019 LoveWorld)'),
 (r'everynation|hispeople','K','Every Nation'),(r'doxadeo','K','Doxa Deo'),(r'vineyard','K','Vineyard Churches'),(r'baptist','B','Baptist'),(r'adventist','D','Seventh-day Adventist Church'),(r'universal','K','Universal Church of the Kingdom of God'),
 (r'rccg','T','Redeemed Christian Church of God'),(r'fullgospel|fgcog','T','Full Gospel Church of God'),(r'iag|assembliesofgod','T','Assemblies of God'),(r'presbyterian|upcsa','R','Uniting Presbyterian Church in Southern Africa'),(r'lutheran|elcsa','L','Lutheran'),(r'reach-sa|\bcesa\.','E','REACH South Africa (Church of England in South Africa)')]
def classify(name,tag='',web=''):
    """returns (family, network, network_source) ; family 'X..' = leave out, '?' = not a church"""
    t=norm(name)
    if X.search(t) or (tag in TAG and TAG[tag].startswith('X')): return 'XN','',''
    for r,f,n in NETC:
        if r.search(t): return f,n,'name'
    if tag in TAG and TAG[tag] not in('I','V'): return TAG[tag],TAGN.get(tag,''),'osm' if tag in TAGN else ''
    w=(web or '').lower()
    for p,f,n in WEB:
        if re.search(p,w): return f,n,'website'
    if re.search(r'\bAPOSTOLIC\b',t): return 'Z','',''
    if CATH.search(t) and not re.search(r'MINISTR|INTERNATIONAL|FELLOWSHIP|FAMILY CHURCH|BIBLE',t): return 'C','',''
    if re.search(r'PENTECOST|FULL GOSPEL|HOLINESS',t): return 'T','',''
    if re.search(r'GEMEENTE|\bKERK\b',t): return 'R','',''
    if tag in ('protestant','evangelical') or re.search(r'EVANGELICAL|PROTESTANT',t): return 'V','',''
    if re.search(r'INTERNATIONAL|MINISTR|TABERNACLE|FAMILY CHURCH|FIRE|GLORY|MIRACLE|REVIVAL|PROPHETIC|COVENANT|KINGDOM|\bLIFE\b|GRACE|FAITH|RESTORATION|\bWORD\b|EMBASSY|NATIONS|VICTORY|FOUNTAIN|BREAKTHROUGH|DELIVERANCE|ANOINT|HEALING|POWER|SUPERNATURAL|DOMINION|WORSHIP CENT|CHRISTIAN CENT|OUTPOURING|HARVEST|RHEMA|LIVING WATERS|SPIRIT|ALTAR|ZOE\b|RAIN\b|LIGHT HOUSE|LIGHTHOUSE|HOUSE OF|CITY CHURCH|\bCITY OF\b|TRIUMPH|OVERCOM|DESTINY|IMPACT|PURPOSE|CHAMPIONS|REDEMPTION|SALVATION|EAGLE|NEW BIRTH|BORN AGAIN|ELSHADDAI|EL SHADDAI|SHALOM|EBENEZER|BETHESDA|PENIEL|ZION HILL|HOSANNA|HALLELUJAH|PRAISE',t): return 'J','',''
    return 'I','',''
