#!/usr/bin/env python3
"""يبني خط حياكم: python3 tools/font/build.py <مجلد الإخراج>
يحتاج: fonttools brotli shapely numpy"""
import sys, os, math, json
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import numpy as np
from shapely.geometry import Polygon, box, LineString
from shapely.ops import unary_union
from shapely.affinity import translate, scale
from fontTools.fontBuilder import FontBuilder
from fontTools.pens.ttGlyphPen import TTGlyphPen
from fontTools.pens.cu2quPen import Cu2QuPen
from fontTools.feaLib.builder import addOpenTypeFeaturesFromString
import pen, letters as L

OUT = sys.argv[1] if len(sys.argv) > 1 else 'fonts'
# الاسم: (وزن, عرض القلم, سمك القلم, زاوية, توسيع أفقي, زيادة طول الألف, للأسماء؟)
WEIGHTS = {'Regular': (400, 69, 40, 106, 1.16, 0, False), 'Bold': (700, 94, 50, 106, 1.18, 0, False), 'Names': (400, 88, 25, 112, 1.30, 90, True)}
VER = '1.000'

# حرف: (يونيكود, هيكل, نقاط) ; نقاط u/d + عدد ; h همزة ; m مدة
CH = dict(
 alef=(0x627,'alef',''), alefHamza=(0x623,'alef','uh'), alefHamzaB=(0x625,'alef','dh'), alefMadda=(0x622,'alef','um'), alefWasla=(0x671,'alef','uw'),
 beh=(0x628,'beh','d1'), teh=(0x62A,'beh','u2'), theh=(0x62B,'beh','u3'), peh=(0x67E,'beh','d3'),
 jeem=(0x62C,'jeem','j1'), hah=(0x62D,'jeem',''), khah=(0x62E,'jeem','u1'), tcheh=(0x686,'jeem','j3'),
 dal=(0x62F,'dal',''), thal=(0x630,'dal','u1'), reh=(0x631,'reh',''), zain=(0x632,'reh','u1'),
 seen=(0x633,'seen',''), sheen=(0x634,'seen','u3'), sad=(0x635,'sad',''), dad=(0x636,'sad','u1'),
 tah=(0x637,'tah',''), zah=(0x638,'tah','u1'), ain=(0x639,'ain',''), ghain=(0x63A,'ain','u1'),
 feh=(0x641,'feh','u1'), qaf=(0x642,'qaf','u2'), veh=(0x6A4,'feh','u3'), kaf=(0x643,'kaf',''), keheh=(0x6A9,'kaf',''), gaf=(0x6AF,'kaf','g'),
 lam=(0x644,'lam',''), meem=(0x645,'meem',''), noon=(0x646,'noon','u1'), heh=(0x647,'heh',''), tehMarbuta=(0x629,'heh','u2'),
 waw=(0x648,'waw',''), wawHamza=(0x624,'waw','uh'), yeh=(0x64A,'yeh','d2'), alefMaksura=(0x649,'yeh',''), yehHamza=(0x626,'yeh','uh'), farsiYeh=(0x6CC,'yeh','fy'),
 hamza=(0x621,'hamza',''), lamalef=(None,'lamalef',''), lamalefHamza=(None,'lamalef','uh'), lamalefHamzaB=(None,'lamalef','dh'), lamalefMadda=(None,'lamalef','um'))
FORMS = ('isol', 'init', 'medi', 'fina')

def dot(x, y, r):
    d = Polygon([(x-r*1.02, y+r*.10), (x+r*.10, y+r*1.02), (x+r*1.02, y-r*.10), (x-r*.10, y-r*1.02)])
    return d.buffer(-r*.26, join_style=2).buffer(r*.26, quad_segs=8)
def dots(n, x, y, r, up):
    g = r*1.14
    if n == 1: return [dot(x, y, r)]
    if n == 2: return [dot(x-g, y-3, r), dot(x+g, y+3, r)]
    s = 1 if up else -1
    return [dot(x-g, y-3, r), dot(x+g, y+3, r), dot(x, y+s*r*1.75, r)]

def build(style):
    cls, maj, mn, ang, SX, UPH, NM = WEIGHTS[style]
    P = pen.Pen(maj, mn, ang); r = 30+maj*.27
    def ax(a):
        if isinstance(a, tuple): return tuple(ax(i) for i in a)
        return math.degrees(math.atan2(math.sin(math.radians(a)), SX*math.cos(math.radians(a))))
    def sx(d):
        S = []
        for s in d['s']:
            s = [(k[0]*SX, k[1]*(1+UPH/640) if k[1] > 300 else k[1], ax(k[2]), *k[3:]) for k in s]
            if NM:
                if abs(s[0][1]-640-UPH) < 1 and abs(s[0][0]-s[1][0]) < 20:   # راية على راس الألف واللام
                    x, y = s[0][:2]; s = [(x-84, y-26, 38, .25), (x-22, y+2, 340, .8), (x+4, y-110, 272, .9)]+s[1:]
                if len(s) > 1 and s[0][3:] == (.68,): s = [(*s[0][:3], .95)]+s[1:]   # راس الدال
                A_ = d['a']*SX   # سطر حي: يخف عند الوصل ويثقل في الوسط
                edge = lambda k: k[1] == 0 and (k[0] <= 0 or k[0] >= A_)
                if len(s) == 2 and edge(s[0]) and edge(s[1]): s = [s[0], (A_/2, -7, 180, 1.06), s[1]]
                s = [(*k[:3], .7) if edge(k) else k for k in s]
            S.append(s)
        return dict(s=S, a=round(d['a']*SX), up=(d['up'][0]*SX, d['up'][1]+(UPH if d['up'][1] > 600 else 0)), dn=(d['dn'][0]*SX, d['dn'][1]))
    small = pen.Pen(maj*.66, mn*.72, ang); tiny = pen.Pen(maj*.52, mn*.62, ang)
    half = maj/2
    HZ = [[(150-138, 0, 180)]]
    def hamza(x, y, p=small):   # y = أسفل الهمزة
        k = .62; S = L.G['hamza']['isol']['s']
        return p_scaled(p, S, k, x-130*k, y-44*k)
    def p_scaled(p, S, k, dx, dy): return unary_union([p.stroke([(a[0]*k+dx, a[1]*k+dy, *a[2:]) for a in s]) for s in S])
    def madda(x, y, p=small): return p.stroke([(x-88, y+6, 60, .6), (x-40, y+34, 350), (x+34, y+12, 350), (x+88, y+44, 58, .5)])
    def wasla(x, y): return tiny.stroke([(x-62, y+4, 0, .7), (x+10, y+4, 10), (x+58, y+44, 100), (x+18, y+66, 200), (x-14, y+4, 262, .7)])
    shapes, adv, anc = {}, {}, {}
    sk = {}
    def skeleton(d): return unary_union([P.stroke(s) for s in d['s']])
    def make(name, d, mk, f):
        d = sx(d)
        S = skeleton(d); x, y = d['up']; dx, dy = d['dn']; parts = [S]; top, bot = None, None
        def clear_up(ps, gap=26):   # ارفع النقاط لو لمست الحرف
            u = unary_union(ps)
            while u.distance(S) < gap: u = translate(u, 0, 6)
            return u
        def clear_dn(ps, gap=26):
            u = unary_union(ps)
            while u.distance(S) < gap: u = translate(u, 0, -6)
            return u
        if mk[:1] == 'u' and mk[1].isdigit(): parts.append(clear_up(dots(int(mk[1]), x, y, r, True)))
        elif mk == 'uh': parts.append(clear_up([hamza(x, y-40)]))
        elif mk == 'um': parts.append(clear_up([madda(x, y-40)]))
        elif mk == 'uw': parts.append(clear_up([wasla(x, y-30)]))
        elif mk == 'dh': parts.append(clear_dn([hamza(dx, dy-100)]))
        elif mk[:1] == 'd': parts.append(clear_dn(dots(int(mk[1]), dx, dy, r, False)))
        elif mk[:1] == 'j':
            if f in ('isol', 'fina'): parts.append(unary_union(dots(int(mk[1]), 282*SX, -146, r*(1 if mk[1] == '1' else .85), False)))
            else: parts.append(clear_dn(dots(int(mk[1]), dx, dy, r, False)))
        elif mk == 'fy' and f in ('init', 'medi'): parts.append(clear_dn(dots(2, dx, dy, r, False)))
        elif mk == 'g': parts.append(P.stroke([(x+130, y+110-(0 if f in('init','medi') else 0), 205, .6), (x-60, y, 215, .7)]))
        U = unary_union(parts); shapes[name] = U; adv[name] = d['a']
        b = U.bounds; above = U.intersection(box(x-90, -900, x+90, 1500)); below = U.intersection(box(dx-90, -900, dx+90, 1500))
        ay = (above.bounds[3] if not above.is_empty else b[3])+34; by = (below.bounds[1] if not below.is_empty else b[1])-34
        anc[name] = ((x, max(ay, 330)), (dx, min(by, -70)))
    def fit(g):   # الذيل يدخل ضمن عرض الحرف عشان ما ينقص مع التدريج الذهبي
        m = 12-shapes[g].bounds[0]
        if m <= 0: return
        shapes[g] = translate(shapes[g], m, 0); adv[g] += round(m); anc[g] = tuple((x+m, y) for x, y in anc[g])
    sub = {f: [] for f in FORMS}; ss = []; cmap = {}
    for n, (u, k, mk) in CH.items():
        for f, d in L.G[k].items():
            g = n if f == 'isol' else f'{n}.{f}'
            make(g, d, mk, f)
            if f != 'isol': sub[f].append((n, g))
        for f, d in L.SW.get(k, {}).items():
            g = f'{n}.sw' if f == 'isol' else f'{n}.{f}.sw'
            make(g, d, mk, f); fit(g); ss.append((n if f == 'isol' else f'{n}.{f}', g))
        if u: cmap[u] = n
    make('tatweel', L.G['tatweel']['isol'], '', 'medi'); cmap[0x640] = 'tatweel'
    # كلمة الله
    # ligature الله تبنى من ل ل ه + شدة وألف
    # أرقام
    dp = pen.Pen(maj*.86, mn*1.12, 112)
    for i, (S, a) in L.D.items():
        g = f'd{i}'; shapes[g] = unary_union([dp.stroke(s) for s in S]); adv[g] = a; cmap[0x30+int(i)] = g
    for i, (S, a) in L.A.items():
        g = f'a{i}'; shapes[g] = unary_union([P.stroke(s) for s in S]); adv[g] = a; cmap[0x660+int(i)] = g; cmap[0x6F0+int(i)] = g
    # ترقيم
    def g_(name, u, shp, a):
        shapes[name] = shp; adv[name] = a
        for c in (u if isinstance(u, (list, tuple)) else [u]): cmap[c] = name
    st = lambda *S: unary_union([P.stroke(s) for s in S]); rr = r*.92
    y0 = rr-half
    g_('period', 0x2E, dot(80, y0, rr), 160)
    cm = lambda x, y: unary_union([dot(x, y, rr), small.stroke([(x-30, y+10, 100, .9), (x+26, y+96, 48, .45)])])
    g_('commaAr', 0x60C, cm(90, y0), 180)
    g_('comma', 0x2C, unary_union([dot(80, y0, rr), small.stroke([(100, y0-8, 280, .9), (50, y0-92, 228, .45)])]), 160)
    g_('semicolonAr', 0x61B, unary_union([dot(90, y0, rr), translate(cm(90, y0), 0, 165)]), 180)
    g_('colon', 0x3A, unary_union([dot(80, y0+20, rr), dot(80, y0+215, rr)]), 160)
    g_('exclam', 0x21, unary_union([dot(80, y0, rr), st([(88, 600, 266, .95), (78, 170, 269, .5)])]), 165)
    g_('questionAr', 0x61F, unary_union([dot(150, y0, rr), st([(262, 500, 120, .6), (160, 600, 180), (56, 490, 270), (158, 160, 285, .7)])]), 310)
    g_('hyphen', [0x2D, 0x2010, 0x2011], st([(200, 170, 180, .8), (50, 170, 180, .8)]), 250)
    g_('endash', 0x2013, st([(400, 170, 180, .75), (50, 170, 180, .75)]), 450)
    g_('emdash', 0x2014, st([(720, 170, 180, .75), (50, 170, 180, .75)]), 770)
    g_('slash', 0x2F, st([(270, 620, 244, .7), (40, -80, 244, .7)]), 310)
    g_('bullet', [0x2022, 0xB7], dot(95, 180, rr), 190)
    g_('plus', 0x2B, st([(300, 200, 180, .8), (50, 200, 180, .8)], [(175, 325, 270), (175, 75, 270)]), 350)
    g_('ellipsis', 0x2026, unary_union([dot(80+i*150, y0, rr) for i in range(3)]), 460)
    pl = [(170, 660, 226, .5), (62, 270, 270), (170, -120, 314, .5)]
    mir = lambda s, w: scale(s, -1, 1, origin=(w/2, 0))
    sp = lambda *S: unary_union([small.stroke(s) for s in S])
    g_('parenleft', 0x28, sp(pl), 215); g_('parenright', 0x29, mir(sp(pl), 215), 215)
    bl = [(160, 640, 180, .8), (70, 640, (180, 270), .8), (70, -100, (270, 0), .8), (160, -100, 0, .8)]
    g_('bracketleft', 0x5B, sp(bl), 205); g_('bracketright', 0x5D, mir(sp(bl), 205), 205)
    gl = [[(170+i, 300, 222, .6), (60+i, 180, (232, 308)), (170+i, 60, 318, .6)] for i in (0, 130)]
    g_('guillemotleft', 0xAB, sp(*gl), 360); g_('guillemotright', 0xBB, mir(sp(*gl), 360), 360)
    q = lambda x: small.stroke([(x+26, 640, 246, .9), (x-14, 520, 246, .4)])
    g_('quotedbl', [0x22, 0x201C, 0x201D], unary_union([q(80), q(180)]), 270); g_('quotesingle', [0x27, 0x2018, 0x2019], q(85), 180)
    ring = lambda x, y, R: sp([(x, y+R, 180), (x-R, y, 270), (x, y-R, 0), (x+R, y, 90), (x, y+R, 180)])
    g_('percentAr', [0x25, 0x66A], unary_union([st([(330, 440, 240, .7), (90, 0, 240, .7)]), ring(100, 350, 56), ring(320, 90, 56)]), 420)
    g_('decimalAr', 0x66B, small.stroke([(110, 90, 262, .9), (50, -60, 226, .4)]), 170)
    g_('thousandsAr', 0x66C, small.stroke([(110, 460, 262, .9), (60, 340, 226, .4)]), 170)
    # نجمة فاصلة
    star = Polygon([(180+(170 if i % 2 == 0 else 72)*math.cos(math.pi/8*i*1.0+0), 200+(170 if i % 2 == 0 else 72)*math.sin(math.pi/8*i)) for i in range(16)])
    g_('starAr', [0x66D, 0x2A], star.buffer(-6).buffer(6), 360)
    for n, u, a in (('space', [0x20, 0xA0], 205), ('zwnj', 0x200C, 0), ('zwj', 0x200D, 0), ('rlm', [0x200E, 0x200F, 0x202A, 0x202B, 0x202C, 0x2066, 0x2067, 0x2069], 0)):
        g_(n, u, Polygon(), a)
    # تشكيل: مرسوم حول x=0 ; فوق y من 0 لفوق، تحت y من 0 لتحت
    sm = lambda *S: unary_union([small.stroke(s) for s in S]); ty = lambda *S: unary_union([tiny.stroke(s) for s in S])
    fat = lambda y: [(74, y+62, 206, .8), (-74, y, 206, .55)]
    dam = lambda x: [(x+22, 62, 96), (x-10, 98, 180), (x-34, 64, 270), (x, 40, 350), (x+26, 60, 280), (x-52, -22, 200, .45)]
    shad = [(78, 88, 262, .75), (42, 26, 180), (10, 76, (90, 266), .8), (-30, 22, 180), (-72, 92, 86, .6)]
    up = dict(fatha=(0x64E, sm(fat(8))), fathatan=(0x64B, sm(fat(8), fat(82))), damma=(0x64F, ty(dam(8))), dammatan=(0x64C, ty(dam(52), dam(-52))),
              shadda=(0x651, ty(shad)), sukun=(0x652, ty([(0, 84, 180), (-38, 46, 270), (0, 8, 0), (38, 46, 90), (0, 84, 180)])),
              alefabove=(0x670, sm([(6, 150, 264, .8), (0, 6, 272, .7)])), hamzaabove=(0x654, hamza(0, 12)), maddaabove=(0x653, madda(0, 6)))
    dn = dict(kasra=(0x650, sm(fat(-78))), kasratan=(0x64D, sm(fat(-78), fat(-152))), hamzabelow=(0x655, hamza(0, -135)))
    for n, (u, s) in {**up, **dn}.items(): g_(n, u, s, 0)
    for n, a, h in (('fatha', 'shaddaFatha', 8), ('damma', 'shaddaDamma', 0), ('fathatan', 'shaddaFathatan', 8), ('dammatan', 'shaddaDammatan', 0), ('alefabove', 'shaddaAlef', 0)):
        lig = unary_union([up['shadda'][1], translate(up[n][1], 0, 128+h)]); shapes[a] = lig; adv[a] = 0; up[a] = (None, lig)
    lig = unary_union([translate(up['shadda'][1], 0, 78), sm(fat(-12))]); shapes['shaddaKasra'] = lig; adv['shaddaKasra'] = 0; up['shaddaKasra'] = (None, lig)
    # الله
    la = [P.stroke([(106+x, h, 264, .72), (98+x, 110, 268), (-14+x, 0, 180)]) for x, h in ((250, 520), (415, 600))]
    he = sx(L.G['heh']['fina']); la = [translate(q, he['a']-250, 0) for q in la]
    body = unary_union(la+[skeleton(he)])
    ab = unary_union([body, translate(up['shaddaAlef'][1], he['a']+50, 580)])
    for n, s, a in (('lellah', body, 580), ):
        pass
    shapes['lamlamheh'] = ab; adv['lamlamheh'] = he['a']+330; anc['lamlamheh'] = ((130, 340), (300, -70))
    # ---- kerning بصري ----
    order = [n for n in shapes]
    def prof(s):
        out = {}
        if s.is_empty: return out
        for y in range(-420, 840, 30):
            c = s.intersection(box(-3000, y, 3000, y+30))
            if not c.is_empty: out[y] = (c.bounds[0], c.bounds[2])
        return out
    pf = {n: prof(shapes[n]) for n in order}
    R_only = [k for k in CH if CH[k][1] in ('alef', 'dal', 'reh', 'waw', 'lamalef')]
    firsts = [g for n in R_only for g in (n, n+'.fina', n+'.sw', n+'.fina.sw') if g in shapes and n != 'x']
    starts = [g for n in CH for g in (n, n+'.init', n+'.sw') if g in shapes]
    kern = []
    for a in firsts:
        for b in starts:   # a يمين، b يسار: مسافة = يسار a - يمين b
            gap = 1e9
            for y, (l, _) in pf[a].items():
                for yy in range(y-90, y+91, 30):
                    if yy in pf[b]:
                        gap = min(gap, l+adv[b]-pf[b][yy][1]+(0 if yy == y else 14))
            tgt = 62
            if gap > 900: k = -70
            else: k = max(-150, min(260, tgt-gap))
            k = max(k, -(adv[a]-90))
            if '.sw' in a and k > 60: k = min(k, 60)
            if abs(k) > 7: kern.append((a, b, int(round(k))))
    # ---- features ----
    fea = ['languagesystem DFLT dflt;', 'languagesystem arab dflt;', 'languagesystem arab ARA;']
    marks = ' '.join(list(up)+list(dn))
    fea.append(f'@MK=[{marks}];')
    allsh = 'shadda'
    fea.append('feature ccmp {\n'+'\n'.join(f'sub {x} {y} by {z}; sub {y} {x} by {z};' for x, y, z in (('shadda', 'fatha', 'shaddaFatha'), ('shadda', 'damma', 'shaddaDamma'), ('shadda', 'fathatan', 'shaddaFathatan'), ('shadda', 'dammatan', 'shaddaDammatan'), ('shadda', 'alefabove', 'shaddaAlef'), ('shadda', 'kasra', 'shaddaKasra')))+'\n} ccmp;')
    for f in ('init', 'medi', 'fina'):
        fea.append(f'feature {f} {{ lookupflag IgnoreMarks;\n'+'\n'.join(f'sub {a} by {b};' for a, b in sub[f] if not a.startswith('lamalef'))+f'\n}} {f};')
    rl = ['feature rlig { lookupflag IgnoreMarks;']
    for x, y in (('alef', 'lamalef'), ('alefHamza', 'lamalefHamza'), ('alefHamzaB', 'lamalefHamzaB'), ('alefMadda', 'lamalefMadda')):
        rl += [f'sub lam.init {x}.fina by {y};', f'sub lam.medi {x}.fina by {y}.fina;']
    rl += ['sub lam.init lam.medi heh.fina by lamlamheh;', '} rlig;']
    fea.append('\n'.join(rl))
    # الذيل الطويل لآخر حرف في السطر أو الاسم بس، عشان ما يصدم اللي بعده
    base_ = [g for g in order if g not in up and g not in dn]
    fea.append('@AFT=['+' '.join(base_)+'];\n@SWF=['+' '.join(a for a, _ in ss)+'];\nlookup SWL { lookupflag IgnoreMarks;\n'+'\n'.join(f'sub {a} by {b};' for a, b in ss)+"\n} SWL;")
    for t in (('calt', 'ss01') if NM else ('ss01',)):
        fea.append(f"feature {t} {{ lookupflag IgnoreMarks;\nignore sub @SWF' @AFT;\nsub @SWF' lookup SWL;\n}} {t};")
    fea.append('feature kern { lookupflag RightToLeft IgnoreMarks;\n'+'\n'.join(f'pos {a} {b} <{0} 0 {k} 0>;' if False else f'pos {a} <{k} 0 {k} 0> {b};' if False else f'pos {a} {b} <{k} 0 {k} 0>;' for a, b, k in kern)+'\n} kern;')
    mk = ['feature mark {']
    for n in up: mk.append(f'markClass {n} <anchor 0 0> @UP;')
    for n in dn: mk.append(f'markClass {n} <anchor 0 0> @DN;')
    for n, (u, d) in anc.items(): mk.append(f'pos base {n} <anchor {int(u[0])} {int(u[1])}> mark @UP <anchor {int(d[0])} {int(d[1])}> mark @DN;')
    mk.append('} mark;'); fea.append('\n'.join(mk))
    # ---- file ----
    UPM = 1000 if NM else 860   # نص البطاقات أكبر شوي عشان يبين على التلفون
    fb = FontBuilder(UPM, isTTF=True); names = ['.notdef']+order
    shapes['.notdef'] = box(50, 0, 350, 500).difference(box(90, 40, 310, 460)); adv['.notdef'] = 400
    fb.setupGlyphOrder(names); fb.setupCharacterMap(cmap); gl = {}
    for n in names:
        tp = TTGlyphPen(None); cp = Cu2QuPen(tp, 1.0, reverse_direction=False)
        s = shapes[n]
        if not s.is_empty:
            s = translate(s, 0, half) if n not in up and n not in dn and n != '.notdef' else s
            for c in pen.curves(s):
                cp.moveTo(tuple(c[0][0]))
                for b in c: cp.curveTo(tuple(b[1]), tuple(b[2]), tuple(b[3]))
                cp.closePath()
        gl[n] = tp.glyph()
    fb.setupGlyf(gl)
    fb.setupHorizontalMetrics({n: (adv[n], gl[n].xMin if hasattr(gl[n], 'xMin') and gl[n].numberOfContours else 0) for n in names})
    asc, desc = (1040, -500) if NM else (930, -430)
    fb.setupHorizontalHeader(ascent=asc, descent=desc)
    fam = 'Hayyakum Names' if NM else 'Hayyakum'; sty = 'Regular' if NM else style
    fb.setupNameTable(dict(familyName=fam, styleName=sty, uniqueFontIdentifier=f'Hayyakum-{style}-{VER}', fullName=f'{fam} {sty}', psName=f'Hayyakum-{style}', version=f'Version {VER}', copyright='Copyright 2026 Hayyakum. All rights reserved.', designer='Hayyakum', vendorURL='https://hayyakum.net'))
    fb.setupOS2(sTypoAscender=asc, sTypoDescender=desc, sTypoLineGap=0, usWinAscent=asc, usWinDescent=-desc, usWeightClass=cls, sxHeight=230, sCapHeight=640, achVendID='HYKM', fsSelection=0x20 if cls == 700 else 0x40, ulUnicodeRange1=1 << 13)
    fb.setupPost(); fb.font['head'].macStyle = 1 if cls == 700 else 0
    addOpenTypeFeaturesFromString(fb.font, '\n'.join(fea))
    os.makedirs(OUT, exist_ok=True)
    fb.save(f'{OUT}/Hayyakum-{style}.ttf'); fb.font.flavor = 'woff2'; fb.save(f'{OUT}/Hayyakum-{style}.woff2')
    print(style, len(names), 'glyphs', len(kern), 'kerns', os.path.getsize(f'{OUT}/Hayyakum-{style}.woff2'), 'bytes')

if __name__ == '__main__':
    from multiprocessing import Pool
    ws = sys.argv[2].split(',') if len(sys.argv) > 2 else list(WEIGHTS)
    with Pool(len(ws)) as p: p.map(build, ws)
