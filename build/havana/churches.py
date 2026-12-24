# Rules for Havana churches. Safety rule (Cuba): show only Catholic churches and churches of denominations that are
# legally recognised in Cuba, at public church buildings. House churches (casas culto) and unregistered networks are
# never shown. Seventh-day Adventists are kept.
import re,unicodedata,math
def norm(s):
    s=unicodedata.normalize('NFKD',s or '').encode('ascii','ignore').decode().upper()
    return re.sub(r'\s+',' ',re.sub(r'[^A-Z0-9 ]+',' ',s)).strip()
def dist(a,b,c,d): return math.hypot((b-d)*102400,(a-c)*110700)
FAM=[('C','Catholic','Católica','#b23a3a'),('O','Orthodox and Eastern','Ortodoxa y oriental','#8a6d1f'),('P','Presbyterian, Reformed and Lutheran','Presbiteriana, reformada y luterana','#0f7c86'),('E','Methodist, Episcopal (Anglican) and Nazarene','Metodista, episcopal (anglicana) y nazarena','#7d3c98'),('B','Baptist','Bautista','#d2691e'),('T','Pentecostal','Pentecostal','#c2185b'),('V','Evangelical','Evangélica','#2f6fb0'),('A','Adventist','Adventista','#5d7a1f')]
# Recognised denominations (pattern on name+tags, family, English name). First match wins.
DENOMS=[
 (r'MARONIT|CHARBEL','C','Maronite Catholic Church'),
 (r'ORTODOXA RUSA|RUSSIAN ORTHODOX|KAZAN|KAZANSK','O','Russian Orthodox Church (Our Lady of Kazan Cathedral)'),
 (r'ORTODOXA GRIEGA|GREEK ORTHODOX|SAN NICOLAS DE MIRA|NICOLAS DE MYRA','O','Greek Orthodox Church (Ecumenical Patriarchate)'),
 (r'ORTODOX|ORTHODOX','O','Orthodox Church'),
 (r'PRESBITERIAN|PRESBYTERIAN|REFORMISTA','P','Presbyterian-Reformed Church in Cuba'),
 (r'CRISTIANA REFORMADA|SINODOIPRC','P','Christian Reformed Church in Cuba'),
 (r'LUTERAN|LUTHERAN','P','Lutheran church'),
 (r'EPISCOPAL|ANGLICAN|SANTISIMA TRINIDAD.*EPISC','E','Episcopal Church of Cuba (Anglican)'),
 (r'METODIST|METHODIST','E','Methodist Church in Cuba'),
 (r'NAZAREN(?!O DE)','E','Church of the Nazarene'),
 (r'EJERCITO DE SALVACION|SALVATION ARMY','E','Salvation Army'),
 (r'ADVENTIST|7MO DIA|SEPTIMO DIA','A','Seventh-day Adventist Church'),
 (r'BAUTISTA LIBRE|FREE WILL','B','Free Will Baptist Convention of Cuba'),
 (r'\bIBSS\b|MCCALL|OCCIDENTAL','B','Baptist Convention of Western Cuba'),
 (r'BAUTISTA|BAPTIST','B','Baptist (convention not stated)'),
 (r'ASAMBLEAS? DE DIOS|ASSEMBL|EVANGELICA PENTECOSTAL|\bIEP\b','T','Assemblies of God (Evangelical Pentecostal Church of Cuba)'),
 (r'CRISTIANA PENTECOSTAL DE CUBA','T','Christian Pentecostal Church of Cuba'),
 (r'BIBLIA ABIERTA|OPEN BIBLE','T','Open Bible Standard Church of Cuba'),
 (r'IGLESIA DE DIOS|EVANGELIO COMPLETO','T','Church of God (Pentecostal)'),
 (r'SANTIDAD PENTECOSTAL|PENTECOSTAL HOLINESS','T','Pentecostal Holiness Church'),
 (r'LOS PINOS NUEVOS|LIGA EVANGELICA|\bLEC\b','V','Evangelical League of Cuba (Los Pinos Nuevos)'),
 (r'SOLDADOS DE LA CRUZ','V','Soldiers of the Cross of Christ (Evangelical)'),
 (r'AMIGOS|CUAQUER|QUAKER','V','Friends (Quakers)'),
]
# never shown: other religions, non-Trinitarian and non-mainstream groups, offices, schools, shops, house churches
EXCL=re.compile(r"TESTIGOS? DE JEHOV|SALON DEL REINO|SANTOS DE LOS ULTIMOS|MORMON|LATTER|CATOLICA ANTIGUA|ROSACRUZ|ROSA CRUZ|BAHA|YORUBA|OSHA|OCHA|ORISHA|IFA\b|ILE |OSHUN|YALORDE|SANTERIA|CABILDO|ESPIRITIS|SINAGOGA|ISLAM|MEZQUITA|BUDIS|ABAKUA|PALO MONTE|MASON|LOGIA|INCLUYENTE|METROPOLITAN COMMUNITY|PENTECOSTAL UNIDA|SOLO JESUS|EN EL NOMBRE DE JESUS|CIENCIA CRISTIANA")
NOTC=re.compile(r"^LMJ\b|CENTRO LOYOLA|HIJAS DE LA CARIDAD|SEMINARIO|INSTITUTO|ESCUELA|COLEGIO|POSTULANTADO|NOVICIADO|^CONVENTO\b|^ANTIGUO CONVENTO|CARITAS|ARZOBISPADO|CONFERENCIA|OBISPOS|CABALLEROS DE COLON|ARTICULOS|TIENDA|LIBRERIA|MINISTERIO DE (NINOS|DANZA|LA FAMILIA)|DE NINOS|DANZA|FRATERNIDAD|FUNDACION|ASOCIACION|CONVENCION|CONSEJO|SEDE|OFICINA|CEMENTERIO|NECROPOLIS|MUSEO|CASA C\b|CASA CULTO|CASA DE ORACION|CASA DE CULTO|CELULA|CAMBIAR|MUNECA|LEVANTATE|CANTO GREGORIANO|LA IGLESIA (EPISCOPAL|METODISTA) EN CUBA|IGLESIA METODISTA EN CUBA|ASOCIACION DEL OESTE")
# a public church building: the record must call itself a church, temple, parish, chapel, cathedral, basilica or shrine
BLD=re.compile(r"IGLESIA|TEMPLO|PARROQUIA|CAPILLA|CATEDRAL|BASILICA|SANTUARIO|ERMITA|CHURCH|CATHEDRAL|CHAPEL|\bIBSS\b|^IB[A-Z]?\b|ХРАМ")
CATHOLIC=re.compile(r'PARROQ|CAPILLA|BASILICA|CATEDRAL(?! EPISC)|SANTUARIO|ERMITA|\bSAN [A-Z]|\bSANTA [A-Z]|\bSANTO [A-Z]|NUESTRA SENORA|\bNTRA\b|VIRGEN|SAGRAD|INMACULAD|CORPUS CHRISTI|CRISTO REY|BUEN VIAJE|ESPIRITU SANTO|DEL CARMEN|DE LAS MERCEDES|DELASMERCEDES|DEL PILAR|DE LA CARIDAD|DE REGLA|DE GUADALUPE|DE MONSERRATE|MILAGROSA|ANGEL CUSTODIO|CATOLIC|CATHOLIC')
def family(n,extra=''):
    s=norm(n)+' | '+norm(extra)
    for rx,f,name in DENOMS:
        if re.search(rx,s): return f,name
    if CATHOLIC.search(s) and not re.search(r'CRISTIAN|EVANGEL|PENTECOST|MINISTERIO|BAUTIST|METODIST',s): return 'C',''
    return None,''
LANGS=[('English','Inglés',r'\bENGLISH\b|INTERNATIONAL CHURCH'),('Russian','Ruso',r'RUSA|RUSSIAN|KAZAN'),('Greek','Griego',r'GRIEG|GREEK'),('Arabic','Árabe',r'MARONIT|CHARBEL'),('Chinese','Chino',r'\bCHIN[AO]S?\b|CHINESE')]
def langs(n):
    s=norm(n); return sorted({l for l,_,rx in LANGS if re.search(rx,s)})
