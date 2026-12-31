const fs=require('node:fs'),vm=require('node:vm'),assert=require('node:assert/strict');
const html=fs.readFileSync('Genesis-10-Lab.html','utf8');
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
const result=s=>assert(nodes.main.markup.includes(s),s);
result('Совпало');bits[2].onclick();assert(!nodes.main.markup.includes('№ 26156 ·'));nodes.reset.onclick();nodes.next.onclick();result('Совпало');
function set(k,v){nodes[k].value=String(v);nodes.params.input();assert(!/NaN|undefined|Infinity/.test(nodes.main.markup))}
for(let k=1;k<=16;k++)set('t',k);
for(let k=0;k<48;k++)set('j',k);
nav[1].onclick();result('совпадают');for(let k=0;k<16;k++)set('phase',k);
set('anchor',0);result('различны');nav[2].onclick();result('>32</b>');set('k',32);result('>2</b>');
nav[3].onclick();result('85,3404%');for(let m=0;m<2;m++){set('mode',m);for(let r=0;r<3;r++){set('group',r);for(let l=0;l<3;l++){set('model',l);for(let i=1;i<=64;i++)set('d',i)}}}
const orbits=fs.readFileSync('results/orbits.csv','utf8').trim().split('\n').slice(1);
let count=0;for(let row of orbits){let [mode,j,k,path]=row.split(',');let ps=path.split(' ').map(Number);
 ps.forEach((p,i)=>{const a=context.read(p,Number(j),16,mode==='canonical');assert.equal(a.n,8);assert.equal(a.z,ps[(i+1)%ps.length]);count++})}
nav[4].onclick();result('>32</b>');set('link',2);result('>16</b>');set('link',0);result('>16</b>');
for(let j=0;j<48;j++)for(let mode=0;mode<3;mode++){
 const x=context.rings(j,mode);assert.equal(x.period,mode===1?32:16);set('slot',j);set('link',mode);set('frame',15)}
console.log('Lab OK. 5 panels, 144 pairs, 1152 graph modes, '+count+' cycle states. DOM emulation only.');
