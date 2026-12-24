# Denomination (synod / church body) and family for each Jakarta congregation, read from its name.
# Indonesian church names almost always start with the synod name or its abbreviation (GPIB, HKBP, GBI ...).
import re,json,collections,sys
sys.path.insert(0,'/mnt/project-files/jakarta-church-map/build')
# (regex on the cleaned, abbreviation-expanded upper-case name, denomination label, family code)
# families: C Catholic, O Orthodox, E Anglican, L Lutheran and Batak, R Reformed and mainline Protestant (PGI),
# M Methodist, B Baptist, T Pentecostal and Charismatic, V Evangelical, A Adventist, X Other and independent
D=[
 (r'ORTODOKS|ORTHODOX','Orthodox Church','O'),
 (r'ANGLIKAN|ANGLICAN|ALL SAINTS','Anglican Church','E'),
 (r'HURIA KRISTEN BATAK PROTESTAN|\bHKBP\b','HKBP (Huria Kristen Batak Protestan)','L'),
 (r'HURIA KRISTEN INDONESIA|\bHKI\b','HKI (Huria Kristen Indonesia)','L'),
 (r'KRISTEN PROTESTAN SIMALUNGUN|\bGKPS\b','GKPS (Simalungun)','L'),
 (r'KRISTEN PROTESTAN INDONESIA|\bGKPI\b','GKPI (Gereja Kristen Protestan Indonesia)','L'),
 (r'KRISTEN PROTESTAN ANGKOLA|\bGKPA\b','GKPA (Angkola)','L'),
 (r'PROTESTAN PERSEKUTUAN|\bGPP\b','GPP','L'),
 (r'BANUA NIHA|\bBNKP\b|ONKP|ORAHUA NIHA','BNKP and Nias churches','L'),
 (r'PUNGUAN KRISTEN BATAK|\bGPKB\b','GPKB (Punguan Kristen Batak)','L'),
 (r'METHODIST|METODIS|\bGMI\b','Methodist Church in Indonesia (GMI)','M'),
 (r'BATAK KARO|\bGBKP\b','GBKP (Batak Karo)','R'),
 (r'PROTESTAN DI INDONESIA BAGIAN BARAT|PROTESTAM DI INDONESIA BAGIAN BARAT|\bGPIB\b','GPIB (Protestant Church in Western Indonesia)','R'),
 (r'KRISTEN INDONESIA\b(?! NUSANTARA)|\bGKI\b','GKI (Gereja Kristen Indonesia)','R'),
 (r'KRISTEN JAWA(?! TENGAH)|\bGKJ\b','GKJ (Gereja Kristen Jawa)','R'),
 (r'KRISTEN JAWI WETAN|\bGKJW\b','GKJW (East Java)','R'),
 (r'KRISTEN PASUNDAN|\bGKP\b','GKP (Pasundan)','R'),
 (r'INJILI DI TANAH JAWA|\bGITJ\b','GITJ (Mennonite)','R'),
 (r'KRISTEN MUREN|\bGKMI\b','GKMI (Mennonite)','R'),
 (r'MASEHI INJILI DI MINAHASA|\bGMIM\b|KGPM|KERAPATAN GEREJA PROTESTAN MINAHASA','GMIM and Minahasa churches','R'),
 (r'MASEHI INJILI SANGIHE|\bGMIST\b','GMIST (Sangihe Talaud)','R'),
 (r'MASEHI INJILI DI TIMOR|\bGMIT\b','GMIT (Timor)','R'),
 (r'PROTESTAN MALUKU|\bGPM\b','GPM (Maluku)','R'),
 (r'GEREJA TORAJA|\bGT\b JEMAAT|TORAJA MAMASA','Gereja Toraja','R'),
 (r'KALIMANTAN EVANGELIS|\bGKE\b','GKE (Kalimantan Evangelis)','R'),
 (r'KRISTEN SULAWESI|\bGKST\b|GEPSULTRA|\bGKSS\b','Sulawesi churches (GKST and others)','R'),
 (r'INJILI DI TANAH PAPUA|GKI DI TANAH PAPUA','GKI di Tanah Papua','R'),
 (r'PROTESTAN INDONESIA DONGGALA|\bGPID\b|PROTESTAN INDONESIA GORONTALO|\bGPIG\b|PROTESTAN INDONESIA BUOL|PROTESTAN INDONESIA DI PAPUA|\bGPI\b PAPUA','Other GPI member churches','R'),
 (r'KRISTEN SUMBA|\bGKS\b','GKS (Sumba)','R'),
 (r'PROTESTAN TUGU','GPIB (Protestant Church in Western Indonesia)','R'),
 (r'GEREJA KRISTEN OIKOUMENE|KRISTEM OIKOUMENE|\bGKO\b','GKO (Gereja Kristen Oikoumene)','R'),
 (r'KRISTEN NAZARENE|NAZARENE','Church of the Nazarene','V'),
 (r'REFORMED INJILI|\bGRII\b','GRII (Reformed Evangelical)','R'),
 (r'GEREJA REFORMED|\bGRI\b|CALVINIS|GEREJA KRISTEN CALVINIS|\bGKC\b','Reformed churches (other)','R'),
 (r'KRISTEN KALAM KUDUS|\bGKKK\b|\bGKKD\b','GKKK (Kalam Kudus)','V'),
 (r'KRISTUS YESUS|\bGKY\b','GKY (Gereja Kristus Yesus)','V'),
 (r'KRISTUS RAHMANI|\bGKRI\b','GKRI (Kristus Rahmani)','V'),
 (r'KEMAH INJIL|\bGKII\b|\bGKKI\b','GKII (Kemah Injil, C&MA)','V'),
 (r'GEREJA INJILI INDONESIA|\bGII\b','Gereja Injili Indonesia','V'),
 (r'KRISTEN ABDIEL|\bGKA\b','GKA (Abdiel)','V'),
 (r'KRISTEN SETIA INDONESIA|\bGKSI\b','GKSI (Setia Indonesia)','V'),
 (r'KRISTEN PERJANJIAN BARU|\bGKPB\b','GKPB (Perjanjian Baru)','V'),
 (r'KRISTEN KALAM ALLAH|\bGKKA\b','GKKA (Kalam Allah)','V'),
 (r'ISA ALMASIH|ISA AL MASIH|\bGIA\b','Gereja Isa Almasih','V'),
 (r'INJILI SEPENUH|BETHEL INJIL SEPENUH|\bGBIS\b','GBIS (Bethel Injil Sepenuh)','T'),
 (r'BAPTIS|BAPTIST|\bGBI[A-Z]? \(GBI[A-Z]?\)','Baptist churches','B'),
 (r'GEREJA BETHEL INDONESIA|\bGBI\b','GBI (Gereja Bethel Indonesia)','T'),
 (r'PANTEKOSTA DI INDONESIA|PENTAKOSTA DI INDONESIA|\bGPDI\b','GPdI (Pantekosta di Indonesia)','T'),
 (r'SIDANG.?SIDANG JEMAAT ALLAH|SIDANG JEMAAT ALLAH|\bGSJA\b','GSJA (Assemblies of God)','T'),
 (r'PANTEKOSTA SERIKAT|\bGPPS\b','GPPS (Pantekosta Serikat)','T'),
 (r'PANTEKOSTA KUDUS|\bGPKDI\b','GPKdI (Pantekosta Kudus)','T'),
 (r'PANTEKOSTA ISA ALMASIH|\bGPIAI\b','GPIAI (Pantekosta Isa Almasih)','T'),
 (r'PANTEKOSTA TABERNAKEL|\bGPT\b','GPT (Pantekosta Tabernakel)','T'),
 (r'BETHEL TABERNAKEL|\bGBT\b','GBT (Bethel Tabernakel)','T'),
 (r'GEREJA PENTAKOSTA INDONESIA|GEREJA PANTEKOSTA INDONESIA|\bGPI\b(?! PAPUA)','GPI (Pentakosta Indonesia)','T'),
 (r'GERAKAN PENTAKOSTA|GERAKAN PANTEKOSTA|\bGGP\b','GGP (Gerakan Pentakosta)','T'),
 (r'SIDANG PANTEKOSTA|\bGSPDI\b','GSPdI (Sidang Pantekosta)','T'),
 (r'PANTEKOSTA HAPPY|\bGPHI\b','GPHI','T'),
 (r'BETHEL APOSTOLIK|\bGBAP\b','GBAP (Bethel Apostolik)','T'),
 (r'BETHANY|\bGBI?Y\b','Bethany churches','T'),
 (r'TIBERIAS','Gereja Tiberias Indonesia','T'),
 (r'MAWAR SHARON|\bGMS\b','GMS (Mawar Sharon)','T'),
 (r'JAKARTA PRAISE COMMUNITY|\bJPCC\b','JPCC','T'),
 (r'KASIH KARUNIA INDONESIA|\bGEKARI\b','GEKARI (Kasih Karunia)','T'),
 (r'SANTAPAN ROHANI|\bGSRI\b','GSRI (Santapan Rohani)','T'),
 (r'KEHIDUPAN ROHANI','Gereja Kehidupan Rohani','T'),
 (r'GERAKAN PIMPINAN ROH|GPRK','GPRK (Gerakan Pimpinan Rohulkudus)','T'),
 (r'ELIM|\bGEKI\b','Elim churches','T'),
 (r'TABERNAKEL','Tabernakel churches','T'),
 (r'NEXT GENERATION|\bNDC\b|\bNEW\b.*\bDIMENSI\b','Other Pentecostal and charismatic networks','T'),
 (r'GEREJA KRISTUS TUHAN|\bGKT\b','GKT (Kristus Tuhan)','T'),
 (r'GEREJA TUHAN DI INDONESIA|\bGTDI\b','GTdI (Church of God)','T'),
 (r'PERSEKUTUAN PEMULIHAN|\bGPPK\b','GPPK','T'),
 (r'GEREJA KEMAH DAUD|KEMAH DAUD','Gereja Kemah Daud','T'),
 (r'KATOLIK|KATHOLIK|KATEDRAL|PAROKI|\bSTASI\b|SANTA MARIA|SANTO |SANTA |\bST\.? (?:PETRUS|PAULUS|YOSEPH|YOSEF|THERESIA|ANTONIUS|FRANSISKUS|IGNATIUS|ALOYSIUS|MARKUS|MATIUS|YOHANES|ANDREAS|BONAVENTURA|STEFANUS|ROBERTUS|LAURENSIUS|MONIKA|ODILIA|KRISTOFORUS|GABRIEL|MIKAEL|BARTOLOMEUS|FILIPUS|ALFONSUS|ANNA|CLARA|PERAWAN|AGUSTINUS|EMILIA|TOMAS|THOMAS|YAKOBUS|LUKAS|VINSENSIUS|KLEMENS|NIKOLAUS|BERNADET|ALBERTUS|SERVATIUS|HELENA)|HATI KUDUS|BUNDA HATI|KRISTUS RAJA|REGINA|MATER DEI|ARNOLDUS|BELLARMINUS|IMAKULATA|PERAWAN MARIA|BUNDA MARIA|MARIA BUNDA|DAMAI KRISTUS|KRISTUS SALVATOR|SANG PENEBUS|MARTINUS|KANISIUS|ARNOLDUS','Catholic Church (Archdiocese of Jakarta)','C'),
 (r'ORTODOX|ORTHODOX','Orthodox Church','O'),
 (r'NIHA|KERISO','BNKP and Nias churches','L'),
 (r'KAPEL ST|\bST\.? (?:KTISTOFORUS|KRISTOFORUS|LUCAS|LUKAS|CAROLUS)|PHILIPUS RASUL|FILIPUS RASUL|CAROLUS|BINTANG LAUT','Catholic Church (Archdiocese of Jakarta)','C'),
 (r'OIKOUMENE|OIKUMENE|OEKUMENE|OUIKEMENE|OLKUMENE','Oikumene churches (military and ecumenical)','R'),
 (r'PANTAI KOSTA|PANTEKOS[TA ]*DI INDONESIA|PANTEKOST DI','GPdI (Pantekosta di Indonesia)','T'),
 (r'PANTEKOSA|PANTESKOSTA','Other Pentecostal and charismatic networks','T'),
 (r'BATHEL INDONESIA|GEREJA BI\b','GBI (Gereja Bethel Indonesia)','T'),
 (r'PROTESTAN DI INDONESIA BAGIAN|PROTESTAN INDONESIA BAGIAN BARAT','GPIB (Protestant Church in Western Indonesia)','R'),
 (r'PRESBYTERIAN','Gereja Presbyterian Indonesia','R'),
 (r'PROTESTAN SOTERIA|\bGPSI\b','GPSI (Protestan Soteria)','V'),
 (r'OIKOS','Gereja Oikos Indonesia','T'),
 (r'RASULI','Gereja Rasuli Indonesia','T'),
 (r'SANTOSA ASIH','Gereja Santosa Asih','X'),
 (r'KABAR BAIK|\bGKBI\b','GKBI (Kabar Baik Indonesia)','X'),
 (r'KASIH KRISTUS INDONESIA','Gereja Kasih Kristus Indonesia','X'),
 (r'KRISTEN BERSINAR','Gereja Kristen Bersinar','X'),
 (r'MISI INJILI','Gereja Misi Injili Indonesia','V'),
 (r'KRISTEN INJILI DI INDONESIA|KRISTEN INJILI INDONESIA|KRISTEN INJILI NUSANTARA','Gereja Kristen Injili (Indonesia)','V'),
 (r'KRISTEN MURIA|MUREN','GKMI (Mennonite)','R'),
 (r'PAKPAK','GKPPD (Pakpak Dairi)','L'),
 (r'KRISTEN PROTESTAN JAWA BARAT','Gereja Kristen Protestan Jawa Barat','R'),
 (r'\bG?JKI\b|JEMAAT KRISTEN INDONESIA','JKI (Jemaat Kristen Indonesia)','T'),
 (r'\bC3\b','C3 Church','T'),
 (r'ABBA ?LOVE|ABOLOVE','Abbalove Ministries','T'),
 (r'KIBAID|KERAPATAN INJIL','KIBAID (Kerapatan Injil Bangsa Indonesia)','V'),
 (r'SEGALA BANGSA|GESBA','Gereja Segala Bangsa','X'),
 (r'UTUSAN KRISTUS','Gereja Utusan Kristus','X'),
 (r'\bGIDI\b|INJILI DI INDONESIA','GIDI (Gereja Injili di Indonesia)','V'),
 (r'PEMBERITA INJIL|PENGANTAR INJIL','Gereja Pemberita Injil','V'),
 (r'\bGKBJ\b|KRISTEN BAPTIS JAKARTA','Baptist churches','B'),
 (r'KALAM KUDUS','GKKK (Kalam Kudus)','V'),
 (r'TONGKONAN|TORAYA','Gereja Toraja','R'),
 (r'SOMANG','Korean churches','X'),
 (r'MESSIANIC|MESIANIK','Messianic fellowships','X'),
 (r'GEMINDO|GEREJA MASEHI INJIL INDONESIA','Gemindo (Gereja Masehi Indonesia)','X'),
 (r'YESUS KRISTUS TUHAN','GYKT (Gereja Yesus Kristus Tuhan)','X'),
 (r'INTERNATIONAL CHRISTIAN FELLOWSHIP|INTERNATIONAL FULL GOSPEL|INJIL SEUTUH','International fellowships','X'),
 (r'KRISTEN RAHMANI','GKRI (Kristus Rahmani)','V'),
 (r'PUNGUAN KRISTEN BATA','GPKB (Punguan Kristen Batak)','L'),
 (r'BATAK SIMALUNGU','GKPS (Simalungun)','L'),
 (r'GEREJA KARO\b','GBKP (Batak Karo)','R'),
 (r'GEREJA SAHABAT','Gereja Sahabat (Friends)','V'),
 (r'CITY BLESSING|KASIH ANUGERAH','City Blessing Church','T'),
 (r'\bGSJPDI\b|SIDANG JEMAAT PANTEKOSTA','GSJPdI (Sidang Jemaat Pantekosta)','T'),
 (r'\bGPSDI\b|PANTEKOSTA SIDANG','GPSdI (Pantekosta Sidang)','T'),
 (r'SANGKAKALA','Gereja Sangkakala','T'),
 (r'SUNGAI YORDAN','Gereja Sungai Yordan','T'),
 (r'\bGGPR\b|ROHULKUDUS','GPRK (Gerakan Pimpinan Rohulkudus)','T'),
 (r'GEREJA KRISTUS\b(?! YESUS| TUHAN| RAHMANI| RAJA| SALVATOR| RAHMANI)','Gereja Kristus (GK)','R'),
 (r'GEREJA KRISTEN JAKARTA','GKJ (Gereja Kristen Jakarta)','R'),
 (r'\bGBII\b|BAPTIS INDEPENDEN','Baptist churches','B'),
 (r'KRISTEN ALKITAB','GKAI (Kristen Alkitab Indonesia)','V'),
 (r'WESLEY','Wesleyan Church','M'),
 (r'MASEHI INJILI INDONESIA','Other evangelical synods','V'),
 (r'PROTESTAN INDONESIA LUWU|\bGPIL\b','Other GPI member churches','R'),
 (r'NEW ?LIFE','The New Life Church','T'),
 (r'KERASULAN BARU|NEW APOSTOLIC','New Apostolic Church','X'),
 (r'GEREJA BETHEL\b','GBI (Gereja Bethel Indonesia)','T'),
 (r'ADVENT','Seventh-day Adventist Church (GMAHK)','A'),
 (r'BALA KESELAMATAN|SALVATION ARMY','Salvation Army','V'),
 (r'SIDANG JEMAAT KRISTUS|CHURCH OF CHRIST','Churches of Christ','V'),
 (r'LUTHER','Lutheran churches (other)','L'),
 (r'KOREA|KOREAN|한인','Korean churches','X'),
 (r'PANTEKOSTA|PENTAKOSTA|PENTECOST|KHARISMATIK|CHARISMATIC|\bREVIVAL\b|MINISTRY|MINISTRIES','Other Pentecostal and charismatic networks','T'),
]
CRX=[(re.compile(p),l,f) for p,l,f in D]
FAM=[['C','Catholic','#b23a3a'],['L','Lutheran and Batak churches','#4a6fa5'],['R','Reformed and mainline Protestant (PGI)','#0f7c86'],['M','Methodist','#2e8b57'],
     ['V','Evangelical','#d2691e'],['B','Baptist','#8b5a2b'],['T','Pentecostal and charismatic','#c2185b'],['A','Seventh-day Adventist','#5d7a8c'],
     ['O','Orthodox','#8a6d1f'],['E','Anglican','#7d3c98'],['X','Other synods and independent','#6b6f80']]
def classify(names,dtag=''):
    from merge_util import expand
    for n in names:
        e=expand(n)+' '+n.upper()
        for rx,l,f in CRX:
            if rx.search(e): return l,f
    t={'roman_catholic':('Catholic Church (Archdiocese of Jakarta)','C'),'catholic':('Catholic Church (Archdiocese of Jakarta)','C'),'seventh_day_adventist':('Seventh-day Adventist Church (GMAHK)','A'),
       'anglican':('Anglican Church','E'),'lutheran':('Lutheran churches (other)','L'),'pentecostal':('Other Pentecostal and charismatic networks','T'),'methodist':('Methodist Church in Indonesia (GMI)','M'),
       'baptist':('Baptist churches','B'),'reformed':('Reformed churches (other)','R'),'presbyterian':('Reformed churches (other)','R')}.get(dtag)
    return t or ('Independent or not stated','X')

def runs(rows):
    """Split register rows (sorted by id) into alphabetical runs: a church body's own submission is usually sorted by name."""
    out=[];cur=[]
    for r in rows:
        n=(r['nama_tempat_ibadah'] or '').strip().upper()[:2]
        if cur and (int(r['id'])!=int(cur[-1]['id'])+1 or n<(cur[-1]['nama_tempat_ibadah'] or '').strip().upper()[:2]):
            out.append(cur);cur=[]
        cur.append(r)
    if cur: out.append(cur)
    return out
def by_run(rows,known,need=3,share=0.75,minlen=6):
    out={}
    for R in runs(rows):
        if len(R)<minlen: continue
        ks=[known[r['id']] for r in R if r['id'] in known]
        if len(ks)<need: continue
        c=collections.Counter(ks).most_common(1)[0]
        if c[1]/len(ks)>=share:
            for r in R:
                if r['id'] not in known: out[r['id']]=(c[0][0],c[0][1],c[1],len(ks))
    return out
def by_list_neighbours(rows,known,win=5,need=3,share=0.6):
    """rows: d23 register rows sorted by id; known: id->(label,fam) for rows whose own name gives a synod.
    The 2023 register was filled in by church bodies in blocks, so an entry with no synod in its name
    usually sits among entries of its own synod. Returns id->(label,fam,n_agree,n_known)."""
    out={}
    ids=[r['id'] for r in rows]
    for i,r in enumerate(rows):
        if r['id'] in known: continue
        nb=[known[x] for x in ids[max(0,i-win):i]+ids[i+1:i+1+win] if x in known]
        if len(nb)<need: continue
        c=collections.Counter(nb).most_common(1)[0]
        if c[1]/len(nb)>=share: out[r['id']]=(c[0][0],c[0][1],c[1],len(nb))
    return out
