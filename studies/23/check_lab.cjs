/* Check the offline logic and control bindings without emulating layout. */
const vm=require("node:vm"),fs=require("node:fs"),assert=require("node:assert/strict");
const html=fs.readFileSync(__dirname+"/Genesis-23-Lab.html","utf8");
const nodes={};
for(const [,id] of html.matchAll(/ id="(\w+)"/g)){assert(!nodes[id]);nodes[id]={style:{}}}
const ctx=vm.createContext({document:{getElementById:x=>nodes[x]}});
const run=x=>vm.runInContext(x,ctx);
run(html.split("<script>")[1].split("</script>")[0]);
const val=k=>nodes[k].textContent,pct=x=>(100*x).toFixed(2).replace(".",",")+"%";
const lines=file=>fs.readFileSync(__dirname+"/results/"+file+".csv","utf8").trim().split("\n").slice(1).map(s=>s.split(","));
function change(key,v){let x=nodes[key];x.value=String(v);(x.oninput||x.onchange)()}
function options(k){return Array.from(html.split('<select id="'+k+'">')[1].split('</select>')[0].matchAll(/value="(\w+)"/g),x=>x[1])}
const rows=lines("summary"),find=(study,m,d)=>rows.find(r=>r[0]===study&&r[1]===m&&r[2]===String(d));
assert.equal(val("correct"),"85,31%");
for(const m of options("world"))for(const d of [1,0]){
 change("world",m);change("context",d);
 const r=find("consensus",m,d);
 for(const [k,i]of Object.entries({w:4,e:5,n:6,correct:8,new:9}))assert.equal(val(k),pct(+r[i]));
 assert(val("why"));
}
const bins=lines("consensus_bins");
for(const s of options("stage"))for(let i=0;i<14;i++){
 change("stage",s);change("bin",i);
 assert(!/NaN|undefined/.test(nodes.chart.innerHTML));
 for(const d of [0,1]){
  const r=bins.find(x=>x[0]===s&&+x[1]===d&&+x[2]===2**i);
  assert(val(d?"weak":"strong").endsWith(pct(+r[4]/ +r[3])));
 }
}
for(const m of options("cut")){
 change("cut",m);const r=find("match",m,1);
 for(let i=4;i<7;i++)assert(val("distribution").includes(pct(+r[i])));
}
const fraction=s=>s.split("/").reduce((a,b)=>a/b);
for(const [i,,a,b]of lines("limits")){
 change("trials",i);assert.equal(val("known"),pct(fraction(a)));assert.equal(val("unknown"),pct(fraction(b)));
}
for(const m of options("policy")){
 change("policy",m);
 const r=find("active",m,1);
 assert.equal(val("testW"),pct(+r[13]));assert.equal(val("testE"),pct(+r[14]));
 assert(val("combined").includes((100*find("active",m,"all")[10]).toFixed(3).replace(".",",")));
}
for(const k of options("metric")){
 change("metric",k);nodes.best.onclick();
 assert.equal(val("loss1"),val("loss2"));
 assert.equal(val("rate"),pct(4/(k==="old"?9:27)));
 nodes.none.onclick();assert.equal(val("fake"),"75,00%");nodes.all.onclick();assert.equal(val("real"),pct(k==="old"?7/8:25/32));
 for(let i=0;i<=100;i++){change("share",i);assert(!/NaN/.test(val("solution")))}
}
for(const k of options("source")){
 change("source",k);const r=lines("contrast").find(t=>t.slice(0,3).join("")===k);
 for(const [id,i]of Object.entries({sel:5,mix:6,fw:7,fe:8}))assert.equal(val(id),pct(+r[i]));
}
console.log("All seven offline panels checked against data and exact solutions.");
