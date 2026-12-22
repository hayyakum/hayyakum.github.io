# ورد كورشيه مفتوح بشكل طبيعي: بتلات قليلة وعريضة مب متساوية، من جدام ومن الجنب، وبراعم وأوراق طويلة بعنق.
# python3 tools/crochet/bloom.py ثم branch.py. كل قطعة تنرسم بغرز (صفوف أعمدة مزدوجة وطرف سلسلة) من yarn.py.
import os,math,tempfile
import numpy as np
import yarn
from yarn import Cv,vst
from scipy.ndimage import gaussian_filter
D=os.path.join(tempfile.gettempdir(),'crochet')+'/'
mix=lambda a,b,t:np.array(a,float)*(1-t)+np.array(b,float)*t
def petal(cv,o,ang,L,W,z,r,deep,pale,tilt=(1.,0.),cup=16,ruf=.05,k=5,ph=0.,bend=0.,rnd=.42,neck=.62,rows=6):
    """بتلة: o القاعدة، L الطول، W نص العرض، tilt=(ضغطة المنظور، زاويته)"""
    ca,sa=math.cos(ang),math.sin(ang); sq,ta=tilt; ct,st=math.cos(ta),math.sin(ta)
    def P(u,v):
        x=L*v*(1-rnd*abs(u)**2.4*v)*(1+ruf*math.sin(k*u+ph)*v**3); y=u*W*(max(v,0)**neck)*(1-.10*v*v)+bend*L*v*v
        X,Y=ca*x-sa*y,sa*x+ca*y; a,b=(X*ct+Y*st),(-X*st+Y*ct)*sq
        return (o[0]+a*ct-b*st,o[1]+a*st+b*ct)
    Z=lambda u,v:z+cup*math.sin(v*2.2)+cup*.55*math.sin(k*u*1.1+ph)*v*v
    ed=np.linspace(.03,1,rows+1)
    for j in range(rows):
        v0,v1=ed[j],ed[j+1]; w=W*((v0+v1)/2)**neck; n=max(3,int(2*w/(r*1.6)))
        for i in range(n):
            u=-1+2*(i+.5)/n; lean=.55/n*(1 if i%2 else -1); q=[];zz=[]
            for t in np.linspace(-.12,1.06,6):
                v=v0+(v1-v0)*t; uu=u*.97-lean*(1-t); q.append(P(uu,v)); zz.append(Z(uu,v)+r*1.25*math.sin(max(t,0)*2.9)+j*.35)
            cv.strand(q,r,mix(deep,pale,min(1,((v0+v1)/2)**1.25+.05*math.sin(u*9+j))),np.array(zz),taper=.72)
    C=[P(-1,v) for v in np.linspace(.12,1,26)]+[P(u,1) for u in np.linspace(-1,1,60)]+[P(1,v) for v in np.linspace(1,.12,26)]
    V=[(-1,v) for v in np.linspace(.12,1,26)]+[(u,1) for u in np.linspace(-1,1,60)]+[(1,v) for v in np.linspace(1,.12,26)]
    C=np.array(C); s=np.r_[0,np.cumsum(np.hypot(*np.diff(C,axis=0).T))]; m=int(s[-1]/(r*2.1)); g=np.linspace(0,s[-1],m)
    zz=np.interp(g,s,[Z(*q) for q in V]); X=np.interp(g,s,C[:,0]);Y=np.interp(g,s,C[:,1]); vv=np.interp(g,s,[q[1] for q in V])
    for i in range(m-1): vst(cv,(X[i],Y[i]),math.atan2(Y[i+1]-Y[i],X[i+1]-X[i]),r*1.7,r*.74,mix(deep,pale,vv[i]**1.2)*1.015,zz[i]+r*.7)
def knots(cv,o,R,n,r,col,z):
    for i in range(n):
        a=i*2.4; q=R*math.sqrt(i/n); x,y=o[0]+q*math.cos(a),o[1]+q*math.sin(a)
        cv.strand([(x+math.cos(t)*r*.9,y+math.sin(t)*r*.9) for t in np.linspace(0,6.6,9)],r*.8,col,z+(1-q/R)*r,taper=1)
def bloom(out,petals,deep,pale,N=1200,r=.0062,tilt=(1.,0.),o=(.5,.5),heart=None,calyx=None,seed=1):
    """petals: (زاوية بالدرجات، طول، نص عرض، ارتفاع، خيارات)"""
    yarn.rng=np.random.default_rng(seed); cv=Cv(N); O=(o[0]*N,o[1]*N); r*=N
    if calyx:
        ln,col=calyx
        for i,a in enumerate((62,118,90)): petal(cv,(O[0],O[1]+N*.075),-math.radians(a),N*ln,N*.040,150+i*6,r*.85,np.array(col)*.92,col,cup=8,ruf=0,rnd=.75,neck=.5,rows=4)
        cv.strand([(O[0],O[1]+N*t) for t in np.linspace(.04,.13,5)],r*2.2,col,150,taper=.8)
    for i,(a,L,W,z,kw) in enumerate(petals):
        t=.10*((i*7)%3-1); petal(cv,O,-math.radians(a),N*L,N*W,z,r,mix(deep,pale,max(0,t)),mix(pale,deep,max(0,-t)+.04*(i%2)),tilt=tilt,ph=i*1.9+seed,**kw)
    if heart: knots(cv,O,N*heart[0],heart[1],r*1.05,np.array(heart[2],float),max(p[3] for p in petals)+26)
    im=cv.render(D+out+'.png'); return im
def leaf(out,col,tip,N=1000,wid=.095,bend=.10,seed=1,fat=.42):
    """ورقة طويلة ناعمة: عنق رفيع، أعرض شي عند fat، وطرف مدبب"""
    yarn.rng=np.random.default_rng(seed); cv=Cv(N); r=N*.0078; L=N*.70; x0=N*.20; k=math.log(.5)/math.log(fat)
    mid=lambda t:(x0+L*t,N/2-math.sin(t*math.pi*.9)*N*bend)
    w=lambda t:N*wid*math.sin(math.pi*min(max(t,1e-4),1)**k)**1.15
    n=int(L/(r*1.8))
    for sd in(-1,1):
        E=[mid(0)]
        for i in range(1,n):
            t=i/n; m=mid(max(t-.05,0)); e=mid(min(t+.05,1)); y=w(t); q=[(m[0]+(e[0]-m[0])*s,m[1]+(e[1]-m[1])*s+sd*y*s) for s in np.linspace(0,1,6)]
            cv.strand(q,r*1.05,mix(col,tip,t),8+13*np.sin(np.linspace(.1,2.3,6)),taper=.85); E.append(q[-1])
        E=np.array(E+[mid(1.0)]); s=np.r_[0,np.cumsum(np.hypot(*np.diff(E,axis=0).T))]; m=int(s[-1]/(r*2.3)); g=np.linspace(0,s[-1],m); X=np.interp(g,s,E[:,0]);Y=np.interp(g,s,E[:,1])
        for i in range(m-1): vst(cv,(X[i],Y[i]),math.atan2(Y[i+1]-Y[i],X[i+1]-X[i]),r*1.8,r*.72,mix(col,tip,i/m)*1.03,13)
    cv.strand([mid(t) for t in np.linspace(0,.96,30)],r*.95,np.array(col,float)*.93,21,taper=.4)
    y0=mid(0)[1]; cv.strand([(N*.06,y0+N*.012),(N*.13,y0+N*.010),(x0+4,y0)],r*1.15,np.array(col,float)*.95,10,taper=.9)
    return cv.render(D+out+'.png')
d=dict
ROSE,ROSE2,BLUSH=((206,122,142),(238,184,196)),((190,100,124),(228,160,176)),((232,170,184),(250,224,227))
OL,OT=(150,150,98),(188,184,132)
JOBS={
 # وردة مفتوحة مايلة: خمس بتلات عريضة، وحدة منها طالعة على جنب
 'p1':(bloom,([(112,.37,.235,0,d(k=4)),(24,.42,.165,20,d(bend=-.12,k=4)),(192,.36,.215,44,d(k=5,bend=.05)),(322,.33,.195,74,d(k=4)),(256,.36,.235,104,d(k=5))],*ROSE),d(tilt=(.74,-.45),heart=(.028,9,(178,92,114)),seed=3)),
 'p2':(bloom,([(66,.40,.225,0,d(k=4)),(156,.35,.215,26,d(k=4,bend=-.06)),(346,.38,.185,46,d(k=4,bend=.10)),(218,.35,.20,78,d(k=5)),(286,.34,.235,106,d(k=4))],*BLUSH),d(tilt=(.68,.45),heart=(.027,8,(214,140,156)),seed=7)),
 # من الجنب: كوب مفتوح طالع من كاس أخضر
 's1':(bloom,([(128,.40,.15,0,d(k=4,bend=.08)),(52,.45,.13,6,d(k=4,bend=-.12)),(92,.44,.20,22,d(k=5)),(112,.35,.185,50,d(k=4,bend=.05)),(68,.33,.15,66,d(k=4,bend=-.06))],*ROSE),d(o=(.5,.74),calyx=(.15,(158,158,106)),seed=5)),
 's2':(bloom,([(122,.38,.13,0,d(k=4)),(58,.38,.13,8,d(k=4)),(90,.41,.17,24,d(k=5)),(100,.31,.18,52,d(k=4))],*BLUSH),d(o=(.5,.72),calyx=(.15,(158,158,106)),seed=9)),
 # زهور صغيرة: خمس بتلات بينهم فراغ
 'b1':(bloom,([(92,.37,.140,0,d(ruf=.06)),(20,.35,.145,6,d(ruf=.06)),(166,.36,.13,8,d(ruf=.06)),(236,.35,.145,14,d(ruf=.06)),(306,.36,.13,18,d(ruf=.06))],*ROSE2),d(N=760,r=.0105,tilt=(.86,.6),heart=(.045,7,(246,214,206)),seed=2)),
 'b2':(bloom,([(80,.37,.13,0,d(ruf=.06)),(8,.36,.14,6,d(ruf=.06)),(150,.35,.14,8,d(ruf=.06)),(224,.36,.13,14,d(ruf=.06)),(296,.34,.14,18,d(ruf=.06))],*BLUSH),d(N=760,r=.0105,tilt=(.78,-.7),heart=(.045,7,(206,128,146)),seed=4)),
 'b3':(bloom,([(140,.33,.10,0,d()),(40,.33,.10,4,d()),(112,.38,.11,16,d()),(66,.38,.11,22,d())],*ROSE2),d(N=760,r=.0105,o=(.5,.70),calyx=(.17,(158,158,106)),seed=6)),
 # برعم مسكر
 'u1':(bloom,([(104,.34,.085,0,d(rnd=.6,neck=.42)),(78,.34,.08,14,d(rnd=.6,neck=.42))],*ROSE),d(N=760,r=.0105,o=(.5,.70),calyx=(.24,(158,158,106)),seed=8)),
 'f1':(leaf,(OL,OT),d(seed=1)),'f2':(leaf,((166,164,112),(202,196,146)),d(wid=.075,bend=-.13,seed=2,fat=.36)),
 'f3':(leaf,((158,157,104),(196,190,138)),d(wid=.115,bend=.04,seed=3,fat=.48)),'f4':(leaf,((144,146,94),(180,178,126)),d(wid=.06,bend=.16,seed=4,fat=.4))}
def go(k): f,a,kw=JOBS[k]; f(k,*a,**kw); return k
if __name__=='__main__':
    os.makedirs(D,exist_ok=True)
    from multiprocessing import Pool
    with Pool(4) as p: print(p.map(go,JOBS,chunksize=1))
