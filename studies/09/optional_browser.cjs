const {chromium}=require('playwright'),assert=require('node:assert/strict'),fs=require('node:fs'),path=require('node:path');
(async()=>{
 const browser=await chromium.launch({executablePath:process.env.CHROMIUM || undefined,headless:true});
 try{
  for(const w of [390,1250]){
   const page=await browser.newPage({viewport:{width:w,height:1020}});
   const errors=[];page.on('pageerror',e=>errors.push(String(e)));
   await page.goto(require('node:url').pathToFileURL(path.resolve('Genesis-9-Lab.html')).href);
   let check=async s=>{const a=await page.locator('#result').innerText();assert.ok(a.includes(s),a+' expected '+s)};
   for(let i=0;i<5;i++){
    await page.locator('nav button').nth(i).click();
    await check(['78,03%','52,12%','16','100,00%','16,67%'][i]);
    assert.ok(await page.evaluate(()=>document.documentElement.scrollWidth<=innerWidth));
    if(process.env.PREVIEW && i===1)await page.screenshot({path:'/tmp/g9lab'+w+'.png',fullPage:true});
    for(const input of await page.locator('#params input').all()){
      await input.press('End');await input.press('Home');
      assert.ok(!/NaN|undefined|Infinity/.test(await page.locator('#result').innerText()));
    }
    await page.locator('#reset').click();
    if(i===0){await page.selectOption('#cut','1');await check('50,00%')}
    if(i===1){await page.locator('#c').press('Home');await check('100,00%')}
    if(i===2){
     const rows=fs.readFileSync('results/robust_constructions.csv','utf8').trim().split('\n').slice(1).map(l=>l.split(','));
     assert.equal(await page.evaluate(rows=>rows.filter(([m,t,s,n])=>+m/best(+m,+t)[0]!==+n).length,rows),0);
    }
    if(i===3){await page.locator('#z').press('Home');await check('4,17%')}
    if(i===4){await page.selectOption('#mode','1');await check('100,00%');await page.selectOption('#change','1');await check('0,00%')}
   }
   assert.deepEqual(errors,[]);await page.close();console.log(w,'OK');
  }
 }finally{await browser.close()}
})().catch(err=>{console.error(err);process.exitCode=1});
