import openpyxl,glob,csv
w=csv.writer(open('/tmp/seoul/raw/survey_religion.csv','w',newline=''));w.writerow(['year','gu','birth','rel','wt'])
for f in sorted(glob.glob('/tmp/seoul/raw/survey/*/1. DATA/*가구원*')):
    yr='2025' if '2025' in f else '2024'
    wb=openpyxl.load_workbook(f,read_only=True);ws=wb.worksheets[0]
    it=ws.iter_rows(values_only=True);h=list(next(it))
    gi=h.index('GU') if 'GU' in h else h.index('자치구');bi=h.index('SQ1_3');ri=h.index('SQ1_5');wi=h.index('wtb1')
    n=0
    for r in it:
        w.writerow([yr,r[gi],r[bi],r[ri],r[wi]]);n+=1
    print(f,n,flush=True)
