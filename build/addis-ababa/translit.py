# Amharic (Ethiopic script) church names -> English spelling: known words first, then a simple syllable transliteration.
import re
ROWS="h l h m s r s sh q qw qh qhw b v t ch h hw n ny ' k kw kh khw w ' z zh y d dd j g gw gg t ch p ts ts f p".split()
# row starts U+1200 step 8, but labialised rows (qw,qhw,hw,kw,khw,gw,ggw) use a different layout; handle generically
VOW=['e','u','i','a','e','','o','wa']
def syl(ch):
    o=ord(ch)
    if not 0x1200<=o<=0x135A: return ''
    r,v=divmod(o-0x1200,8)
    c=ROWS[r] if r<len(ROWS) else ''
    if c.endswith('w') and len(c)>1: # labialised rows: ቈ ቊ ቋ ቌ ቍ
        return c[:-1]+{0:'we',2:'wi',3:'wa',4:'we',5:'w'}.get(v,'wa')
    if c=="'": return {0:'a',1:'u',2:'i',3:'a',4:'e',5:'i',6:'o',7:'wa'}[v]
    return c+VOW[v]
WORDS=[("ቤተ ክርስቲያን","Church"),("ቤተክርስቲያን","Church"),("ቤተ ክርስትያን","Church"),("ቤተክርስትያን","Church"),("ቤ/ክ","Church"),("ቤ/ክርስቲያን","Church"),
("ኦርቶዶክስ ተዋሕዶ","Orthodox Tewahedo"),("ኦርቶዶክስ","Orthodox"),("ተዋሕዶ","Tewahedo"),("ተዋህዶ","Tewahedo"),("ካቶሊክ","Catholic"),("ካቶሊካዊት","Catholic"),("ካቴድራል","Cathedral"),("ገዳም","Monastery"),
("ቅድስት","Kidist"),("ቅዱሳን","Saints"),("ቅዱስ","Kidus"),("ማርያም","Mariam"),("ሚካኤል","Michael"),("ጊዮርጊስ","Giorgis"),("ገብርኤል","Gabriel"),("መድኃኔዓለም","Medhane Alem"),("መድኃኔ ዓለም","Medhane Alem"),("መድሃኔዓለም","Medhane Alem"),("መድሀኔዓለም","Medhane Alem"),("መድኀኔዓለም","Medhane Alem"),("መድሐኔዓለም","Medhane Alem"),("መድሃኒዓለም","Medhane Alem"),
("ሥላሴ","Selassie"),("ስላሴ","Selassie"),("ሥላሤ","Selassie"),("ኪዳነ ምሕረት","Kidane Mihret"),("ኪዳነምሕረት","Kidane Mihret"),("ኪዳነ ምህረት","Kidane Mihret"),("ኪዳነምህረት","Kidane Mihret"),("ዮሐንስ","Yohannes"),("ዮሃንስ","Yohannes"),("ተክለ ሃይማኖት","Tekle Haymanot"),("ተክለሃይማኖት","Tekle Haymanot"),
("ቂርቆስ","Kirkos"),("ኡራኤል","Urael"),("ራጉኤል","Raguel"),("ልደታ","Lideta"),("ቁስቋም","Kuskuam"),("ሩፋኤል","Rufael"),("ኤልያስ","Elias"),("ማርቆስ","Markos"),("አማኑኤል","Amanuel"),("ጴጥሮስ ወጳውሎስ","Petros and Paulos"),("ጳውሎስ","Paulos"),("ጴጥሮስ","Petros"),
("ጻድቃኔ","Tsadkane"),("ፃድቃኔ","Tsadkane"),("ሐና","Hanna"),("ፋኑኤል","Fanuel"),("ሳሙኤል","Samuel"),("አቡነ","Abune"),("ገብረ መንፈስ ቅዱስ","Gebre Menfes Kidus"),("እግዚአብሔር","Egziabher"),("ደብረ","Debre"),("አቦ","Abo"),("ኢየሱስ","Yesus"),("ክርስቶስ","Kristos"),("መስቀል","Meskel"),("ቅዱስ ዑራኤል","Kidus Urael"),("ቅዱስ ያሬድ","Kidus Yared"),("ዑራኤል","Urael"),("ሰላም","Selam"),("እና","and"),("ብርሃን","Berhan"),("ገነት","Genet"),("ኢትዮጵያ","Ethiopia"),("የኢትዮጵያ","Ethiopian"),
("ሙሉ ወንጌል","Full Gospel"),("ሙሉወንጌል","Full Gospel"),("አማኞች","Believers"),("መካነ ኢየሱስ","Mekane Yesus"),("መካነኢየሱስ","Mekane Yesus"),("ቃለ ሕይወት","Kale Heywet"),("ቃለ ህይወት","Kale Heywet"),("ቃለሕይወት","Kale Heywet"),("ቃለህይወት","Kale Heywet"),("መሠረተ ክርስቶስ","Meserete Kristos"),("መሰረተ ክርስቶስ","Meserete Kristos"),("መሰረተ ከርስቶስ","Meserete Kristos"),
("ሕይወት ብርሃን","Hiwot Berhan"),("ህይወት ብርሃን","Hiwot Berhan"),("ወንጌላዊት","Evangelical"),("ወንጌላዊ","Evangelical"),("አድቬንቲስት","Adventist"),("ሰባተኛ ቀን","Seventh-day"),("7ተኛ ቀን","Seventh-day"),("ጉባኤ እግዚአብሔር","Assemblies of God"),("ዓለም አቀፍ","International"),("አለም አቀፍ","International"),("አለምአቀፍ","International"),("ዓለምአቀፍ","International"),("ወንጌል","Gospel"),("ቃል","Kal"),("ሕይወት","Hiwot"),("ህይወት","Hiwot"),("እምነት","Emnet"),("ቤዛ","Beza"),("ሰማይ","Semay"),("ጸጋ","Tsega"),("ፀጋ","Tsega"),("ጽዮን","Tsion"),("ፅዮን","Tsion"),("ኤልሻዳይ","El Shaddai"),("መንፈስ ቅዱስ","Holy Spirit")]
WORDS.sort(key=lambda x:-len(x[0]))
def eth(s): return bool(re.search('[\u1200-\u137f]',s or ''))
def tr(s):
    s=s.replace('፡',' ').replace('።',' ')
    for a,b in WORDS: s=s.replace(a,' '+b+' ')
    out=[]
    for w in s.split():
        if eth(w):
            ps=[syl(c) for c in w]
            for k in range(len(ps)-1):
                if ps[k] and ps[k][-1] not in 'aeiouw' and eth(w[k]) and divmod(ord(w[k])-0x1200,8)[1]==5: ps[k]+='i'
            t=''.join(ps)
            t=re.sub(r"^ye(?=[a-z]{3})",lambda m:"Ye ",t)
            if t.startswith('Ye '): t='Ye '+t[3:4].upper()+t[4:]
            out.append(t[:1].upper()+t[1:])
        else: out.append(w)
    r=' '.join(out)
    r=re.sub('[\u1200-\u137f]+','',r)
    return re.sub(r'\s+',' ',r).strip()
if __name__=='__main__':
    for x in ["ቅዱስ ጊዮርጊስ ቤተ ክርስቲያን","ወይ ብላ ማርያም","የመካኒሳ ደብረ ገነት ቅዱስ ሚካኤል ካቴድራል","ፉሪ ቅዱስ ሚካኤል ቤተ ክርስቲያን","ቀጠና ሁለት ሙሉ ወንጌል ቤተ ክርስቲያን","ህያው ቃል ቤተክርስቲያን","ጃቲ ኪዳነምህረት ቤተክርስቲያን"]: print(x,'->',tr(x))
