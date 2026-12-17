/* LAWYGO website delivery QA: 13 public routes x 4 responsive viewports.
 * Runs only against localhost. Mocks API for interaction checks; no production data writes.
 */
const { chromium } = require('playwright');
const fs = require('node:fs');
const path = require('node:path');
const BASE = process.env.QA_BASE_URL || 'http://127.0.0.1:8018';
const OUT = process.env.QA_OUT_DIR || 'qa-output';
const ROUTES = ['/', '/journal', '/p/wiki', '/p/note', '/pro', '/p/pan', '/channel',
  '/pricing', '/partnership', '/payment', '/dashboard', '/strategy', '/p/channel'];
const SCREENS = [
 {name:'desktop',width:1440,height:900},
 {name:'tablet',width:768,height:1024},
 {name:'mobile',width:390,height:844},
 {name:'mobile-small',width:360,height:780}
];
const slug = route => route === '/' ? 'home' : route.replace(/^\/|\/$/g,'').replace(/\//g,'-');
const tasks = [];
(async()=>{
 fs.mkdirSync(path.join(OUT,'screens'),{recursive:true});
 const browser=await chromium.launch({headless:true,args:['--no-sandbox']});
 const results=[];
 for(const screen of SCREENS){
  const context=await browser.newContext({viewport:{width:screen.width,height:screen.height},
   isMobile:screen.name.startsWith('mobile'),hasTouch:screen.name.startsWith('mobile')});
  for(const route of ROUTES){
   const page=await context.newPage(),pageErrors=[];
   page.on('pageerror',error=>pageErrors.push(String(error.message).slice(0,180)));
   let http=0,error='',metrics={};
   try{
    const res=await page.goto(BASE+route,{waitUntil:'domcontentloaded',timeout:25000});
    http=res?.status()||0;
    await page.waitForTimeout(450);
    metrics=await page.evaluate(()=>{
     const w=window.innerWidth;
     const header=document.querySelector('.lp8-portal-top');
     const img=[...document.images].filter(x=>{
      try{const u=new URL(x.currentSrc||x.src);const r=x.getBoundingClientRect();
       return u.origin===location.origin&&r.top<innerHeight+150&&r.bottom>-150&&x.loading!=='lazy';
      }catch{return false;}
     });
     return {
      title:document.title,
      main:!!document.querySelector('main,[role="main"]'),
      headerVisible:!!header&&getComputedStyle(header).display!=='none',
      moduleCount:document.querySelectorAll('.lp8-module').length,
      overflow:document.documentElement.scrollWidth>w+3,
      documentWidth:document.documentElement.scrollWidth,
      brokenImages:img.filter(x=>x.complete&&!x.naturalWidth).map(x=>x.getAttribute('src')),
      journalEditorial:!!document.querySelector('.front-grid #journal-lead'),
      wikiTextIndex:!!document.querySelector('body.wiki-reference-v12 .wref-searchbox'),
      noteComposer:!!document.getElementById('lnw-chat-form'),
      panKorean:!!document.querySelector('body.pan-hub-page .pan-us-disclaimer'),
      proKorean:!!document.querySelector('.pro-ko-guide'),
      repeatedHomeNav:!!document.querySelector('.v7-fastbar,.v7-products')
     };
    });
    await page.screenshot({path:path.join(OUT,'screens',screen.name+'_'+slug(route)+'.jpg'),
      type:'jpeg',quality:68,fullPage:true,animations:'disabled',timeout:25000});
   }catch(e){error=String(e).slice(0,250);}
   results.push({screen:screen.name,route,http,error,pageErrors,...metrics});
   console.log(screen.name,route,http,error||metrics.overflow?'CHECK':'PASS');
   await page.close();
  }
  await context.close();
 }
 // Dedicated mocked interactions: real DOM and event handlers; no production writes.
 const testContext=await browser.newContext({viewport:{width:390,height:844},isMobile:true,hasTouch:true});
 const page=await testContext.newPage();
 const check=(name,pass,details)=>tasks.push({name,pass:!!pass,...(details?{details}: {})});
 try{
  await page.route('**/api/journal/feed',r=>r.fulfill({json:{editorial:[],kr:[],us:[]}}));
  const feed=[1,2].map((i)=>({id:'qa-news-'+i,content_type:'newswire',title:'한국 지식재산 정책 개정 '+i,summary:'테스트 전용 공개 기사',source:'QA',published:'2026-11-'+(20+i),url:'https://www.newswire.co.kr/newsRead.php?no=qa'+i,thumb_url:'https://www.newswire.co.kr/thumb/qa'+i+'.png'}));
  await page.route('https://www.newswire.co.kr/thumb/qa*.png',r=>r.fulfill({path:path.resolve('static/brand/icon-32.png'),contentType:'image/png'}));
  await page.route('**/api/pan/content?**',r=>r.fulfill({json:{items:feed}}));
  await page.goto(BASE+'/journal',{waitUntil:'domcontentloaded'});
  await page.locator('#journal-front-left .side-story').first().waitFor({timeout:12000});
  check('journal-newspaper-layout',await page.locator('.front-grid,#journal-lead,#journal-front-left,#journal-right').count()===4);
  const story=page.locator('#journal-front-left .side-story').first();
  check('journal-live-feed-restored',(await story.textContent()).includes('한국 지식재산 정책 개정'));
  check('journal-source-link-safe',(await story.getAttribute('href')).startsWith('https://www.newswire.co.kr/')&&(await story.getAttribute('rel')).includes('noopener'));
  await page.unroute('**/api/pan/content?**');
  await page.route('**/api/pan/content?**',r=>r.fulfill({json:{items:[]}}));
  await page.reload({waitUntil:'domcontentloaded'});
  await page.locator('#journal-lead .lyd-feed-empty').waitFor();
  check('journal-truthful-empty',await page.locator('#journal-lead .lyd-feed-empty').isVisible());
  check('journal-newsletter-preserved',await page.locator('#newsletterSignupJournal').count()===1);
  await page.unroute('**/api/pan/content?**');
  await page.unroute('**/api/journal/feed');
 }catch(e){check('journal-restoration-smoke',false,String(e).slice(0,250))}
 try{
  await page.route('**/api/posts?product=wiki&limit=12',route=>route.fulfill({status:200,contentType:'application/json',
   body:JSON.stringify({total:1,items:[{id:'qa-law',kind:'encyclopedia',title:'임대차 법률 용어',summary:'민법 계약',source:'공개 위키',updated_at:'2026-11-21'}]})}));
  await page.route('**/api/wiki/search?**',route=>route.fulfill({status:200,contentType:'application/json',
   body:JSON.stringify({items:[{id:'qa-law',kind:'encyclopedia',title:'임대차 법률 용어',summary:'민법 계약',source:'공개 위키'}]})}));
  await page.route('**/api/posts/qa-law',route=>route.fulfill({status:200,contentType:'application/json',
   body:JSON.stringify({id:'qa-law',kind:'encyclopedia',title:'임대차 법률 용어',summary:'민법 임대차',body:'임대차 자료 본문',source:'공개 위키'})}));
  await page.goto(BASE+'/p/wiki',{waitUntil:'domcontentloaded'});
  await page.locator('#wikiLatestList .wresult').first().waitFor({timeout:11000});
  check('wiki-text-first-layout',await page.locator('.wref-searchbox,.wref-topic-index').count()===2);
  check('wiki-real-public-index',(await page.locator('#wikiLatestList').textContent()).includes('임대차 법률 용어'));
  await page.locator('#wikiHomeQuery').fill('임대차');
  await page.locator('#wiki-home-search button[type="submit"]').click();
  await page.locator('#wikiResults .wresult').first().waitFor({timeout:11000});
  check('wiki-search-still-functional',await page.locator('#view-search').isVisible());
  await page.locator('#wikiResults .wresult').first().click();
  await page.locator('#wikiArticleTitle').filter({hasText:'임대차 법률 용어'}).waitFor({timeout:11000});
  check('wiki-article-reader-preserved',(await page.locator('#wikiArticleBody').textContent()).includes('임대차 자료 본문'));
  check('wiki-source-section-preserved',await page.locator('#wikiArticleSourceLabel').count()===1);
 }catch(e){check('wiki-reference-qa',false,String(e).slice(0,260))}
 try{
  await page.route('**/api/pan/content?**',route=>route.fulfill({status:200,contentType:'application/json',
   body:JSON.stringify({items:[{id:'qa-us-law',content_type:'us_legal',title:'U.S. Workplace Act',
    title_ko:'미국 근로자 보호 법률',title_original:'U.S. Workplace Act',summary:'Original summary',
    summary_ko:'한국어 편집 핵심 요약',translation_status:'editorial',source:'Law Firm',url:'https://example.com/law',
    published:'2026-11-21'}]})}));
  await page.goto(BASE+'/p/pan',{waitUntil:'domcontentloaded'});
  const card=page.locator('#pan-us-post-cards .pan-us-card').first();
  await card.waitFor({timeout:14000});
  check('pan-korean-editorial-title',(await card.textContent()).includes('미국 근로자 보호 법률'));
  check('pan-korean-navigation',(await page.locator('.pan-side-nav').first().textContent()).includes('법률 콘텐츠 홈'));
  check('pan-korean-hero',await page.locator('.pan-video-hero h1').innerText()==='법률 영상·전문가 콘텐츠');
  await card.click();
  const detail=page.locator('#pan-post-detail');
  check('pan-source-translation-action',await detail.locator('a.pan-auto-translation-link').count()===1);
  check('pan-original-en-retained',(await detail.textContent()).includes('U.S. Workplace Act'));
  await page.unroute('**/api/pan/content?**');
 }catch(e){check('pan-korean-source-interaction',false,String(e).slice(0,250))}
 try{
  await page.goto(BASE+'/pro',{waitUntil:'domcontentloaded'});
  check('pro-korean-feature-guide',await page.locator('.pro-ko-guide-grid>div').count()===3);
  check('pro-official-product-link',(await page.locator('a.pro-launch').getAttribute('href')).startsWith('https://lawygo.com'));
 }catch(e){check('pro-korean-guide',false,String(e).slice(0,250))}
 try{
  await page.goto(BASE+'/p/note',{waitUntil:'domcontentloaded'});
  check('note-intact-composer',await page.locator('#lnw-chat-form').count()===1);
  check('note-decorative-mark-removed',await page.locator('.lawygo-ai-icon,.lawygo-ai-brand-mark').count()===0);
  check('note-korean-text-heading',(await page.locator('#lnw-chat-welcome h1').innerText()).includes('법률자료 검색과 문서 정리'));
  check('note-visible-korean-send',(await page.locator('#lnw-chat-send').innerText()).trim()==='실행');
  check('note-editor-order',await page.evaluate(()=>document.getElementById('note-chat-workspace').compareDocumentPosition(document.getElementById('note-editor')) & Node.DOCUMENT_POSITION_FOLLOWING));
  await page.locator('[data-lnw-example]').first().click();
  check('note-quick-prompt-fills',((await page.locator('#lnw-chat-input').inputValue()).includes('개인정보')));
  await page.locator('[data-note-template="case"]').click();
  check('note-case-template-action',(await page.locator('#noteDraftTitle').inputValue())==='사건 검토 메모');
 }catch(e){check('note-smoke',false,String(e).slice(0,250))}
 
 for(const width of [1440,768,390,320]){const ctx=await browser.newContext({viewport:{width,height:900}});const b=await ctx.newPage();try{for(const route of ['/','/static/b2c/topics/index.html','/static/b2c/topics/lease.html','/static/b2c/tools.html']){const res=await b.goto(BASE+route,{waitUntil:'domcontentloaded'});await b.locator('.lg-b2c').first().waitFor();const m=await b.evaluate(async()=>{const imgs=[...document.querySelectorAll('.lg-b2c img')];for(const i of imgs)i.loading='eager';await Promise.all(imgs.map(i=>i.decode().catch(()=>{})));return {overflow:document.documentElement.scrollWidth>innerWidth+3,broken:imgs.filter(i=>!i.naturalWidth).map(i=>i.src)}});check('b2c-'+width+'-'+route,res.status()===200&&!m.overflow&&!m.broken.length,m);await b.screenshot({path:path.join(OUT,'screens','b2c_'+width+'_'+slug(route)+'.jpg'),type:'jpeg',quality:72,fullPage:true});}await b.goto(BASE+'/static/b2c/topics/index.html?q='+encodeURIComponent('보증금'));check('b2c-search-'+width,await b.locator('[data-topic]:visible').count()===1);await b.goto(BASE+'/static/b2c/tools.html');for(const [k,n] of [["interest",250000],["balance",4000000],["cost",170000],["share",5000000],["installment",500000],["difference",10],["deposit",39500000],["rent",6000000],["wages",5000000],["hours",300000],["refund",400000],["damages",1500000],["netassets",250000000],["support",7200000],["contract",10000000],["arrears",500000],["budget",800000],["recovery",30],["overtime",180000],["average_wage",100000],["severance_scenario",6000000],["fee_rate",50000],["vat_scenario",1100000],["compensation_share",8000000],["installment_interest",1100000],["rent_increase",1050000],["escrow_difference",770000],["deposit_ratio",70],["daily_cost",1000000],["remaining_debt",4300000]]){const box=b.locator('[data-calc="'+k+'"]');await box.locator('button').click();const o=await box.locator('output').innerText();check('b2c-calc-'+width+'-'+k,Number(o.replace(/[,원%]/g,''))===n,o);}await b.locator('[data-calc="installment"] [data-field="n"]').fill('0');await b.locator('[data-calc="installment"] button').click();check('b2c-invalid-'+width,(await b.locator('[data-calc="installment"] output').innerText()).includes('입력값'));}catch(e){check('b2c-smoke-'+width,false,String(e).slice(0,350))}await ctx.close();}
await testContext.close();await browser.close();
 const critical=results.filter(r=>r.error||r.http!==200||r.pageErrors.length||r.overflow||r.brokenImages?.length||
  !r.main||!r.headerVisible||r.moduleCount!==5||
  (r.route==='/journal'&&!r.journalEditorial)||
  (r.route==='/p/wiki'&&!r.wikiTextIndex)||
  (r.route==='/p/note'&&!r.noteComposer)||
  (r.route==='/pro'&&!r.proKorean)||
  (r.route==='/p/pan'&&!r.panKorean)||
  (r.route==='/'&&r.repeatedHomeNav));
 const report={at:new Date().toISOString(),base:BASE,total:results.length,critical:critical.length,results,tasks};
 fs.writeFileSync(path.join(OUT,'result.json'),JSON.stringify(report,null,2));
 console.log('RESULT',JSON.stringify({screenshots:results.length,critical:critical.map(r=>({route:r.route,screen:r.screen,http:r.http,error:r.error,
    overflow:r.overflow,width:r.documentWidth,js:r.pageErrors,broken:r.brokenImages})),tasks}));
 if(critical.length||tasks.some(t=>!t.pass))process.exitCode=1;
})().catch(error=>{console.error(error);process.exitCode=1});
