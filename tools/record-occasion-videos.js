// Records the 390x844 walkthrough videos of the occasion templates for the home page (about/<occ>.mp4).
// Run with the site served on :8765; OUT=<dir> node tools/record-occasion-videos.js [occasion]
const {chromium}=require('playwright');
const B='http://localhost:8765/';
async function glide(p,dy,ms){await p.evaluate(([dy,ms])=>new Promise(r=>{const y0=scrollY,t0=performance.now();(function f(t){const k=Math.min(1,(t-t0)/ms),e=k<.5?2*k*k:1-Math.pow(-2*k+2,2)/2;scrollTo(0,y0+dy*e);k<1?requestAnimationFrame(f):r()})(t0)}),[dy,ms])}
async function to(p,sel,ms,off=70){const y=await p.evaluate(([s,off])=>{const e=document.querySelector(s);return e?e.getBoundingClientRect().top-off:0},[sel,off]);await glide(p,y,ms)}
async function scratch(p){const r=await (await p.$('#scratch')).boundingBox();
  await p.mouse.move(r.x+8,r.y+8);await p.mouse.down();
  for(let row=0;row<7;row++){const y=r.y+8+row*(r.height-16)/6;for(let k=0;k<=10;k++){const x=row%2?r.x+r.width-8-k*(r.width-16)/10:r.x+8+k*(r.width-16)/10;await p.mouse.move(x,y,{steps:2})}}
  await p.mouse.up()}
const jobs={
 baby:async p=>{await p.goto(B+'n/baby/');await p.waitForTimeout(2200);await scratch(p);await p.waitForTimeout(2400);
   const g=await p.$('#go');if(g&&await g.isVisible())await g.click();await p.waitForTimeout(2600);
   await to(p,'.band.sage',2600);await p.waitForTimeout(1800);await to(p,'.band.blushb',3000,40);await p.waitForTimeout(1400);await to(p,'.band.visit',2200);await p.waitForTimeout(900)},
 grad:async p=>{await p.goto(B+'n/grad/');await p.waitForTimeout(2200);await p.click('#cover');await p.waitForTimeout(4200);
   await to(p,'#scroll',2600,140);await p.waitForTimeout(2200);await to(p,'.pass',3200,160);await p.waitForTimeout(1400)},
 ramadan:async p=>{await p.goto(B+'n/ramadan/');await p.waitForTimeout(2200);await p.click('#cover');await p.waitForTimeout(4200);
   await to(p,'#mg',2600,20);await p.waitForTimeout(2200);await to(p,'#venue',2600,20);await p.waitForTimeout(1200)},
 corp:async p=>{await p.goto(B+'n/corp/?g='+encodeURIComponent('بو خالد'));await p.waitForTimeout(2200);await p.click('#cover');await p.waitForTimeout(3600);
   await to(p,'main section:nth-of-type(3)',2600,60);await p.waitForTimeout(1800);await to(p,'main section:nth-of-type(4)',2400,60);await p.waitForTimeout(1400)},
 'corp-basic':async p=>{await p.goto(B+'n/corp/');await p.waitForTimeout(2200);await p.click('#cover');await p.waitForTimeout(3600);
   await to(p,'main section:nth-of-type(3)',2600,60);await p.waitForTimeout(1800);await to(p,'main section:nth-of-type(4)',2400,60);await p.waitForTimeout(1400)},
 tarab:async p=>{await p.goto(B+'n/tarab/');await p.waitForTimeout(2200);const r=await (await p.$('#oud')).boundingBox(),y=r.y+r.height*.62;
   for(let s=0;s<2;s++){await p.mouse.move(r.x+r.width*.15,y);await p.mouse.down();for(let k=0;k<=14;k++)await p.mouse.move(r.x+r.width*(.15+.7*k/14),y,{steps:2});await p.mouse.up();await p.waitForTimeout(250)}
   await p.waitForTimeout(3200);await to(p,'.arch',2400,140);await p.waitForTimeout(1200);await to(p,'.art',2400,90);await p.waitForTimeout(1200);await to(p,'.when',2400,160);await p.waitForTimeout(1600);await to(p,'.place',2200,120);await p.waitForTimeout(900)},
 birthday:async p=>{await p.goto(B+'n/birthday/');await p.waitForTimeout(2200);await p.click('#cake');await p.waitForTimeout(3800);
   await to(p,'#party',2400,120);await p.waitForTimeout(700);
   for(const b of await p.$$('#party .pb')){await b.click({force:true});await p.waitForTimeout(800)}
   await p.waitForTimeout(1200);await to(p,'.venue',2200,120);await p.waitForTimeout(900)}};
(async()=>{const b=await chromium.launch();
 for(const [n,fn] of Object.entries(jobs).filter(([n])=>!process.argv[2]||n===process.argv[2])){
  const c=await b.newContext({viewport:{width:390,height:844},recordVideo:{dir:(process.env.OUT||'vid')+'/'+n,size:{width:390,height:844}}});
  const p=await c.newPage();const t0=Date.now();await fn(p);console.log(n,(Date.now()-t0)/1000);await c.close()}
 await b.close()})();
