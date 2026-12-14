const {chromium}=require('playwright');
const B='http://localhost:8765/';
async function glide(p,dy,ms){await p.evaluate(([dy,ms])=>new Promise(r=>{const y0=scrollY,t0=performance.now();(function f(t){const k=Math.min(1,(t-t0)/ms),e=k<.5?2*k*k:1-Math.pow(-2*k+2,2)/2;scrollTo(0,y0+dy*e);k<1?requestAnimationFrame(f):r()})(t0)}),[dy,ms])}
async function scrollTo(p,sel,ms){const y=await p.evaluate(s=>{const e=document.querySelector(s);return e.getBoundingClientRect().top-80},sel);await glide(p,y,ms)}
(async()=>{const b=await chromium.launch();
 const jobs={
  ready:async p=>{await p.goto(B+'n/royal/');await p.waitForTimeout(2600);await p.mouse.click(195,515);await p.waitForTimeout(3200);await glide(p,1500,4500);await p.waitForTimeout(800);await scrollTo(p,'#place',3000);await p.waitForTimeout(1500)},
  custom:async p=>{await p.goto(B+'n/custom/');await p.waitForTimeout(3000);await p.mouse.click(195,515);await p.waitForTimeout(3600);await glide(p,1200,4000);await p.waitForTimeout(1200)},
  royal:async p=>{await p.goto(B+'n/guest/');await p.waitForTimeout(3200);await p.mouse.click(195,515);await p.waitForTimeout(2600);await scrollTo(p,'#rsvp',4500);await p.waitForTimeout(500);
    await p.click('#nm');await p.keyboard.type('بو خالد',{delay:120});await p.waitForTimeout(400);await p.selectOption('#cnt','3');await p.waitForTimeout(400);
    await p.click('#f button[type=submit]');await glide(p,140,500);await p.waitForTimeout(1600);await p.goto(B+'n/royal-full/follow.html');await p.waitForTimeout(1600);await glide(p,500,2000);await p.waitForTimeout(1200)}};
 for(const [n,fn] of Object.entries(jobs).filter(([n])=>!process.argv[2]||n===process.argv[2])){
  const c=await b.newContext({viewport:{width:390,height:844},recordVideo:{dir:'vid/'+n,size:{width:390,height:844}}});
  const p=await c.newPage();const t0=Date.now();await fn(p);console.log(n,(Date.now()-t0)/1000);await c.close()}
 await b.close()})();
