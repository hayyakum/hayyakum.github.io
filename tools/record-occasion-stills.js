// Takes the service pictures of the occasion templates for the home page cards (about/<occ>-<service>.webp).
// Run with the site served on :8765; OUT=<dir> node tools/record-occasion-stills.js, then turn the PNGs into webp (max 600 wide, q72).
// Each shot is a 390-wide band in the cards' 4:3.4 shape, placed on one part of the template.
const {chromium}=require('playwright');const B='http://localhost:8765/',OUT=process.env.OUT||'st';
const H=Math.round(390*3.4/4);
async function scratch(p){const r=await (await p.$('#scratch')).boundingBox();await p.mouse.move(r.x+8,r.y+8);await p.mouse.down();
  for(let row=0;row<7;row++){const y=r.y+8+row*(r.height-16)/6;for(let k=0;k<=10;k++){const x=row%2?r.x+r.width-8-k*(r.width-16)/10:r.x+8+k*(r.width-16)/10;await p.mouse.move(x,y,{steps:2})}}
  await p.mouse.up();await p.waitForTimeout(2400);const g=await p.$('#go');if(g&&await g.isVisible())await g.click()}
// [service, selector, where]: 'c' centres the band on the element, a number puts the band that many px above its top
const PLAN={
 baby:{open:scratch,shots:[['sig','.band.sage',10],['date','main > section:nth-of-type(3)',10],['rsvp','.band.blushb',10],['place','.band.visit','c']],cover:'#ticket',card:'#hero .nm'},
 grad:{open:p=>p.click('#cover'),shots:[['sig','#scroll',0],['date','#cdd',205],['place','.pass','c'],['rsvp','main section:last-of-type',10]],cover:'#cap',card:'#invite .host',cardAt:88},
 ramadan:{open:p=>p.click('#cover'),shots:[['sig','#mt',250],['date','#cdd',95],['place','#venue','c'],['rsvp','#rsvp',0]],cover:'#lan',card:'#invite',cardAt:10},
 corp:{q:'?g='+encodeURIComponent('بو خالد'),open:p=>p.click('#cover'),shots:[],cover:'#cover',card:'#invite',cardAt:10},
 birthday:{open:p=>p.click('#cake'),pre:async p=>{await band(p,'#party',10);await p.waitForTimeout(900);for(const x of await p.$$('#party .pb')){await x.click({force:true});await p.waitForTimeout(600)}await p.waitForTimeout(1400)},
  shots:[['sig','#party',10],['date','.t.date',12],['place','.venue',10],['rsvp','.rs',10]],cover:'#cake',card:'#invite',cardAt:10}};
async function band(p,sel,at){return p.evaluate(([sel,at,H])=>{const e=document.querySelector(sel);if(!e)return null;const r=e.getBoundingClientRect(),abs=r.top+scrollY;
  const top=at==='c'?abs+r.height/2-H/2:abs-at;scrollTo(0,Math.max(0,top-120));return top-scrollY},[sel,at,H])}
async function shot(p,name,sel,at){const y=await band(p,sel,at);if(y==null){console.log('missing',name,sel);return}await p.waitForTimeout(1600);
  const y2=await band(p,sel,at);await p.screenshot({path:`${OUT}/${name}.png`,clip:{x:0,y:Math.max(0,y2),width:390,height:H}})}
(async()=>{const b=await chromium.launch();const c=await b.newContext({viewport:{width:390,height:844},deviceScaleFactor:2});const p=await c.newPage();
 for(const [o,P] of Object.entries(PLAN).filter(([o])=>!process.argv[2]||o===process.argv[2])){
  await p.goto(B+'n/'+o+'/'+(P.q||''));await p.addStyleTag({content:'#demo{display:none!important}'});await p.waitForTimeout(2600);
  await p.screenshot({path:`${OUT}/${o}-cover.png`});// whole screen: the hero phone and the package demo
  const r=await (await p.$(P.cover)).boundingBox();await p.screenshot({path:`${OUT}/${o}-open.png`,clip:{x:0,y:Math.max(0,r.y+r.height/2-H/2),width:390,height:H}});
  await P.open(p);await p.waitForTimeout(4200);
  // walk down once so every part that appears on scroll has appeared
  await p.evaluate(async()=>{for(let y=0;y<document.body.scrollHeight;y+=250){scrollTo(0,y);await new Promise(r=>setTimeout(r,140))}scrollTo(0,0)});await p.waitForTimeout(900);
  await shot(p,o+'-card',P.card,P.cardAt??'c');
  if(P.pre)await P.pre(p);
  for(const [k,sel,at] of P.shots)await shot(p,o+'-'+k,sel,at)}
 // the follow-up page as each occasion's host would see it; a birth announcement gets wishes instead of replies
 const F={baby:['بشارة حمد · 10 ديسمبر 2026','&w=1'],grad:['تخرج مريم · 6 مايو 2027',''],ramadan:['دعوة إفطار · 12 رمضان 1448','&m=1'],birthday:['عيد ميلاد شما · 13 مارس 2027',''],corp:['افتتاح الفرع الجديد · 2027','&m=1']};
 for(const [o,[t,q]] of Object.entries(F).filter(([o])=>!process.argv[2]||o===process.argv[2])){await p.goto(B+'n/royal-full/follow.html?t='+encodeURIComponent(t)+q);await p.waitForTimeout(1800);await p.screenshot({path:`${OUT}/${o}-follow.png`,clip:{x:0,y:0,width:390,height:700}})}
 await b.close()})();
