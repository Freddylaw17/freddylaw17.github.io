import re,html,csv,sys
def rows(path):
    t=open(path,'rb').read().decode('cp949',errors='replace')
    out=[]
    for r in re.finditer(r'<Row[^>]*>(.*?)</Row>',t,re.S):
        cells=[];
        for c in re.finditer(r'<Cell([^>]*)>(.*?)</Cell>|<Cell([^>]*)/>',r.group(1),re.S):
            attrs=c.group(1) or c.group(3) or ''
            m=re.search(r'ss:Index="(\d+)"',attrs)
            if m:
                while len(cells)<int(m.group(1))-1: cells.append('')
            d=re.search(r'<Data[^>]*>(.*?)</Data>',c.group(2) or '',re.S)
            v=html.unescape(re.sub('<[^>]+>','',d.group(1))).strip() if d else ''
            cells.append(v)
            m2=re.search(r'ss:MergeAcross="(\d+)"',attrs)
            if m2: cells.extend(['']*int(m2.group(1)))
        out.append(cells)
    return out
if __name__=='__main__':
    R=rows(sys.argv[1]);w=csv.writer(open(sys.argv[2],'w',newline=''));w.writerows(R);print(len(R),R[:4])
