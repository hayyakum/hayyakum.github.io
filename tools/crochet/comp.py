# يركب باقات الورد من قطع yarn.py: python3 tools/crochet/comp.py <مجلد البطاقة>
import sys,os,math,tempfile
from PIL import Image,ImageDraw,ImageFilter
D=os.path.join(tempfile.gettempdir(),'crochet')+'/'; O=sys.argv[1].rstrip('/')+'/'
I={k:Image.open(f'{D}{k}.png') for k in('r1','r2','r3','r4','r5','l1','l2')}
S=3   # نرسم بدقة مضاعفة ونصغر
def bez(p,n=60):
    r=[]
    for i in range(n+1):
        t=i/n;a,b,c_,d=(1-t)**3,3*(1-t)**2*t,3*(1-t)*t*t,t**3
        r.append((a*p[0][0]+b*p[1][0]+c_*p[2][0]+d*p[3][0],a*p[0][1]+b*p[1][1]+c_*p[2][1]+d*p[3][1]))
    return r
def comp(name,W,H,stems,items,q=88):
    P=14; W+=2*P; H+=2*P
    c=Image.new('RGBA',(W*S,H*S),(0,0,0,0)); d=ImageDraw.Draw(c)
    for st in stems:                                   # ساق رفيعة: خيطين ملفوفين
        pt=bez([(x+P,y+P) for x,y in st],420)
        for k,(x,y) in enumerate(pt):
            o=math.sin(k*.9)*.7
            for sg,col in((1,(166,172,126,255)),(-1,(188,193,150,255))): d.ellipse([(x-.8)*S,(y+sg*o-.8)*S,(x+.8)*S,(y+sg*o+.8)*S],fill=col)
    c=c.resize((W,H),Image.LANCZOS)
    for k,x,y,w,rot in items:
        if k in('r1','r2','r3'): w=round(w*.92)
        i=I[k]; i=i.resize((w,round(i.height*w/i.width)),Image.LANCZOS).rotate(rot,expand=True,resample=Image.BICUBIC)
        p=(round(x+P-i.width/2),round(y+P-i.height/2)); z=(0,0,0,0)
        sh=Image.new('RGBA',(W,H),z); sh.paste((150,110,105,16),(p[0]+1,p[1]+2),i.getchannel('A')); c=Image.alpha_composite(c,sh.filter(ImageFilter.GaussianBlur(5)))
        l=Image.new('RGBA',(W,H),z); l.paste(i,p); c=Image.alpha_composite(c,l)
    c.save(O+name,quality=q,method=6); return c
def lv(st,t,side,w,k='l1',open_=42):
    """ورقة قاعدتها على الساق st عند t (0..1)، side=1 فوق/يسار الاتجاه و-1 الصوب الثاني"""
    b=bez(st,100); n=int(t*100); (x,y),(x2,y2)=b[min(n,99)],b[min(n,99)+1]
    a=math.degrees(math.atan2(-(y2-y),x2-x))+side*open_; r=math.radians(a)
    return (k,x+math.cos(r)*w*.47,y-math.sin(r)*w*.47,w,a)
def flip(items,H): return [(k,x,H-y,w,-r) for k,x,y,w,r in items]
def vine(st,n,w0,w1,t0=.06,t1=.95,side=1,open_=38):
    """أوراق متبادلة على الساق، تصغر كل ما قربنا من الطرف"""
    r=[]
    for i in range(n):
        u=i/(n-1); t=t0+(t1-t0)*u; r.append(lv(st,t,side if i%2 else -side,round(w0+(w1-w0)*u),'l1' if i%3 else 'l2',open_-8*u))
    return r
def off(st,t,side,ln,bend=.35):
    """غصين صغير يطلع من الساق وينتهي ببرعم"""
    b=bez(st,100); n=min(int(t*100),99); (x,y),(x2,y2)=b[n],b[n+1]; a=math.atan2(y2-y,x2-x)-side*.75
    e=lambda d,k:(x+math.cos(a+k)*d,y+math.sin(a+k)*d)
    return [(x,y),e(ln*.35,0),e(ln*.7,side*bend*.5),e(ln,side*bend)]
# توزيع ناعم: أغصان رفيعة من طرفين متقابلين وورد متفرق، بدون باقات
# 1) فوق: غصن يدخل من الزاوية اليمين ويمشي فوق، وغصن ثاني ينزل على الطرف
A=[(845,30),(690,105),(520,10),(300,74)]; B=[(800,44),(730,190),(838,300),(772,500)]
a1,a2,b1,b2=off(A,.42,-1,84),off(A,.72,1,66),off(B,.40,1,80),off(B,.70,-1,56)
comp('vine-top.webp',840,540,[A,B,a1,a2,b1,b2],vine(A,7,50,26,.16)+vine(B,7,50,24,.14,side=-1)+vine(a1,2,30,22,.35,.8)+vine(b1,2,30,22,.35,.8)+
 [('r2',742,64,86,10),('r1',776,232,66,30),('r4',300,74,26,0),('r5',*a1[-1],28,0),('r4',*a2[-1],22,20),('r5',772,502,26,0),('r4',*b1[-1],28,0),('r5',*b2[-1],22,0),('r3',560,48,50,0)])
# 2) تحت: مب انعكاس، غصن أطول يطلع على اليسار وواحد قصير على الأرض
C=[(-5,520),(120,430),(-10,300),(66,90)]; D_=[(30,498),(190,560),(330,440),(560,498)]
c1,c2,d1=off(C,.45,-1,86),off(C,.74,1,50),off(D_,.5,1,72)
comp('vine-low.webp',840,540,[C,D_,c1,c2,d1],vine(C,7,50,24,.16)+vine(D_,10,48,24,.14,side=-1)+vine(c1,2,30,22,.35,.8)+vine(d1,2,28,20,.35,.8)+
 [('r1',62,476,88,0),('r3',46,300,56,20),('r2',262,494,58,0),('r5',66,88,26,0),('r4',*c1[-1],28,0),('r5',*c2[-1],22,0),('r4',560,498,26,0),('r5',*d1[-1],26,0)])
# 3) دائرة المسح: طرف دانتيل، وغصن رفيع يلف على طرفها من تحت اليسار
def arc(a,b,R=318,o=350):
    a,b=math.radians(a),math.radians(b); k=4/3*math.tan((b-a)/4)*R
    p,q=(o+R*math.cos(a),o+R*math.sin(a)),(o+R*math.cos(b),o+R*math.sin(b))
    return [p,(p[0]-k*math.sin(a),p[1]+k*math.cos(a)),(q[0]+k*math.sin(b),q[1]-k*math.cos(b)),q]
E,F=arc(138,62),arc(138,214); e1,f1=off(E,.62,1,40),off(F,.6,-1,40)
m=lambda deg,R=318:(350+R*math.cos(math.radians(deg)),350+R*math.sin(math.radians(deg)))
comp('ring-vine.webp',700,700,[E,F,e1,f1],vine(E,7,42,22,.12)+vine(F,7,42,22,.12,side=-1)+
 [('r1',*m(138),70,0),('r2',*m(112),44,0),('r3',*m(166),40,0),('r4',*m(62),24,0),('r5',*m(214),24,0),('r5',*e1[-1],20,0),('r4',*f1[-1],20,0)])
l=Image.open(D+'lace.png').resize((700,700),Image.LANCZOS); al=l.getchannel('A')
l=Image.blend(l.convert('RGB'),Image.new('RGB',l.size,(255,247,243)),.45); l.putalpha(al); l.save(O+'lace.webp',quality=74,method=6)   # أفتح وأنعم
# 4) فاصل رفيع لآخر البطاقة
K=[(20,64),(170,10),(310,110),(470,52)]; k1,k2=off(K,.3,1,40),off(K,.68,-1,42)
comp('sprig.webp',490,130,[K,k1,k2],vine(K,9,34,22,.08,.93)+[('r2',250,60,50,0),('r4',20,64,22,0),('r5',470,52,22,0),('r5',*k1[-1],20,0),('r4',*k2[-1],20,0)])
b=I['r5']; b.resize((96,round(96*b.height/b.width)),Image.LANCZOS).save(O+'bud.webp',quality=88)
