/* Script-level replay against a minimal local DOM. */
const vm=require('node:vm'),fs=require('node:fs'),assert=require('node:assert/strict');
const html=fs.readFileSync(__dirname+'/Genesis-18-Lab.html','utf8');
const nodes={};
for(const [,id] of html.matchAll(/ id="(\w+)"/g)){assert(!nodes[id]);nodes[id]={style:{}}}
const ctx=vm.createContext({document:{getElementById:x=>nodes[x]}});
for(const [id,v] of Object.entries({who:0,world:0,forced:0,time:62,rate:0,colours:2}))nodes[id].value=String(v);
const run=x=>vm.runInContext(x,ctx);
run(html.split('<script>')[1].split('</script>')[0]);
const val=k=>nodes[k].textContent;
const agents=run('agents');
assert.equal(agents.length,9);let total=0;
for(let i=0;i<agents.length;i++){
 nodes.who.value=String(i);nodes.who.onchange();const a=agents[i];
 for(let k=0;k<=a.events.length;k++){
  nodes.time.value=String(k);nodes.time.oninput();
  assert.equal(nodes.cells.innerHTML.split('<span>').length,10);
  assert(!/NaN|undefined|Infinity/.test(val('readout')+nodes.cells.innerHTML))
 }
 total+=a.events.length;nodes.begin.onclick();assert.equal(val('count'),'Закреплено 0 из 8');
 for(let k=1;k<=8;k++){nodes.latch.onclick();assert.equal(val('count'),'Закреплено '+k+' из 8')}
 for(let f=0;f<=2;f++)for(let w=0;w<4;w++){
  nodes.forced.value=f;nodes.world.value=w;nodes.forced.onchange();
  const v=run('trial(current(),val("world"),val("forced"))');
  assert.equal(v.success,w!==3);assert.equal(v.steps.length,(f===2?3:1)+(v.steps[0].u===v.steps[0].y?1:0));
  assert.equal(val('verdict').includes('есть'),w!==3);
 }
}
assert.equal(total,1054);
for(let i=0;i<=300;i++){
 nodes.rate.value=i;nodes.rate.oninput();
 assert.equal(val('difference').startsWith('Равенство'),i===100);
 assert.equal(val('difference').startsWith('Расписание'),i>100);
}
nodes.zero.onclick();assert.equal(val('adaptive'),'100,00%');assert.equal(val('clock'),'93,75%');
nodes.half.onclick();assert.equal(val('clock'),'87,50%');assert.equal(val('adaptive'),'75,00%');
nodes.bypass.onclick();nodes.cut.onclick();assert.equal(val('output'),'0');nodes.straight.onclick();assert.equal(val('output'),'1');
nodes.switch.onclick();assert.equal(val('output'),'0');
for(let i=1;i<=12;i++){
 nodes.colours.value=i;nodes.colours.oninput();
 assert.equal(Number(val('original').replace(/\D/g,'')),5**i+2);
 assert.equal(Number(val('honest').replace(/\D/g,'')),3**i+2);
 assert.equal(Number(val('shared').replace(/\D/g,'')),2*3**i+1);
}
console.log('Lab passed. 9 lives, 1,054 recorded events, 108 scenarios, 301 inversion levels, 12 colour counts and route changes.');
