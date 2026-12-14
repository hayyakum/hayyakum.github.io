const {chromium}=require('playwright');const B='http://localhost:8765/';
const SIG={baby:'#baby',grad:'#diploma',ramadan:'#mg',birthday:'#party'};
const OPEN={baby:async p=>{const r=await (await p.$('#scratch')).boundingBox();await p.mouse.move(r.x+8,r.y+8);await p.mouse.down();for(let row=0;row<7;row++){const y=r.y+8+row*(r.height-16)/6;for(let k=0;k<=10;k++){const x=row%2?r.x+r.width-8-k*(r.width-16)/10:r.x+8+k*(r.width-16)/10;await p.mouse.move(x,y,{steps:2})}}await p.mouse.up();await p.waitForTimeout(2600);await p.click('#go')},
 grad:p=>p.click('#cover'),ramadan:p=>p.click('#cover'),birthday:p=>p.click('#cake')};
(async()=>{const b=await chromium.launch();const c=await b.newContext({viewport:{width:390,height:844},deviceScaleFactor:2});const p=await c.newPage();
for(const o of Object.keys(SIG)){await p.goto(B+'n/'+o+'/');await p.waitForTimeout(2500);await p.screenshot({path:`st2/${o}-cover.png`});
 await OPEN[o](p);await p.waitForTimeout(4200);await p.screenshot({path:`st2/${o}-card.png`});
 if(o==='birthday'){const s=await p.$('#party');await s.scrollIntoViewIfNeeded();await p.waitForTimeout(1200);for(const x of await p.$$('#party .pb')){await x.click({force:true});await p.waitForTimeout(500)}await p.waitForTimeout(1200)}
 for(const [k,sel] of [['sig',SIG[o]],['date','#date'],['place','#place'],['rsvp','#rsvp']]){const e=await p.$(sel);await e.scrollIntoViewIfNeeded();await p.waitForTimeout(1500);await e.screenshot({path:`st2/${o}-${k}.png`})}}
await b.close()})();
