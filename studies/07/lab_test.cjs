const fs=require("node:fs"),vm=require("node:vm"),assert=require("node:assert/strict");
const html=fs.readFileSync("Genesis-7-Lab.html","utf-8");
const ctx={},dom={};
for(const [,id] of html.matchAll(/id="(\w+)"/g)){assert(!dom[id]);dom[id]={checked:false}}
for(const [id,value] of Object.entries({price:100,shock:0,count:35}))dom[id].value=value;
ctx.document={getElementById:id=>dom[id]};
vm.createContext(ctx);vm.runInContext(html.match(/<script>([\s\S]+?)<\/script>/)[1],ctx);
assert.equal(dom.static.textContent,"успех");assert.equal(dom.copy.textContent,"успех");assert.equal(dom.delta.textContent,"3,750");
dom.flip.checked=true;dom.flip.onchange();assert.equal(dom.static.textContent,"промах");
dom.shift.checked=true;dom.shift.onchange();assert.equal(dom.static.textContent,"успех");
dom.price.value=400;dom.price.oninput();assert.equal(dom.delta.textContent,"-6,000");
dom.shock.value=100;dom.shock.oninput();assert.equal(dom.delta.textContent,"-13,000");
let last=3060;
for(let i=0;i<36;i++){const z=ctx.memory(i);assert(z.blind>0&&z.blind<=last);last=z.blind}
dom.minus.onclick();console.log("35:",dom.proof.textContent,dom.blind.textContent);
dom.full.onclick();assert.equal(dom.blind.textContent,0);assert.equal(dom.edges.textContent,'12 / 12');
dom.w28.onclick();assert(dom.loss.textContent>0);console.log("28:",dom.loss.textContent,dom.verdict.textContent);
dom.w31.onclick();assert.equal(dom.loss.textContent,0);dom.w24.onclick();assert(dom.loss.textContent>0);
dom.word.value='Ак';dom.word.oninput();assert.equal(dom.loss.textContent,"—");
const lines=fs.readFileSync('deletions.csv','utf8').trim().split(/\r?\n/).slice(1);
for(const line of lines){const w=line.split(',')[2];assert(ctx.test(w).bad>0)}
console.log("Prices, late shock, masking, controls, 37 schedules and",lines.length,"deletions OK");
