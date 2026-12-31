const assert=require('node:assert'),vm=require('node:vm');
const script=require('fs').readFileSync(__dirname+'/lab.html','utf8').split('<script>')[1].split('</script>')[0]
const elements={}
const ui={document:{getElementById(s){return elements[s]??={value:'-1',innerHTML:'',add(){}}}},Option:function(){}}
vm.runInNewContext(script,ui)
for(let s=0;s<16;s++)for(let f=-2;f<6;f++){
 elements.world.value=String(s);elements.fault.value=String(f);elements.reset.onclick()
 let t=0
 while(!elements.next.disabled){elements.next.onclick();assert(++t<=6)}
 assert(elements.result.textContent.startsWith('Вывод агента — '+(s&&f!=-2?6:3)))
}
console.log('128/128 OK')
