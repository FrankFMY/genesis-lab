/* Exercise all controls with a minimal document. Does not check CSS or browser layout. */
const vm=require("node:vm"),fs=require("node:fs"),assert=require("node:assert/strict");
const html=fs.readFileSync(__dirname+"/Genesis-20-Lab.html","utf8");
const nodes={};
for(const [,id] of html.matchAll(/ id="(\w+)"/g)){assert(!nodes[id]);nodes[id]={style:{}}}
const ctx=vm.createContext({document:{getElementById:x=>nodes[x]}});
const run=x=>vm.runInContext(x,ctx);
run(html.split("<script>")[1].split("</script>")[0]);
const val=k=>nodes[k].textContent;
const pct=(v,d=2)=>(100*v).toFixed(d).replace(".",",")+"%";
const lines=file=>fs.readFileSync(__dirname+"/results/"+file+".csv","utf8").trim().split("\n").slice(1).map(s=>s.split(","));
assert.equal(val("share"),"65,35%");assert.equal(val("ideal"),"96,875%");
nodes.cut.onclick();assert.equal(val("pre"),val("post"));
nodes.base.onclick();assert.equal(val("post"),"82,68%");
let points=0;
const options=html.split('<select id="mode">')[1].split('</select>')[0];
for(let [,m] of options.matchAll(/value="(\w+)"/g)){
  nodes.mode.value=m;nodes.mode.onchange();
  let [, ,share,,,,,base,hint]=lines("summary").find(x=>x[0]===m);
  assert.equal(val("share"),pct(share));assert.equal(val("pre"),pct(base));assert.equal(val("post"),pct(hint));
  for(let [,b,t,n,k] of lines("curve").filter(x=>x[0]===m)){
    nodes.stage.value=b;nodes.stage.onchange();
    nodes.point.value=Math.log2(t);nodes.point.oninput();
    assert(val("sample").endsWith(pct(k/n)+" ("+k+" из "+n+")"));
    assert(!nodes.plot.innerHTML.includes("NaN"));points++;
  }
}
for(let [i,[n,,,q,,s]] of lines("stationary").entries()){
 nodes.depth.value=i;nodes.depth.oninput();
 assert.equal(val("slots"),n);assert.equal(val("steadyK"),pct(q));assert.equal(val("steadyS"),pct(s));
}
for(let [,b,port,r,,,,hit] of lines("recovery_summary").filter(x=>x[0]==="free")){
 nodes.access.value=b;nodes.access.onchange();
 assert.equal(val("repair"),pct(r));assert.equal(val("port"),pct(port));assert.equal(val("success"),pct(hit));
 for(let n=0;n<=12;n++){
  nodes.reads.value=n;nodes.reads.oninput();
  assert.equal(val("ideal"),pct([0,3].includes(+b)||!n ? .5 : 1-1/(2**n),3));
 }
}
for(let [m,,s,,,,p] of lines("private").slice(0,2)){
 nodes.rule.value=m;nodes.rule.onchange();
 assert(val("means").includes(pct(s)+" и "+pct(p)));
 let [,c,a]=lines("ordinary").find(x=>x[0]===m);
 assert.equal(val("conf"),pct(c));assert.equal(val("agree"),pct(a));
 for(let j=0;j<512;j++){
    nodes.id.value=j;nodes.id.oninput();
    assert.equal(val("idx"),String(j));assert(!nodes.matrix.innerHTML.includes("undefined"));
    assert.equal(nodes.matrix.innerHTML.match(/<tr>/g).length,8);
    if(m==="linked")assert(parseFloat(val("same").replace(",","."))>50);
 }
 nodes.prev.onclick();assert.equal(val("idx"),"510");
 nodes.next.onclick();assert(nodes.next.disabled);
}
const f=s=>s.split("/").map(Number).reduce((a,b)=>a/b);
for(let n=1;n<=32;n++){
 nodes.freq.value=n;nodes.freq.oninput();assert(!nodes.rare.innerHTML.includes("NaN"));
 let row=lines("rarity").find(x=>f(x[0])===n/64);
 if(row)assert(nodes.rare.innerHTML.includes(pct(f(row[4]))));
}
console.log("Passed",points,"curve points, 6 trace sizes, 65 diagnostic settings, 1024 snapshots and 32 base rates.");
