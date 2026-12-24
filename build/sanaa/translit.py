# Rough Arabic -> Latin transliteration for Sanaa place names (no vowel marks in OSM, so vowels are guessed).
import re
WORD={'بستان':'Bustan','السلطان':'al-Sultan','باب':'Bab','ميدان':'Midan','منصور':'Mansur','محمد':'Muhammad','محمود':'Mahmud','داود':'Dawud','الشهداء':'al-Shuhada','الشهيد':'al-Shahid','الابهر':'al-Abhar','الأبهر':'al-Abhar','الجامع':"al-Jami'",'سبأ':'Saba','سبا':'Saba','قاع':"Qa'",'النهرين':'al-Nahrayn','اليمن':'al-Yaman','السلام':'al-Salam','الصباح':'al-Sabah','المدرسة':'al-Madrasa','المذهب':'al-Madhhab','الميدان':'al-Midan','الجديد':'al-Jadid','علي':'Ali','حسن':'Hasan','حسين':'Husayn','احمد':'Ahmad','أحمد':'Ahmad','صالح':'Salih','عمر':'Umar','عثمان':'Uthman','الغزالي':'al-Ghazali','الطبري':'al-Tabari','الفليحي':'al-Fulayhi','القاسمي':'al-Qasimi','الوشلي':'al-Washali','شراب':'Sharab','القليس':'al-Qalis','غرقة':'Ghurqat','غرقه':'Ghurqat','عقيل':'Aqil','خضير':'Khudayr','معمر':"Mu'ammar",'ناصر':'Nasir','الحرقان':'al-Harqan','الخراز':'al-Kharraz','الطواشي':'al-Tawashi','الشرعي':"al-Shar'i",'الزمر':'al-Zumar','القزالي':'al-Qazali','الفقيه':'al-Faqih','طاهر':'Tahir','أيوب':'Ayyub','ايوب':'Ayyub','الشعب':"al-Sha'b",'مسجد':'Masjid','جامع':"Jami'",'دار':'Dar','الدار':'al-Dar','قرية':'Qaryat','الحيمي':'al-Haymi','الراعي':"al-Ra'i",'الحرة':'al-Hurra','الشرقي':'al-Sharqi','الجنية':'al-Jinniya','العروق':'al-Uruq','الغرزة':'al-Gharza','الحشيشية':'al-Hushayshiya','القصير':'al-Qusayr','الفاروق':'al-Faruq','عرهب':'Arhab','الصعدي':"al-Sa'di",'الحياسي':'al-Hayasi','خميس':'Khamis','حمران':'Hamran','بيت':'Bayt','بيت':'Bayt','بني':'Bani','بنى':'Bani','بئر':'Bir','بير':'Bir','بيرالحسن':'Bir al-Hasan','حي':'Hay','حارة':'Harat','حاره':'Harat','شارع':'Shari','قرية':'Qaryat','مدينة':'Madinat','سوق':'Suq','جبل':'Jabal','وادي':'Wadi','عزلة':'Uzlat','مدرسة':'Madrasat','دار':'Dar','ذي':'Dhi','ذو':'Dhu','عبد':'Abd','ابو':'Abu','أبو':'Abu','الله':'Allah','الرحمن':'al-Rahman','صنعاء':"Sana'a",'القديمة':'al-Qadima','القديمه':'al-Qadima','النبي':'al-Nabi','شعوب':"Shu'ub",'معين':"Ma'in",'السبعين':"al-Sab'in",'الوحدة':'al-Wahda','الوحده':'al-Wahda','التحرير':'al-Tahrir','الثورة':'al-Thawra','الثوره':'al-Thawra','الصافية':'al-Safiya','الصافيه':'al-Safiya','ازال':'Azal','أزال':'Azal','الحارث':'al-Harith','حدة':'Hadda','حده':'Hadda','الحصبة':'al-Hasaba','الحصبه':'al-Hasaba','الروضة':'al-Rawda','الروضه':'al-Rawda','الجراف':'al-Jiraf','سعوان':"Sa'wan",'نقم':'Nuqum','عصر':'Asr','مذبح':'Madhbah','شملان':'Shamlan','دارس':'Dharis','الصياح':'al-Sayyah','الاصبحي':'al-Asbahi','الأصبحي':'al-Asbahi','بيت بوس':'Bayt Bus','الجامعة':"al-Jami'a",'الجامعه':"al-Jami'a",'الدائري':"al-Da'iri",'التحرير':'al-Tahrir','الزبيري':'al-Zubayri','هائل':'Hayil','السنينة':'al-Sunayna','السنينه':'al-Sunayna','شميلة':'Shumayla','شميله':'Shumayla','مسيك':'Musayk','الحتارش':'al-Hatarish','عطان':"'Attan",'فج':'Fajj','الخمسين':'al-Khamsin','الستين':'al-Sittin','الحي':'al-Hay','السياسي':'al-Siyasi','الليبي':'al-Libi','الشرقي':'al-Sharqi','الغربي':'al-Gharbi','الشمالي':'al-Shamali','الجنوبي':'al-Janubi','الشمالية':'al-Shamaliya','الجنوبية':'al-Janubiya','الشرقية':'al-Sharqiya','الغربية':'al-Gharbiya','العليا':'al-Ulya','العلياء':'al-Ulya','السفلى':'al-Sufla','الكبرى':'al-Kubra','الصغرى':'al-Sughra','الجديدة':'al-Jadida','الجديده':'al-Jadida','مطار':'Matar','المطار':'al-Matar'}
C={'ا':'a','أ':'a','إ':'i','آ':'a','ء':"'",'ئ':"'",'ؤ':"'",'ب':'b','ت':'t','ث':'th','ج':'j','ح':'h','خ':'kh','د':'d','ذ':'dh','ر':'r','ز':'z','س':'s','ش':'sh','ص':'s','ض':'d','ط':'t','ظ':'z','ع':"'",'غ':'gh','ف':'f','ق':'q','ك':'k','ل':'l','م':'m','ن':'n','ه':'h','ة':'a','و':'w','ي':'y','ى':'a','ـ':''}
SUN=set('تثدذرزسشصضطظلن')
def word(w):
    if w in WORD: return WORD[w]
    pre=''
    if w.startswith('ال') and len(w)>3:
        rest=w[2:]
        if rest in WORD: return 'al-'+WORD[rest].lower() if not WORD[rest].startswith('al-') else WORD[rest]
        pre='al-';w=rest
    elif w.startswith('وال') and len(w)>4: pre='wa-l-';w=w[3:]
    out='';n=len(w)
    for i,ch in enumerate(w):
        if ch=='و':
            out+=('w' if i==0 or (i>0 and w[i-1] in 'اوي') else 'u' if i<n-1 else 'u' if i>0 else 'w')
            if i==0: out+='a'
            continue
        if ch=='ي':
            out+=('y' if i==0 else 'i' if 0<i<n-1 else 'i')
            if i==0: out+='a'
            continue
        if ch in 'اآ':
            out+='a';continue
        if ch=='ة' or (ch in 'هى' and i==n-1): out+='a';continue
        t=C.get(ch,ch)
        out+=t
        # guess a short vowel between two consonants
        if i<n-1:
            nx=w[i+1]
            if nx not in 'اويةىآ' and ch not in 'ءئؤ' and t and not (i>0 and w[i-1] not in 'اويةىآ' and out[-1:] not in 'aiu'):
                out+='a'
    out=out.replace("''","'").strip("'")
    return pre+out
def tr(s):
    s=s.replace('ـ','').strip()
    for k in sorted([k for k in WORD if ' ' in k],key=len,reverse=True):
        s=s.replace(k,'§'+k.replace(' ','_')+'§')
    ws=[]
    for w in s.split():
        if w.startswith('§'): ws.append(WORD[w.strip('§').replace('_',' ')]);continue
        if re.fullmatch(r'[A-Za-z0-9\-\'\.]+',w): ws.append(w);continue
        ws.append(word(w))
    r=' '.join(ws)
    r=re.sub(r'(^|\s)([a-z])',lambda m:m.group(1)+m.group(2).upper(),r)
    r=re.sub(r'(^|\s)al-',lambda m:m.group(1)+('Al-' if m.group(1)=='' else 'al-'),r)
    r=re.sub(r"(^|\s)'([a-z])",lambda m:m.group(1)+"'"+m.group(2).upper(),r)
    r=re.sub(r'(al-|Al-)([a-z])',lambda m:m.group(1)+m.group(2).upper(),r)
    r=re.sub(r"(al-|Al-)'([a-z])",lambda m:m.group(1)+m.group(2).upper(),r)
    r=re.sub(r'aa+','a',r);r=r.replace('Aa','A')
    r=re.sub(r'(?<=\s)Al-','al-',r)
    return r
if __name__=='__main__':
    for s in ['بيت خميس','بيت الحياسي','بئر العلياء','الجنية','العروق','الغرزة','بني حوات','الحشيشية','الفقيه طاهر','النبي أيوب','الحنبصي','مدرسة الشعب','الصعدي','عرهب','الفاروق','القصير','حدة','الحصبة','نقم','شملان','السنينة']:print(s,'->',tr(s))
