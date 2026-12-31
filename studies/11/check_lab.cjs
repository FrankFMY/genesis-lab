const fs=require('node:fs'),vm=require('node:vm'),assert=require('node:assert/strict');
const html=fs.readFileSync('Genesis-11-Lab.html','utf8');
const parts=html.split('<script>'),js=parts[1].split('</script>')[0];let nodes={},nav=[],bits=[];
class Obj{
 append(e){nav.push(e)}
 setAttribute(k,v){this[k]=v}
 addEventListener(k,v){this[k]=v}
 set innerHTML(str){
  this.markup=str;
  if(this===nodes.params){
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
result('Отсутствует');
function set(k,v){nodes[k].value=String(v);nodes.params.input();assert(!/NaN|undefined|Infinity/.test(nodes.main.markup))}
set('t',5);result('Собралась');set('freeze',1);result('Отсутствует');
nav[1].onclick();result('72 / 96');result('63 / 96');
for(const [w,n,a,b,c,d,e,f] of [[0,96,60,57,63,72,63,75],[1,128,72,71,76,80,78,86],[2,78,46,45,47,46,45,49]]){
 set('w',w);
 for(const goal of [0,1])for(const power of [0,1]){
    let z=evaljs('score('+JSON.stringify({w,goal,power,flip:0,noise:0})+')');
    assert.equal(z.n,n);assert.equal(z.m,8);assert.equal(z.hits,goal?d:a);assert.equal(z.best,goal?(power?f:e):(power?c:b))
 }
 for(let k=0;k<=24;k++)set('flip',k);set('flip',0);for(let k=0;k<4;k++)set('noise',k);
}
nav[2].onclick();set('change',100);result('192');set('change',0);result('100');
nav[3].onclick();for(let i=8;i<33;i++){set('wait',i);result('8 / 8')}
nodes.reset.onclick();result('8 / 8');console.log('Lab logic and DOM stub checks passed')
