import numpy as np, cv2, re, asyncio, os
from PIL import Image
import matplotlib.colors as mc
SRC='/home/claude/demo/'
V=[ # key, name, hue, ks, kv, groom, bride, f1, f2, extra css
 ('royal','الملكي',None,1,1,'سلطـان','مريـم','سالم أحمد','خالد محمد',''),
 ('olive','الزيتوني',74,.50,.80,'حمـدان','شيخـة','راشد سعيد','علي حسن',''),
 ('rose','الوردي',354,.42,.98,'راشـد','اليازيـة','محمد عبدالله','سيف خليفة',':root{--f-name:"Amiri",serif}.cv-names,.names,footer .n{font-weight:700}'),
 ('sky','السماوي',213,.50,.90,'منصـور','ميثـاء','أحمد يوسف','حمد سلطان',':root{--f-name:"Reem Kufi","Amiri",sans-serif}'),
 ('night','الليلي',32,.30,.20,'زايـد','سلامـة','خليفة ناصر','عبدالله جمعة','#cover .eyebrow,.hint{color:#ecdcae!important}.cv-names.foil{background-image:linear-gradient(100deg,#c9a352,#fff1c4 30%,#d9b866 52%,#fff6d8 76%,#c9a352)!important;filter:none!important}.front,.front .eyebrow,.front .ico{color:#f1e2b8!important}.front h3{color:#f6e7bf}footer .n.foil{background-image:linear-gradient(100deg,#c9a352,#fff1c4 30%,#d9b866 52%,#fff6d8 76%,#c9a352)}footer .d,footer .w{color:#e2c478!important}#demo{display:none}'),
]
def envelope_mask(rgb):
    hsv=mc.rgb_to_hsv(rgb); H,W=hsv.shape[:2]
    e=((hsv[...,1]<0.30)&(hsv[...,2]>0.74)).astype(np.uint8)
    e=cv2.morphologyEx(e,cv2.MORPH_OPEN,np.ones((9,9),np.uint8))
    n,lab,st,_=cv2.connectedComponentsWithStats(e,8)
    k=1+np.argmax(st[1:,cv2.CC_STAT_AREA]); x,y,w,h=st[k,:4]
    m=np.zeros((H,W),np.float32); m[570:981,86:667]=1
    return cv2.GaussianBlur(m,(0,0),1.6),(x,y,w,h)
def grade(rgb,hue,ks,kv,keep=None):
    hsv=mc.rgb_to_hsv(rgb); s=hsv[...,1]
    w=np.ones_like(s)
    if keep is not None: w=1-keep        # the whole envelope (paper, gold lines, seal) keeps its colours
    out=hsv.copy(); out[...,0]=(hue/360.0); out[...,1]=np.clip(s*ks,0,1); out[...,2]=np.clip(hsv[...,2]*kv,0,1)
    g=mc.hsv_to_rgb(out); w=w[...,None]
    return rgb*(1-w)+g*w
cov=np.asarray(Image.open(SRC+'cover2.jpg').convert('RGB')).astype(np.float32)/255
silk=np.asarray(Image.open(SRC+'silk2.jpg').convert('RGB')).astype(np.float32)/255
m,box=envelope_mask(cov); print('envelope box',box,cov.shape)
html=open(SRC+'index.html',encoding='utf-8').read()
for key,name,hue,ks,kv,g,b,f1,f2,css in V:
    os.makedirs(key,exist_ok=True)
    c,s=(cov,silk) if hue is None else (grade(cov,hue,ks,kv,m),grade(silk,hue,ks,kv))
    Image.fromarray((c*255).round().astype(np.uint8)).save(f'{key}/cover2.jpg',quality=90)
    Image.fromarray((s*255).round().astype(np.uint8)).save(f'{key}/silk2.jpg',quality=90)
    avg=(s.reshape(-1,3).mean(0)*255).round().astype(int); champ='#%02x%02x%02x'%tuple(avg)
    h=html.replace('سلطـان',g).replace('مريـم',b).replace('سالم أحمد',f1).replace('خالد محمد',f2)
    h=h.replace("'سلطان مريم'","'"+g.replace('ـ','')+' '+b.replace('ـ','')+"'")
    h=h.replace('family=Amiri:','family=Reem+Kufi:wght@500;700&family=Amiri:')
    h=h.replace('</head>','<style>:root{--champ:'+champ+'}'+css+'</style>\n</head>')
    open(f'{key}/index.html','w',encoding='utf-8').write(h)
    print(key,champ)
