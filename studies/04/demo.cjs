const vm=require('node:vm'),assert=require('node:assert')
const script=require('fs').readFileSync(__dirname+'/Genesis-4-Lab.html','utf8').split('<script>')[1].split('</script>')[0]
let ui={range:{value:96},show:{checked:false}},ctx={document:{getElementById(x){return ui[x]??={add(){}}}},Option:function(){}}
vm.runInNewContext(script,ctx)
for(let i=0;i<96;i++)for(let key of ['start','middle','end'])for(let b of [true,false]){
 ui.pick.value=i;ui.show.checked=b;ui[key].onclick()
 assert.equal((ui.cases.innerHTML.match(/<section>/g)||[]).length,4)
 assert(!ui.cases.innerHTML.includes('NaN'))
 if(key=='end')assert(ui.cases.innerHTML.split('<section>')[4].includes('Точно'))
}
console.log('576 checks OK')
