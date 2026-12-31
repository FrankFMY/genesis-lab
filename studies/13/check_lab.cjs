const fs=require('node:fs'),vm=require('node:vm'),assert=require('node:assert/strict');
const html=fs.readFileSync('Genesis-13-Lab.html','utf8');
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
result('>Покой<');result('>6<');
for(let h=0;h<2;h++){set('start',h);for(let i=0;i<4;i++){set('order',i);result((i<2||h&&i===2)?'>Покой<':'>Цикл ');for(let t of [0,6,12])set('step',t)}}
nav[1].onclick();result('>2</b>ошибок');result('>X</b>результат');set('mode',1);result('>Y</b>результат');set('mode',2);result('>X</b>результат');
nav[2].onclick();for(let j of [0,1])for(let t of [0,1])for(let gap=1;gap<=6;gap++){set('g',j);set('which',t);set('gap',gap);result('>'+['X','Y'][gap===1?t:j]+'</b>устойчивый')}
nav[3].onclick();for(let g of [0,1])for(let a of [0,1])for(let b of [0,1])for(let q=0;q<4;q++){set('g',g);set('old',a);set('wire',b);set('fresh',q);result('>Да</b>ожидаемая')}
nav[4].onclick();for(let k=0;k<4;k++)for(let j=0;j<2;j++){set('case',k);set('shift',j);result('>Нет</b>возврат')}
console.log('Lab OK')
nav[0].onclick();
for(const trial of fs.readFileSync('results/perturb.csv','utf8').trim().split('\n').slice(1,13)){
 const [group,ix,mask,order,g,hA,hB,back,step,period]=trial.split(',');
 assert.equal(ix,'266-1129');set('start',1+Number(mask));set('order',['AB','BA','AABB','sync'].indexOf(order));
 result(Number(back)?'>Покой<':'>Цикл '+period+'<');result('>'+step+'</b>раундов');
}
console.log('After recovery OK')
set('start',0);set('order',4);result('>Цикл 1<');result('Внутри одного раунда');
for(let h=0;h<5;h++)for(let order of [4,5]){set('start',h);set('order',order)}
console.log('Eight turns OK')
