const fs=require('node:fs'),vm=require('node:vm'),assert=require('node:assert/strict');
const html=fs.readFileSync('Genesis-5-Lab.html','utf-8'),code=html.match(/<script>([\s\S]+?)<\/script>/)[1];
const dom={};
for(const [,id] of html.matchAll(/id="(\w+)"/g))dom[id]={events:{},addEventListener(e,cb){this.events[e]=cb}};
for(const [id,value] of Object.entries({phase:'00',action:'invert',h:256,c:.2,q:1,pattern:'001100',coin:'fair'}))dom[id].value=value;
const ctx={document:{getElementById:id=>dom[id]}};
vm.createContext(ctx);vm.runInContext(code,ctx);
for(const [mode,count] of Object.entries({reset:64,invert:0,single:32,none:64,fast:32})){
 for(const ph of ['00','01','10','11']){
  dom.phase.value=ph;dom.action.value=mode;dom.action.events.change();
  assert.equal(dom.accuracy.textContent,count+' / 64');
 }
}
assert.deepEqual([...dom.stats.innerHTML.matchAll(/<b>(.*?)<\/b>/g)].map(t=>t[1]),['1,28500','1,10777','1,26656','0,82433']);
let checks=0;
for(const row of fs.readFileSync('panel.csv','utf8').trim().split(/\r?\n/).slice(1).filter((_,j)=>!(j%157))){
 const [id,h,q,c,no,lower,word,coin,loss]=row.split(',');
 const [u,v]=ctx.observe(+h,word,coin);
 assert(Math.abs(u*c+v*q-loss)<1e-8);
 assert(Math.abs(ctx.optimum(+h,+q,+c,24)-lower)<1e-8);
 checks++;
}
dom.pattern.value='111111';dom.coin.value='r75';dom.coin.events.input();
assert(dom.stats.innerHTML.includes('2,04487'));
dom.restore.onclick();assert(dom.stats.innerHTML.includes('1,10777'));
console.log('Lab OK. 20 histories, '+checks+' parameter sets and reset.');
