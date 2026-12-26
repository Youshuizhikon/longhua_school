"""Print QA sheets from actual renders and locally indexed references."""
from m03_verify import F,P,ROOT,font
from PIL import Image,ImageDraw,ImageOps
def sheet(key,title,subtitle,rows):
    w=1696;h=151+len(rows)*530
    im=Image.new('RGB',(w,h),'#142621');d=ImageDraw.Draw(im)
    d.text((32,16),title,font=font(40,True),fill='#f8f4ea')
    d.text((32,83),subtitle,font=font(24),fill='#a9c8b9')
    d.text((1430,28),'M03   /   02',font=font(25,True),fill='#d6e692')
    for i,row in enumerate(rows):
        for j,(label,src,rect) in enumerate(row):
            x,y=32+832*j,143+i*530
            pic=Image.open(src).convert('RGB')
            if rect:pic=pic.crop(rect)
            im.paste(ImageOps.fit(pic,(800,450),method=Image.Resampling.LANCZOS),(x,y))
            d.text((x,y+462),str(2*i+j+1).zfill(2),font=font(24,True),fill='#d6e692')
            d.text((x+55,y+461),label,font=font(25),fill='#f7f2e7')
    im.save(F/(key+'.jpg'),quality=95,subsampling=0)
def view(t,k,box=None,r='r2'):return (t,P/r/(k+'.png'),box)
ref=ROOT/'assets/refs'
def photo(t,f):return t,ref/f,None
sheet('six','图书馆与竹石庭院   /   六视角','Workbench   960 × 540   ·   待定位的局部构造原型，背面和两侧为审查封边。',[
 [view('庭院正面','front'),view('背侧封边','back')],
 [view('左侧','left'),view('右侧','right')],
 [view('俯视与花池轮廓','top'),view('45° 斜上方','45')]])
sheet('details','竹影入廊   /   午后','EEVEE   1920 × 1080   ·   64 采样   ·   AgX   ·   太阳高度 37.994°',[
 [view('弧檐与地面排水沟','detail_arc'),view('花池、矮灯与竹丛','detail_hero')],
 [view('玻璃上的竹影与对侧廊柱','detail_mirror'),view('白檐下的灰色圆柱','detail_column')],
 [view('逆光叶片与竹节','detail_bamboo'),view('石根、落叶与碎石','detail_stone')]])
sheet('reference','立面与庭院   /   影像依据','左侧为已登记的现场影像，右侧为实渲。比较构造关系，未按画面反推校园落位。',[
 [photo('VID1080   /   145 秒','VID1080_145s.jpg'),view('连续挑檐与曲面转角','detail_eave')],
 [photo('VID1080   /   148 秒','VID1080_148s.jpg'),view('窗格、弧檐与花池间的窄路','detail_arc')],
 [photo('WEB_SZNEWS_07   /   庭院实拍','WEB_SZNEWS_07_sunken_court.jpg'),view('三角池、矮灯、竹与景石','detail_hero')]])
sheet('repairs','两轮对照   /   竹丛与玻璃','左列为初版或调试帧，右列为交付版。上两组沿用机位，底行调整了相机后退距离。',[
 [view('R1   玻璃偏暗，只有模糊亮斑','detail_arc',None,'r1'),view('R2   可辨竹影与檐线','detail_arc')],
 [view('R1   探针向墙内移，缺少庭院倒影','test_project_13',None,'r1'),view('R2   探针向庭院侧移，恢复倒影','detail_mirror')],
 [view('R1   竹竿下部过空，池尖被裁','detail_hero',None,'r1'),view('R2   增加中低竹，保留池尖','detail_hero')]])
sheet('crops','细节核对   /   材质与使用痕迹','上三处对照表面变化，下三处记录日常通行、照明与落叶。位置和磨耗均为美术推定。',[
 [view('白檐竖向细痕','detail_arc',(700,16,1596,520)),view('石根深色湿痕','detail_stone',(923,516,1915,1074))],
 [view('灰石压顶、接缝和立面','detail_hero',(437,497,1461,1073)),view('拉手、防撞点与防滑条','detail_doors',(656,325,1552,829))],
 [view('花池尖端照路的矮灯','detail_lamp',(843,357,1787,888)),view('池边扫落的干竹叶','detail_hero',(993,753,1569,1077))]])
