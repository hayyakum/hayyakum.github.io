# يركب غصن حي متصل من قطع yarn.py: python3 tools/crochet/comp.py <مجلد البطاقة>
# الساق منحنى يمر على نقاط، ومعاه ساق ثانية تلتف عليه، والأوراق والورد يطلعون من الساق نفسها.
import sys,os,math,tempfile
import numpy as np
from PIL import Image,ImageDraw,ImageFilter
D=os.path.join(tempfile.gettempdir(),'crochet')+'/'; O=sys.argv[1].rstrip('/')+'/'
def tint(i,c,a):
    al=i.getchannel('A'); r=Image.blend(i.convert('RGB'),Image.new('RGB',i.size,c),a); r.putalpha(al); return r
I={k:Image.open(f'{D}{k}.png') for k in('r1','r2','r3','r4','r5','l1','l2')}
I['l1']=tint(I['l1'],(178,184,132),.28); I['l2']=tint(I['l2'],(200,203,158),.25); I['l3']=tint(I['l2'],(206,196,140),.35)
S=3
def spline(P,n=60):
    P=np.array(P,float); P=np.vstack([2*P[0]-P[1],P,2*P[-1]-P[-2]]); o=[]
    for i in range(1,len(P)-2):
        a,b,c,d=P[i-1:i+3]; t=np.linspace(0,1,n,endpoint=False)[:,None]
        o.append(.5*(2*b+(c-a)*t+(2*a-5*b+4*c-d)*t*t+(3*b-a-3*c+d)*t**3))
    C=np.vstack(o+[P[-2][None]]); s=np.r_[0,np.cumsum(np.hypot(*np.diff(C,axis=0).T))]; u=np.linspace(0,s[-1],max(int(s[-1]/2),20))
    return np.c_[np.interp(u,s,C[:,0]),np.interp(u,s,C[:,1])]
class Branch:
    def __init__(s,W,H,seed): s.W,s.H=W,H; s.r=np.random.default_rng(seed); s.st=[]; s.lv=[]; s.fl=[]
    def at(s,C,t):
        i=min(int(t*(len(C)-1)),len(C)-2); d=C[i+1]-C[i]; return C[i],math.degrees(math.atan2(-d[1],d[0]))
    def stem(s,P,w0=2.2,w1=1.1): C=spline(P); s.st.append((C,w0,w1)); return C
    def twin(s,C,amp,waves,w0=1.6,w1=.9,ph=0.):
        """ساق ثانية تلتف حول الأولى"""
        d=np.gradient(C,axis=0); d/=np.hypot(*d.T)[:,None]; u=np.linspace(0,1,len(C)); o=np.sin(u*waves*math.pi*2+ph)*amp*(.6+.4*np.sin(u*7+1))
        T=C+np.c_[-d[:,1],d[:,0]]*o[:,None]; s.st.append((T,w0,w1)); return T
    def leaf(s,p,a,w,k=None,thin=.72): s.lv.append((k or s.r.choice(['l1','l1','l2','l2','l3']),p[0],p[1],w,a,thin))
    def leaves(s,C,n,w0,w1,t0=.05,t1=.97,op=(26,52)):
        sd=1
        for i in range(n):
            t=t0+(t1-t0)*(i+s.r.uniform(-.28,.28))/max(n-1,1); t=min(max(t,0),.99); p,a=s.at(C,t); w=(w0+(w1-w0)*t)*s.r.uniform(.78,1.2)
            s.leaf(p,a+sd*s.r.uniform(*op),w); sd=-sd if s.r.random()<.85 else sd
    def sprig(s,C,n,w0,w1):
        """غصين بأوراق صغيرة متقابلة"""
        for i in range(n):
            t=.16+.80*i/(n-1); p,a=s.at(C,t); w=w0+(w1-w0)*t
            for sd in(-1,1): s.leaf(p,a+sd*s.r.uniform(34,48),w*s.r.uniform(.88,1.1),thin=.8)
        p,a=s.at(C,.99); s.leaf(p,a,w1*.95,thin=.8)
    def side(s,C,t,turn,ln,curl=0.,w=1.2):
        """عنق يطلع من الساق: يرجع المنحنى"""
        p,a=s.at(C,t); a=math.radians(a); P=[p]
        for k in range(1,5):
            b=a+math.radians(turn)*min(1,.45+k*.18)+math.radians(curl)*k/4; P.append(P[-1]+np.array([math.cos(b),-math.sin(b)])*ln/4)
        return s.stem(P,w,.8)
    def flower(s,k,p,w,rot=0,sq=1.): s.fl.append((k,p[0],p[1],w,rot,sq))
    def bud(s,C,t,turn,ln,k,w,curl=0,lf=1):
        E=s.side(C,t,turn,ln,curl); s.flower(k,E[-1],w,s.r.uniform(0,60),s.r.uniform(.8,1))
        for i in range(lf): p,a=s.at(E,.45+.2*i); s.leaf(p,a+(-1)**i*42,w*.95)
    def save(s,name,q=86,sh=26):
        W,H=s.W,s.H; c=Image.new('RGBA',(W*S,H*S),(0,0,0,0)); d=ImageDraw.Draw(c)
        for C,w0,w1 in s.st:
            for sg,col in((1,(158,164,114,255)),(-1,(186,190,146,255))):
                for i,(x,y) in enumerate(C):
                    r=(w0+(w1-w0)*i/len(C))*.62; o=math.sin(i*1.1)*r*.55*sg; d.ellipse([(x+o-r)*S,(y+o-r)*S,(x+o+r)*S,(y+o+r)*S],fill=col)
        c=c.resize((W,H),Image.LANCZOS); z=(0,0,0,0)
        def put(i,x,y,sh,c):
            p=(round(x-i.width/2),round(y-i.height/2)); box=(p[0]-10,p[1]-10,p[0]+i.width+12,p[1]+i.height+14); l=Image.new('RGBA',(box[2]-box[0],box[3]-box[1]),z); s2=l.copy()
            s2.paste((130,92,88,sh),(11,13),i.getchannel('A')); s2=s2.filter(ImageFilter.GaussianBlur(3)); l.paste(i,(10,10)); l=Image.alpha_composite(s2,l)
            b=Image.new('RGBA',c.size,z); b.paste(l,box[:2]); return Image.alpha_composite(c,b)
        for k,x,y,w,a,th in s.lv:
            i=I[k]; w=max(int(w),12); i=i.resize((w,max(int(i.height*w/i.width*th),5)),Image.LANCZOS).rotate(a,expand=True,resample=Image.BICUBIC); r=math.radians(a)
            c=put(i,x+math.cos(r)*w*.47,y-math.sin(r)*w*.47,sh//2,c)
        for k,x,y,w,rot,sq in s.fl:
            i=I[k]; i=i.resize((int(w),int(w*sq)),Image.LANCZOS).rotate(rot,expand=True,resample=Image.BICUBIC); c=put(i,x,y,sh+14,c)
        c.save(O+name,quality=q,method=6); print(name,c.size)
# ===== 1) صفحة الاسم: غصن واحد يدخل من طرف اليمين، ينزل بهدوء ويحضن الكلام من تحت، ويرتفع طرفه يسار =====
b=Branch(840,1460,11)
M=b.stem([(870,96),(806,210),(764,380),(784,560),(800,740),(766,930),(690,1100),(560,1240),(400,1318),(250,1306),(140,1222),(84,1090),(70,960)],2.6,1.2)
T=b.twin(M,15,4.2,1.8,.9)
b.leaves(M,24,74,40,.03,.98); b.leaves(T,13,56,34,.08,.92)
b.flower('r2',b.at(M,.075)[0],92,20,.94); b.flower('r1',b.at(M,.47)[0],118,0,.96); b.flower('r3',b.at(T,.665)[0],84,30,.9); b.flower('r2',b.at(M,.83)[0],74,10,.86)
b.bud(M,.27,34,64,'r4',34,20); b.bud(M,.375,-40,84,'r4',40,26); b.bud(T,.60,46,92,'r5',46,-34); b.bud(M,.73,48,110,'r4',44,-30,2); b.bud(M,.90,44,70,'r5',36,16)
b.flower('r5',M[-1],38,0,.92)
E=b.side(M,.50,26,250,34,1.5); b.sprig(E,8,40,22)                 # غصين نازل من الوردة الكبيرة
E=b.side(M,.625,42,220,-46,1.4); b.leaves(E,9,46,26,.12,.98,(22,40)); b.flower('r4',E[-1],30)
E=b.side(M,.775,56,190,-60,1.3); b.sprig(E,6,34,20)
E=b.side(M,.035,-78,270,-16,1.4); b.leaves(E,8,46,26,.2,.98); b.flower('r4',E[-1],34)   # فرع فوق ناعم صوب اليسار
b.save('vine.webp')
# ===== 2) دائرة المسح: الغصن يلف من تحت الدائرة ويطلع طرفيه برع =====
m=lambda g,R=322:(420+R*math.cos(math.radians(g)),420+R*math.sin(math.radians(g)))
r=Branch(840,840,5)
A=r.stem([(826,300),m(6,344),m(30,326),m(56),m(84),m(112),m(138,326),m(160,342),(30,440)],2.2,1.1); B=r.twin(A,11,3.1,1.5,.9,.6)
r.leaves(A,19,62,34,.04,.97); r.leaves(B,8,46,30,.1,.9)
r.flower('r1',r.at(A,.60)[0],100,0,.96); r.flower('r2',r.at(A,.43)[0],68,20,.9); r.flower('r3',r.at(A,.77)[0],62,30,.92)
r.bud(A,.20,-34,54,'r4',36,-20); r.bud(A,.50,-40,66,'r5',38,30); r.bud(A,.88,-36,56,'r4',32,20); r.flower('r5',A[-1],32)
E=r.side(A,.66,-44,120,50,1.2); r.sprig(E,5,28,18)
r.save('ring-vine.webp')
# ===== 3) غصين صغير فوق عناوين الأقسام، وغصن لآخر البطاقة =====
s=Branch(380,150,3); A=s.stem([(16,96),(100,62),(190,76),(280,98),(362,52)],1.8,1.); B=s.twin(A,7,1.6,1.3,.8); s.leaves(A,9,44,28,.05,.97); s.leaves(B,4,34,26,.15,.85)
s.flower('r1',s.at(A,.47)[0],62,0,.95); s.bud(A,.66,34,44,'r5',28); s.bud(A,.30,30,40,'r4',26); s.flower('r4',A[0],24); s.save('sprig.webp')
f=Branch(840,330,8); A=f.stem([(-20,120),(110,190),(270,196),(430,150),(590,160),(730,214),(866,170)],2.2,1.6); B=f.twin(A,13,3.2,1.6,1.1); f.leaves(A,17,62,46,.04,.97); f.leaves(B,8,48,36,.1,.9)
f.flower('r1',f.at(A,.50)[0],96,0,.96); f.flower('r2',f.at(A,.31)[0],66,20,.9); f.flower('r3',f.at(A,.72)[0],62,10,.9); f.bud(A,.40,44,66,'r5',36); f.bud(A,.60,-46,70,'r4',36); f.bud(A,.17,40,64,'r4',34); f.bud(A,.84,-40,56,'r5',32)
E=f.side(A,.54,-52,130,30); f.sprig(E,5,28,18); f.save('vine-end.webp')
l=Image.open(D+'lace.png').resize((700,700),Image.LANCZOS); al=l.getchannel('A')
l=Image.blend(l.convert('RGB'),Image.new('RGB',l.size,(255,247,243)),.45); l.putalpha(al); l.save(O+'lace.webp',quality=74,method=6)
