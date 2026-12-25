// usage: [OUT_DIR=<dir>] node lhsum.js <label>     Prints the median run of what lh.sh wrote.
const fs=require('fs'),path=require('path');const dir=process.env.OUT_DIR||'./lighthouse-out';const label=process.argv[2];
for(const mode of ['mobile','desktop']){
  const rs=fs.readdirSync(dir).filter(f=>f.startsWith(label+'-'+mode+'-')&&f.endsWith('.json')).map(f=>JSON.parse(fs.readFileSync(path.join(dir,f),'utf8')));
  if(!rs.length){console.log(mode,'no runs');continue}
  rs.sort((a,b)=>a.categories.performance.score-b.categories.performance.score);
  const r=rs[Math.floor(rs.length/2)],s=k=>Math.round(r.categories[k].score*100),a=k=>r.audits[k];
  console.log(`${label} ${mode} (median of ${rs.length}; perf runs ${rs.map(x=>Math.round(x.categories.performance.score*100)).join(',')}): perf ${s('performance')} a11y ${s('accessibility')} bp ${s('best-practices')} seo ${s('seo')} | FCP ${a('first-contentful-paint').displayValue} LCP ${a('largest-contentful-paint').displayValue} TBT ${a('total-blocking-time').displayValue} CLS ${a('cumulative-layout-shift').displayValue} SI ${a('speed-index').displayValue} | bytes ${Math.round(a('total-byte-weight').numericValue/1024)} KB | requests ${a('network-requests').details.items.length} | DOM ${a('dom-size-insight')?a('dom-size-insight').displayValue||'':(a('dom-size')?a('dom-size').displayValue:'')}`);
  const lcp=a('largest-contentful-paint-element')||a('lcp-breakdown-insight');
  try{console.log('   LCP element:',JSON.stringify((a('largest-contentful-paint-element')||{}).details?.items?.[0]?.items?.[0]?.node?.snippet||'').slice(0,200))}catch(e){}
  const fails=Object.values(r.audits).filter(x=>x.score!==null&&x.score<0.9&&x.scoreDisplayMode!=='informative'&&x.scoreDisplayMode!=='notApplicable'&&x.scoreDisplayMode!=='manual').map(x=>`${x.id}(${x.score})`);
  console.log('   audits <0.9:',fails.join(', ')||'none');
}
