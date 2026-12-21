const { chromium } = require('playwright');
const assert=require('node:assert/strict'), url=require("node:url");
(async()=>{
const browser=await chromium.launch({headless:true,executablePath:process.env.CHROMIUM_BIN});
try{for(let width of [1320,805,390,320]){
  let page=await browser.newPage({viewport:{width,height:width>800?1034:890},deviceScaleFactor:1}); let errs=[];
  page.on('pageerror',e=>errs.push(e.message));
  await page.goto(url.pathToFileURL(require("node:path").join(__dirname,"figures.html")).href);
  await page.waitForSelector('#board button');
  const check=async()=>{
    let [body,cut]=await page.evaluate(()=>[document.documentElement.scrollWidth,Array.from(document.querySelectorAll('td button')).filter(x=>x.scrollWidth>x.clientWidth+1).map(x=>x.textContent)])
    assert(body<=width,"body "+body);assert.equal(cut.length,0,"clipped "+cut.join(','))
  };
  await check()
  const stats=()=>page.evaluate(()=>[Array.from(document.querySelectorAll('#runs button')).map(b=>b.firstChild.textContent),document.querySelectorAll('#board button[data-mark]').length,document.querySelectorAll('#board button.empty').length]);
  const base=[['96','144','240','320'],12,0];
  assert.deepEqual(await stats(),base);
  assert.equal(await page.locator("#board button").count(),209)
  assert.equal(await page.locator('#detail bdi').textContent(),"قيدور");
  const a=page.locator('#board button.choice');await a.focus();await page.keyboard.press('ArrowRight');
  assert.match(await a.getAttribute("aria-label"),/Row 9, line 4/);
  await page.keyboard.press("ArrowLeft");await page.keyboard.press("ArrowUp");
  assert.match(await a.getAttribute("aria-label"),/Row 8, line 5/);
  await page.locator('#runs button').first().click();assert.match(await a.getAttribute("aria-label"),/Row 2, line 6/);
  await page.locator('#places button').last().click();assert.match(await a.getAttribute("aria-label"),/Row 3, line 3/);
  await page.locator('[data-mode="words"]').click();await check();
  assert.deepEqual(await stats(),[base[0],12,6]);
  await page.locator('#variant').check();
  assert.deepEqual(await stats(),[['240','320'],6,6]);
  assert.equal(await page.locator('#detail bdi').textContent(),'وازع');
  await page.locator('#variant').uncheck();
  assert.deepEqual(await stats(),[base[0],12,6]);
  await page.locator('#board button.empty').first().click();assert.match(await page.locator('#detail').textContent(),/No PI/);
  await page.locator('#switch').click();await check();
  assert.deepEqual(await stats(),[['96','144','240'],9,0]);
  await page.locator('#switch').click();await check();assert.deepEqual(await stats(),base);
  await page.locator('#also').check();assert.deepEqual(await stats(),base);
  await page.locator('#zero').click();assert.equal((await stats())[0].length,3);
  await page.locator('#restore').click();assert.deepEqual(await stats(),base)
  if(width===1320||width===320){
  const points=await page.evaluate(()=>{
    const points=[];
    for(let z of [true,false]){
     document.querySelector('#also').checked=z;
     for(let i=-36;i<=36;i++){
       const b=document.querySelector('#delta');b.value=i;b.dispatchEvent(new Event('input'));
       if(document.querySelector('#headline').textContent.split(' · ').includes('8'))points.push([i,z])
     }
    }return points;
  });assert.deepEqual(points,[[-4,true],[-4,false]])
  }
  await page.locator('[data-mode="printed"]').click();await check();assert.deepEqual(await stats(),base)
  assert.equal(errs.length,0,JSON.stringify(errs));console.log("Passed at",width);await page.close()
}}finally{await browser.close()}})().catch(e=>{console.error(e);process.exitCode=1})
