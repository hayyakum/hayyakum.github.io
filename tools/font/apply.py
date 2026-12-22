#!/usr/bin/env python3
"""يركب خط حياكم على دعوة: python3 tools/font/apply.py n/royal n/rose ...  (ينعاد بأمان)"""
import re, sys, pathlib
CSS = """<style id="hy-font">
@font-face{font-family:"Hayyakum Names";font-weight:400 700;font-display:block;size-adjust:122%;src:url(/fonts/Hayyakum-Names.woff2) format("woff2")}
@font-face{font-family:Hayyakum;font-weight:400;font-display:block;size-adjust:112%;src:url(/fonts/Hayyakum-Regular.woff2) format("woff2")}
@font-face{font-family:Hayyakum;font-weight:700;font-display:block;size-adjust:112%;src:url(/fonts/Hayyakum-Bold.woff2) format("woff2")}
:root{--f-name:"Hayyakum Names","Aref Ruqaa","Amiri",serif;--f-body:"Hayyakum","Amiri",serif}
h2,.cv-names,.names,.front h3,footer .n{font-weight:400;line-height:1.75}
.foil{padding:.45em .15em .4em}h2.foil,p.foil,h3.foil{margin-top:-.05em}.front h3{margin-top:.3em}
.cv-names small{display:block;line-height:1;margin:.1em 0 3.4vh}#cover .cv-names{font-size:min(10.6vw,4.9vh,50px);line-height:1.6}.names .amp{margin:.15em 0 .3em}
</style>
"""
PRE = '<link rel="preload" href="/fonts/Hayyakum-Names.woff2" as="font" type="font/woff2" crossorigin>\n'
for a in sys.argv[1:]:
    p = pathlib.Path(a); p = p/'index.html' if p.is_dir() else p; s = p.read_text()
    s = re.sub(r'<style id="hy-font">.*?</style>\n', '', s, flags=re.S).replace(PRE, '')
    # الملكية فيها اسم الضيف فوق، فأسماء الغلاف في سطر واحد
    css = CSS.replace('</style>', '#cover .cv-names{white-space:nowrap;font-size:min(11.5vw,5.6vh,54px);padding-top:.85em;margin-top:-.4em}#cover .cv-names small{display:inline;margin:0 .5em}\n</style>') if '.cv-top{inset:16%' in s else CSS
    s = s.replace('</head>', PRE+css+'</head>', 1)
    # الكشيدة المكتوبة (ـ) تخرب وصلات الفارسي: تنشال من نص الأسماء بس
    s = re.sub(r'(<(?:span|p|div)[^>]*class="(?:cv-names|nm|n|names)[^"]*"[^>]*>)([^<]*)', lambda m: m[1]+m[2].replace('ـ', ''), s)
    s = re.sub(r'(</small>)([^<]*)', lambda m: m[1]+m[2].replace('ـ', ''), s)
    p.write_text(s); print(p, 'باقي ـ:', re.findall(r'>([^<>]*ـ[^<>]*)<', s)[:6])
