const fs=require("node:fs"),vm=require("node:vm"),assert=require("node:assert/strict");
const html=fs.readFileSync("Genesis-8-Lab.html","utf-8");
const ctx={},dom={};
for(const [,id] of html.matchAll(/id="(\w+)"/g)){assert(!dom[id]);dom[id]={}}
dom.mode.value="one";ctx.document={getElementById:id=>dom[id]};
vm.createContext(ctx);vm.runInContext(html.match(/<script>([\s\S]+?)<\/script>/)[1],ctx);
for(let k=0;k<3;k++)dom.one.onclick();
assert.equal(dom.risk.textContent,"12,857 %");assert(/Остановись/.test(dom.advice.textContent));dom.undo.onclick();
assert.equal(dom.risk.textContent,"18,000 %");
dom.mode.value="erased";dom.mode.onchange();dom.sample.onclick();assert.equal(dom.risk.textContent,"50,000 %");
dom.mode.value="new";dom.mode.onchange();dom.one.onclick();assert.equal(dom.risk.textContent,"30,000 %");
dom.selected.onclick();assert.equal(dom.hits.textContent,'738');dom.adjusted.onclick();assert.equal(dom.hits.textContent,'26601');
assert(!dom.chart.innerHTML.includes("NaN"));let count=0;
for(let i=0;i<744;i++){dom.target.value=i;dom.target.onchange();dom.allPairs.onclick();if(!dom.sense.disabled){count++;dom.sense.onclick()}
assert.equal(+dom.C.textContent*(+dom.N.textContent),0);assert(+dom.remain.textContent>0);
assert(vm.runInContext('active.includes(target)',ctx))}
assert.equal(count,192);
console.log("All 744 local views, 192 extra readings, the three sampling regimes and both sky comparisons passed");
