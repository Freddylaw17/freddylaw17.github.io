import subprocess,re,html,os,hashlib,sys
C='/tmp/cp/raw/web/'
def fetch(u,force=False):
    f=C+hashlib.md5(u.encode()).hexdigest()+'.html'
    if force or not os.path.exists(f):
        subprocess.run(['curl','-sL','-m','45','-A','Mozilla/5.0 (churchmaps.org open data research)','-o',f,u])
    return open(f,errors='ignore').read() if os.path.exists(f) else ''
def text(h):
    h=re.sub(r'(?is)<(script|style|noscript)[^>]*>.*?</\1>',' ',h)
    h=re.sub(r'(?i)<br\s*/?>|</(p|div|li|h\d|tr|td|section|article|a)>','\n',h)
    t=html.unescape(re.sub(r'<[^>]+>',' ',h))
    return '\n'.join(l.strip() for l in re.sub(r'[ \t\xa0]+',' ',t).split('\n') if l.strip())
PC=re.compile(r'\b(1\d{3}|2[0-9]\d{2})\s+[A-ZÆØÅ][a-zæøå]+')
if __name__=='__main__':
    t=text(fetch(sys.argv[1]))
    if len(sys.argv)>2 and sys.argv[2]=='pc':
        L=t.split('\n')
        for i,l in enumerate(L):
            if PC.search(l): print(' | '.join(L[max(0,i-3):i+1]))
    else: print(t[:int(sys.argv[2]) if len(sys.argv)>2 else 6000])
