const fs=require('node:fs'),vm=require('node:vm'),assert=require('node:assert/strict');
const html=fs.readFileSync('Genesis-6-Lab.html','utf-8'),code=html.match(/<script>([\s\S]+?)<\/script>/)[1],dom={};
for(const [,id] of html.matchAll(/id="(\w+)"/g))dom[id]={events:{},addEventListener(e,cb){this.events[e]=cb}};
for(const [id,value] of Object.entries({r:75,source:'raw',success:1000}))dom[id].value=value;
const ctx={document:{getElementById:id=>dom[id]}};
vm.createContext(ctx);vm.runInContext(code,ctx);
assert.equal(dom.root.textContent,'000');assert.equal(dom.miss.textContent,0);assert(dom.allnote.textContent.includes('3'));
assert.equal(dom.info.textContent,'0,58496');assert.equal(dom.mistake.textContent,'96,793%');
dom.source.value='delta';dom.source.events.change();assert.equal(dom.mistake.textContent,'0,091%');
dom.success.value=0;dom.success.events.input();assert.equal(dom.info.textContent,'0,00000');
dom.short.onclick();dom.find.onclick();assert(dom.onenote.textContent.includes('отличается'));
const rows=fs.readFileSync('words.csv','utf8').trim().split(/\r?\n/).slice(1);
for(const line of rows){
 const [word,n,bad,failed]=line.split(',');
 const test=ctx.audit(word);assert.equal(test.bad,+bad);assert.equal(test.good,744-(+failed));
}
console.log('Lab passed. Word traces '+rows.length+', leak, noise, counterexample.');
