# Revised Romanization of Korean (simple: syllable by syllable, with liaison and a few sound rules)
I=['g','kk','n','d','tt','r','m','b','pp','s','ss','','j','jj','ch','k','t','p','h']
V=['a','ae','ya','yae','eo','e','yeo','ye','o','wa','wae','oe','yo','u','wo','we','wi','yu','eu','ui','i']
F=['','k','k','k','n','n','n','t','l','k','m','l','l','l','p','l','m','p','p','t','t','ng','t','t','k','t','p','t']
LIA={1:'g',2:'kk',4:'n',7:'d',8:'r',16:'m',17:'b',19:'s',20:'ss',22:'j',23:'ch',24:'k',25:'t',26:'p',27:''}
def rom(s):
    out=[];chars=list(s)
    for k,ch in enumerate(chars):
        c=ord(ch)
        if not 0xAC00<=c<=0xD7A3: out.append(ch);continue
        c-=0xAC00;i,v,f=c//588,(c%588)//28,c%28
        nx=chars[k+1] if k+1<len(chars) else ''
        ni=(ord(nx)-0xAC00)//588 if nx and 0xAC00<=ord(nx)<=0xD7A3 else None
        ini=I[i]
        if i==5 and k>0 and 0xAC00<=ord(chars[k-1])<=0xD7A3 and (ord(chars[k-1])-0xAC00)%28 in (21,16,1,17): ini='n'
        fin=F[f]
        if ni==11 and f in LIA: fin=LIA[f];  # final moves to the next syllable
        elif ni==5 and f==8: fin='l'  # ㄹㄹ
        elif ni==5 and f==4: fin='l'
        elif ni is not None and ni in (2,6,5) and f in (1,24,2): fin='ng'
        elif ni is not None and ni in (2,6,5) and f in (17,26): fin='m'
        out.append(ini+V[v]+fin)
        if ni==5 and f in (8,4): out.append('\x01')
    s=''.join(out).replace('\x01r','l').replace('\x01','')
    return s
def cap(s): return ' '.join(w[:1].upper()+w[1:] for w in s.split(' '))
import re
SUF=[('감리교회','Methodist Church'),('장로교회','Presbyterian Church'),('성결교회','Holiness Church'),('침례교회','Baptist Church'),('순복음교회','Full Gospel Church'),('대성당','Cathedral'),('성당','Catholic Church'),('교회','Church'),('공소','Mission Chapel'),('구세군','Salvation Army')]
def en_name(n,fam=''):
    n=re.sub(r'\s+',' ',n).strip()
    n=n.replace('(준)',' (quasi-parish)').replace('(선교)',' (mission parish)').replace('국제(외국인)','International (for foreigners)')
    for k,e in SUF:
        if n.endswith(k):
            base=n[:-len(k)].strip()
            if k=='성당' and fam!='Catholic': e='Church'
            return (fix(base)+' '+e).strip()
    return fix(n)
def fix(b):
    # dong numbers: 방화3동 -> Banghwa 3-dong
    parts=[]
    for w in b.split(' '):
        m=re.match(r'^(.*?)(\d*)(동|가동)$',w)
        if m and m.group(1) and len(w)>=2 and re.match(r'[가-힣]',m.group(1)):
            parts.append(cap(rom(m.group(1)))+(' '+m.group(2) if m.group(2) else '')+'-'+rom(m.group(3)))
        else:
            parts.append(cap(rom(w)))
    return ' '.join(parts)
if __name__=='__main__':
    for t in ['흑석동 성당','사랑의교회','믿음교회','명성교회','광림교회','소망교회','방화3동 성당','신림성모 성당','영락교회','충현교회','온누리교회','중계양업 성당','금란감리교회','청량리 성당']: print(t,'->',en_name(t,'Catholic' if '성당' in t else ''))
