const {chromium}=require('playwright');
(async()=>{const b=await chromium.launch();const p=await b.newPage();
await p.goto('https://stat.eseoul.go.kr/statHtml/statHtml.do?orgId=201&tblId=DT_201004_O020029',{waitUntil:'networkidle',timeout:90000});
console.log(await p.evaluate(()=>[...document.querySelectorAll('input[name^=timeChk],input[id^=timeChk]')].slice(0,30).map(e=>e.name+'='+e.value+':'+e.checked).join(' ')));
console.log(await p.evaluate(()=>[...document.querySelectorAll('select')].map(s=>s.id+':'+s.name+':'+[...s.options].slice(0,5).map(o=>o.value).join('|')).join('\n')));
await b.close();})();
