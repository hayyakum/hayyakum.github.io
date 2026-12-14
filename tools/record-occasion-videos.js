const {chromium}=require('playwright');
const B='http://localhost:8765/';
async function glide(p,dy,ms){await p.evaluate(([dy,ms])=>new Promise(r=>{const y0=scrollY,t0=performance.now();(function f(t){const k=Math.min(1,(t-t0)/ms),e=k<.5?2*k*k:1-Math.pow(-2*k+2,2)/2;scrollTo(0,y0+dy*e);k<1?requestAnimationFrame(f):r()})(t0)}),[dy,ms])}
async function to(p,sel,ms){const y=await p.evaluate(s=>{const e=document.querySelector(s);return e?e.getBoundingClientRect().top-70:0},sel);await glide(p,y,ms)}
const jobs={
 baby:async p=>{await p.goto(B+'n/baby/');await p.waitForTimeout(2600);const r=await (await p.$('#scratch')).boundingBox();
   await p.mouse.move(r.x+8,r.y+8);await p.mouse.down();
   for(let row=0;row<7;row++){const y=r.y+8+row*(r.height-16)/6;for(let k=0;k<=10;k++){const x=row%2?r.x+r.width-8-k*(r.width-16)/10:r.x+8+k*(r.width-16)/10;await p.mouse.move(x,y,{steps:2});}}
   await p.mouse.up();await p.waitForTimeout(2600);await p.click('#go');await p.waitForTimeout(2500);await to(p,'#baby',2500);await p.waitForTimeout(1200);await to(p,'#rsvp',3500);await p.waitForTimeout(1000)},
 grad:async p=>{await p.goto(B+'n/grad/');await p.waitForTimeout(2600);await p.click('#cover');await p.waitForTimeout(4000);await to(p,'#diploma',2500);await p.waitForTimeout(2000);await to(p,'#place',3500);await p.waitForTimeout(1000)},
 ramadan:async p=>{await p.goto(B+'n/ramadan/');await p.waitForTimeout(2600);await p.click('#cover');await p.waitForTimeout(4000);await to(p,'#mg',2500);await p.waitForTimeout(2000);await to(p,'#place',3000);await p.waitForTimeout(1000)},
 birthday:async p=>{await p.goto(B+'n/birthday/');await p.waitForTimeout(2600);await p.click('#cake');await p.waitForTimeout(3500);await to(p,'#party',2000);await p.waitForTimeout(600);
   for(const b of await p.$$('#party .pb')){await b.click({force:true});await p.waitForTimeout(700)}
   await p.waitForTimeout(1200);await to(p,'#place',2500);await p.waitForTimeout(800)}};
(async()=>{const b=await chromium.launch();
 for(const [n,fn] of Object.entries(jobs).filter(([n])=>!process.argv[2]||n===process.argv[2])){
  const c=await b.newContext({viewport:{width:390,height:844},recordVideo:{dir:(process.env.OUT||'vid')+'/'+n,size:{width:390,height:844}}});
  const p=await c.newPage();const t0=Date.now();await fn(p);console.log(n,(Date.now()-t0)/1000);await c.close()}
 await b.close()})();
