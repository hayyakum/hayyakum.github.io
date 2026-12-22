# يركب باقات الورد من قطع yarn.py: python3 tools/crochet/comp.py <مجلد البطاقة>
import sys,os,math,tempfile
from PIL import Image,ImageDraw,ImageFilter
D=os.path.join(tempfile.gettempdir(),'crochet')+'/'; O=sys.argv[1].rstrip('/')+'/'
I={k:Image.open(f'{D}{k}.png') for k in('r1','r2','r3','r4','r5','l1','l2')}
S=2   # نرسم بدقة مضاعفة ونصغر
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
        pt=bez([(x+P,y+P) for x,y in st],160)
        for k,(x,y) in enumerate(pt):
            o=math.sin(k*.9)*1.1
            for sg,col in((1,(150,156,108,255)),(-1,(176,180,136,255))): d.ellipse([(x-1.5)*S,(y+sg*o-1.5)*S,(x+1.5)*S,(y+sg*o+1.5)*S],fill=col)
    c=c.resize((W,H),Image.LANCZOS)
    for k,x,y,w,rot in items:
        i=I[k]; i=i.resize((w,round(i.height*w/i.width)),Image.LANCZOS).rotate(rot,expand=True,resample=Image.BICUBIC)
        p=(round(x+P-i.width/2),round(y+P-i.height/2)); z=(0,0,0,0)
        sh=Image.new('RGBA',(W,H),z); sh.paste((120,80,80,58),(p[0]+2,p[1]+4),i.getchannel('A')); c=Image.alpha_composite(c,sh.filter(ImageFilter.GaussianBlur(5)))
        l=Image.new('RGBA',(W,H),z); l.paste(i,p); c=Image.alpha_composite(c,l)
    c.save(O+name,quality=q,method=6); return c
def lv(st,t,side,w,k='l1',open_=42):
    """ورقة قاعدتها على الساق st عند t (0..1)، side=1 فوق/يسار الاتجاه و-1 الصوب الثاني"""
    b=bez(st,100); n=int(t*100); (x,y),(x2,y2)=b[min(n,99)],b[min(n,99)+1]
    a=math.degrees(math.atan2(-(y2-y),x2-x))+side*open_; r=math.radians(a)
    return (k,x+math.cos(r)*w*.47,y-math.sin(r)*w*.47,w,a)
def flip(items,H): return [(k,x,H-y,w,-r) for k,x,y,w,r in items]
# غصن ناعم بعرض الشاشة
A=[(420,125),(300,70),(170,180),(40,110)]; B=[(840-x,y) for x,y in A]
it=[lv(A,.93,1,60,'l2'),lv(A,.80,-1,70),lv(A,.68,1,78,'l2'),lv(A,.55,-1,80),lv(A,.42,1,84),
    lv(B,.93,-1,60,'l2'),lv(B,.80,1,70),lv(B,.68,-1,78,'l2'),lv(B,.55,1,80),lv(B,.42,-1,84),
 ('l2',374,50,76,115),('l1',468,50,76,62),('l1',380,196,72,240),('l2',462,196,72,-58),
 ('r4',40,110,38,0),('r5',800,110,38,20),('r2',330,116,108,20),('r3',510,116,108,40),('r1',420,122,142,0)]
comp('garland.webp',840,230,[A,B],it)
comp('garland-low.webp',840,230,[[(x,230-y) for x,y in s] for s in(A,B)],flip(it,230))
C=[(130,120),(210,60),(290,70),(380,40)]; E=[(130,120),(70,190),(80,240),(40,310)]
comp('corner1.webp',420,340,[C,E],[lv(C,.88,-1,56,'l2'),lv(C,.72,1,66),lv(C,.55,-1,72,'l2'),lv(C,.42,1,76),lv(E,.88,1,56,'l2'),lv(E,.72,-1,64),lv(E,.55,1,70),lv(E,.42,-1,74,'l2'),
 ('l1',62,72,72,140),('r4',384,40,36,0),('r5',40,308,36,0),('r1',128,122,132,0),('r2',212,112,86,10)])
F=[(290,220),(210,280),(130,270),(40,300)]; G=[(290,220),(350,150),(340,100),(380,30)]
comp('corner2.webp',420,340,[F,G],[lv(F,.88,-1,56,'l2'),lv(F,.72,1,66),lv(F,.55,-1,72,'l2'),lv(F,.42,1,76),lv(G,.88,1,56,'l2'),lv(G,.72,-1,64),lv(G,.55,1,70),lv(G,.42,-1,74,'l2'),
 ('l1',360,270,72,-40),('r4',36,300,36,0),('r5',380,32,36,0),('r3',292,218,128,0),('r2',208,230,84,30)])
