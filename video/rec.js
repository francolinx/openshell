const {chromium}=require('playwright');
(async()=>{
  const b=await chromium.launch();
  const ctx=await b.newContext({viewport:{width:1280,height:720},recordVideo:{dir:'/home/user/column/video/raw',size:{width:1280,height:720}},deviceScaleFactor:1});
  const p=await ctx.newPage();
  const errs=[]; p.on('pageerror',e=>errs.push(e.message));
  await p.goto('file:///home/user/column/video/clip.built.html');
  await p.waitForFunction(()=>document.title==='DONE',{timeout:120000});
  await p.waitForTimeout(500);
  console.log('errors',errs.slice(0,3));
  await ctx.close(); await b.close();
})().catch(e=>{console.error(e.message);process.exit(1)});
