const {chromium}=require('playwright');
(async()=>{const b=await chromium.launch();const p=await b.newPage();
await p.goto('https://stat.eseoul.go.kr/statHtml/statHtml.do?orgId=201&tblId=DT_201004_O020029',{waitUntil:'networkidle',timeout:90000});
const s=await p.evaluate(()=>$('#ParamInfo').serialize());
console.log(decodeURIComponent(s).slice(0,4000));
await b.close();})();
