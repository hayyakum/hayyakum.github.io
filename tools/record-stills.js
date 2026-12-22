const {chromium}=require('playwright');const B='http://localhost:8765/';
(async()=>{const b=await chromium.launch();const c=await b.newContext({viewport:{width:390,height:844},deviceScaleFactor:2});const p=await c.newPage();await p.addInitScript(()=>{const h=()=>{const s=document.createElement('style');s.textContent='#demo{display:none!important}';document.head.append(s)};document.addEventListener('DOMContentLoaded',h)});
for(const col of ['royal','olive','rose','sky','night']){await p.goto(B+'n/'+col+'/');await p.waitForTimeout(2200);await p.screenshot({path:`st/c-${col}.png`})}
await p.goto(B+'n/royal/');await p.waitForTimeout(2200);await p.screenshot({path:'st/env.png',clip:{x:0,y:330,width:390,height:310}});
await p.mouse.click(195,515);await p.waitForTimeout(3500);await p.screenshot({path:'st/card.png'});
for(const s of ['#date','#program','#place']){const e=await p.$(s);await e.scrollIntoViewIfNeeded();await p.waitForTimeout(1500);await e.screenshot({path:`st/${s.slice(1)}.png`})}
await p.goto(B+'n/custom/');await p.waitForTimeout(2500);await p.screenshot({path:'st/seal.png',clip:{x:115,y:435,width:160,height:160}});
await p.goto(B+'n/guest/');await p.waitForTimeout(2500);await p.screenshot({path:'st/guest.png',clip:{x:0,y:0,width:390,height:330}});
await p.mouse.click(195,515);await p.waitForTimeout(3000);const r=await p.$('#rsvp');await r.scrollIntoViewIfNeeded();await p.waitForTimeout(1500);await r.screenshot({path:'st/rsvp.png'});
await p.goto(B+'n/royal-full/follow.html');await p.waitForTimeout(2000);await p.screenshot({path:'st/follow.png',clip:{x:0,y:0,width:390,height:700}});
await b.close()})();
