/* Check the offline logic and control bindings without emulating layout. */
const vm=require("node:vm"),fs=require("node:fs"),assert=require("node:assert/strict");
const html=fs.readFileSync(__dirname+"/Genesis-22-Lab.html","utf8");
const nodes={};
for(const [,id] of html.matchAll(/ id="(\w+)"/g)){assert(!nodes[id]);nodes[id]={style:{}}}
const ctx=vm.createContext({document:{getElementById:x=>nodes[x]}});
const run=x=>vm.runInContext(x,ctx);
run(html.split("<script>")[1].split("</script>")[0]);
const val=k=>nodes[k].textContent,pct=x=>(100*x).toFixed(2).replace(".",",")+"%";
const lines=file=>fs.readFileSync(__dirname+"/results/"+file+".csv","utf8").trim().split("\n").slice(1).map(s=>s.split(","));
function change(key,v){let x=nodes[key];x.value=String(v);(x.oninput||x.onchange)()}
function options(k){return Array.from(html.split('<select id="'+k+'">')[1].split('</select>')[0].matchAll(/value="(\w+)"/g),x=>x[1])}
assert.equal(val("threat"),"81,86%");assert.equal(val("safe"),"13,72%");assert.equal(val("old"),"86,35%");
const sums=lines("summary");
for(let m of options("case")){
 change("case",m);
 const r=sums.filter(x=>x[0]==="echo"&&x[1]===m);
 assert.equal(val("threat"),pct(+r[0][4]));assert.equal(val("safe"),pct(+r[1][4]));
 assert.equal(val("all"),pct(+r[0][7]));assert(val("why"));
}
const bins=lines("echo_bins");
for(let b=0;b<3;b++){
 change("phase",b);
 for(let i=0;i<=10;i++){
  change("window",i);let r=bins[b*22+i];
  assert(val("phaseval").includes(pct(r[4]/r[3])));
 }
}
for(let h=0;h<=100;h++){
 change("risk",h);assert.equal(val("which"),h<50?"Изучить новое":h>50?"Повторить":"Оба равноценны");
 assert.equal(val("bias"),h<=13?"Изучить новое":"Повторить")
}
const full=lines("direction");
for(let w of options("world"))for(let d of options("depth")){
 change("world",w);change("depth",d);
 for(let r of full.filter(r=>r[0]==d&&r[1]===w))assert(nodes.directions.innerHTML.includes(pct(r[8]/86016)))
}
const times=lines("duration").map(r=>["raw",...r]).concat(lines("repairs"));
for(let m of options("solver"))for(let e of options("errors")){
 change("solver",m);change("errors",e);
 for(let j of [1,2,10,31,62]){
  change("round",j);
  let rows=times.filter(r=>r[0]===m&&r[2]===e&&r[3]==j);
  assert.equal(val("bal"),pct(rows[0][5]/32768));assert.equal(val("mix"),pct(rows[1][5]/32768));
 }
}
let silent=0,bad=0;
const short=lines("short");
for(let i=1;i<=144;i++){
 change("law",i);assert.equal(val("test"),"4028 / 4028");
 assert.equal([0,1,2,3].map(j=>val("q"+j)).join(""),short[i-1][2]);
 for(let j=0;j<4;j++){
  for(let d=0;d<3;d++){
   nodes["q"+j].onclick();
   assert.notEqual(val("test"),"4028 / 4028");
   if(val("test")==="Обнаружен сбой")bad++;else silent++
  }
  nodes.reset.onclick();
 }
}
assert.equal(silent,864);assert.equal(bad,864);
for(let [n,q,m] of [[6,4,4],[7,4,4],[8,4,5],[1,2,1],[1,12,11],[150,2,9]]){
 change("d",n);change("q",q);assert.equal(val("cap"),"Минимум вопросов — "+m)
}
console.log("Six panels passed. 144 clean rules, 1,728 single changes, 864 silent substitutions.");
