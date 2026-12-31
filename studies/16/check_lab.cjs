/* Exercise the complete inline script with a small DOM stand-in. No browser required. */
const fs = require('node:fs'), vm=require('node:vm'), assert=require('node:assert/strict');
const html=fs.readFileSync(__dirname+'/Genesis-16-Lab.html','utf8');
const nodes={};
class E{
  selectedIndex=0; checked=false; value=''; children=[];style={};
  replaceChildren(){this.children=[]}
  append(el){this.children.push(el)}
  add(el){this.append(el)}
}
for(const [,id] of html.matchAll(/ id="(\w+)"/g)){assert(!nodes[id]);nodes[id]=new E()}
const scope={document:{getElementById:k=>nodes[k],createElement:k=>new E()},Option:class{}};
vm.createContext(scope);
vm.runInContext(html.split('<script>')[1].split('</script>')[0],scope);
const read=s=>vm.runInContext(s,scope);
function pick(k,i){nodes[k].selectedIndex=i;nodes[k].onchange()}
function toggle(k){nodes[k].checked=!nodes[k].checked;nodes[k].onchange()}
const val=k=>parseFloat(nodes[k].textContent.replace(',','.'));
assert.equal(nodes.pair.children.length,9);
assert.equal(val('pro'),60);assert.equal(val('p2'),56.25);
nodes.go.onclick();assert.equal(read('n'),5000);nodes.reset.onclick();assert.equal(read('n'),0);
pick('tape',2);toggle('swap');assert.equal(val('p2'),53.125);
pick('gate',1);assert.equal(val('p2'),56.25);pick('gate',2);assert.equal(val('p2'),50);
pick('tape',0);assert.equal(val('p2'),53.125);
const expected=[3/5,6/11,165/326,1805/3482,125/242,1/2,69/139,582/1165,21/41];
for(let i=0;i<9;i++){
  pick('pair',i);nodes.unit.onclick();
  assert(Math.abs(read('prob')-expected[i])<1e-12);
  for(const z of ['unit','bound','slow']){
    nodes[z].onclick();if(z==='bound'&&i<8)assert(read('prob')>.5);
    toggle('wire');assert.equal(val('pro'),50);toggle('wire');
  }
  for(let t=0;t<3;t++)for(let g=0;g<3;g++)for(let s=0;s<2;s++){
    pick('tape',t);pick('gate',g);toggle('swap');assert(Number.isFinite(val('p2')));
  }
}
pick('pair',0);pick('future',1);assert(nodes.verdict.textContent.includes('меньшему'));
pick('future',2);assert(nodes.verdict.textContent.includes('равны'));
nodes.critical.onclick();assert.equal(val('res'),50);
nodes.act.value='2';nodes.act.oninput();assert(val('res')>50);
console.log('All 9 menu pairs, 162 replay settings, wiring, chronology, simulation and activity checks passed.');
