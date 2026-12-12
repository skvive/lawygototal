'use strict';
const {chromium}=require('playwright');
const assert=require('node:assert/strict');
const fs=require('node:fs');
const base='http://127.0.0.1:8018';
(async()=>{
 const browser=await chromium.launch({headless:true,args:['--no-sandbox']});
 fs.mkdirSync('qa-output/lawsearch',{recursive:true});const results=[];
 try{
  for(const width of [1440,768,390,320]){
   const ctx=await browser.newContext({viewport:{width,height:900}});
   const p=await ctx.newPage();let errors=[];p.on('pageerror',e=>errors.push(String(e)));
   try{
    for(const route of ['', '/lawyers','/check','/booking','/archive','/guides','/partners']){
     const r=await p.goto(base+'/p/lawsearch'+route,{waitUntil:'domcontentloaded'});
     assert.equal(r.status(),200);assert.match(r.headers()['x-robots-tag']||'',/noindex/);
     assert.equal(await p.locator('h1').count(),1);
     const m=await p.evaluate(async()=>{const imgs=[...document.images];for(const i of imgs)i.loading='eager';await Promise.all(imgs.map(i=>i.decode().catch(()=>{})));return {overflow:document.documentElement.scrollWidth>innerWidth+3,broken:imgs.filter(i=>!i.naturalWidth).map(i=>i.src)};});
     assert.equal(m.overflow,false,JSON.stringify(m));assert.deepEqual(m.broken,[]);
     await p.screenshot({path:'qa-output/lawsearch/'+width+'_'+(route.slice(1)||'home')+'.png',fullPage:true});
     results.push({width,route,pass:true});
    }
    await p.goto(base+'/p/lawsearch');await p.locator('#ls-home-q').fill('전세금');await p.locator('#ls-home-search').click();await p.waitForURL('**/topics/lease.html');
    await p.goto(base+'/p/lawsearch/check');await p.locator('#ls-case-type').selectOption('family');await p.locator('#ls-case-run').click();assert.match(await p.locator('#ls-case-result').innerText(),/가족관계/);
    await p.goto(base+'/p/lawsearch/booking');await p.locator('[data-method="전화"]').click();assert.match(await p.locator('#ls-booking-status').innerText(),/실제 예약 아님/);assert.equal(await p.getByRole('button',{name:'예약·결제 미개통'}).isDisabled(),true);
    await p.goto(base+'/p/lawsearch/lawyers');await p.locator('#ls-directory-status').getByText(/미개통/).waitFor();
    assert.deepEqual(errors,[]);results.push({width,interactions:true});
   }finally{await ctx.close();}
  }
 }finally{fs.writeFileSync('qa-output/lawsearch/results.json',JSON.stringify(results,null,2));await browser.close();}
 console.log('LAWSEARCH browser QA PASS',results.length);
})().catch(e=>{console.error(e);process.exitCode=1});
