const fs=require("node:fs"),vm=require("node:vm"),assert=require("node:assert/strict");
const html=fs.readFileSync("Genesis-9-Lab.html","utf-8");
let items={},buttons=[];
class Item{
 constructor(){this.m=Infinity;this.v=0}
 set value(v){this.v=+v} get value(){return Math.min(this.m,this.v)}
 set max(v){this.m=+v}
 setAttribute(k,v){this[k]=v}
 append(v){buttons.push(v)}
 addEventListener(k,f){this[k]=f}
 set innerHTML(val){
  this.html=val;
  if(this!==items.params)return;
  for(let id of Object.keys(items))if(items[id].param)delete items[id];
  for(let [_,kind,key] of val.matchAll(/<(output|input|select) [^>]*id="(\w+)"/g)){
   let item=items[key]=new Item();item.param=true;
   if(kind==='input')item.value=val.split('id="'+key+'"')[0].split('value="').pop().split('"')[0];
  }
 }
}
for(const [,id] of html.split('<script>')[0].matchAll(/id="(\w+)"/g))items[id]=new Item();
const ctx={document:{getElementById:id=>items[id],querySelectorAll:()=>buttons,querySelector:()=>items.nav,createElement:()=>new Item()}};
items.nav=new Item();
vm.createContext(ctx);
vm.runInContext(html.split('<script>')[1].split('</script>')[0],ctx);
ctx.pct=vm.runInContext('pct',ctx);
let check=s=>{assert(items.result.html.includes(s),items.result.html+' expected '+s)};
let set=(k,v)=>{items[k].value=v;items.params.input();assert(!/NaN|undefined|Infinity/.test(items.result.html))};
check('78,03%');set('cut',1);check('50,00%');set('m',4);set('k',4);check('100,00%');
buttons[1].onclick();check('52,12%');check('93,33%');
const rows=f=>fs.readFileSync('results/'+f+'.csv','utf8').trim().split('\n').slice(1).map(l=>l.split(','));
for(const [d,c,p,line,i,s,u,pilot] of rows('tree')){
 if(+d===0)continue;set('d',+d);for(const v of [i,s,u,pilot])check(ctx.pct(+v));
}
for(let q=1;q<=30;q++){set('q',q);for(let c=0;c<=q;c++)set('c',c)}
buttons[2].onclick();check('4 × 4 × 4');
for(let [m,t,s,n] of rows('robust_constructions')){
 set('m',+m);set('t',+t);check('>'+n+'</strong>');assert.equal(+m/ctx.best(+m,+t)[0],+n);
 check('→ 1</div>');
}
buttons[3].onclick();check('100,00%');set('z',0);check('4,17%');set('t',6);check('100,00%');set('b',1);check('50,00%');
buttons[4].onclick();check('16,67%');check('28,57%');
for(let u=0;u<7;u++)for(let v=1;v<=6;v++)for(let w=0;w<7;w++){
 set('u',u);set('v',v);set('w',w);set('mode',1);set('change',0);check('100,00%');
 set('change',1);check('>0,00%');set('mode',0);check('13,89%');
}
items.reset.onclick();check('16,67%');
console.log('Lab OK: mock DOM, 5 tabs, 60 tree rows, 495 noise scenarios, 889 factor tests and 294 laws.');
