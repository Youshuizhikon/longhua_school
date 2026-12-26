from site_common import *
OUT=OUT/"single/blender"
OUT.mkdir(exist_ok=True,parents=True)
from PIL import Image,ImageDraw,ImageFont
import cv2,numpy as np,csv
def board(keys,path,title):
    canvas=Image.new('RGB',(1660,1680),'#101e23')
    d=ImageDraw.Draw(canvas)
    def label(x,y,s,size,c):
        d.text((x,y),s,font=ImageFont.truetype('C:/Windows/Fonts/msyh.ttc',size),fill=c)
    label(22,12,'龙华高级中学   /   '+title,36,'#faf4e6')
    label(1300,23,'M01    •    SITE    /    B',24,'#9ec3b2')
    for i,(name,caption) in enumerate(keys):
        a=Image.open(OUT/(name+'.png')).convert('RGB')
        a.thumbnail((800,450))
        x=20+(i%2)*820;y=95+(i//2)*526
        canvas.paste(a,(x,y))
        label(x,y+457,'%02d    %s'%(i+1,caption),24,'#e5dfd3')
    canvas.save(OUT/path,quality=94)
board(zip(['front','back','left','right','top','45'],['正面','背面','左侧','右侧','俯视  /  与总图同向','45° 鸟瞰']),'six.jpg','场地六视角')
board(zip(['detail_'+k for k in ['oval','paint','turn','goal','pits','line']],['运动场与球场带','罚球区旋磨','内道褪色','球门前踩踏','树池与落叶','起跑线与道次']),'details.jpg','下午四点半  ·  场地材质')
stats={}
times={k:float(v) for k,v,_ in csv.reader((OUT/'times.csv').open())}
for prefix in ('detail_','motion/',''):
    t=[v for k,v in times.items() if (k.startswith(prefix) if prefix else k in ['front','back','left','right','top','45'])]
    stats[prefix or 'six']=[len(t),np.mean(t),np.percentile(t,95)]
for k in range(3):
    a=Image.new('RGB',(1920,1620))
    diffs=[];previous=None
    for i in range(48):
        p=OUT/('motion/%03d.png'%(i+48*k))
        im=cv2.imread(str(p))
        assert im.shape==(540,960,3)
        gray=cv2.cvtColor(im,cv2.COLOR_BGR2GRAY)
        if previous is not None:diffs.append(float(cv2.absdiff(gray,previous).mean()))
        previous=gray
        a.paste(Image.open(p).resize((240,135)),(i%8*240,i//8*135))
    a.crop((0,0,1920,810)).save(OUT/('motion%d.jpg'%k),quality=91)
    stats['segment%d'%k]=[min(diffs),np.median(diffs),max(diffs)]
    assert min(diffs)>0 and max(diffs)<2*np.median(diffs)
(OUT/'stats.json').write_text(json.dumps(stats,indent=2))
print(stats)
