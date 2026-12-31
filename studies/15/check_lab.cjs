const fs=require('node:fs'),vm=require('node:vm'),assert=require('node:assert/strict');
const html=fs.readFileSync('Genesis-15-Lab.html','utf8');
const parts=html.split('<script>'),js=parts[1].split('</script>')[0];let nodes={},nav=[],bits=[];
class Obj{
 append(e){nav.push(e)}
 setAttribute(k,v){this[k]=v}
 addEventListener(k,v){this[k]=v}
 set innerHTML(str){
  this.markup=str;
  if(this===nodes.inputs){
   Object.keys(nodes).forEach(id=>{if(nodes[id].temporary)delete nodes[id]});
   for(let [_,kind,id,s] of str.matchAll(/<(output|input|select) id="(\w+)"(.*?)(?:>|$)/g)){
    let e=nodes[id]=new Obj();e.temporary=true;
    if(kind==='input')e.value=s.match(/value="(\d+)"/)[1];
    if(kind==='select')e.value=str.split('<select id="'+id+'">')[1].split('</select>')[0].match(/value="(\d+)" selected/)[1];
   }
  }
  if(this===nodes.main){bits=[...str.matchAll(/data-bit="(\d+)"/g)].map(a=>({dataset:{bit:a[1]}}));delete nodes.next;if(str.includes('id="next"'))nodes.next=new Obj()}
 }
}
for(const [,id] of parts[0].matchAll(/id="(\w+)"/g))nodes[id]=new Obj();
const context={document:{querySelectorAll:s=>s==='[data-bit]'?bits:nav,getElementById:id=>nodes[id],querySelector:s=>nodes.n,createElement:n=>new Obj()}};nodes.n=new Obj();vm.createContext(context);vm.runInContext(js,context);
const evaljs=s=>vm.runInContext(s,context);
const result=s=>assert(nodes.main.markup.includes(s),s);
function set(k,v){nodes[k].value=String(v);nodes.inputs.input();assert(!/NaN|undefined|Infinity/.test(nodes.main.markup))}
assert.equal(nav.length,4);result('Дверь А');set('door',1);result('Дверь Б');set('door',0);set('world',2);set('port',10);result('Дверь Б');result('Реально M = 6');set('init',1);result('Ничья');
for(let i=0;i<7;i++)for(let j=0;j<2;j++)for(let k=0;k<3;k++){set('world',i);set('law',j);set('init',k)}
const paths=JSON.parse(fs.readFileSync('results/waves.json','utf8'));
for(const [key,path] of Object.entries(paths)){
 const [id,n]=key.split('_');
 path.forEach((x,t)=>{assert.equal(evaljs('run(['+n+'],'+(id==='4762177'?0:1)+','+t+',0,0).st[0].join("")'),x)})
}
nav[1].onclick();result('67,97%');for(let i=0;i<=100;i++)set('p',i);
nav[2].onclick();result('70,0000%');result('44,88%');for(let i=0;i<=7;i++){set('m',i);for(let t=0;t<=34;t++)set('ask',t)}
nav[3].onclick();result('83,3333%');for(let h=0;h<=8;h++)set('h',h);
nodes.reset.onclick();result('83,3333%');
console.log('Lab passed. Four panels, transfer, 36 trajectories, probes, interventions and reset.');
