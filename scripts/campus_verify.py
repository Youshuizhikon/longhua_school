"""Campus acceptance evidence. No scene writes."""
from pathlib import Path
from site_common import ROOT,db,features
from PIL import Image,ImageFont,ImageDraw
import json,sys,csv,subprocess,re,collections,hashlib
import numpy as np,cv2 as cv
cv.setNumThreads(2)
base=ROOT/'reports/CAMPUS'
d=base/'r4'
get=lambda path:json.loads(path.read_text('utf8'))
load=lambda s:get(d/(s+'.json'))
sha=lambda p:hashlib.sha256(p.read_bytes()).hexdigest()
def im(name):return Image.open(d/(name+'.png')).convert('RGB')
def panel(name,title,items,cols,w,h):
    out=Image.new('RGB',(cols*w,66+(h+39)*((len(items)+cols-1)//cols)),'#163034')
    draw=ImageDraw.Draw(out)
    font=lambda size:ImageFont.truetype('C:/Windows/Fonts/msyhbd.ttc',size)
    draw.text((21,11),title,font=font(27),fill='#f8e8be')
    for i,(src,crop,desc) in enumerate(items):
        u,v=i%cols*w,66+i//cols*(h+39)
        img=im(src)
        if crop:img=img.crop(crop)
        img.thumbnail((w-4,h),Image.Resampling.LANCZOS)
        out.paste(img,(u+(w-img.width)//2,v+(h-img.height)//2))
        draw.text((u+8,v+h+4),desc,font=font(18 if h>192 else 14),fill='#f4ecd3')
    out.save(d/(name+'.jpg'),quality=94,subsampling=0)
panel('crops','龙华高级中学    /    午后材质与生活细节',[
('garden',(60,595,672,955),'01   花床土色与绿化覆面'),
('fromTrack',(640,720,1252,1080),'02   跑道磨痕与草皮色差'),
('fromTrack',(950,287,1562,647),'03   粉塔雨迹与深窗'),
('arc',(398,307,1010,667),'04   阳台衣物与外机'),
('garden',(1308,716,1920,1076),'05   检修通道与成组机组'),
('fromTrack',(1189,497,1801,857),'06   灰空间长凳与花箱')],2,562,320)
panel('revision','同机位修正与抬升镜头复核',[
('../r1/45',None,'r1   屋顶步道伸出边界'),('45',None,'r4   分开生成两条步道'),
('../r3/approach',None,'r3   背景板上缘入镜，右下截角'),('approach',None,'r4   调整视点与焦距后完整入画')],2,598,334)
stats=load('stats');z=load('zones');q=load('toggle');extent=load('extent');audit=load('audit')
assert sha(ROOT/'longhua_school.blend')==z['source']
assert sha(d/'Campus.blend')==z['copy']==sha(ROOT/'tmp/campus_portability_r4/Campus.blend')
assert not any(extent[k] for k in ('outside','track_low','courts_low','road_low'))
assert all(a['err']<.02 for a in extent['site'].values())
assert not q['fake_user_missing'] and len(q['packed'])==16 and not z['missing'] and load('before')==load('after')
assert all(a[1]==0 for a in q['zones'].values())
assert all(not audit[k] for k in ('duplicate_mesh_groups','warnings','missing_dependencies','heavy_modifiers','orphan_meshes'))
for k in ['site_plan.json','site_plan.png','SITE_PLAN.md']:
    rel=('docs/' if k.endswith('.md') else 'reports/')+k
    assert sha(ROOT/rel)==sha(ROOT/'reports/VIDEO_REVIEW/roof/recheck'/rel)
assert 'VERIFY RESULT OK' in (ROOT/'reports/VIDEO_REVIEW/roof/recheck/plan.log').read_text('utf8')
assert len(features)==31 and len(db['open_questions'])==11 and not set(features)&{'FB','EC'}
H=np.array(db['meta']['satellite']['homography']+[0,1]).reshape(3,3)
assert H.ravel()[:7].tolist()==get(ROOT/'tmp/sat_h7.json')['h7']
points=np.c_[np.linspace(0,1466,10),np.array([0,708,375,79,155,876,994,512,233,1050]),np.ones(10)]
rev=points@H.T@np.linalg.inv(H).T;err=float(abs(rev/rev[:,2:]-points).max())
assert err<.01
reread=float(cv.absdiff(np.array(im('portable')),np.array(im('hero'))).mean());assert reread<1
print('control',err,'portable',reread,'zones',len(q['zones']))
poses=np.array(load('lift'))
assert poses.shape==(48,7) and abs(np.diff(poses[:,:3],axis=0).std(axis=0)).max()<.00001
times=list(csv.reader((d/'times.csv').open()))
lift=[row for row in times if row[0].startswith("lift/")]
assert len(lift)==48 and [row[0] for row in lift]==['lift/%03d'%i for i in range(48)]
for i,row in enumerate(lift):
    assert row[3]=='BLENDER_EEVEE' and float(row[4])==27
    assert np.max(abs(np.array(row[6:],float)-poses[i,:6]))<.00001
video=d/'Campus_1080p.mp4'
if not video.exists():
    subprocess.run(['ffmpeg','-loglevel','error','-framerate','24','-threads','2','-i',str(d/'lift/%03d.png'),'-c:v','libx264','-threads','3','-vf','scale=out_color_matrix=bt709','-colorspace','bt709','-color_primaries','bt709','-color_trc','bt709','-pix_fmt','yuv420p','-crf','15','-movflags','+faststart','-an',str(video)],check=True)
cap=cv.VideoCapture(str(video))
assert cap.get(cv.CAP_PROP_FPS)==24
delta=[];avg=[];encode=[]
for i in range(48):
    name='lift/%03d'%i
    im1=cv.imread(str(d/(name+'.png')))
    ok,got=cap.read()
    assert ok and got.shape==im1.shape==(1080,1920,3)
    encode.append(float(cv.absdiff(got,im1).mean()))
    if i:delta.append(float(cv.absdiff(last,im1).mean()))
    avg.append(float(cv.cvtColor(im1,cv.COLOR_BGR2GRAY).mean()))
    last=im1
assert not cap.read()[0]
cap.release()
assert max(encode)<6 and min(delta)>0
panel('contact','龙华高级中学    /    抬升试镜    ·    27 mm    ·    24 fps',[('lift/%03d'%i,None,'%02d'%(i+1)) for i in range(48)],6,286,161)
rows=list(csv.reader((d/'resources.csv').open()))
assert all(row[3]=='1' for row in rows)
stats.update(peak_MiB=[max(float(r[j]) for r in rows) for j in (4,5)],min_disk_GiB=[min(float(r[j]) for r in rows) for j in (6,7)],samples=len(rows),max_gap_s=round(max(float(b[0])-float(a[0]) for a,b in zip(rows,rows[1:]) if a[2]==b[2]),4))
assert stats['peak_MiB'][0]<10240 and stats['peak_MiB'][1]<6144 and stats['min_disk_GiB'][0]>20 and stats['max_gap_s']<1
stats.update(lift_s=round(float(np.mean([float(row[1]) for row in lift])),4),lift_mib=round(sum(int(r[2]) for r in lift)/2**20,2),MAEmax=round(max(encode),5),luma=round(float(abs(np.diff(avg)).max()),5),frame_diff=[min(delta),max(delta)],portable_mae=reread,control=err)
(d/'stats.json').write_text(json.dumps(stats,indent=2),'utf8')
print(stats)
