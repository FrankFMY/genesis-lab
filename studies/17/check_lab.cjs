/* Run the embedded program with a minimal DOM. No browser or network required. */
const fs=require('node:fs'),vm=require('node:vm'),assert=require('node:assert/strict');
const text=fs.readFileSync(__dirname+'/Genesis-17-Lab.html','utf8');
const nodes={};
for(const [,key] of text.matchAll(/ id="(\w+)"/g)){assert(!nodes[key]);nodes[key]={style:{}}}
const ctx={document:{getElementById:name=>nodes[name]}};
for(const [id,value] of Object.entries({time:32,m:4,intervene:0,model:'self',noise:.25,flip:0,keep:.5,extra:0}))nodes[id].value=value;
vm.createContext(ctx);
const run=x=>vm.runInContext(x,ctx);
run(text.split('<script>')[1].split('</script>')[0]);
const val=k=>parseFloat(nodes[k].textContent.replace(',','.'));
assert.equal(val('prob'),52.3328);assert.equal(val('hidden'),50.29297);
assert.equal(val('control'),48.24219);
nodes.after.onclick();assert.equal(val('prob'),47.6672);nodes.last.onclick();assert.equal(val('prob'),52.3328);
for(const [key,d] of Object.entries(run('data'))){
  nodes.model.value=key;
  for(let i=1;i<=65;i++){
    nodes.time.value=i;nodes.time.oninput();
    assert(Math.abs(val('prob')-100*d.p[i-1])<.000051);
    assert(!/NaN|undefined|Infinity/.test(nodes.plot.innerHTML));
    assert.equal(nodes.plot.innerHTML.split('<circle ').length-1,66);
  }
}
for(let extra=0;extra<4;extra++){
  nodes.extra.value=extra;nodes.half.onclick();
  if(extra===1||extra===2)assert.equal(val('hidden'),50);
  if(extra===3)assert(val('hidden')<50);
  nodes.all.onclick();assert.equal(val('hidden'),50);
}
nodes.private.onclick();assert(val('control')>50);nodes.anti.onclick();assert(val('control')<50);
for(let j=0;j<=32;j++)for(let k=0;k<=16;k++){
  nodes.flip.value=j/32;nodes.noise.value=k/32;nodes.flip.oninput();
  assert.equal(Math.sign(val('control')-50),Math.sign((j-k)*(32-k-j)));
}
assert.equal(val('best'),50);nodes.fair.onclick();assert.equal(val('device'),52.3438);assert.equal(val('best'),93.75);
nodes.m.value=1;nodes.m.oninput();assert.equal(val('best'),50);
nodes.run.onclick();assert.equal(run('n'),10000);assert(Number.isFinite(val('sim')));nodes.reset.onclick();assert.equal(run('n'),0);
console.log('Lab passed: 520 time points, masks, 561 confound checks and one simulation batch.');
