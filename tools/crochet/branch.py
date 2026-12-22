# يركب أغصان ورد طبيعية من قطع bloom.py: python3 tools/crochet/branch.py <مجلد البطاقة>
# كل زهرة وورقة تنمسك من عنقها وتنحط على راس ساقها، والسيقان خيوط رفيعة تتقاطع وتتفرع.
import sys,os,math,tempfile
import numpy as np
from PIL import Image,ImageDraw,ImageFilter
D=os.path.join(tempfile.gettempdir(),'crochet')+'/'; O=sys.argv[1].rstrip('/')+'/'; S=3; OUT=1.4
I={k:Image.open(f'{D}{k}.png') for k in 'p1 p2 s1 s2 b1 b2 b3 u1 f1 f2 f3 f4'.split()}
def soft(i,c,a): al=i.getchannel('A'); r=Image.blend(i.convert('RGB'),Image.new('RGB',i.size,c),a); r.putalpha(al); return r
for k in('f1','f2','f3','f4'): I[k]=soft(I[k],(214,208,160),.20)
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
    def save(s,name,q=88):
        Z=OUT; W,H=int(s.W*Z),int(s.H*Z); c=Image.new('RGBA',(W*2,H*2),(0,0,0,0)); d=ImageDraw.Draw(c); K=2*Z
        for C,w0,w1 in s.st:
            for i,(x,y) in enumerate(C):
                r=(w0+(w1-w0)*i/len(C))/2; d.ellipse([(x-r)*K,(y-r)*K,(x+r)*K,(y+r)*K],fill=(150,150,100,255))
            for i in range(0,len(C)-3,3):                                  # لفة الخيط
                (x,y),(x2,y2)=C[i],C[i+2]; r=(w0+(w1-w0)*i/len(C))*.24; nx,ny=-(y2-y),(x2-x); l=math.hypot(nx,ny) or 1
                d.line([(x+nx/l*r)*K,(y+ny/l*r)*K,(x2-nx/l*r)*K,(y2-ny/l*r)*K],fill=(196,194,146,255),width=2)
        c=c.resize((W,H),Image.LANCZOS)
        def put(k,p,w,rot,sh,c):
            i=I[k]; f=w*Z/i.width; ax,ay=A[k][0]*f,A[k][1]*f; i=i.resize((max(int(w*Z),4),max(int(i.height*f),4)),Image.LANCZOS); R=int(math.hypot(*i.size))+14
            l=Image.new('RGBA',(2*R,2*R),(0,0,0,0)); l.paste(i,(int(R-ax),int(R-ay))); l=l.rotate(rot,resample=Image.BICUBIC)
            m=Image.new('RGBA',l.size,(126,88,84,0)); e=Image.new('L',l.size,0); e.paste(l.getchannel('A').point(lambda v:v*sh//255),(2,4)); m.putalpha(e.filter(ImageFilter.GaussianBlur(4)))
            l=Image.alpha_composite(m,l); b=Image.new('RGBA',c.size,(0,0,0,0)); b.paste(l,(round(p[0]*Z-R),round(p[1]*Z-R))); return Image.alpha_composite(c,b)
        for k,p,w,a in s.lv: c=put(k,p,w,a,34,c)
        for k,p,w,a in s.fl: c=put(k,p,w,a,62,c)
        c.save(O+name,quality=q,method=6); print(name,c.size,os.path.getsize(O+name)//1024,'KB')
# ===== صفحة الاسم =====
b=Branch(840,1130,21)
P1,P2=(706,612),(392,896)
M=b.stem([(872,150),(796,252),(752,380),(758,500),P1,(652,716),(560,800),P2],2.6,2.2)
N=b.stem([(872,236),(770,300),(782,410),(716,520),P1,(610,712),(500,868),P2],2.0,1.8)
b.stem([(770,300),(732,390),(748,470),P1],1.6,1.4)
C=b.stem([P2,(282,934),(188,880),(128,776),(96,650),(106,560),(78,470),(62,404)],2.4,1.5)
F=b.stem([P2,(292,884),(206,916),(118,902),(58,846)],1.9,1.5); b.tip(F,60,3)
# فوق يمين: زهرة جانبية تطلع فوق الاسم
E=b.stem([(796,252),(764,176),(706,122),(672,96)],1.9,1.5); b.head('s2',E,104,12); b.pairs(E,(.34,.62),44)
b.twig(N,.20,-62,74,-20,50,3)
b.twig(M,.30,64,66,30,44,2,60)
b.twig(M,.12,58,60,20,46,2,60)
# غصين نازل من الوردة الكبيرة
E=b.stem([P1,(752,706),(764,810),(796,916),(790,984)],1.9,1.3); b.pairs(E,(.30,.42,.54,.66,.78,.90),58); b.leaf(E[-1],-100,40)
b.twig(M,.70,60,104,-40,52,2,56); b.twig(M,.80,-52,60,-30,48,2,56)
# تحت: زهور صغيرة وبراعم
E=b.stem([(560,800),(540,900),(478,990),(380,1046)],1.8,1.4); b.pairs(E,(.34,.55),50); b.flower('b1',E[-1]-[8,-4],88,10)
G=b.stem([(530,922),(566,980),(574,1030)],1.6,1.3); b.head('u1',G,34)
G=b.stem([(478,990),(470,1050),(498,1090)],1.6,1.3); b.leaf(G[-1],-50,44); b.leaf(G[-1],-110,38)
# يسار: يطلع بخفة ويحضن طرف الاسم
E=b.stem([(188,880),(196,800),(236,748)],1.9,1.5); b.head('s1',E,112,-8)
b.leaf(b.at(C,.52)[0],128,92,'f4'); b.leaf(b.at(C,.53)[0],62,84,'f2'); b.leaf(b.at(C,.40)[0],150,60)
b.pairs(C,(.64,.72,.80,.88),54); b.flower('b2',C[-1]-[0,14],74,30)
E=b.twig(C,.70,-44,82,16,40,0); b.head('u1',E,28)
E=b.stem([(282,934),(240,990),(170,1010)],1.7,1.3); b.tip(E,54,3,50)
b.flower('p1',P1,196,8); b.flower('p2',P2,176,-14)
b.save('vine.webp')
i=I['b2'].copy(); i.thumbnail((132,132),Image.LANCZOS); c=Image.new('RGBA',(132,132),(0,0,0,0)); c.paste(i,((132-i.width)//2,(132-i.height)//2)); c.save(O+'bud.webp',quality=88)   # زهرة طرف الاسم
