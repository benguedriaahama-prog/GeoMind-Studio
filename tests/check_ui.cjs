/* Run from project root, server.py running on port 8090. Simulated DOM. */
const fs=require('fs'),assert=require('assert'),els={},window={addEventListener(){}};
let blob,arcs=0,polygons=0;
const ctx=new Proxy({arc(){arcs++},closePath(){polygons++}},{get:(t,k)=>t[k]||(()=>{})});
function element(){return {style:{},parentElement:{},children:[],getContext:()=>ctx,getBoundingClientRect:()=>({width:820,height:410}),append(x){this.children.push(x)},replaceChildren(){this.children=[]},attrs:{},setAttribute(k,v){this.attrs[k]=v},getAttribute(k){return this.attrs[k]},querySelector(){return this.children.at(-1).children[0]},click(){this.onclick?.()}}}
const document={getElementById:id=>els[id]??=element(),createElement:element};
for(let [k,v] of Object.entries({kind:'district',lat:59.94,lon:30.31,count:12,seed:42,prompt:'Создай 10 парков, 5 школ и 15 жилых зданий в Санкт-Петербурге'}))document.getElementById(k).value=v;
const fetch=(path,o)=>global.fetch('http://127.0.0.1:8090'+path,o);
URL.createObjectURL=b=>{blob=b;return 'blob:test'};
eval(fs.readFileSync('static/app.js','utf8'));
(async()=>{
 for(let i=0;i<100 && els.generate.disabled;i++)await new Promise(r=>setTimeout(r,30));
console.log(els.message.textContent)
 assert.equal(els.rows.children.length,30);
 assert.equal(arcs,5);assert.equal(polygons,25);
 els.legend.children[0].click();
 assert.equal(els.rows.children.filter(r=>!r.querySelector().checked).length,10);
 els.legend.children[0].click();
 assert(els.rows.children.every(r=>r.querySelector().checked));
 els.zoomin.click();els.reset.click();els.export.click();
 const result=JSON.parse(await blob.text());
 const counts={};for(const f of result.features){let k=f.properties.layer;counts[k]=(counts[k]||0)+1}
 assert.deepEqual(counts,{'Парк':10,'Школа':5,'Дом':15});
 fs.writeFileSync('examples/district.geojson',JSON.stringify(result,null,2));
 els.streets.click();
 for(let i=0;i<100 && els.generate.disabled;i++)await new Promise(r=>setTimeout(r,30));
 assert.equal(els.rows.children.length,15);
 console.log('PASS layer filtering and second preset (15)');
 console.log('PASS Node simulated DOM / Canvas + real Python API + GeoJSON blob',counts)
})();
