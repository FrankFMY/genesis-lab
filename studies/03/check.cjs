const vm=require('node:vm'),assert=require('node:assert')
const script=require('fs').readFileSync(__dirname+'/Genesis-3-Lab.html','utf8').split('<script>')[1].split('</script>')[0]
const e={range:{value:36},order:{value:'repeat'}}
let ui={document:{getElementById(s){return e[s]??={add(){}}}},Option:function(){},crypto:require('node:crypto').webcrypto}
vm.runInNewContext(script,ui)
for(let i=0;i<32;i++)for(let mode of ['repeat','longer','random']){
 e.fault.value=i.toString(2).padStart(5,'0');e.order.value=mode
 e.restart.onclick()
 for(let n=5;n<=36;n++){
 let w=e.trail.textContent
 assert.equal(w.length,n)
 let u=e.fault.value.slice(1)
 assert.equal(e.result.textContent.startsWith('Четырёх'),w.includes('0'+u)&&w.includes('1'+u))
 if(n==36&&mode!='random')assert.equal(e.result.textContent.startsWith('Четырёх'),mode=='longer')
 if(n<36)e.step.onclick()
 }
}
e.roll.onclick()
console.log('UI logic: 3072 checks passed')
