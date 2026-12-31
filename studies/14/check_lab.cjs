const fs=require('node:fs'),vm=require('node:vm'),assert=require('node:assert/strict');
const html=fs.readFileSync('Genesis-14-Lab.html','utf8');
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
assert.equal(nav.length,6);
result('B › C › D › A');set('kind',0);result('A › B › C › D')
for(let w=0;w<4;w++)for(let d=0;d<5;d++)for(let i=0;i<5;i++){set('kind',w);set('extra',d);set('step',i)}
nav[1].onclick();result('>II1<');set('history',0);result('>I1<');
for(let h=0;h<4;h++)for(let v=0;v<3;v++)for(let l=0;l<4;l++)for(let r=0;r<4;r++){set('history',h);set('wire',v);set('left',l);set('right',r)}
nav[2].onclick();result('>48<');result('>24<');result('Первый стал последним.');
const ep=JSON.parse(fs.readFileSync('results/episode.json','utf8'));
for(const x of ep.path){
 set('round',x.t);assert.equal(nodes.main.markup.includes('Первый стал последним.'),x.active);
 result(evaljs('ranks('+JSON.stringify(x.h[x.actor])+')'));result(evaljs('ranks('+JSON.stringify(x.after[x.actor])+')'));
}
for(let a=0;a<3;a++)for(let b=0;b<3;b++){set('link',a);set('seed',b);set('round',96);if(!b)result('Совпадение импульсов')}
nav[3].onclick();
for(let k=1;k<=6;k++){set('modes',k);result([0,72,100,110,116,121,124][k]+' / 144');for(let i=0;i<3;i++)set('probe',i)}
nav[4].onclick();
for(let d=0;d<5;d++)for(let w=0;w<2;w++){set('origin',d);set('post',w);assert.equal(nodes.main.markup.split(' → ').length,7)}
nodes.reset.onclick();result('A › B › C › D');
nav[5].onclick();result('>18 / 24<');result('Доступ к B сохранился.');
set('realMap',1);result('>6 / 24<');result('не даёт доступа к B');
set('shown',1);result('>18 / 24<');result('Доступ к B сохранился.');
for(let a=0;a<3;a++)for(let b=0;b<3;b++)for(let f=0;f<4;f++){
 set('shown',a);set('realMap',b);set('fav',f);
 const s=a===2?12:a===0?18:6;result('>'+s+' / 24<');
 result(b===2?'>Поровну<':'>'+(b===0?s:24-s)+' / 24<')
}
console.log('Lab passed. Six sections, state changes, episode replay and exact switch optima.')
