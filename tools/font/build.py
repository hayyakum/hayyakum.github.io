#!/usr/bin/env python3
"""يبني خط حياكم من أساس مفتوح الرخصة (OFL): python3 tools/font/build.py <مجلد الإخراج>
Hayyakum Names  <- Gulzar (فارسي) + ذيول وسحبات خاصة بحياكم لآخر حرف
Hayyakum        <- Markazi Text (عادي وعريض)
يحتاج: fonttools brotli shapely numpy uharfbuzz"""
import sys, os, copy
HERE = os.path.dirname(os.path.abspath(__file__)); sys.path.insert(0, HERE)
import numpy as np
from fontTools.ttLib import TTFont
from fontTools.ttLib.tables import otTables as ot
from fontTools.pens.ttGlyphPen import TTGlyphPen
from fontTools.pens.cu2quPen import Cu2QuPen
from fontTools.pens.boundsPen import BoundsPen
from fontTools.feaLib.builder import addOpenTypeFeaturesFromString
from shapely.geometry import Polygon
from shapely.ops import unary_union
from shapely.affinity import translate
import pen, lettering
OUT = sys.argv[1] if len(sys.argv) > 1 else 'fonts'
VER = '2.000'
S5 = lambda u: (lambda u: u*u*u*(u*(6*u-15)+10))(np.clip(u, 0, 1))
def stretch(x0, w, L, dip=0, lift=0, end=None, head=None):
    """يمد الحرف عند x0 (عرض w) بطول L لليسار، ويحني الذيل: ينزل شوي ثم يرتفع طرفه"""
    def f(P):
        k = S5((P[:, 0]-x0)/w+.5)
        if head is not None: k = np.maximum(k, S5((P[:, 1]-head)/40))   # راس الحرف ما يتمدد
        x = P[:, 0]+L*k; y = P[:, 1].copy()
        if end is not None:
            u = np.clip((end+L-x)/(end+L-f.tip), 0, 1.05); y += -dip*np.sin(np.pi*np.minimum(u, 1))**2+lift*u**3
        return np.stack([x, y], 1)
    f.tip = 0; return f
def sweep(B, y0=-120, H=480):
    """ذيل الميم: ينحني لليسار بدل ما ينزل سيده"""
    def f(P):
        v = np.clip((y0-P[:, 1])/H, 0, 1.2); return np.stack([P[:, 0]-B*v**2.3, P[:, 1]+B*.22*v**3], 1)
    f.tip = 0; return f
TAIL = lambda head=None: stretch(120, 170, 270, 34, 92, 230, head)
REHF = lambda: stretch(0, 170, 210, 14, 105, 130)
BOWL = lambda L=95: stretch(330, 520, L)
BOAT = lambda L=260: stretch(430, 560, L, 16, 0, 820)
SWASH = {'glyph00105': TAIL, 'uni062F': lambda: TAIL(190), 'uni0648': lambda: TAIL(140), 'uni0631': TAIL, 'glyph00510': REHF, 'glyph00509': REHF,
         'glyph00459': lambda: sweep(250), 'uni0645': lambda: sweep(250), 'glyph00112': BOAT, 'uni06A1': BOAT, 'uni066E': lambda: BOAT(300), 'glyph00598': lambda: BOAT(300),
         **{g: BOWL for g in ('uni06BA', 'glyph00501', 'glyph00416', 'uni0644', 'glyph00102', 'uni0649', 'uni06CC', 'uni0633', 'uni0635', 'uni0639')}}

def rings_to_poly(R):
    out = None
    for r in sorted(R, key=lambda r: -abs(Polygon(r).area)):
        q = Polygon(r).buffer(0)
        out = q if out is None else (out.difference(q) if out.contains(q.representative_point()) and Polygon(r).exterior.is_ccw != ccw0 else out.union(q))
        if out is q: ccw0 = Polygon(r).exterior.is_ccw
    return out
def glyph_rings(f, g):
    return lettering.glyph_rings(f.getGlyphSet(), g)

def clone_gpos(f, m, dx):
    """كل قاعدة في GPOS تخص الحرف الأصلي تنطبق على شكله المزخرف، والمراسي تتحرك مع إزاحة الرسم"""
    def cov(c):
        hit = []
        if c is None: return hit
        for g, s in m.items():
            if g in c.glyphs: hit.append((c.glyphs.index(g), g)); c.glyphs.append(s)
        return hit
    def anc(a, d):
        if a is None: return None
        a = copy.deepcopy(a); a.XCoordinate, a.YCoordinate = d((a.XCoordinate, a.YCoordinate)); return a
    def cd(c):
        if c is None: return
        for g, s in m.items():
            if g in c.classDefs: c.classDefs[s] = c.classDefs[g]
    for lk in f['GPOS'].table.LookupList.Lookup:
        for st in lk.SubTable:
            st = getattr(st, 'ExtSubTable', st); n = type(st).__name__
            if n == 'MarkBasePos':
                for i, g in cov(st.BaseCoverage):
                    r = copy.copy(st.BaseArray.BaseRecord[i]); r.BaseAnchor = [anc(a, dx[g]) for a in r.BaseAnchor]; st.BaseArray.BaseRecord.append(r)
                st.BaseArray.BaseCount = len(st.BaseArray.BaseRecord); continue
            if n in ('MarkMarkPos', 'MarkLigPos'): continue
            hit = cov(getattr(st, 'Coverage', None))
            if n == 'CursivePos':
                for i, g in hit:
                    r = copy.copy(st.EntryExitRecord[i]); r.EntryAnchor = anc(r.EntryAnchor, dx[g]); r.ExitAnchor = anc(r.ExitAnchor, dx[g]); st.EntryExitRecord.append(r)
            for a in ('Value', 'PairSet', 'ChainPosRuleSet', 'PosRuleSet', 'ChainPosClassSet_'):
                v = getattr(st, a, None)
                if isinstance(v, list) and hit: v.extend(copy.deepcopy(v[i]) for i, _ in hit)
            for ps in getattr(st, 'PairSet', None) or []:
                have = {r.SecondGlyph: r for r in ps.PairValueRecord}
                for g, s in m.items():
                    if g in have and s not in have: r = copy.deepcopy(have[g]); r.SecondGlyph = s; ps.PairValueRecord.append(r)
            for a in ('ClassDef', 'ClassDef1', 'ClassDef2', 'BacktrackClassDef', 'InputClassDef', 'LookAheadClassDef'): cd(getattr(st, a, None))
            for a in ('BacktrackCoverage', 'InputCoverage', 'LookAheadCoverage'):
                for c in getattr(st, a, None) or []: cov(c)
    G = f['GDEF'].table; cd(G.GlyphClassDef); cd(getattr(G, 'MarkAttachClassDef', None))

def add_calt(f, m, marks):
    """آخر حرف في السطر أو الاسم بس ياخذ الذيل"""
    order = f.getGlyphOrder(); base = [g for g in order if g not in marks and g not in ('.notdef', 'space')]
    d = copy.deepcopy(f); del d['GSUB']; del d['GPOS']
    fea = 'languagesystem DFLT dflt; languagesystem arab dflt;\nlookup S { lookupflag IgnoreMarks;\n'+'\n'.join(f'sub {a} by {b};' for a, b in m.items())+'\n} S;\n@B=['+' '.join(base)+'];\n@X=['+' '.join(m)+"];\nfeature calt { lookupflag IgnoreMarks;\nignore sub @X' @B, @X' space @B;\nsub @X' lookup S;\n} calt;"
    addOpenTypeFeaturesFromString(d, fea, tables=['GSUB'])
    S, D = f['GSUB'].table, d['GSUB'].table; off = len(S.LookupList.Lookup)
    def shift(o, seen):
        if id(o) in seen or not hasattr(o, '__dict__'): return
        seen.add(id(o))
        if hasattr(o, 'LookupListIndex') and isinstance(o.LookupListIndex, int): o.LookupListIndex += off
        for v in list(o.__dict__.values()):
            for q in (v if isinstance(v, list) else [v]): shift(q, seen)
    for l in D.LookupList.Lookup: shift(l, set())
    S.LookupList.Lookup.extend(D.LookupList.Lookup); S.LookupList.LookupCount = len(S.LookupList.Lookup)
    fr = next(r for r in D.FeatureList.FeatureRecord if r.FeatureTag == 'calt'); fr.Feature.LookupListIndex = [i+off for i in fr.Feature.LookupListIndex]
    F = S.FeatureList.FeatureRecord; at = next((i for i, r in enumerate(F) if r.FeatureTag > 'calt'), len(F)); F.insert(at, fr); S.FeatureList.FeatureCount = len(F)
    for sr in S.ScriptList.ScriptRecord:
        for ls in [sr.Script.DefaultLangSys]+[x.LangSys for x in sr.Script.LangSysRecord]:
            if ls is None: continue
            ls.FeatureIndex = sorted([i+(i >= at) for i in ls.FeatureIndex]+[at]); ls.FeatureCount = len(ls.FeatureIndex)

def rename(f, fam, style, src, cls):
    n = f['name']; n.names = []
    c = {'Gulzar': 'Copyright 2021 The Gulzar Project Authors (http://github.com/googlefonts/gulzar/)', 'Markazi Text': 'Copyright 2017 The Markazi Text Project Authors (https://github.com/BornaIz/markazitext)'}[src]
    for i, v in {0: c+'. Modified 2026 by Hayyakum.', 1: fam, 2: style, 3: f'{VER};{fam} {style}', 4: f'{fam} {style}', 5: f'Version {VER}', 6: f'{fam.replace(" ", "")}-{style}', 10: f'Based on {src}, modified by Hayyakum.',
                 13: 'This Font Software is licensed under the SIL Open Font License, Version 1.1.', 14: 'https://openfontlicense.org'}.items(): n.setName(v, i, 3, 1, 0x409)
    f['OS/2'].usWeightClass = cls
def save(f, name):
    os.makedirs(OUT, exist_ok=True); f.flavor = 'woff2'; f.save(f'{OUT}/{name}.woff2'); print(name, os.path.getsize(f'{OUT}/{name}.woff2'), 'bytes')

def names():
    f = TTFont(f'{HERE}/base/gulzar-arabic-400-normal.woff2'); f.flavor = None
    marks = {g for g, c in f['GDEF'].table.GlyphClassDef.classDefs.items() if c == 3}
    m, dx = {}, {}
    for g, mk in SWASH.items():
        R = glyph_rings(f, g); fn = mk(); fn.tip = min(r[:, 0].min() for r in R)
        U = rings_to_poly([fn(r) for r in R])
        s = g+'.hyk'; sh = max(0, round(24-U.bounds[0])); U = translate(U, sh, 0); m[g] = s
        dx[g] = lambda a, fn=fn, sh=sh: tuple(int(round(v)) for v in fn(np.array([a], float))[0]+[sh, 0])
        tp = TTGlyphPen(None); cp = Cu2QuPen(tp, .6)
        for c in pen.curves(U, .45):
            cp.moveTo(tuple(c[0][0]))
            for b in c: cp.curveTo(*(tuple(q) for q in b[1:]))
            cp.closePath()
        adv = dx[g]((f['hmtx'][g][0], 0))[0]; f.setGlyphOrder(f.getGlyphOrder()+[s]); f['glyf'].glyphs[s] = tp.glyph(); f['glyf'].glyphOrder = f.getGlyphOrder()
        gl = f['glyf'].glyphs[s]; gl.recalcBounds(f['glyf']); f['hmtx'].metrics[s] = (adv, gl.xMin)
    f['maxp'].numGlyphs = len(f.getGlyphOrder())
    if hasattr(f, '_reverseGlyphOrderDict'): f._reverseGlyphOrderDict = {g: i for i, g in enumerate(f.getGlyphOrder())}
    clone_gpos(f, m, dx); add_calt(f, m, marks)
    f['hmtx'].metrics['space'] = (f['hmtx']['space'][0]+90, 0)
    h, o = f['hhea'], f['OS/2']; h.ascent = o.sTypoAscender = 1080; h.descent = o.sTypoDescender = -700; h.lineGap = o.sTypoLineGap = 0; o.usWinAscent, o.usWinDescent = 1500, 1200
    rename(f, 'Hayyakum Names', 'Regular', 'Gulzar', 400); save(f, 'Hayyakum-Names')

if __name__ == '__main__':
    names()
    for w, st in ((400, 'Regular'), (700, 'Bold')):
        f = TTFont(f'{HERE}/base/markazi-text-arabic-{w}-normal.woff2'); rename(f, 'Hayyakum', st, 'Markazi Text', w); save(f, f'Hayyakum-{st}')
