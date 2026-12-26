"""Review boards, delta checks, motion test, and audit measurements. Does not run Blender."""
from PIL import Image,ImageDraw,ImageFont
from pathlib import Path
import json,subprocess,cv2 as cv,numpy as np,csv,sys
root=Path(__file__).resolve().parents[1]
folder=root/'reports'/sys.argv[1]
quad='quad' in folder.parts
def font(n):return ImageFont.truetype('C:/Windows/Fonts/msyhbd.ttc',n)
def board(name,label,items,w,h,n=2,bar=48):
    a=Image.new('RGB',(w*n,(h+bar)*((len(items)+n-1)//n)+75),'#112c2c')
    d=ImageDraw.Draw(a)
    d.text((22,14),label,font=font(32),fill='#e4eccd')
    for i,(k,title) in enumerate(items):
        im=Image.open(folder/k).convert('RGB')
        im.thumbnail((w-6,h))
        x=i%n*w;y=75+(i//n)*(h+bar)
        a.paste(im,(x+(w-im.width)//2,y+(h-im.height)//2))
        d.text((x+14,y+h+4),title,font=font(21 if bar>33 else 14),fill='#f1e5c9')
    a.save(folder/(name+'.jpg'),quality=92,subsampling=0)
names=['front','back','left','right','top','45']
title='龙华高级中学   /   空间试摆   ·   未确认定位'
board('six',title+'   /   六视角',[(k+'.png',t) for k,t in zip(names,['正面','背面','左侧','右侧','俯视','45°'])],710,399)
detail=['hero','aerial','fromTrack','garden','reverse','approach','far','arc']
titles=['全校轴测','空中透视','从跑道望向教学楼','九个顶盖与架空廊','背面关系','上升试镜起幅','反向鸟瞰','宿舍转角与设备']
board('detail',title+'   /   午后',[(k+'.png',t) for k,t in zip(detail,titles)],710,399)
def data(path):return json.loads((folder/path).read_text(encoding='utf8'))
def read(k):return cv.imread(str(folder/(k+'.png')))
audit=data('audit.json');prev=data('audit_prev.json')
assert audit['warnings']==[] and not audit['duplicate_mesh_groups'] and not audit['orphan_meshes']
for k in names:assert read(k).shape==(540,960,3)
for k in detail:assert read(k).shape==(1080,1920,3)
rows=list(csv.reader((folder/'resources.csv').open()))
times=list(csv.reader((folder/'times.csv').open()))
stats={'peak_MiB':[max(float(a[j]) for a in rows) for j in (4,5)],'min_disk_GiB':[min(float(a[j]) for a in rows) for j in (6,7)],'samples':len(rows),'max_gap_s':round(max(float(b[0])-float(a[0]) for a,b in zip(rows,rows[1:]) if a[2]==b[2]),4)}
assert all(a[3]=='1' for a in rows)
for k in ('six','detail','motion'):
 vals=[float(a[1]) for a in times if (a[0] in names if k=='six' else (a[0] in detail if k=='detail' else a[0].startswith(k)))]
 if vals:stats[k]=[len(vals),round(float(np.mean(vals)),5)]
def fields(a):
 return [a['counts']['objects'],a['geometry']['total_tris'],a['counts']['mesh_datablocks'],a['duplicate_mesh_groups'],a['geometry']['instancing_ratio'],a['geometry']['shared_object_ratio'],a['textures']['total_mpx'],a['file_size_mb'],a['load_seconds']]
stats['prev']=fields(prev);stats['current']=fields(audit)
stats['delta']=[round(b-a,6) for a,b in zip(fields(prev),fields(audit))]
if (folder/'readback.png').exists():
 stats['readback_rgb_mae']=round(float(cv.absdiff(read('readback'),read('hero')).mean()),4)
if (folder/'motion/047.png').exists():
 seq=[read('motion/%03d'%i) for i in range(48)]
 changes=[cv.absdiff(a,b).mean() for a,b in zip(seq,seq[1:])]
 stats['sequence']={'max_luma_step':round(float(abs(np.diff([cv.cvtColor(a,cv.COLOR_BGR2GRAY).mean() for a in seq])).max()),4),'min_change':round(float(min(changes)),4),'max_change':round(float(max(changes)),4)}
 board('motion',title+'    /    48 帧检查',[('motion/%03d.png'%i,'%02d'%(i+1)) for i in range(48)],236,132,6,26)
 if not (folder/'preview.mp4').exists():subprocess.run(['ffmpeg','-loglevel','error','-threads','2','-framerate','24','-i',str(folder/'motion/%03d.png'),'-c:v','libx264','-threads','3','-pix_fmt','yuv420p','-crf','16','-movflags','+faststart','-an',str(folder/'preview.mp4')],check=True)
 cap=cv.VideoCapture(str(folder/'preview.mp4'));i=0
 while True:
    ok,im=cap.read()
    if not ok:break
    assert cv.absdiff(im,seq[i]).mean()<6;i+=1
 assert i==48 and cap.get(cv.CAP_PROP_FPS)==24
 cap.release()
print(stats)
(folder/'stats.json').write_text(json.dumps(stats,indent=1),'utf8')
