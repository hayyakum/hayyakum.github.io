"""رسم الأسماء: يكتب الاسم بخط حياكم ويمد وصلاته بانحناءة ناعمة (kashida)، ويرجعه مسار SVG"""
import uharfbuzz as hb, math, glob, sys
import numpy as np
from fontTools.ttLib import TTFont
from fontTools.pens.recordingPen import DecomposingRecordingPen
from shapely.geometry import Polygon, LineString, box
from shapely.ops import unary_union
_c={}
def load(p):
    if p not in _c:
        f=TTFont(p); f.flavor=None; q='/tmp/_%d.ttf'%abs(hash(p)); f.save(q); _c[p]=(f,f.getGlyphSet(),hb.Font(hb.Face(hb.Blob.from_file_path(q))))
    return _c[p]
def glyph_rings(gs,name,ox=0,oy=0,n=14):
    pen=DecomposingRecordingPen(gs); gs[name].draw(pen); ring=[]; R=[]
    def seg(ps):
        t=np.linspace(0,1,n+1)[1:,None]; P=[np.array(a,float) for a in ps]
        return (1-t)*P[0]+t*P[1] if len(P)==2 else (1-t)**2*P[0]+2*t*(1-t)*P[1]+t*t*P[2] if len(P)==3 else (1-t)**3*P[0]+3*t*(1-t)**2*P[1]+3*t*t*(1-t)*P[2]+t**3*P[3]
    for op,a in pen.value:
        if op=='moveTo': ring=[np.array(a[0],float)]
        elif op=='lineTo': ring+=list(seg([ring[-1],a[0]]))
        elif op=='curveTo': ring+=list(seg([ring[-1],*a]))
        elif op=='qCurveTo':
            a=list(a)
            if a[-1] is None: a=a[:-1]; q=((a[0][0]+a[-1][0])/2,(a[0][1]+a[-1][1])/2); ring=[np.array(q,float)]; a.append(q)
            pts=a[:-1]
            for k,c in enumerate(pts):
                e=a[-1] if k==len(pts)-1 else ((c[0]+pts[k+1][0])/2,(c[1]+pts[k+1][1])/2)
                ring+=list(seg([ring[-1],c,e]))
        elif op in('closePath','endPath') and len(ring)>2: ring+=list(seg([ring[-1],ring[0]])); R.append(np.array(ring)+[ox,oy])
    return R
def outline(p,text,feat={}):
    """قائمة حلقات (نقاط كثيفة) لكلمة مكتوبة بالخط"""
    f,gs,F=load(p); b=hb.Buffer(); b.add_str(text); b.guess_segment_properties(); hb.shape(F,b,feat); x=y=0; R=[]
    for i,q in zip(b.glyph_infos,b.glyph_positions):
        R+=glyph_rings(gs,f.getGlyphName(i.codepoint),x+q.x_offset,y+q.y_offset); x+=q.x_advance; y+=q.y_advance
    return R
def small(r): return np.ptp(r[:,0])<345 and np.ptp(r[:,1])<215 and np.ptp(r[:,0])*np.ptp(r[:,1])<62000
def kashida(R,x0,w,L,sag=0,rise=0):
    """يمد الوصلة عند x0 (عرض w) بطول L بانحناءة ناعمة"""
    def f(P):
        u=np.clip((P[:,0]-x0)/w+.5,0,1); s=u*u*u*(u*(6*u-15)+10)
        return np.stack([P[:,0]+L*s, P[:,1]-sag*np.sin(np.pi*s)**1.5+rise*s],1)
    out=[]
    for r in R:
        if small(r): c=(r.min(0)+r.max(0))/2; out.append(r+(f(c[None])[0]-c))
        else:
            d=[r[0]]
            for a,b in zip(r,r[1:]):
                m=max(1,int(np.linalg.norm(b-a)/2)); d+=[a+(b-a)*t for t in np.linspace(0,1,m+1)[1:]]
            out.append(f(np.array(d)))
    return out
def joins(R):
    g=[Polygon(r).buffer(0) for r in R if not small(r)]; U=unary_union(g); x0,y0,x1,y1=U.bounds; res=[]
    for x in range(int(x0),int(x1),8):
        s=U.intersection(LineString([(x,y0-9),(x,y1+9)])); k=len(getattr(s,'geoms',[1]))
        res.append((x,k,round(s.length),round(s.centroid.y) if s.length else None))
    return res
def d(R):
    s=''
    for r in R: s+='M'+'L'.join(f'{a:.1f} {-b:.1f}' for a,b in r)+'Z'
    return s
def bounds(R): A=np.vstack(R); return A[:,0].min(),A[:,1].min(),A[:,0].max(),A[:,1].max()
