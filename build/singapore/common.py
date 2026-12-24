import json,glob,re,math,collections
import json,glob,re,math,collections
# HDB centroids as geocode fallback
CH=re.compile(r'church|chapel|cathedral|parish|gospel hall|assembly|assemblies|gereja|congregation|tabernacle|sanctuary|christian centre|evangelical centre|mission church|fellowship',re.I)
INCLUDE={'Bethesda Hall (Ang Mo Kio)','BETHESDA HALL (DEPOT WALK) LIMITED','Charis Full Gospel Centre','Christian Ekklesia','Deeper Life Christian Center (DLCC )','Household of God in Singapore','Huria Kristen Batak Protestant (Batak Christian Protestant) Singapore','KINGDOMCITY SINGAPORE LIMITED','Pentecostal Christian Community','Planetshakers (Singapore)','VICTORY FAMILY CENTRE LTD','Yishun Methodist Mission','Christian Outreach Centre','En Community','THE CITY','Glory Centre','Crossways Life Centre','Centre of New Life','WORD, LIFE AND FAITH CENTRE','Bethesda Community','Grace Jubilee Centre','Faith Antioch Hub','PETRA COMMUNITY LTD.','The Spirit Community','LIFE CENTRE','Jesus Lives','Risen Grace Ministries','El-Shaddai Ministries','Glad Tidings Gateway','St Peter\'s Hall'}
EXCLUDE_RX=re.compile(r'annual conference|general conference|synod|presbytery of|council of|national council|treasurer|secretary of|trustees|centenary trust|senior missionary|assemblies of god of singapore|evangelical free church of singapore, the|lutheran church in singapore$|presbyterian church in singapore$|co-ordination board|true jesus|latter-day|iglesia ni cristo|christadelphian|kingdom of jesus christ|christian science|student|varsity|polytechnic|graduates|nurses|university staff|prison fellowship|child evangelism|bible study fellowship|church in missions association|chinese church union|asia evangelistic fellowship|fellowship of evangelical|world revival prayer|ntu tabernacle|singapore gospel halls|church of christ of malaya|christian stewards|international full gospel fellowship|khush khabri|peace home fellowship|revival fellowship|fisherman of christ|new destiny fellowship|singapore japanese christian fellowship|christian philadelphia|christian parousia|hephzibah christian fellowship|oikos fellowship',re.I)
KEEP_FELLOWSHIP={'Bethany Christian Fellowship','Changi Christian Fellowship','Christ Gospel Fellowship','CHRISTIAN AGAPE FELLOWSHIP LTD','CHRISTIAN COVENANT FELLOWSHIP LTD.','Festival of Praise Fellowship','Open Hand Christian Fellowship','SINGAPORE CHRISTIAN FELLOWSHIP LTD.','The Living Word Fellowship','Living Word Fellowship, The','EMMANUEL BAPTIST FELLOWSHIP LTD.','BAPTIST FELLOWSHIP CHURCH LIMITED','The Singapore Japanese Christian Fellowship','Singapore Japanese Christian Fellowship, The'}
CATH=re.compile(r"^(church of (st|sts|our lady|the holy|the sacred|the nativity|the immaculate|the transfiguration|the risen christ|divine mercy|christ the king)|blessed sacrament|cathedral of the good shepherd|st anne's church|st joseph's church)",re.I)
ANG=re.compile(r"^(st andrew|st george|st hilda|st james|st john|st matthew|st paul|st peter's church|holy trinity church|church of the true light|church of the good shepherd|church of the epiphany|church of the ascension|church of our saviour|chapel of|all saints' church|parish of christ church|my saviour|light of christ|marine parade christian centre|yishun christian church \(anglican|pasir panjang christ church)",re.I)
FAM=[('C','Catholic','#b23a3a'),('O','Orthodox and Eastern','#8a6d1f'),('E','Anglican','#7d3c98'),('M','Methodist','#2e8b57'),('P','Presbyterian and Reformed','#0f7c86'),('V','Bible-Presbyterian','#1f9aa8'),('B','Baptist','#d2691e'),('L','Lutheran','#2f6fb0'),('F','Evangelical Free','#6b8e23'),('T','Pentecostal and Charismatic','#c2185b'),('R','Brethren and gospel halls','#8d6e63'),('A','Adventist','#5d7a1f'),('I','Independent and other','#455a64')]
FN={k:n for k,n,_ in FAM}
def family(n,obj=''):
    s=n.lower()
    if CATH.search(n) : return 'C'
    if ANG.search(n): return 'E'
    if re.search(r'orthodox|armenian|mar thoma',s): return 'O'
    if 'methodist' in s or re.search(r'\(trac\)|\(etac\)',s): return 'M'
    if re.search(r'bible[- ]+presbyterian|\bbp church',s): return 'V'
    if re.search(r'presbyterian|reformed',s): return 'P'
    if 'baptist' in s: return 'B'
    if 'lutheran' in s or 'batak' in s: return 'L'
    if 'evangelical free' in s: return 'F'
    if re.search(r'assembly of god|assemblies of god|pentecost|full gospel|foursquare|charismatic|trinity christian centre|city harvest|new creation|faith community baptist|victory family|planetshakers|kingdomcity|heart of god|every nation|hillsong|cornerstone community|church of our saviour',s): return 'T'
    if re.search(r'gospel hall|brethren|bethesda|chapel ltd|chapel limited|gospel chapel|salem chapel|community chapel|assembly of christians|yio chu kang chapel|depot walk',s): return 'R'
    if 'adventist' in s: return 'A'
    return 'I'
LANGS=[('Mandarin',r'chinese|mandarin|hwa|kum yan|foochow|hinghwa|hakka|cantonese|telok ayer|toong chai|chen li|leng kwang|kam kwong|eng kong|kim keat|kim tian|tai seng|gky|chin lien'),('Tamil',r'tamil'),('Telugu',r'telugu'),('Korean',r'korean|hankook'),('Japanese',r'japanese'),('German',r'german'),('Batak / Indonesian',r'batak|gereja|gky'),('Thai',r'santiphap|thai'),('Karen',r'karen'),('Hokkien',r'hokkien'),('Malayalam',r'mar thoma|orthodox syrian'),('Armenian',r'armenian')]
def langs(n): return [l for l,rx in LANGS if re.search(rx,n,re.I)]
def title(n):
    if n.isupper() or n.islower():
        t=n.title()
        t=re.sub(r"'S\b","'s",t); t=re.sub(r'\b(Ltd|Limited)\b\.?','',t)
        for a in ['Of','The','And','In','At']: t=re.sub(r'(?<=\s)'+a+r'\b',a.lower(),t)
        t=t.replace('Bp ','BP ').replace('(Trac)','(TRAC)').replace('(Etac)','(ETAC)').replace('Gky','GKY').replace('Ntu','NTU')
        return re.sub(r'\s+',' ',t).strip(' ,.')
    return re.sub(r'\b(Ltd|LTD|Limited|LIMITED|LTD\.)\b\.?','',n).strip(' ,.')
