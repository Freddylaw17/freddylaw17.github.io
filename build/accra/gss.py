# GSS StatsBank (PxWeb API v2) 2021 PHC tables for Greater Accra districts
import json,urllib.request,urllib.parse,sys,time
B='https://statsbank.statsghana.gov.gh/api/v2/tables/'
def meta(t): return json.load(urllib.request.urlopen(B+t+'/metadata?lang=en',timeout=60))
def get(t,sel):
    sel=dict(sel);sel.setdefault('CONTENTS',['content'])
    body=json.dumps({'selection':[{'variableCode':k,'valueCodes':v} for k,v in sel.items()]}).encode()
    u=B+t+'/data?lang=en&outputFormat=json-stat2'
    for i in range(4):
        try: return json.load(urllib.request.urlopen(urllib.request.Request(u,data=body,headers={'Content-Type':'application/json'}),timeout=120))
        except Exception as e: print('retry',e,file=sys.stderr);time.sleep(5)
def flat(d):
    ids=d['id'];sz=d['size'];cats=[sorted(d['dimension'][i]['category']['index'],key=lambda c:d['dimension'][i]['category']['index'][c]) if isinstance(d['dimension'][i]['category']['index'],dict) else d['dimension'][i]['category']['index'] for i in ids]
    out=[];import itertools
    for k,combo in enumerate(itertools.product(*cats)):
        out.append((dict(zip(ids,combo)),d['value'][k]))
    return out
if __name__=='__main__':
    t=sys.argv[1];m=meta(t)
    print(json.dumps({k:list(v['category']['label'].items())[:60] for k,v in m['dimension'].items()},ensure_ascii=False)[:6000])
