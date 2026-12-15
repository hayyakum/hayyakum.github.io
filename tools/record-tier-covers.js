// Full-screen covers of each package's own sample, for the package demo on the home page (about/<name>-cover.webp).
// Run with the site served on :8765; OUT=<dir> node tools/record-tier-covers.js, then convert each png to webp (600 wide, q72).
const {chromium}=require('playwright');
const B='http://localhost:8765/';
const PAGES={'corp':'n/corp/','corp-premium':'n/corp/premium/',
 'baby-custom':'n/baby/custom/','grad-custom':'n/grad/custom/','ramadan-custom':'n/ramadan/custom/','birthday-custom':'n/birthday/custom/','tarab':'n/tarab/','tarab-custom':'n/tarab/custom/'};
(async()=>{const b=await chromium.launch();const c=await b.newContext({viewport:{width:390,height:844},deviceScaleFactor:2});const p=await c.newPage();
 for(const [n,u] of Object.entries(PAGES)){await p.goto(B+u);await p.addStyleTag({content:'#demo{display:none!important}'});await p.waitForTimeout(2600);
  await p.screenshot({path:(process.env.OUT||'.')+'/'+n+'-cover.png'});console.log(n)}
 await b.close()})();
