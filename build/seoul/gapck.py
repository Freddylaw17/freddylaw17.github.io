import json,subprocess,time
UA='Mozilla/5.0 Chrome/120';items=[];p=1
while True:
    for k in range(4):
        r=subprocess.run(['curl','-s','-A',UA,'-m','40',f'https://gapck.org/api/churches?type=addr&q=%EC%84%9C%EC%9A%B8&nh=&page={p}&size=100'],capture_output=True,text=True)
        try: d=json.loads(r.stdout);break
        except Exception: time.sleep(2)
    items+=d['items'];print(p,d['size'],d['total'],len(items),flush=True)
    if len(items)>=d['total'] or not d['items']: break
    p+=1;time.sleep(0.3)
json.dump(items,open('/tmp/seoul/raw/gapck_churches.json','w'),ensure_ascii=False)
