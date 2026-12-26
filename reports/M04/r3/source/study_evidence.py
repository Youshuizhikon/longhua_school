"""Analytical comparison boards for the two isolated studies, no georeferencing."""
from PIL import Image,ImageDraw,ImageFont
from pathlib import Path
import json
root=Path(__file__).resolve().parents[1]
r=root/'reports';v=r/'VIDEO_REVIEW';q=r/'M03/quad/r3';l=r/'M04/r3'
def font(n):return ImageFont.truetype('C:/Windows/Fonts/msyhbd.ttc',n)
def title(label,sub,h=1140):
    global page,d
    page=Image.new('RGB',(1510,h),'#102c30')
    d=ImageDraw.Draw(page)
    d.text((34,20),label,font=font(34),fill='#ffe7b5')
    d.text((36,77),sub,font=font(22),fill='#d1e7df')
def add(x,y,w,h,path,txt,box=None):
    im=Image.open(path).convert('RGB')
    if box:im=im.crop(box)
    im.thumbnail((w,h))
    page.paste(im,(x+(w-im.width)//2,y+(h-im.height)//2))
    d.text((x+4,y+h+8),txt,font=font(21),fill='#f1eddf')
def save(path):page.save(path,quality=93,subsampling=0)
title('M04     /     建筑候选与相对关系','上方为跑道，左侧为北。框线标示需要核对的屋面范围，未作墙脚配准。',1270)
def mark(x,y,path,areas):
    im=Image.open(path).convert('RGB');im=im.resize((706,398))
    dr=ImageDraw.Draw(im)
    for i,(a,b,c,e) in enumerate(areas):
        co=['#ffcc7a','#7effde','#f4b2ec'][i]
        dr.rectangle((a,b,c,e),outline=co,width=3)
        dr.rectangle((a,b,a+25,b+29),fill=co)
        dr.text((a+7,b+2),str(i+1),fill='#122929',font=font(19))
    page.paste(im,(x,y))
mark(36,132,v/'B114.jpg',[(119,139,244,292),(339,155,424,305),(1,97,84,307)])
mark(768,132,root/'assets/refs/SAT-01.png',[(150,169,226,270),(291,180,357,291),(6,158,75,263)])
for j,txt in enumerate(['B  01:54   /   近俯视观察','SAT-01   /   各自缩放，非等比例']):d.text((38+732*j,542),txt,font=font(23),fill='#dfebea')
for j,(f,n,desc) in enumerate([('C031.5','1   精一楼中翼','竖幅、暖色墙与深窗套'),('B030','2   粉色塔一翼','P2 三排横窗与下层架空'),('B169','3   成德楼长翼','白色墙面与屋顶围网')]):
    x=36+488*j
    add(x,615,465,262,v/(f+'.jpg'),n)
    d.text((x+4,927),desc,font=font(21),fill='#b6d1cd')
for j,t in enumerate(['首选 1 作为窗带构造参考。2 沿用 M02 的独立研究，3 单独核对屋顶场地。','三个候选都没有 D 房号与外墙楼名同框的画面，不能凭此给实验室定址。','来源  /  B 00:30、01:54、02:49，C 00:31.5，SAT-01。模型不制作楼名推定牌。']):
    d.text((38,1023+j*65),t,font=font(23),fill=('#ffda9f' if j==0 else '#c5d8d1'))
save(l/'candidates.jpg')
for folder,label,items in [(q,'四边花池与三角原型',[('match','原机位，观察前沿'),('arc','弧檐与玻璃'),('lamp','矮灯与景石')]),(l,'入口与连廊调整',[('hero','树池与入口比例'),('gallery','连廊相机移到窗外'),('life','长凳、花箱与柱贴')])]:
    title(label,'左侧为旧版本，右侧为复核后实渲。后两行部分视角有调整。',1510)
    for j,(k,n) in enumerate(items):
        f=(r/'M03/r2' if folder==q else r/'M04/r1')
        add(35,132+450*j,707,398,f/('detail_'+('hero' if k=='match' else k)+'.png'),'原版   /   '+n)
        add(768,132+450*j,707,398,folder/('detail_'+k+'.png'),'复核版   /   '+n)
    save(folder/'changes.jpg')
for folder,entries in [(l,[('bay','雨迹与窗台分缝',(42,322,785,866)),('gallery','拉丝扶手与栏板',(0,359,771,1050)),('shade','深色柱脚与踏步',(735,406,1413,1050)),('life','柱面张贴',(260,12,810,635)),('life','休息区木凳与花箱',(771,557,1482,1075)),('roof','设备与遮挡',(339,0,1251,526))]),(q,[('arc','檐口竖向雨痕',(266,77,1099,514)),('lamp','砾石与景石底部',(211,345,997,904)),('hero','池沿压顶和拼缝',(333,754,1138,1066)),('lamp','夜间步道矮灯',(560,469,1253,1078)),('arc','贴墙排水',(425,721,1660,1079)),('hero','路面干叶',(1156,780,1892,1079))])]:
    title('局部实渲裁切   /   '+('M04' if folder==l else 'M03'),'前三项检查材质变化，后三项检查使用痕迹与维护设施。',1110)
    for i,(k,n,box) in enumerate(entries):
        add(30+i%3*489,134+i//3*474,469,384,folder/('detail_'+k+'.png'),str(i+1)+'    '+n,box)
    save(folder/'crops.jpg')
