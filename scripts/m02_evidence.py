"""Assemble QA boards using the actual Blender outputs and registered stills."""
from site_common import ROOT,json
from PIL import Image,ImageFont,ImageDraw,ImageOps
import cv2,csv,hashlib,sys,numpy as np,collections,statistics,shutil
p=ROOT/'reports/M02'
v=p/'r4'
bg='#12242a';bone='#fcf4e7';teal='#9ec9bd';orange='#f7af90'
def words(d,x,y,t,size=24,c=bone,bold=False):
    f=ImageFont.truetype('C:/Windows/Fonts/'+('msyhbd.ttc' if bold else 'msyh.ttc'),size)
    d.text((x,y),t,font=f,fill=c)
def base(title,sub,h=1770):
    im=Image.new('RGB',(1696,h),bg);d=ImageDraw.Draw(im)
    words(d,32,18,title,41,bone,True);words(d,34,84,sub,24,teal)
    words(d,1396,31,'M02   /   P2    +   B',27,orange,True)
    return im,d
def get(src,rect=None):
    im=Image.open(src).convert('RGB')
    if rect:im=im.crop(rect)
    return im
def board(name,keys,labels,title,sub):
    im,d=base(title,sub)
    for i,k in enumerate(keys):
        a=get(v/(k+'.png'));x=32+(i%2)*832;y=154+(i//2)*536
        im.paste(a.resize((800,450),Image.Resampling.LANCZOS),(x,y))
        words(d,x,y+463,str(i+1).zfill(2),23,orange,True)
        words(d,x+58,y+460,labels[i],25)
    im.save(v/(name+'.jpg'),quality=96,subsampling=0)
def boards():
    board('six',['front','back','left','right','top','45'],['内院正立面','背立面','跑道端楼梯塔','连接端立面','屋顶园路','斜上方总览'],'教学楼与连廊   /   六视角','独立比例原型    ·    Workbench   960 × 540    ·    局部坐标，未在校内落位')
    board('details',['detail_'+x for x in ('sun','court','windows','passage','roof','motto')],['南向试光与落地柱网','院内视角与连廊','深窗套、开启扇与雨痕','转角排水与三角梅','折曲园路与种植岛','校训横幅与架空层'],'教学楼与连廊   /   午后材质','EEVEE    ·    64 采样    ·    AgX    ·    铺装与天空仅供原型审查')
    im,d=base('教学楼与连廊   /   立面依据','左列为 1080p 视频局部，右列为 Blender 实渲。按构造特征对照，摄影机角度有差异。',2230)
    for i,(sec,rect,detail,rr,caption) in enumerate([
        ('029',(1335,668,1695,947),'hero',None,'端部粉塔、窄过渡窗与连续三排横窗'),
        ('034',(76,6,1480,847),'bridge',(0,0,1260,1040),'暖色分隔片、挑窗台、深灰方柱与黄绿栏板'),
        ('188',(0,108,619,947),'tower',(0,0,1160,1080),'转角、横向洞口与涂层旧痕'),
        ('103',(1290,239,1920,600),'roof',None,'不规则种植岛与白色折曲园路')]):
        y=142+i*519
        for j,a in enumerate([get(ROOT/('assets/refs/VID1080_'+sec+'s.jpg'),rect),get(v/('detail_'+detail+'.png'),rr)]):
            x=32+832*j
            im.paste(ImageOps.fit(a,(800,436),Image.Resampling.LANCZOS,centering=(.47,.40)),(x,y))
        words(d,32,y+447,'VID1080   /   '+sec+' s',22,orange,True)
        words(d,321,y+447,caption,22,teal)
        words(d,864,y+447,'detail_'+detail+'.png',22,bone)
    im.save(v/'reference.jpg',quality=95,subsampling=0)
    im,d=base('教学楼与连廊   /   修订记录','左列为修复前，右列为本次交付。各行使用同一局部或同类机位。')
    for i,(old,k,caption) in enumerate([('r1','windows','窗面增加云层倒影与细帘，保留开启扇'),('r1','sun','补全雨水管转折与栏杆端部'),('r3','hero','庭院补光移远，消除地面硬切线')]):
        y=150+i*537
        for j,path in enumerate([p/old/(('test_' if old=='r1' else 'detail_')+k+'.png'),v/('detail_'+k+'.png')]):
            im.paste(get(path).resize((800,450),Image.Resampling.LANCZOS),(32+832*j,y))
        words(d,32,y+461,old.upper()+'    /    '+k,24,orange,True)
        words(d,864,y+461,caption,24,bone)
    im.save(v/'repairs.jpg',quality=95,subsampling=0)
    im,d=base('教学楼与连廊   /   材质与使用痕迹','局部裁切    ·    立面细节为艺术推定，参考图来源见建筑证据表',1320)
    for i,(key,rect,txt) in enumerate([
        ('windows',(0,30,920,436),'深窗台下方的雨水残迹'),('tower',(120,330,1040,736),'楼梯塔的涂层风化'),
        ('passage',(720,371,1640,777),'扶手与栏板的光泽差异'),('flowers',(905,674,1825,1080),'花盆、散落花瓣与干叶'),
        ('motto',(693,353,1613,759),'系在二层栏杆上的校训横幅'),('windows',(0,652,920,1058),'通风中的上悬窗与拉开一角的窗帘')]):
        x=32+i%2*832;y=141+(i//2)*394
        im.paste(get(v/('detail_'+key+'.png'),rect).resize((747,330),Image.Resampling.LANCZOS),(x,y))
        words(d,x,y+337,'%02d   '%(i+1)+txt,22)
    im.save(v/'crops.jpg',quality=96,subsampling=0)
def series(name):
    folder=v/name
    frames=sorted(folder.glob('*.png'))
    assert [f.stem for f in frames]==[str(i).zfill(3) for i in range(144)],len(frames)
    results=[];signatures=[]
    for k in range(3):
        sheet=Image.new('RGB',(1920,810))
        prev=None;diff=[];means=[]
        for j in range(48):
            f=frames[k*48+j]
            rgb=cv2.imread(str(f))
            assert rgb.shape==((540,960,3) if name=='motion' else (1080,1920,3))
            signatures.append(hashlib.sha256(rgb.tobytes()).hexdigest())
            gray=cv2.cvtColor(rgb,cv2.COLOR_BGR2GRAY)
            means.append(float(gray.mean()))
            if prev is not None:diff.append(float(cv2.absdiff(prev,gray).mean()))
            prev=gray
            thumb=cv2.resize(rgb,(240,135),interpolation=cv2.INTER_AREA)
            sheet.paste(Image.fromarray(thumb[:,:,::-1]),(j%8*240,j//8*135))
        sheet.save(v/(name+str(k)+'.jpg'),quality=93)
        results.append(dict(start=k*48,end=k*48+47,delta_min=min(diff),delta_median=statistics.median(diff),delta_max=max(diff),worst_frame=k*48+1+int(np.argmax(diff)),max_brightness_jump=float(np.max(np.abs(np.diff(means))))))
    assert len(set(signatures))==144
    print(name,results)
    (v/(name+'_check.json')).write_text(json.dumps(dict(segments=results,images=signatures),indent=2),'utf8')
def stats():
    report=[]
    for i in range(1,5):
        a=p/('r'+str(i));doc=json.loads((a/'audit.json').read_text('utf8'))
        old=json.loads((a/'audit_prev.json').read_text('utf8'))
        rows=list(csv.reader((a/'resources.csv').open()))
        active=next(int(r[2]) for r in rows if r[1]=='audit')
        rows=[r for r in rows if int(r[2])>=active]
        times={r[0]:(float(r[1]),int(r[2])) for r in csv.reader((a/'times.csv').open())}
        for k,(sec,size) in times.items():assert (a/(k+'.png')).stat().st_size==size
        metric=lambda values:[len(values),round(float(np.mean(values)),5),round(float(np.percentile(values,95)),5)] if values else None
        timeset={k:metric([t for n,(t,z) in times.items() if n in ['front','back','left','right','top','45']]) if k=='six' else metric([t for n,(t,z) in times.items() if n.startswith(k)]) for k in ['six','detail_' if i>2 else 'test_','motion/','reel/']}
        vals=dict(revision=i,objects=doc['counts']['objects'],total_tris=doc['geometry']['total_tris'],assembly=doc['teaching']['evaluated_triangles'],duplicates=doc['duplicate_mesh_groups'],instancing_ratio=doc['geometry']['instancing_ratio'],Mpx=doc['textures']['total_mpx'],MiB=doc['file_size_mb'],load=doc['load_seconds'],samples=len(rows),jobs=len(set(r[2] for r in rows)),max_in_task_gap=round(max(float(b[0])-float(a[0]) for a,b in zip(rows,rows[1:]) if a[2]==b[2]),4),rss=max(float(r[4]) for r in rows),gpu=max(int(r[5]) for r in rows),C=min(float(r[6]) for r in rows),F=min(float(r[7]) for r in rows),times=timeset)
        print(vals);report.append(vals)
    (v/'stats.json').write_text(json.dumps(report,indent=2),'utf8')
if __name__=='__main__':
    for opt in sys.argv[1:]:
        if opt=='boards':boards()
        if opt=='stats':stats()
        if opt in ('motion','reel'):series(opt)