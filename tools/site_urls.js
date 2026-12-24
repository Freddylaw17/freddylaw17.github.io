#!/usr/bin/env node
// Print every church website on the maps as JSON lines: {"url","city","name"}.
// Reads D.cong[].w (or D.cc rows, column 10, in São Paulo) from each map on the home page.
const fs=require('fs'),path=require('path'),vm=require('vm');const ROOT=path.join(__dirname,'..');
const home=fs.readFileSync(path.join(ROOT,'index.html'),'utf8');
const cities=[...new Set([...home.matchAll(/<a class="card" href="\/([a-z0-9-]+)\/"/g)].map(m=>m[1]))];
for(const c of cities){const f=[path.join(ROOT,c,'d.js'),path.join(ROOT,c,'index.html')].find(x=>fs.existsSync(x)&&fs.readFileSync(x,'utf8').includes('const D='));if(!f)continue;
 const t=fs.readFileSync(f,'utf8'),i=t.indexOf('const D='),j=t.indexOf('{',i);let d=0,k=j,s=null;
 for(;k<t.length;k++){const ch=t[k];if(s){if(ch=='\\'){k++;continue}if(ch==s)s=null;continue}if(ch=='"'||ch=="'"){s=ch;continue}if(ch=='{')d++;else if(ch=='}'){d--;if(!d)break}}
 const D=vm.runInNewContext('('+t.slice(j,k+1)+')');
 for(const x of (D.cong||[]))if(x.w&&/^https?:\/\//.test(x.w))console.log(JSON.stringify({url:x.w,city:c,name:x.n}));
 for(const r of (D.cc||[]))if(r[10]&&/^https?:\/\//.test(r[10]))console.log(JSON.stringify({url:r[10],city:c,name:r[0]}));}
