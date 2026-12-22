# يركب باقات الورد من قطع yarn.py: python3 tools/crochet/comp.py <مجلد البطاقة>
import sys,os,tempfile
from PIL import Image,ImageFilter
D=os.path.join(tempfile.gettempdir(),'crochet')+'/'; O=sys.argv[1].rstrip('/')+'/'
I={k:Image.open(f'{D}{k}.png') for k in('r1','r2','r3','r4','r5','l1','l2')}
def comp(name,W,H,items,q=86):
    P=14; W+=2*P; H+=2*P; items=[(k,x+P,y+P,w,r) for k,x,y,w,r in items]   # هامش عشان ما ينقص الظل
    c=Image.new('RGBA',(W,H),(0,0,0,0))
    for k,x,y,w,rot in items:
        i=I[k];i=i.resize((w,round(i.height*w/i.width)),Image.LANCZOS).rotate(rot,expand=True,resample=Image.BICUBIC)
        p=(round(x-i.width/2),round(y-i.height/2))
        sh=Image.new('RGBA',(W,H),(0,0,0,0)); sh.paste((92,48,52,95),(p[0]+5,p[1]+9),i.getchannel('A')); c=Image.alpha_composite(c,sh.filter(ImageFilter.GaussianBlur(8)))
        l=Image.new('RGBA',(W,H),(0,0,0,0)); l.paste(i,p); c=Image.alpha_composite(c,l)
    c.save(O+name,quality=q,method=6); return c
# garland, 2x of 390 wide
g=[('l1',95,175,190,12),('l2',150,95,170,-28),('l2',690,95,170,208),('l1',745,175,190,168),('l1',290,60,160,60),('l2',560,60,160,115),
('l2',235,265,170,215),('l1',610,265,170,-35),
('r4',55,215,82,0),('r5',785,215,82,0),('r2',215,180,215,20),('r3',625,180,215,40),('r1',420,170,290,0),('r5',312,290,92,10),('r4',528,290,92,0)]
a=comp('garland.webp',840,372,[(k,x,y+18,w,r) for k,x,y,w,r in g])
c1=[('l1',95,235,170,70),('l2',300,85,190,5),('l1',250,210,160,-40),('l2',55,95,120,140),('r1',150,130,215,0),('r2',262,150,130,10),('r4',85,250,74,0),('r5',205,240,70,0)]
comp('garland-low.webp',840,372,[(k,x,372-(y+18),w,-r) for k,x,y,w,r in g])
b=comp('corner1.webp',420,340,c1)
c2=[('l2',330,95,170,75),('l1',110,255,190,185),('l1',170,140,160,140),('l2',365,255,120,-40),('r3',270,205,205,0),('r2',155,205,125,30),('r5',335,85,74,0),('r4',215,100,68,0)]
d=comp('corner2.webp',420,340,c2)
