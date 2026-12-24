# Oslo kommune Statistikkbanken (PxWeb v2): population by delbydel, projection, low income
import json,subprocess
A='https://statistikkbanken.oslo.kommune.no/api/v2'
def get(t,sel,out):
    body=json.dumps({'selection':[{'variableCode':k,'valueCodes':v} for k,v in sel.items()]},ensure_ascii=False)
    r=subprocess.run(['curl','-s','-g','-X','POST',f'{A}/tables/{t}/data?lang=no&outputFormat=json-stat2','-H','Content-Type: application/json','-d',body],capture_output=True,text=True).stdout
    d=json.loads(r);json.dump(d,open('/tmp/os/raw/'+out,'w'),ensure_ascii=False);print(t,d['id'],d['size']);return d
get('OK-BEF002',{'bosted':['*'],'år':['2016','2026'],'aldersgruppe':['*'],'kjønn':['*'],'statistikkvariabel':['*']},'bef002.json')
get('OK-BEF038',{'geografi':['*'],'kjønn':['0'],'alder':['*'],'statistikkvariabel':['*'],'år':['2026','2036']},'bef038.json')
get('OK-INN007',{'År':['2024'],'Geografi':['*'],'Husholdningstype':['0'],'Statistikkvariabel':['*']},'inn007.json')
