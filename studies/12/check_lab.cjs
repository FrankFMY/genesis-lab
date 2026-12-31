const fs=require('node:fs'),vm=require('node:vm'),assert=require('node:assert/strict');
const html=fs.readFileSync('Genesis-12-Lab.html','utf8');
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
function set(k,v){nodes[k].value=String(v);nodes.params.input();assert(!/NaN|undefined|Infinity/.test(nodes.main.markup))}
for(let common=0;common<2;common++)for(let mode=0;mode<2;mode++)for(let k=0;k<2;k++){
 const x=evaljs('fork({mode:'+mode+',common:'+common+'},'+k+')');assert.equal(x.final,(mode^k)?'B':'A');
}
set('mode',3);for(let i=0;i<64;i++)set('act',i);
nav[1].onclick();result('>4<');set('pulse',1);result('Нет');set('pulse',2);result('>6<');
for(let h=0;h<6;h++)for(let j=0;j<4;j++){set('hit',h);set('pulse',j)}
nav[2].onclick();result('Сбой +10');for(let i=0;i<20;i++){set('phase',i);for(let j=0;j<=9;j++)set('which',j)}
nav[3].onclick();result('71,4075%');for(let l=0;l<2;l++)for(let j=0;j<4;j++)for(let k=0;k<5;k++){set('where',l);set('grace',j);set('horizon',k)}
nav[4].onclick();result('>D</b>итог из C');result('>C</b>итог из D');for(let i=0;i<64;i++){set('toggle',i);assert.equal(nodes.main.markup.includes('>D</b>итог из C')&&nodes.main.markup.includes('>C</b>итог из D'),i===36)}
nav[5].onclick();result('>7<');for(let j of [0,1]){set('damage',j);for(let i=0;i<10;i++){set('position',i);result('>'+[[4,3,2,3,4],[6,7,2,7,6]][j][i%5]+'</b>шагов до полного возврата')}}
console.log('Interactive logic checked in Node.js')
