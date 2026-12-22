# يركب أغصان ورد طبيعية من قطع wash.py: python3 tools/crochet/branch.py <مجلد البطاقة>
# كل زهرة وورقة تنمسك من عنقها وتنحط على راس ساقها، والسيقان رفيعة وانسيابها هادي، وبدون ظل.
import sys,os,math,tempfile
import numpy as np
from PIL import Image,ImageDraw,ImageFilter
D=os.path.join(tempfile.gettempdir(),'crochet')+'/'; O=sys.argv[1].rstrip('/')+'/'; S=3; OUT=1.8
I={k:Image.open(f'{D}{k}.png') for k in 'p1 p2 s1 s2 b1 b2 b3 u1 f1 f2 f3 f4'.split()}
def anchor(k):
    i=I[k]; a=np.asarray(i.getchannel('A')); h,w=a.shape
    if k[0]=='f': return 1,float(np.nonzero(a[:,3]>90)[0].mean())
    if k[0]=='s' or k in('b3','u1'): return float(np.nonzero(a[-4]>90)[0].mean()),h-1
    return w/2,h/2
A={k:anchor(k) for k in I}
def spline(P,n=50):
    P=np.array(P,float); P=np.vstack([2*P[0]-P[1],P,2*P[-1]-P[-2]]); o=[]
    for i in range(1,len(P)-2):
        a,b,c,d=P[i-1:i+3]; t=np.linspace(0,1,n,endpoint=False)[:,None]
        o.append(.5*(2*b+(c-a)*t+(2*a-5*b+4*c-d)*t*t+(3*b-a-3*c+d)*t**3))
    C=np.vstack(o+[P[-2][None]]); s=np.r_[0,np.cumsum(np.hypot(*np.diff(C,axis=0).T))]; u=np.linspace(0,s[-1],max(int(s[-1]),20))
    return np.c_[np.interp(u,s,C[:,0]),np.interp(u,s,C[:,1])]
class Branch:
    def __init__(s,W,H,seed): s.W,s.H=W,H; s.r=np.random.default_rng(seed); s.st=[]; s.lv=[]; s.fl=[]
    def at(s,C,t):
        i=min(int(t*(len(C)-1)),len(C)-2); j=max(i-3,0); d=C[i+1]-C[j]; return C[i],math.degrees(math.atan2(-d[1],d[0]))
    def stem(s,P,w0=2.4,w1=1.5): C=spline(P); s.st.append((C,w0,w1)); return C
    def leaf(s,p,a,w,k=None): s.lv.append((k or s.r.choice(['f1','f2','f3','f4']),p,w*1.14,a))
    def tip(s,C,w,n=3,sp=44):
        """راس غصين: ورقتين أو ثلاث تفتح من نقطة وحدة"""
        p,a=s.at(C,1)
        for i in range(n): s.leaf(p,a+(i-(n-1)/2)*sp+s.r.uniform(-9,9),w*s.r.uniform(.78,1.12))
    def twig(s,C,t,turn,ln,curl=0,w=52,n=3,sp=44):
        p,a=s.at(C,t); P=[p]
        for k in range(1,4):
            b=math.radians(a+turn+curl*k/3); P.append(P[-1]+np.array([math.cos(b),-math.sin(b)])*ln/3)
        E=s.stem(P,1.9,1.4)
        if n: s.tip(E,w,n,sp)
        return E
    def pairs(s,C,ts,w,op=40):
        for i,t in enumerate(ts):
            p,a=s.at(C,t); q=w*(1-.35*t)
            for sd in((-1,1) if s.r.random()<.55 else ((-1)**i,)): s.leaf(p,a+sd*op*s.r.uniform(.75,1.2),q*s.r.uniform(.8,1.15))
    def flower(s,k,p,w,rot=0,front=1): s.fl.append((k,p,w,rot))
    def head(s,k,C,w,dr=0): p,a=s.at(C,1); s.fl.append((k,p,w,a-90+dr))   # زهرة جانبية على راس ساقها
    def save(s,name,q=90):
        Z=OUT; W,H=int(s.W*Z),int(s.H*Z); c=Image.new('RGBA',(W*2,H*2),(0,0,0,0)); d=ImageDraw.Draw(c); K=2*Z
        for C,w0,w1 in s.st:
            for i,(x,y) in enumerate(C):
                r=(w0+(w1-w0)*i/len(C))/2*(1+.16*math.sin(i*.031+w0*9)); t=.5+.5*math.sin(i*.019+w1*7); d.ellipse([(x-r)*K,(y-r)*K,(x+r)*K,(y+r)*K],fill=(int(176+16*t),int(170+16*t),int(108+20*t),235))
        c=c.resize((W,H),Image.LANCZOS)
        def put(k,p,w,rot,c):
            i=I[k]; f=w*Z/i.width; ax,ay=A[k][0]*f,A[k][1]*f; i=i.resize((max(int(w*Z),4),max(int(i.height*f),4)),Image.LANCZOS); R=int(math.hypot(*i.size))+6
            l=Image.new('RGBA',(2*R,2*R),(0,0,0,0)); l.paste(i,(int(R-ax),int(R-ay))); l=l.rotate(rot,resample=Image.BICUBIC); b=Image.new('RGBA',c.size,(0,0,0,0)); b.paste(l,(round(p[0]*Z-R),round(p[1]*Z-R)))
            u=c.copy(); m=b.getchannel('A').point(lambda v:255-min(255,int(v*1.08))); u.putalpha(Image.composite(c.getchannel('A'),Image.new('L',c.size,0),m)); return Image.alpha_composite(u,b)   # الساق ما تبين من ورا الورد
        for k,p,w,a in s.lv: c=put(k,p,w,a,c)
        for k,p,w,a in s.fl: c=put(k,p,w,a,c)
        c.save(O+name,quality=q,method=6); print(name,c.size,os.path.getsize(O+name)//1024,'KB')
# ===== صفحة الاسم =====
b=Branch(840,1130,21)
P1,P2=(722,600),(418,884)
M=b.stem([(872,176),(800,262),(770,372),(764,486),P1,(652,712),(548,808),P2],1.9,1.6)
N=b.stem([(872,262),(806,330),(748,404),(738,508),P1,(690,694),(590,816),P2],1.5,1.3)
C=b.stem([P2,(306,918),(204,886),(136,786),(108,664),(100,560),(74,474),(80,392)],1.8,1.2)
F=b.stem([P2,(318,884),(232,920),(140,918),(74,866)],1.4,1.1); b.tip(F,54,3)
# فوق يمين
E=b.stem([(800,262),(778,190),(730,132),(700,92)],1.4,1.1); b.head('s2',E,62,14); b.pairs(E,(.32,.58),40)
b.twig(M,.27,66,64,30,46,2,60); b.twig(N,.36,-56,66,-20,46,3); b.twig(M,.10,54,58,20,44,2,60)
# غصين نازل من الوردة الكبيرة
E=b.stem([P1,(758,690),(768,790),(790,890),(780,958)],1.5,1.0); b.pairs(E,(.26,.38,.50,.62,.74,.86),52); b.leaf(E[-1],-100,36)
b.twig(M,.70,58,100,-40,50,2,56); b.twig(M,.82,-50,64,-30,46,3,46)
# تحت: زهور صغيرة وبراعم
E=b.stem([(548,808),(536,896),(484,974),(404,1022)],1.4,1.1); b.pairs(E,(.30,.52,.70),46); b.flower('b1',E[-1]-[6,-3],62,10)
G=b.stem([(524,922),(560,972),(572,1016)],1.2,1.0); b.head('u1',G,20)
G=b.stem([(484,974),(478,1030),(502,1070)],1.2,1.0); b.leaf(G[-1],-50,40); b.leaf(G[-1],-112,36)
# يسار
E=b.stem([(204,886),(206,822),(240,770)],1.4,1.1); b.head('s1',E,74,-8)
b.leaf(b.at(C,.50)[0],126,84,'f4'); b.leaf(b.at(C,.515)[0],64,78,'f2'); b.leaf(b.at(C,.38)[0],148,54)
b.pairs(C,(.62,.70,.78,.87),48); b.flower('b2',C[-1]-[0,8],58,30)
E=b.twig(C,.70,-44,74,16,40,0); b.head('u1',E,18)
E=b.stem([(306,918),(262,974),(196,994)],1.3,1.0); b.tip(E,48,3,50)
b.flower('p1',P1,112,8); b.flower('p2',P2,98,-14)
b.save('vine.webp')
i=I['b2'].copy(); i.thumbnail((132,132),Image.LANCZOS); c=Image.new('RGBA',(132,132),(0,0,0,0)); c.paste(i,((132-i.width)//2,(132-i.height)//2)); c.save(O+'bud.webp',quality=88)   # زهرة طرف الاسم
