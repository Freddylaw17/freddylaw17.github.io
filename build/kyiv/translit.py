# Ukrainian national transliteration (Cabinet of Ministers resolution 55, 2010)
import re
M={'а':'a','б':'b','в':'v','г':'h','ґ':'g','д':'d','е':'e','є':'ie','ж':'zh','з':'z','и':'y','і':'i','ї':'i','й':'i','к':'k','л':'l','м':'m','н':'n','о':'o','п':'p','р':'r','с':'s','т':'t','у':'u','ф':'f','х':'kh','ц':'ts','ч':'ch','ш':'sh','щ':'shch','ь':'','ю':'iu','я':'ia',"'":'','’':'','ʼ':''}
INIT={'є':'ye','ї':'yi','й':'y','ю':'yu','я':'ya'}
def tr(s):
    out=[];prev=' '
    for i,ch in enumerate(s):
        lo=ch.lower()
        if lo in M:
            r=INIT[lo] if (lo in INIT and not prev.isalpha()) else M[lo]
            if lo=='г' and i>0 and s[i-1].lower()=='з': r='gh'
            if ch.isupper() and r: r=r[0].upper()+r[1:]
            out.append(r)
        else: out.append(ch)
        if ch not in "'’ʼ": prev=ch
    return ''.join(out)
if __name__=='__main__':
    for w in ['Київ','Святошин','Позняки','Троєщина','Згурівка','Юрковиця','Лукʼянівка','Їжакевича','Ялинкова']: print(tr(w))
