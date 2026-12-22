# ورد وأوراق كورشيه مرسومة بالكود (بدون أي أداة مدفوعة). يحتاج numpy و scipy و Pillow.
# python3 tools/crochet/yarn.py  ثم  python3 tools/crochet/comp.py <مجلد البطاقة>. الألوان (RGB) في آخر الملف.
import numpy as np, math, os, tempfile
from PIL import Image
from scipy.ndimage import gaussian_filter
rng=np.random.default_rng(4)
class Cv:
    def __init__(s,n):
        s.n=n; s.z=np.full((n,n),-1e3,np.float32); s.c=np.zeros((n,n,3),np.float32); s.g=np.ones((n,n),np.float32)
    def strand(s,P,r,col,z,ply=None,taper=.55):
        """yarn tube along points P; z = scalar or per-point height"""
        P=np.asarray(P,float); m=len(P); zz=np.broadcast_to(np.asarray(z,float),(m,))
        L=np.r_[0,np.cumsum(np.hypot(*np.diff(P,axis=0).T))]; T=L[-1] or 1; ply=ply or r*1.15
        col=np.asarray(col,float)*(1+rng.normal(0,.025))
        for i in range(m-1):
            a,b=P[i],P[i+1]; d=b-a; l=math.hypot(*d)
            if l<1e-6: continue
            x0=max(int(min(a[0],b[0])-r-1),0);x1=min(int(max(a[0],b[0])+r+2),s.n)
            y0=max(int(min(a[1],b[1])-r-1),0);y1=min(int(max(a[1],b[1])+r+2),s.n)
            if x0>=x1 or y0>=y1: continue
            Y,X=np.mgrid[y0:y1,x0:x1]; X=X-a[0];Y=Y-a[1]
            t=np.clip((X*d[0]+Y*d[1])/l,0,l); q=(X*d[1]-Y*d[0])/l
            D=np.hypot(X-t*d[0]/l,Y-t*d[1]/l)
            u=(L[i]+t)/T; R=r*(taper+(1-taper)*np.sqrt(np.clip(np.sin(np.pi*np.clip(u,.02,.98)),0,1)))
            k=D<R
            if not k.any(): continue
            h=np.sqrt(np.clip(R*R-D*D,0,None))
            ph=(L[i]+t)/ply+np.arcsin(np.clip(q/np.maximum(R,1e-3),-1,1))*.75
            gr=np.abs(np.sin(np.pi*ph/2))**.45            # plies of the twisted yarn
            fib=np.sin(ph*17+q*.9)*.035
            H=zz[i]+(zz[i+1]-zz[i])*t/l+h*(.72+.28*gr)
            sl=(slice(y0,y1),slice(x0,x1)); k&=H>s.z[sl]
            s.z[sl][k]=H[k]; s.c[sl][k]=col; s.g[sl][k]=(.66+.34*gr+fib)[k]
    def render(s,out):
        a=s.z>-500; f=np.where(a,s.z,s.z[a].min()-14)
        gy,gx=np.gradient(gaussian_filter(f,.8)); gx=np.clip(gx,-2.2,2.2);gy=np.clip(gy,-2.2,2.2)
        n=1/np.sqrt(gx*gx+gy*gy+1.1); lx,ly,lz=-.42,-.58,.70
        dif=np.clip((-gx*lx-gy*ly+lz)*n,0,1)
        ao=1-np.clip((gaussian_filter(f,9)-f)/42,0,.55)-np.clip((gaussian_filter(f,30)-f)/130,0,.3)
        sh=(.76+.38*dif)*(.42+.58*ao)*(.45+.55*s.g)
        c=s.c*sh[...,None]
        c=c+(255-c)*(np.clip(dif-.82,0,1)*.55)[...,None]
        warm=np.array([1.0,.93,.93]); w=np.clip(1-sh,0,1)[...,None]; c=c*(1-w*(1-warm)*1.2)   # soft coloured shadows
        A=gaussian_filter(a.astype(np.float32),.8)*255
        im=np.dstack([np.clip(c,0,255),A]).astype(np.uint8)
        im=Image.fromarray(im,'RGBA'); im=im.crop(im.getbbox()); im=im.resize((im.width//2,im.height//2),Image.LANCZOS); im.save(out); return im
def vst(cv,p,ang,s,r,col,z):
    """one crochet V stitch pointing along ang"""
    ca,sa=math.cos(ang),math.sin(ang)
    for sd in(-1,1):
        q=[]
        for t in np.linspace(0,1,6):
            along=(t-.35)*s*1.5; ac=sd*s*(.08+.46*math.sin(t*1.75))
            q.append((p[0]+ca*along-sa*ac,p[1]+sa*along+ca*ac))
        cv.strand(q,r,col,z+np.sin(np.linspace(.2,2.6,6))*r*.7)
def petal(cv,cx,cy,ang,r0,r1,half,col,z,r,lift=14):
    """fan of double-crochet posts with a chain-stitch scalloped edge"""
    n=max(5,int(half*2*r1/(r*2.15))); col=np.asarray(col,float)
    def edge(u): return r0+(r1-r0)*(1-.42*abs(u)**2.6)
    for i in range(n):
        u=-1+2*(i+.5)/n; th=ang+u*half; e=edge(u); q=[];zz=[]
        for t in np.linspace(0,1,8):
            rr=r0+(e-r0)*t; w=th+(-.05*math.sin(t*3.1))
            q.append((cx+math.cos(w)*rr,cy+math.sin(w)*rr)); zz.append(z+lift*math.sin(t*1.9)*(1-.45*u*u))
        cv.strand(q,r*1.12,col*(.94+.06*(1-abs(u))),np.array(zz),taper=.8)
        # little wrap around each post
        w=th;rr=r0+(e-r0)*.55;hx,hy=-math.sin(w),math.cos(w);bx,by=cx+math.cos(w)*rr,cy+math.sin(w)*rr;o=r*1.0
        cv.strand([(bx-hx*o-hy*o*.5,by-hy*o+hx*o*.5),(bx,by),(bx+hx*o+hy*o*.5,by+hy*o-hx*o*.5)],r*.62,col*1.02,z+lift*.95*(1-.45*u*u)+r*.75)
    m=int(n*1.05)+1
    for i in range(m):
        u=-1+2*i/(m-1); th=ang+u*half; e=edge(u)+r*.6
        u2=u+.02; e2=edge(min(u2,1))+r*.6
        p=(cx+math.cos(th)*e,cy+math.sin(th)*e); p2=(cx+math.cos(ang+u2*half)*e2,cy+math.sin(ang+u2*half)*e2)
        vst(cv,p,math.atan2(p2[1]-p[1],p2[0]-p[0]),r*2.1,r*.92,col*1.05,z+lift*(1-.4*u*u)+r*.5)
def rose(out,pal,N=1300,seed=1,layers=((7,.98),(6,.76),(5,.55),(4,.37)),yarn=.0082):
    global rng; rng=np.random.default_rng(seed); cv=Cv(N); c=N/2; R=N*.43; r=N*yarn
    for k,(n,f) in enumerate(layers):
        off=rng.random()*6.28; col=np.array(pal[min(k,len(pal)-1)],float)
        for j in range(n):
            a=off+j*2*math.pi/n+rng.normal(0,.05)
            petal(cv,c,c,a,R*f*.20,R*f*(1+rng.normal(0,.03)),math.pi/n*1.24,col*(1+rng.normal(0,.025)),k*19+(j%2)*8+j*.5,r*(1-.05*k),lift=9)
    # rolled heart: a spiral of V stitches
    col=np.array(pal[-1],float); th=0.
    while True:
        rr=R*.215*(1-th/(2*math.pi*3.1))
        if rr<r*.7: break
        p=(c+math.cos(th)*rr,c+math.sin(th)*rr); vst(cv,p,th+math.pi/2+.12,r*2.1,r*1.0,col*(1.0+.02*th/6),len(layers)*19+17+th*2)
        th+=r*2.5/max(rr,r*2.2)
    return cv.render(out)
def leaf(out,col,N=1000,seed=1,bend=.12):
    global rng; rng=np.random.default_rng(seed); cv=Cv(N); r=N*.0105; col=np.array(col,float); L=N*.84; x0=N*.08
    mid=lambda t:(x0+L*t,N/2+math.sin(t*math.pi)*-N*bend)
    wid=lambda t:N*.125*math.sin(math.pi*min(max(t,0),1)**.82)**.85
    n=int(L/(r*2.15))
    for sd in(-1,1):
        E=[]
        for i in range(1,n):
            t=i/n; m=mid(t*.93); w=wid(t); tip=(m[0]+w*.42,m[1]+sd*w)
            q=[(m[0]+(tip[0]-m[0])*s,m[1]+(tip[1]-m[1])*s+0) for s in np.linspace(0,1,7)]
            cv.strand(q,r*1.12,col*(.95+.05*math.sin(i)),8+16*np.sin(np.linspace(.1,2.2,7)),taper=.85); E.append(tip)
        E=[mid(0)]+E+[mid(1)]
        E=np.array(E); s=np.r_[0,np.cumsum(np.hypot(*np.diff(E,axis=0).T))]; k=int(s[-1]/(r*2.4)); u=np.linspace(0,s[-1],k); X=np.interp(u,s,E[:,0]);Y=np.interp(u,s,E[:,1])
        for i in range(k-1): vst(cv,(X[i],Y[i]),math.atan2(Y[i+1]-Y[i],X[i+1]-X[i]),r*2.1,r*.9,col*1.07,16)
    for i in range(n):
        a,b=mid(i/n),mid((i+1)/n); vst(cv,a,math.atan2(b[1]-a[1],b[0]-a[0]),r*2.2,r*.95,col*.86,30)
    return cv.render(out)
def lace(out,col,N=1500,seed=9,shells=36):
    """دائرة دانتيل مفتوحة من الوسط: سلسلة، أعمدة رفيعة، وأقواس بطرف بيكو"""
    global rng; rng=np.random.default_rng(seed); cv=Cv(N); c=N/2; col=np.array(col,float); r=N*.0031; R0=N*.415
    P=lambda R,a:(c+math.cos(a)*R,c+math.sin(a)*R)
    for R,k in((R0,1.),(R0+r*9,.99)):
        n=int(2*math.pi*R/(r*2.6))
        for i in range(n): vst(cv,P(R,2*math.pi*i/n),2*math.pi*i/n+math.pi/2,r*2.1,r,col*k,14)
    n=shells*5
    for i in range(n):
        a=2*math.pi*i/n; cv.strand([P(R0+(r*9)*t,a) for t in np.linspace(0,1,5)],r*.95,col*.98,8,taper=.9)
    for j in range(shells):
        a0=2*math.pi*j/shells; w=2*math.pi/shells; Rb=R0+r*10
        for lift,rad in((r*8,.85),(r*15,1.)):
            cv.strand([P(Rb+lift*math.sin(math.pi*t)**.7,a0+w*t) for t in np.linspace(0,1,22)],r*rad,col,12)
        for t in(.3,.5,.7): cv.strand([P(Rb+r*8*math.sin(math.pi*t)**.7,a0+w*t),P(Rb+r*15*math.sin(math.pi*t)**.7,a0+w*t)],r*.7,col*.98,10,taper=.9)
        x,y=P(Rb+r*17.5,a0+w/2); cv.strand([(x+math.cos(q)*r*1.8,y+math.sin(q)*r*1.8) for q in np.linspace(0,6.6,12)],r*.7,col,13,taper=1)
    return cv.render(out)
def veil(im,out,col,a=.72,soft=.10):
    """بطانة شفافة داخل البتلات وتفتيح خفيف للخيط"""
    from scipy.ndimage import binary_fill_holes
    A=np.asarray(im).astype(float); al=A[...,3:]/255; f=gaussian_filter(binary_fill_holes(al[...,0]>.35).astype(float),1.2)[...,None]*a
    yarn=A[...,:3]*(1-soft)+np.array([255,246,244.])*soft; o=al+f*(1-al)
    rgb=(yarn*al+np.array(col,float)*f*(1-al))/np.maximum(o,1e-4)
    im=Image.fromarray(np.dstack([rgb,o*255]).clip(0,255).astype(np.uint8),'RGBA'); im.save(out); return im
def airy(out,pal,n=5,layers=2,N=760,seed=1,y=.0085,threads=3):
    """وردة خفيفة: بتلات مفتوحة (حلقة خيط وخيوط قليلة داخلها) مثل الدانتيل، بدون طبقات كثيفة"""
    global rng; rng=np.random.default_rng(seed); cv=Cv(N); c=N/2; r=N*y
    for k in range(layers):
        R=N*.44*(1-.40*k); off=k*math.pi/n+.2; col=np.array(pal[min(k,len(pal)-1)],float); hw=math.pi/n*.98
        for j in range(n):
            a=off+j*2*math.pi/n+rng.normal(0,.03); z=k*22+j*.5
            def pt(u,f=1.):                      # u: -1..1 حول حافة البتلة
                th=a+hw*math.sin(u*math.pi/2)*(.96 if abs(u)<1 else 1); rr=R*(.16+.84*math.cos(u*math.pi/2)**.42)*(1-.05*math.exp(-(u/.16)**2))*f
                return (c+math.cos(th)*rr,c+math.sin(th)*rr)
            for i in range(threads):
                u=-.62+1.24*i/(threads-1); e=pt(u,.96); b=(c+math.cos(a+u*.25)*R*.12,c+math.sin(a+u*.25)*R*.12)
                cv.strand([(b[0]+(e[0]-b[0])*t,b[1]+(e[1]-b[1])*t) for t in np.linspace(0,1,7)],r*.72,col*1.0,z,taper=.8)
            if layers==1: cv.strand([pt(u,.70) for u in np.linspace(-.8,.8,15)],r*.62,col*1.01,z+r*.8,taper=.8)
            E=np.array([pt(u) for u in np.linspace(-1,1,60)]); q=np.r_[0,np.cumsum(np.hypot(*np.diff(E,axis=0).T))]; m=int(q[-1]/(r*2.5)); g=np.linspace(0,q[-1],m)
            X=np.interp(g,q,E[:,0]); Y=np.interp(g,q,E[:,1])
            for i in range(m-1): vst(cv,(X[i],Y[i]),math.atan2(Y[i+1]-Y[i],X[i+1]-X[i]),r*2.0,r*.85,col*1.01,z+r)
    col=np.array(pal[-1],float)
    for R,m in((N*.045,9),(N*.016,4)):
        for i in range(m):
            t=2*math.pi*i/m; vst(cv,(c+math.cos(t)*R,c+math.sin(t)*R),t+math.pi/2,r*2,r*.95,col,layers*22+14)
    return veil(cv.render(out),out,np.array(pal[0],float)*.6+np.array([255,240,240.])*.4)
def airy_leaf(out,col,N=700,seed=1,bend=.10):
    """ورقة رفيعة مفتوحة: حافة وعرق وخيوط قليلة"""
    global rng; rng=np.random.default_rng(seed); cv=Cv(N); r=N*.0095; col=np.array(col,float); L=N*.86; x0=N*.07
    mid=lambda t:(x0+L*t,N/2-math.sin(t*math.pi)*N*bend); wid=lambda t:N*.105*math.sin(math.pi*t**.85)**.9 if 0<t<1 else 0
    for sd in(-1,1):
        for i in range(1,8):
            t=i/8.6; m=mid(t); e=mid(min(t+.1,1)); w=wid(min(t+.1,.99)); cv.strand([(m[0]+(e[0]-m[0])*s,m[1]+(e[1]+sd*w-m[1])*s) for s in np.linspace(0,1,6)],r*.8,col,6,taper=.8)
        E=np.array([(mid(t)[0],mid(t)[1]+sd*wid(t)) for t in np.linspace(0,1,50)]); q=np.r_[0,np.cumsum(np.hypot(*np.diff(E,axis=0).T))]; k=int(q[-1]/(r*2.5)); g=np.linspace(0,q[-1],k); X=np.interp(g,q,E[:,0]); Y=np.interp(g,q,E[:,1])
        for i in range(k-1): vst(cv,(X[i],Y[i]),math.atan2(Y[i+1]-Y[i],X[i+1]-X[i]),r*2,r*.9,col*1.02,12)
    cv.strand([mid(t) for t in np.linspace(0,1,30)],r*1.0,col*.96,16,taper=.8)
    return veil(cv.render(out),out,col*.5+np.array([250,250,236.])*.5,.7,.05)
if __name__=='__main__':
    D=os.path.join(tempfile.gettempdir(),'crochet')+'/'; os.makedirs(D,exist_ok=True)
    from multiprocessing import Pool
    J=[(airy,(D+'r1.png',[(236,180,191),(243,202,209),(222,150,166)]),dict(seed=1,n=6)),
     (airy,(D+'r2.png',[(246,212,217),(249,224,227),(228,160,174)]),dict(seed=2,n=6)),
     (airy,(D+'r3.png',[(231,168,181),(241,196,204),(250,230,230)]),dict(seed=3,n=5)),
     (airy,(D+'r4.png',[(240,190,199),(222,150,166)]),dict(N=420,seed=5,layers=1,y=.016,threads=3)),
     (airy,(D+'r5.png',[(232,170,183),(251,236,235)]),dict(N=420,seed=6,layers=1,y=.016,threads=3)),
     (lace,(D+'lace.png',(253,246,241)),{}),
     (airy_leaf,(D+'l1.png',(164,171,122)),dict(seed=1)),(airy_leaf,(D+'l2.png',(184,190,146)),dict(seed=2,bend=-.08))]
    with Pool(4) as p:
        for h in [p.apply_async(*j) for j in J]: h.get()
