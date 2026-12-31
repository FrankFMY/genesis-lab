/* Offline script test in a minimal DOM. Node.js, no dependencies. */
const vm=require("node:vm"),fs=require("node:fs"),assert=require("node:assert/strict");
const html=fs.readFileSync(__dirname+"/Genesis-19-Lab.html","utf8");
const nodes={};
for(const [,id] of html.matchAll(/ id="(\w+)"/g)){assert(!nodes[id]);nodes[id]={}}
const ctx=vm.createContext({document:{getElementById:x=>nodes[x]}});
const run=x=>vm.runInContext(x,ctx);
run(html.split("<script>")[1].split("</script>")[0]);
const val=k=>nodes[k].textContent;
const log=run("trace");
assert.equal(log.length,872);
let buf=[];
nodes.empty.onclick();
for(let j=0;j<=log.length;j++){
  nodes.time.value=j;nodes.time.oninput();
  if(j){buf.push(2*log[j-1][3]-1);if(buf.length>128)buf.shift()}
  assert.equal(Number(val("weight")),buf.reduce((x,y)=>x+y,0));
  assert(!nodes.plot.innerHTML.includes("NaN"));
}
nodes.empty.onclick();
for(let j of [3275,27312,8219]){nodes.next.onclick();assert(val("world").endsWith(" "+j))}
for(let j=0;j<3;j++){nodes["a"+j].onclick();assert.equal(Number(val("weight")),[-86,-8,94][j])}
for(let j=0;j<192;j++){
  nodes.id.value=j;nodes.id.onchange();
  assert.equal(nodes.triplet.innerHTML.includes("Ожидалось"),j===46||j===60);
}
assert.equal(val("score"),"190 из 192");assert.equal(val("all"),"186 из 192");
const lines=file=>fs.readFileSync(__dirname+"/results/"+file+".csv","utf8").trim().split("\n").slice(1).map(s=>s.split(","));
for(let [n,,,,, ,full] of lines("gain")){
  nodes.strength.value=Number(n.slice(1));nodes.strength.oninput();
  assert.equal(val("all"),full+" из 192");
}
nodes.def.onclick();
for(let i=0;i<43;i++){
 nodes.life.value=i;nodes.life.onchange();
 nodes.skip.onclick();nodes.one.onclick();assert(nodes.skip.disabled);
 nodes.p1.onclick();assert(val("act").includes("С₀"));
 nodes.p2.onclick();assert(val("act").includes("D"));
}
const f=s=>s.split("/").map(Number).reduce((a,b)=>a/b);
for(let [h,e,world,model,p,r]of lines("stationary")){
 if(world!=="matched"||!["extra","revision"].includes(model))continue;
 const x=run("compare("+f(h)+","+f(e)+")");
 assert(Math.abs(x[model==="extra"?1:0]-f(r))<1e-12 && Math.abs(x[2]-f(p))<1e-12);
}
nodes.clean.onclick();assert(val("winner").endsWith("замены"));
nodes.mixed.onclick();assert(val("winner").endsWith("автомата"));
nodes.random.onclick();assert(val("winner").startsWith("Равный"));
console.log("Passed 872 writes, 192 lives, 33 strengths, 43 tables and 98 budget comparisons.");
