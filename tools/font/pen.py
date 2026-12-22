"""قلم حياكم: يحول هيكل الحرف (نقاط + اتجاه) إلى شكل بسماكة قلم خط، ثم إلى منحنيات."""
import math
import numpy as np
from shapely.geometry import Polygon, MultiPoint
from shapely.ops import unary_union

def _rho(a, b):
    sa, sb, ca, cb = math.sin(a), math.sin(b), math.cos(a), math.cos(b)
    n = 2 + math.sqrt(2) * (sa - sb/16) * (sb - sa/16) * (ca - cb)
    return n / (3 * (1 + .5*(math.sqrt(5)-1)*ca + .5*(3-math.sqrt(5))*cb))

def seg(p0, a0, p1, a1, n=None):
    (x0, y0), (x1, y1) = p0, p1
    d = math.hypot(x1-x0, y1-y0); ch = math.atan2(y1-y0, x1-x0)
    w = lambda t: (t+math.pi) % (2*math.pi) - math.pi
    th, ph = w(math.radians(a0)-ch), w(ch-math.radians(a1))
    ph = -ph if False else ph
    r = min(max(_rho(th, ph), .15), 1.1)*d; s = min(max(_rho(ph, th), .15), 1.1)*d
    c0 = (x0+r*math.cos(math.radians(a0)), y0+r*math.sin(math.radians(a0)))
    c1 = (x1-s*math.cos(math.radians(a1)), y1-s*math.sin(math.radians(a1)))
    n = n or max(6, int(d/7))
    t = np.linspace(0, 1, n+1)[:, None]
    P = [np.array(q, float) for q in (p0, c0, c1, p1)]
    return (1-t)**3*P[0]+3*(1-t)**2*t*P[1]+3*(1-t)*t*t*P[2]+t**3*P[3]

def path(knots):
    """knots: (x, y, angle[, width]) ; angle may be (in, out) for a corner."""
    pts, ws = [], []
    for k0, k1 in zip(knots, knots[1:]):
        a0 = k0[2][1] if isinstance(k0[2], tuple) else k0[2]
        a1 = k1[2][0] if isinstance(k1[2], tuple) else k1[2]
        q = seg(k0[:2], a0, k1[:2], a1)
        w0 = k0[3] if len(k0) > 3 else 1; w1 = k1[3] if len(k1) > 3 else 1
        t = np.linspace(0, 1, len(q)); t = t*t*(3-2*t)
        w = w0+(w1-w0)*t
        if pts: q, w = q[1:], w[1:]
        pts.extend(q); ws.extend(w)
    return np.array(pts), np.array(ws)

class Pen:
    def __init__(s, major, minor, angle):
        t = np.linspace(0, 2*math.pi, 33)[:-1]; c, d = math.cos(math.radians(angle)), math.sin(math.radians(angle))
        x, y = major/2*np.cos(t), minor/2*np.sin(t)
        s.nib = np.stack([x*c-y*d, x*d+y*c], 1)
        s.major, s.minor, s.angle = major, minor, angle
    def stroke(s, knots):
        P, W = path(knots)
        hulls = [MultiPoint(np.vstack([P[i]+s.nib*W[i], P[i+1]+s.nib*W[i+1]])).convex_hull for i in range(len(P)-1)]
        return unary_union(hulls)

# ---- polygon -> cubic beziers (Schneider) ----
def _fit(P, t0, t1, err, out):
    if len(P) == 2:
        d = np.linalg.norm(P[1]-P[0])/3
        out.append((P[0], P[0]+t0*d, P[1]+t1*d, P[1])); return
    u = np.concatenate([[0], np.cumsum(np.linalg.norm(np.diff(P, axis=0), axis=1))]); u /= u[-1]
    for it in range(5):
        b0, b1, b2, b3 = (1-u)**3, 3*u*(1-u)**2, 3*u*u*(1-u), u**3
        A0, A1 = t0[None]*b1[:, None], t1[None]*b2[:, None]
        T = P-(P[0][None]*(b0+b1)[:, None]+P[-1][None]*(b2+b3)[:, None])
        C = np.array([[(A0*A0).sum(), (A0*A1).sum()], [(A0*A1).sum(), (A1*A1).sum()]]); X = np.array([(A0*T).sum(), (A1*T).sum()])
        L = np.linalg.norm(P[-1]-P[0]); dt = np.linalg.det(C)
        a = np.linalg.solve(C, X) if abs(dt) > 1e-9 else np.array([L/3, L/3])
        if a.min() < 1e-3*L or a.max() > 2.5*L+1: a = np.array([L/3, L/3])
        B = [P[0], P[0]+t0*a[0], P[-1]+t1*a[1], P[-1]]
        Q = b0[:, None]*B[0]+b1[:, None]*B[1]+b2[:, None]*B[2]+b3[:, None]*B[3]
        e = ((Q-P)**2).sum(1); k = int(e.argmax())
        if e[k] < err*err: out.append(tuple(B)); return
        if e[k] > (err*8)**2: break
        d1 = 3*((1-u)**2)[:, None]*(B[1]-B[0])+6*(u*(1-u))[:, None]*(B[2]-B[1])+3*(u*u)[:, None]*(B[3]-B[2])
        d2 = 6*(1-u)[:, None]*(B[2]-2*B[1]+B[0])+6*u[:, None]*(B[3]-2*B[2]+B[1])
        den = (d1*d1).sum(1)+((Q-P)*d2).sum(1)
        u = np.clip(u-np.where(abs(den) > 1e-9, ((Q-P)*d1).sum(1)/np.where(den == 0, 1, den), 0), 0, 1); u = np.maximum.accumulate(u)
    k = min(max(k, 1), len(P)-2)
    c = P[max(k-2, 0)]-P[min(k+2, len(P)-1)]; c = c/(np.linalg.norm(c) or 1)
    _fit(P[:k+1], t0, c, err, out); _fit(P[k:], -c, t1, err, out)

def _resample(R, step=5):
    R = np.asarray(R)[:-1]; n = len(R); keep = []
    # corners on lightly simplified ring
    ang = []
    L = np.linalg.norm(np.roll(R, -1, 0)-R, axis=1); cum = np.concatenate([[0], np.cumsum(L)]); tot = cum[-1]
    RR = np.vstack([R, R[:1]])
    at = lambda s: np.array([np.interp(s % tot, cum, RR[:, 0]), np.interp(s % tot, cum, RR[:, 1])])
    corners = []
    for i in range(n):
        a, b, c = at(cum[i]-7), R[i], at(cum[i]+7)
        v, w = b-a, c-b; g = abs(math.atan2(v[0]*w[1]-v[1]*w[0], v @ w))
        ang.append(g)
    for i in range(n):
        if ang[i] > .75 and all(ang[i] >= ang[j] for j in range(n) if min(abs(cum[i]-cum[j]), tot-abs(cum[i]-cum[j])) < 9) and all(min(abs(cum[i]-c), tot-abs(cum[i]-c)) > 9 for c in corners):
            corners.append(cum[i])
    return at, tot, corners, step

def curves(poly, err=.9):
    """list of closed contours; each = list of cubic segments"""
    out = []
    for g in (poly.geoms if hasattr(poly, 'geoms') else [poly]):
        for r in [g.exterior, *g.interiors]:
            if abs(Polygon(r).area) < 60: continue
            at, tot, cs, step = _resample(r.simplify(.12).coords)
            smooth0 = not cs
            if smooth0: cs = [0]
            segs = []
            for a, b in zip(cs, cs[1:]+[cs[0]+tot]):
                m = max(3, int((b-a)/step)); P = np.array([at(s) for s in np.linspace(a, b, m+1)])
                if smooth0:
                    t = at(a+3)-at(a-3); t /= np.linalg.norm(t); t0, t1 = t, -t
                else:
                    t0 = P[1]-P[0]; t0 = t0/(np.linalg.norm(t0) or 1); t1 = P[-2]-P[-1]; t1 = t1/(np.linalg.norm(t1) or 1)
                _fit(P, t0, t1, err, segs)
            out.append(segs)
    return out
