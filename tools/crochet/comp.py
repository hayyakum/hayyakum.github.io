# يجهز قطع الورد (كل وردة بروحها) من yarn.py: python3 tools/crochet/comp.py <مجلد البطاقة>
# الورد يتوزع في الصفحة نفسها (معلق بخيوط رفيعة)، مب في صورة وحدة.
import sys,os,math,tempfile
from PIL import Image,ImageFilter
D=os.path.join(tempfile.gettempdir(),'crochet')+'/'; O=sys.argv[1].rstrip('/')+'/'
I={k:Image.open(f'{D}{k}.png') for k in('r1','r2','r3','r4','r5','l1','l2')}
def comp(name,W,H,items,sh=44):
    c=Image.new('RGBA',(W,H),(0,0,0,0)); z=(0,0,0,0)
    for k,x,y,w,rot in items:
        i=I[k]; i=i.resize((w,round(i.height*w/i.width)),Image.LANCZOS).rotate(rot,expand=True,resample=Image.BICUBIC); p=(round(x-i.width/2),round(y-i.height/2))
        s=Image.new('RGBA',(W,H),z); s.paste((130,90,90,sh),(p[0]+1,p[1]+3),i.getchannel('A')); c=Image.alpha_composite(c,s.filter(ImageFilter.GaussianBlur(4)))
        l=Image.new('RGBA',(W,H),z); l.paste(i,p); c=Image.alpha_composite(c,l)
    c.save(O+name,quality=88,method=6)
for k in('r1','r2','r3','r4','r5'): comp(k+'.webp',160,160,[(k,80,80,140,0)])
comp('leaf.webp',160,90,[('l2',80,45,136,0)],30)
# وردة وحدة بورقتين لدائرة المسح
comp('rose.webp',300,240,[('l1',66,150,104,205),('l2',226,60,100,38),('r1',146,116,140,0)])
l=Image.open(D+'lace.png').resize((700,700),Image.LANCZOS); al=l.getchannel('A')
l=Image.blend(l.convert('RGB'),Image.new('RGB',l.size,(255,247,243)),.45); l.putalpha(al); l.save(O+'lace.webp',quality=74,method=6)
