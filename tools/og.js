// صورة معاينة الواتساب (og:image) لأي دعوة أو صفحة في الموقع.
// الاستعمال (من جذر المستودع):
//   node tools/og.js rashid-rawaa                       ← دعوة وحدة
//   node tools/og.js n/royal n/baby --desc "نص"         ← أكثر من صفحة
//   node tools/og.js --all                              ← كل الصفحات اللي فيها index.html
// خيارات: --skip a,b (مع --all) --title "..." --desc "..." --url "مسار?g=..." (يفتح الصفحة بباراميتر معين للتصوير)
// يسوي: <مجلد>/og.jpg (1200×630) + يحط وسوم og/twitter في <مجلد>/index.html بين <!--og--> و <!--/og-->.
// الوصف لو ما انعطى: من invite.ics (اليوم والتاريخ والوقت بتوقيت الإمارات والمكان)، وإلا من meta description.
// كل شي محلي بـ Playwright، بدون أي خدمة مدفوعة.
const fs = require('fs'), path = require('path'), http = require('http'), crypto = require('crypto');
let pw; try { pw = require('playwright'); } catch { pw = require('/opt/node-tools/node_modules/playwright'); }

const ROOT = path.resolve(__dirname, '..');
const DOMAIN = 'https://' + (fs.existsSync(path.join(ROOT, 'CNAME')) ? fs.readFileSync(path.join(ROOT, 'CNAME'), 'utf8').trim() : 'hayyakum.net');

// ---------- args ----------
const argv = process.argv.slice(2), opt = {}, dirs = [];
for (let i = 0; i < argv.length; i++) {
  const a = argv[i];
  if (a === '--all') opt.all = true;
  else if (a.startsWith('--')) opt[a.slice(2)] = argv[++i];
  else dirs.push(a.replace(/^\.?\/*/, '').replace(/\/+$/, '').replace(/\/index\.html$/, ''));
}
if (opt.all) {
  const walk = d => fs.readdirSync(path.join(ROOT, d), { withFileTypes: true }).flatMap(e => {
    if (!e.isDirectory() || e.name.startsWith('.') || ['tools', 'about', 'node_modules'].includes(e.name)) return [];
    const sub = d ? d + '/' + e.name : e.name;
    return (fs.existsSync(path.join(ROOT, sub, 'index.html')) ? [sub] : []).concat(walk(sub));
  });
  const skip = (opt.skip || '').split(',').filter(Boolean).map(d => d === '.' ? '' : d); // . = الصفحة الرئيسية
  dirs.push(...['', ...walk('')].filter(d => !skip.includes(d)));
}
if (!dirs.length) { console.error('اكتب اسم مجلد الدعوة، مثال: node tools/og.js rashid-rawaa'); process.exit(1); }

// ---------- helpers ----------
const esc = s => String(s).replace(/&/g, '&amp;').replace(/"/g, '&quot;').replace(/</g, '&lt;').replace(/>/g, '&gt;');
const unesc = s => String(s).replace(/&quot;/g, '"').replace(/&lt;/g, '<').replace(/&gt;/g, '>').replace(/&amp;/g, '&');
const meta = (h, n) => { const m = h.match(new RegExp('<meta[^>]+(?:name|property)="' + n + '"[^>]*content="([^"]*)"', 'i')); return m ? unesc(m[1]) : ''; };
const DAYS = ['الأحد', 'الإثنين', 'الثلاثاء', 'الأربعاء', 'الخميس', 'الجمعة', 'السبت'];
const MONTHS = ['يناير', 'فبراير', 'مارس', 'أبريل', 'مايو', 'يونيو', 'يوليو', 'أغسطس', 'سبتمبر', 'أكتوبر', 'نوفمبر', 'ديسمبر'];
function fromIcs(dir) {
  const f = path.join(ROOT, dir, 'invite.ics'); if (!fs.existsSync(f)) return null;
  const t = fs.readFileSync(f, 'utf8').replace(/\r?\n[ \t]/g, '');
  const ds = (t.match(/^DTSTART[^:]*:(\d{8}T\d{6})(Z?)/m) || []);
  const loc = ((t.match(/^LOCATION:(.*)$/m) || [])[1] || '').replace(/\\,/g, '\u0001').replace(/\\(.)/g, '$1').trim();
  const sum = ((t.match(/^SUMMARY:(.*)$/m) || [])[1] || '').replace(/\\(.)/g, '$1').trim();
  const loc2 = loc.replace(/\u0001/g, /[\u0600-\u06FF]/.test(loc) ? '،' : ',');
  if (!ds[1]) return null;
  const [, Y, M, D, h, mi] = ds[1].match(/(\d{4})(\d\d)(\d\d)T(\d\d)(\d\d)/);
  let d = new Date(Date.UTC(+Y, M - 1, +D, +h, +mi));
  if (ds[2] === 'Z') d = new Date(d.getTime() + 4 * 3600e3); // بتوقيت الإمارات
  const H = d.getUTCHours(), m = d.getUTCMinutes();
  const time = ((H % 12) || 12) + ':' + String(m).padStart(2, '0') + ' ' + (H < 12 ? 'صباحاً' : 'مساءً');
  const date = DAYS[d.getUTCDay()] + ' ' + d.getUTCDate() + ' ' + MONTHS[d.getUTCMonth()] + ' ' + d.getUTCFullYear();
  return { date, time, loc: loc2, sum };
}

// ---------- tiny static server ----------
const TYPES = { '.html': 'text/html; charset=utf-8', '.js': 'text/javascript', '.css': 'text/css', '.jpg': 'image/jpeg', '.jpeg': 'image/jpeg', '.png': 'image/png', '.webp': 'image/webp', '.svg': 'image/svg+xml', '.mp3': 'audio/mpeg', '.mp4': 'video/mp4', '.json': 'application/json', '.ics': 'text/calendar', '.woff2': 'font/woff2' };
function serve() {
  return new Promise(res => {
    const s = http.createServer((q, r) => {
      let p = decodeURIComponent(q.url.split('?')[0]); if (p.endsWith('/')) p += 'index.html';
      const f = path.join(ROOT, p);
      if (!f.startsWith(ROOT) || !fs.existsSync(f) || fs.statSync(f).isDirectory()) { r.writeHead(404); return r.end(); }
      r.writeHead(200, { 'content-type': TYPES[path.extname(f).toLowerCase()] || 'application/octet-stream' }); fs.createReadStream(f).pipe(r);
    }).listen(0, () => res(s));
  });
}

// ---------- the preview card ----------
function cardHtml(shot, title, lines, light, top, bot) {
  const fg = light ? '#2b2217' : '#fbf3e2', sub = light ? 'rgba(43,34,23,.78)' : 'rgba(251,243,226,.86)';
  const veil = light ? 'rgba(255,250,240,.55)' : 'rgba(10,8,6,.55)';
  return `<!doctype html><html dir="rtl"><head><meta charset="utf-8">
<link href="https://fonts.googleapis.com/css2?family=Reem+Kufi:wght@600;700&family=IBM+Plex+Sans+Arabic:wght@500;600&display=block" rel="stylesheet">
<style>*{margin:0;box-sizing:border-box}html,body{width:1200px;height:630px;overflow:hidden}
body{position:relative;font-family:"IBM Plex Sans Arabic",sans-serif;color:${fg}}
.base{position:absolute;inset:0;background:linear-gradient(160deg,${top},${bot})}.bg{position:absolute;inset:-80px;background:url(${shot}) center top/100% auto;filter:blur(40px) saturate(1.1);opacity:.45}
.veil{position:absolute;inset:0;background:linear-gradient(90deg,${veil} 0%,${veil.replace('.55', '.25')} 55%,${veil.replace('.55', '.1')} 100%)}
.frame{position:absolute;inset:14px;border:1px solid ${light ? 'rgba(120,90,40,.28)' : 'rgba(230,200,140,.28)'};border-radius:6px}
.phone{position:absolute;left:330px;top:28px;width:266px;height:574px;border-radius:30px;overflow:hidden;
 box-shadow:0 26px 60px rgba(0,0,0,.45),0 0 0 6px rgba(255,255,255,.14);background:url(${shot}) center top/cover}
.txt{position:absolute;right:70px;left:650px;top:0;bottom:0;display:flex;flex-direction:column;justify-content:center;gap:18px;text-align:right}
h1{font-family:"Reem Kufi",sans-serif;font-weight:700;font-size:${title.length > 26 ? 40 : title.length > 16 ? 48 : 58}px;line-height:1.25}
p{font-size:25px;line-height:1.5;color:${sub};font-weight:500}
.brand{position:absolute;left:44px;bottom:30px;display:flex;gap:12px;align-items:baseline;font:600 22px "Reem Kufi";color:${sub}}.brand bdi{font:500 17px "IBM Plex Sans Arabic";letter-spacing:.6px;opacity:.85}
</style></head><body><div class="base"></div><div class="bg"></div><div class="veil"></div><div class="frame"></div>
<div class="phone"></div><div class="txt"><h1>${esc(title)}</h1>${lines.filter(Boolean).map(l => `<p>${esc(l)}</p>`).join('')}</div>
<div class="brand"><span>حيّاكم</span> <bdi>hayyakum.net</bdi></div></body></html>`;
}

function setTags(html, tags) {
  html = html.replace(/\n?<!--og-->[\s\S]*?<!--\/og-->/, '');
  html = html.replace(/\n?<meta[^>]+(?:property="og:[^"]*"|name="twitter:[^"]*")[^>]*>/g, '');
  const block = '\n<!--og-->\n' + tags + '\n<!--/og-->';
  const anchor = html.match(/<meta name="description"[^>]*>/) || html.match(/<\/title>/);
  return anchor ? html.replace(anchor[0], anchor[0] + block) : html.replace('</head>', block + '\n</head>');
}

(async () => {
  const srv = await serve(), port = srv.address().port;
  const b = await pw.chromium.launch();
  for (const dir of dirs) {
    const file = path.join(ROOT, dir, 'index.html');
    if (!fs.existsSync(file)) { console.error('ما لقيت', file); continue; }
    let html = fs.readFileSync(file, 'utf8');
    const ics = fromIcs(dir);
    const title = opt.title || (html.match(/<title>([^<]*)<\/title>/) || [, ''])[1].trim() || (ics && ics.sum) || 'حيّاكم';
    const desc = opt.desc ? opt.desc.replace(/\s*\|\s*/g, ' · ') : (ics ? [ics.date + ' · ' + ics.time, ics.loc].filter(Boolean).join(' · ') : meta(html, 'description'));
    const lines = opt.desc ? opt.desc.split(/\s*\|\s*/) : ics ? [ics.date + ' · ' + ics.time, ics.loc] : [desc];

    // 1) صورة الغلاف كما يشوفها الضيف على التلفون
    const p = await b.newPage({ viewport: { width: 390, height: 844 }, deviceScaleFactor: 2 });
    await p.goto(`http://localhost:${port}/${dir ? dir + '/' : ''}${opt.url || ''}`, { waitUntil: 'networkidle' }).catch(() => {});
    await p.evaluate(() => document.fonts && document.fonts.ready).catch(() => {});
    await p.waitForTimeout(1800);
    const buf = await p.screenshot({ type: 'jpeg', quality: 88 });
    // فاتح ولا غامق؟ (لون النص فوق الخلفية)
    const light = await p.evaluate(() => {
      const c = getComputedStyle(document.body).backgroundColor.match(/\d+/g) || [255, 255, 255];
      return (0.299 * c[0] + 0.587 * c[1] + 0.114 * c[2]) > 150 && (c[3] === undefined || +c[3] > 0);
    }).catch(() => false);
    await p.close();
    const [lum, top, bot] = await (async () => { // سطوع الصورة ولون أعلاها وأسفلها
      const q = await b.newPage();
      const v = await q.evaluate(async src => { const i = new Image(); i.src = src; await i.decode(); const c = document.createElement('canvas'); c.width = 40; c.height = 80; const x = c.getContext('2d'); x.drawImage(i, 0, 0, 40, 80); const d = x.getImageData(0, 0, 40, 80).data;
        const avg = (y0, y1) => { let r = 0, g = 0, bl = 0, n = 0; for (let y = y0; y < y1; y++) for (let k = 0; k < 40; k++) { const o = (y * 40 + k) * 4; r += d[o]; g += d[o + 1]; bl += d[o + 2]; n++; } return [r / n, g / n, bl / n].map(Math.round); };
        let s = 0; for (let k = 0; k < d.length; k += 4) s += 0.299 * d[k] + 0.587 * d[k + 1] + 0.114 * d[k + 2];
        return [s / (d.length / 4), avg(3, 14), avg(66, 78)]; }, 'data:image/jpeg;base64,' + buf.toString('base64'));
      await q.close(); return [v[0], 'rgb(' + v[1] + ')', 'rgb(' + v[2] + ')'];
    })();
    const isLight = lum > 150 || (lum > 120 && light);

    // 2) نركب صورة المعاينة 1200×630
    const c = await b.newPage({ viewport: { width: 1200, height: 630 }, deviceScaleFactor: 1 });
    await c.setContent(cardHtml('data:image/jpeg;base64,' + buf.toString('base64'), title, lines, isLight, top, bot), { waitUntil: 'networkidle' });
    await c.evaluate(() => document.fonts.ready);
    const out = path.join(ROOT, dir, 'og.jpg');
    await c.screenshot({ path: out, type: 'jpeg', quality: 84 });
    await c.close();

    // 3) الوسوم (مع ?v= عشان الواتساب ما يعرض صورة قديمة من الكاش)
    const v = crypto.createHash('md5').update(fs.readFileSync(out)).digest('hex').slice(0, 8);
    const url = DOMAIN + '/' + (dir ? dir + '/' : '');
    const img = url + 'og.jpg?v=' + v;
    const tags = [
      `<meta property="og:type" content="website">`,
      `<meta property="og:site_name" content="حيّاكم">`,
      `<meta property="og:locale" content="ar_AE">`,
      `<meta property="og:url" content="${esc(url)}">`,
      `<meta property="og:title" content="${esc(title)}">`,
      `<meta property="og:description" content="${esc(desc)}">`,
      `<meta property="og:image" content="${esc(img)}">`,
      `<meta property="og:image:secure_url" content="${esc(img)}">`,
      `<meta property="og:image:type" content="image/jpeg">`,
      `<meta property="og:image:width" content="1200">`,
      `<meta property="og:image:height" content="630">`,
      `<meta property="og:image:alt" content="${esc(title)}">`,
      `<meta name="twitter:card" content="summary_large_image">`,
      `<meta name="twitter:title" content="${esc(title)}">`,
      `<meta name="twitter:description" content="${esc(desc)}">`,
      `<meta name="twitter:image" content="${esc(img)}">`,
    ].join('\n');
    fs.writeFileSync(file, setTags(html, tags));
    console.log('✓', dir || '(الرئيسية)', '→', path.relative(ROOT, out), Math.round(fs.statSync(out).size / 1024) + 'KB', isLight ? 'فاتح' : 'غامق', '|', title, '|', desc);
  }
  await b.close(); srv.close();
})();
