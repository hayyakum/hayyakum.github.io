# ورد وأوراق بنعومة الألوان المايية، وغرزة الكورشيه خفيفة تبين يوم تقرب بس. بدون ظل ولا بروز.
# python3 tools/crochet/wash.py ثم python3 tools/crochet/branch.py <مجلد البطاقة>
import os,math,tempfile
import numpy as np
from PIL import Image,ImageDraw
from scipy.ndimage import gaussian_filter as G
from scipy.interpolate import griddata
D=os.path.join(tempfile.gettempdir(),'crochet')+'/'; N=640
d=dict
class Wash:
    """طبقات صبغ شفافة فوق بعض: كل بتلة تغمّق اللي تحتها شوي، مثل المايي على الورق"""
    def __init__(s,seed): s.r=np.random.default_rng(seed); s.T=np.ones((N,N,3)); s.A=np.zeros((N,N))
    def noise(s,k): n=G(s.r.normal(size=(N,N)),k); return n/n.std()
    def shape(s,P,deep,pale,a=.92,n=13,rows=6,st=.17,cover=.80,jag=.0045):
        """P(u,v)->x,y بوحدة 0..1"""
        us,vs=np.linspace(-1,1,61),np.linspace(.0,1,34); wob=s.r.normal(size=8)
        def Q(u,v): x,y=P(u,v); e=v**5*jag*(math.sin(u*7+wob[0]*3)+.7*math.sin(u*13+wob[1]*3)+.4*math.sin(u*23+wob[2]*3)); return x*N+e*N,y*N+e*N*.8
        E=[Q(-1,v) for v in vs]+[Q(u,1) for u in us]+[Q(1,v) for v in vs[::-1]]
        m=Image.new('L',(N*2,N*2),0); ImageDraw.Draw(m).polygon([(x*2,y*2) for x,y in E],fill=255); m=np.asarray(m.resize((N,N),Image.LANCZOS))/255.
        m=G(m,1.3); pts=[];U=[];V=[]
        for v in vs:
            for u in us: pts.append(Q(u,v)); U.append(u); V.append(v)
        ys,xs=np.nonzero(m>.01); g=griddata(np.array(pts),np.c_[U,V],(xs,ys),method='linear'); b=np.isnan(g[:,0]); g[b]=(1,.95)
        u,v=np.zeros((N,N)),np.zeros((N,N)); u[ys,xs]=g[:,0]; v[ys,xs]=np.clip(g[:,1],0,1)
        row=v*rows; k=np.floor(row); f=row-k; post=u*n/2+.5*(k%2)+(f-.5)*.34*np.where(np.floor(u*n)%2==0,1,-1)
        rib=np.abs(np.sin(np.pi*post))**.6; ln=np.exp(-((f-.02)/.10)**2)+np.exp(-((f-1)/.10)**2)                       # أعمدة وصفوف الغرز
        tex=G((1-rib)*.75+ln*.55,1.1)
        pig=1+.10*s.noise(26)+.05*s.noise(7); rim=np.clip(m-G(m,7),0,1)*m
        t=np.clip(v**1.1+.10*s.noise(40),0,1)[...,None]; col=(np.array(deep,float)*(1-t)+np.array(pale,float)*t)/255
        dens=(m*a*pig*(1+st*(tex-.35)*2.2)+rim*.20)[...,None]
        s.T=1-(1-s.T)*(1-m[...,None]*cover); s.T*=np.clip(1-(1-col)*np.clip(dens,0,1.5),0,1); s.A=np.maximum(s.A,m)
    def petal(s,o,ang,L,W,deep,pale,tilt=(1.,0.),ruf=.05,k=4,ph=0.,bend=0.,rnd=.32,neck=.62,notch=0.,**kw):
        a0=-math.radians(ang); ca,sa=math.cos(a0),math.sin(a0); sq,ta=tilt; ct,st_=math.cos(ta),math.sin(ta)
        def P(u,v):
            x=L*v*(1-rnd*abs(u)**2.6*v-notch*math.exp(-(u/.28)**2)*v**4)*(1+ruf*math.sin(k*u+ph)*v**3); y=u*W*(max(v,0)**neck)*(1-.12*v*v)+bend*L*v*v
            X,Y=ca*x-sa*y,sa*x+ca*y; a,b=X*ct+Y*st_,(-X*st_+Y*ct)*sq; return o[0]+a*ct-b*st_,o[1]+a*st_+b*ct
        s.shape(P,deep,pale,**kw)
    def dots(s,o,R,n,col):
        Y,X=np.mgrid[0:N,0:N]
        for i in range(n):
            q=R*math.sqrt(i/n); a=i*2.4; m=np.clip(6.2-np.hypot(X-(o[0]+q*math.cos(a))*N,Y-(o[1]+q*math.sin(a))*N),0,1)[...,None]*.75
            s.T=s.T*(1-m)+np.array(col)/255*m
    def save(s,out):
        T=np.clip(s.T,0,1); al=np.maximum(1-T.min(-1),s.A*.90); c=(T-(1-al[...,None]))/np.maximum(al[...,None],1e-3)
        im=Image.fromarray(np.dstack([np.clip(c,0,1)*255,al*255]).astype(np.uint8),'RGBA'); b=im.getchannel('A').point(lambda v:255*(v>10)).getbbox(); im.crop(b).save(D+out+'.png')
ROSE,CORAL,BLUSH=((222,128,138),(238,166,170)),((232,148,146),(245,190,186)),((234,164,170),(247,204,205))
OL,OT=(176,172,104),(206,198,138)
def flower(out,pet,pal,tilt=(1.,0.),o=(.5,.5),dots=None,calyx=None,seed=1):
    w=Wash(seed)
    for i,(a,L,W,kw) in enumerate(pet):
        q=.10*((i*7)%3-1); p0,p1=np.array(pal[0],float),np.array(pal[1],float); w.petal(o,a,L,W,p0+(p1-p0)*max(q,0),p1+(p0-p1)*max(-q,0),tilt=tilt,ph=i*1.9+seed,**kw)
    if dots: w.dots(o,*dots)
    if calyx:
        for a in(66,114,90): w.petal((o[0],o[1]+calyx*.62),a,calyx,calyx*.26,OL,OT,ruf=0,rnd=.8,neck=.5,n=5,rows=4,jag=0)
        w.petal((o[0],o[1]+calyx*1.15),90,calyx*.7,calyx*.10,OL,OL,ruf=0,rnd=.1,neck=.15,n=2,rows=2,jag=0)
    w.save(out)
def leaf(out,wid,bend,fat,seed,c0=OL,c1=OT):
    w=Wash(seed); k=math.log(.5)/math.log(fat); mid=lambda t:(.20+.72*t,.5-math.sin(t*math.pi*.9)*bend)
    def P(u,v): x,y=mid(v); return x,y+u*(.0035+wid*math.sin(math.pi*min(max(v,1e-4),1)**k)**1.25)
    w.shape(P,c0,c1,n=5,rows=15,st=.08,jag=0)
    x,y=mid(0); w.petal((.06,y+.012),4,.155,.006,c0,c0,ruf=0,rnd=0,neck=.05,n=2,rows=3,jag=0); w.save(out)
JOBS=[(flower,('p1',[(112,.36,.25,d(k=4)),(26,.41,.155,d(bend=-.12)),(192,.35,.22,d(k=5,bend=.05)),(322,.33,.19,d()),(256,.36,.25,d(k=5))],ROSE),d(tilt=(.80,-.45),seed=3)),
 (flower,('p2',[(66,.40,.23,d()),(156,.35,.22,d(bend=-.06)),(346,.38,.17,d(bend=.10)),(218,.35,.21,d(k=5)),(286,.34,.24,d())],BLUSH),d(tilt=(.74,.45),seed=7)),
 (flower,('s1',[(134,.36,.15,d(bend=.08)),(44,.44,.115,d(bend=-.14)),(94,.41,.21,d(k=5)),(116,.33,.18,d()),(68,.31,.15,d())],ROSE),d(o=(.5,.70),calyx=.13,seed=5)),
 (flower,('s2',[(124,.37,.14,d()),(56,.37,.13,d()),(90,.39,.18,d(k=5)),(102,.29,.17,d())],BLUSH),d(o=(.5,.70),calyx=.13,seed=9)),
 (flower,('b1',[(a,.36+.02*(i%2),.155,d(ruf=.03,notch=.13,jag=.003)) for i,a in enumerate((92,18,166,238,308))],CORAL),d(tilt=(.86,.6),dots=(.032,7,(214,196,120)),seed=2)),
 (flower,('b2',[(a,.35+.02*(i%2),.145,d(ruf=.03,notch=.12,jag=.003)) for i,a in enumerate((80,8,150,224,296))],BLUSH),d(tilt=(.78,-.7),dots=(.032,7,(216,150,150)),seed=4)),
 (flower,('b3',[(146,.30,.09,d(notch=.1,jag=.0025)),(34,.30,.09,d(notch=.1,jag=.0025)),(112,.35,.11,d(notch=.1,jag=.0025)),(68,.35,.11,d(notch=.1,jag=.0025))],CORAL),d(o=(.5,.66),calyx=.15,seed=6)),
 (flower,('u1',[(102,.33,.08,d(rnd=.7,neck=.42,jag=.001)),(80,.32,.075,d(rnd=.7,neck=.42,jag=.001))],ROSE),d(o=(.5,.66),calyx=.22,seed=8)),
 (leaf,('f1',.080,.08,.45,1),{}),(leaf,('f2',.070,-.10,.38,2,(192,184,118),(218,208,152)),{}),(leaf,('f3',.092,.03,.50,3,(184,178,110),(212,203,146)),{}),(leaf,('f4',.055,.13,.42,4,(168,165,98),(196,189,128)),{})]
def go(j): j[0](*j[1],**j[2])
if __name__=='__main__':
    os.makedirs(D,exist_ok=True)
    from multiprocessing import Pool
    with Pool(4) as p: p.map(go,JOBS,chunksize=1)
