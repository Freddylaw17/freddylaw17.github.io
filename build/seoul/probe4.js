const {chromium}=require('playwright');
(async()=>{const b=await chromium.launch();const p=await b.newPage();
await p.goto('https://stat.eseoul.go.kr/statHtml/statHtml.do?orgId=201&tblId=DT_201004_O020029',{waitUntil:'networkidle',timeout:90000});
const r=await p.evaluate(()=>[...document.querySelectorAll('input[name^=classLvlAllChk],input[id^=classLvlAllChk]')].map(e=>[e.name,e.id,e.checked,e.parentElement.textContent.trim().slice(0,30)]));
console.log(JSON.stringify(r));
const r2=await p.evaluate(()=>[...document.querySelectorAll('input[name=classChkLi1_1]')].length);console.log(r2);
await b.close();})();
