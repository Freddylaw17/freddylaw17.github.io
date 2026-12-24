const {chromium}=require('playwright');
(async()=>{const b=await chromium.launch();const p=await b.newPage();
const tbl=process.argv[2];
await p.goto('https://stat.eseoul.go.kr/statHtml/statHtml.do?orgId=201&tblId='+tbl,{waitUntil:'networkidle',timeout:90000});
const r=await p.evaluate(()=>{const s=$('#ParamInfo').serializeArray();const o={};s.forEach(x=>{if(x.name!='fieldList')o[x.name]=x.value.slice(0,200)});const fl=JSON.parse($('#ParamInfo [name=fieldList]').val()||'[]');const c={};fl.forEach(f=>{c[f.targetId]=(c[f.targetId]||[]);c[f.targetId].push(f.targetValue||f.prdValue)});return {o,c,title:$('#tblNm').val()}});
console.log(r.title);for(const k in r.c)console.log(k,r.c[k].length,r.c[k].slice(0,5).join('|'));console.log(JSON.stringify(r.o));
await b.close();})();
