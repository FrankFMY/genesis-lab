/* Minimal DOM and independent expectations, without CSS layout emulation. */
const vm=require("node:vm"),fs=require("node:fs"),assert=require("node:assert/strict");
const html=fs.readFileSync(__dirname+"/Genesis-21-Lab.html","utf8");
const nodes={};
for(const [,id] of html.matchAll(/ id="(\w+)"/g)){assert(!nodes[id]);nodes[id]={style:{}}}
const ctx=vm.createContext({document:{getElementById:x=>nodes[x]}});
const run=x=>vm.runInContext(x,ctx);
run(html.split("<script>")[1].split("</script>")[0]);
const val=k=>nodes[k].textContent,pct=x=>(100*x).toFixed(2).replace(".",",")+"%";
const lines=file=>fs.readFileSync(__dirname+"/results/"+file+".csv","utf8").trim().split("\n").slice(1).map(s=>s.split(","));
assert.equal(val("pref"),"62,07%");assert.equal(val("late"),"95,80%");
assert.equal(val("prob"),"100,00%");assert.equal(val("sensitivity"),"93,75%");
function options(k){return Array.from(html.split('<select id="'+k+'">')[1].split('</select>')[0].matchAll(/value="(\w+)"/g),x=>x[1])}
for(let m of options("first")){
 nodes.first.value=m;nodes.first.onchange();
 const r=lines("effects").find(x=>x[0]===m);
 assert.equal(val("pref"),pct(+r[1]));assert.equal(val("future"),pct(+r[7]));
}
for(let i=0;i<5;i++){
 nodes.uses.value=i;nodes.uses.oninput();
 assert.equal(val("choice"),pct(+lines("effects").find(r=>r[0]==="trade"+i)[1]));
}
for(let [, ,h,p] of lines("paths").filter(x=>x[0]==4&&x[1]==3)){
 nodes.hops.value=h;nodes.hops.oninput();
 const [a,b]=p.split("/").map(Number);assert.equal(val("pathshare"),pct(a/b));
}
let count=0;
for(let [id,cue,source,topic,...entries] of lines("waves")){
 nodes.world.value=id;nodes.cue.value=cue;
 const flat=entries.slice(0,4).every(x=>x==="1");
 for(let [state,rule,expect] of [["base","max",flat?1/3:1],["hidden","max",flat?1/3:0],
    ["seen","min",flat?1/3:1],["seen","all",1/3],["base","flat",1/3]]){
    nodes.state.value=state;nodes.rule.value=rule;nodes.world.oninput();
    assert.equal(val("prob"),pct(expect));
    assert(!nodes.map.innerHTML.includes("NaN"));count++;
    if(state==="base")assert(val("reality").includes("A"+(+source+1))&&val("reality").includes("D"+(+topic+1)));
 }
}
nodes.empty.onclick();assert.equal(val("prob"),pct(1/3));nodes.reset.onclick();
for(let [,,e,,,p] of lines("sensitivity").filter(x=>x[0]==3)){
 nodes.epsilon.value=e;
 const v=lines("sensitivity").filter(x=>x[0]==3&&x[2]===e);
 nodes.examples.value=v.findIndex(x=>x[5]===p);nodes.examples.oninput();assert.equal(val("sensitivity"),pct(+p));
}
for(let tag of options("case")){
 nodes.case.value=tag;nodes.case.onchange();
 let r=lines("outcomes").find(x=>x[0]==="objects"&&x[1]===tag);
 assert.equal(val("picked"),pct(+r[4]));assert.equal(val("late"),pct(+r[8]));
}
for(let i=0;i<3;i++){
 nodes.subject.value=i;nodes.subject.onchange();
 nodes.full.onclick();nodes.test.onclick();assert(val("all").includes("100,00%"));
 assert.equal(run("cases.length"),4032);
 for(let k=1;k<=4032;k++){
    nodes.item.value=k;nodes.item.oninput();
    assert(val("estimate").endsWith("100,00%."));
 }
 for(let k=0;k<=64;k++){nodes.size.value=k;nodes.size.oninput();assert(!nodes.answers.innerHTML.includes("NaN"))}
 nodes.size.value=0;nodes.size.oninput();nodes.test.onclick();assert(val("all").includes("25,00%"));
}
console.log("Passed",count,"world settings, three lessons with 12096 held-out items, and summary controls.");
