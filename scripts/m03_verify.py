"""M03 offline evidence. No Blender session or source changes."""
from pathlib import Path
import hashlib,csv,json,statistics,sys
from site_common import ROOT
import cv2,numpy as np
from PIL import Image,ImageDraw,ImageFont,ImageOps
P=ROOT/'reports/M03';F=P/'r2'
def read(path):return json.loads(path.read_text('utf8'))
def save(path,obj):path.write_text(json.dumps(obj,ensure_ascii=False,indent=2),'utf8')
def sha(f):return hashlib.sha256(f.read_bytes()).hexdigest()
def font(n,b=False):return ImageFont.truetype('C:/Windows/Fonts/'+('msyhbd.ttc' if b else 'msyh.ttc'),n)
def series(name,width,height,file):
    paths=sorted((F/name).glob('*.png'));assert [p.stem for p in paths]==['%03d'%i for i in range(64)]
    cap=cv2.VideoCapture(str(F/file))
    assert cap.isOpened() and cap.get(cv2.CAP_PROP_FPS)==24
    sheet=Image.new('RGB',(2048,8*168),'#15221f');d=ImageDraw.Draw(sheet)
    prev=None;rows=[]
    for i,path in enumerate(paths):
        a=cv2.imread(str(path));ok,b=cap.read()
        assert ok and a.shape==b.shape==(height,width,3)
        y=cv2.cvtColor(a,cv2.COLOR_BGR2GRAY)
        delta=None if i==0 else float(cv2.absdiff(prev,y).mean())
        thumb=cv2.resize(a,(256,144),interpolation=cv2.INTER_AREA)
        x=256*(i%8);t=168*(i//8)
        sheet.paste(Image.fromarray(thumb[:,:,::-1]),(x,t))
        d.text((x+5,t+145),'%03d'%i,font=font(13),fill='#e6e0ca')
        rows.append(dict(frame=i,luma=float(y.mean()),delta=delta,encoding_error=float(cv2.absdiff(a,b).mean()),source_hash=sha(path),decoded_hash=hashlib.sha256(b.tobytes()).hexdigest()))
        prev=y
    assert not cap.read()[0];cap.release()
    assert len({r['source_hash'] for r in rows})==len({r['decoded_hash'] for r in rows})==64
    assert max(r['encoding_error'] for r in rows)<10
    sheet.save(F/(name+'.jpg'),quality=94,subsampling=0)
    vals=[r['delta'] for r in rows[1:]];l=[r['luma'] for r in rows]
    stats=dict(video=file,video_hash=sha(F/file),frames=len(rows),fps=24,width=width,height=height,delta_min=min(vals),delta_max=max(vals),delta_median=statistics.median(vals),worst_delta=1+int(np.argmax(vals)),max_luma_jump=float(np.max(np.abs(np.diff(l)))),worst_luma=1+int(np.argmax(np.abs(np.diff(l)))),max_encode_error=max(r['encoding_error'] for r in rows))
    print(stats)
    save(F/(name+'_check.json'),dict(summary=stats,rows=rows))
def stats():
    items=[]
    for rev in ['r0','r1','r2']:
        d=P/rev;a=read(d/'audit.json');g=a['geometry']
        assert not a['warnings'] and not a['orphan_meshes'] and not a['missing_dependencies'] and not a['duplicate_mesh_groups']
        rows=list(csv.reader((d/'resources.csv').open()))
        assert set(r[3] for r in rows)=={'1'}
        gaps=[float(b[0])-float(c[0]) for c,b in zip(rows,rows[1:]) if c[2]==b[2]]
        metrics=dict(rev=rev,objects=a['counts']['objects'],tris=g['total_tris'],duplicate_groups=a['duplicate_mesh_groups'],instancing=g['instancing_ratio'],coverage=g['shared_object_ratio'],mp=a['textures']['total_mpx'],size_mb=a['file_size_mb'],open_s=a['load_seconds'],batches=len({r[2] for r in rows}),samples=len(rows),max_in_batch_gap_s=max(gaps),gpu_mib=max(int(r[5]) for r in rows),rss_mib=max(float(r[4]) for r in rows),free_gib=[min(float(r[j]) for r in rows) for j in (6,7)])
        assert max(gaps)<1 and metrics['gpu_mib']<=6144 and metrics['rss_mib']<=10240 and metrics['free_gib'][0]>20 and metrics['free_gib'][1]>1.2
        if rev!='r0':
            t={k:(float(sec),int(size)) for k,sec,size,*etc in csv.reader((d/'times.csv').open())}
            times={}
            for key in ('six','common','detail_','motion/','reel/'):
                sub={k:v for k,v in t.items() if (key=='six' and k in 'front back top left right 45'.split()) or (key=='common' and k in ['detail_'+n for n in 'hero arc bamboo walk eave stone'.split()]) or k.startswith(key)}
                for k,(sec,z) in sub.items():
                    path=d/(k+'.png')
                    assert path.stat().st_size==z
                    with Image.open(path) as im:assert im.size==((960,540) if key in ['six','motion/'] else (1920,1080))
                v=[x[0] for x in sub.values()]
                if v:times[key]=dict(frames=len(v),mean_s=float(np.mean(v)),p95_s=float(np.percentile(v,95)),bytes=sum(x[1] for x in sub.values()))
            metrics['times']=times
        items.append(metrics)
    save(F/'stats.json',items)
    print(items[-1])
def playback():
    exp=read(F/'standalone.json')
    assert exp['sha256']==sha(F/'M03_Court.blend') and exp['source_sha256']==sha(ROOT/'longhua_school_M03_r2.blend') and not exp['images']
    pb=read(F/'playback.json')
    assert len(pb['renders'])==3 and pb['keys_per_curve']==64 and pb['curves']==7 and not pb['dirty']
    checks=[]
    for idx,n in enumerate((1,32,64)):
        a=cv2.imread(str(F/f'verify_{n:03}.png'))
        b=[cv2.imread(str(F/f'reel/{i:03}.png')) for i in (0,31,63)]
        diffs=[round(float(cv2.absdiff(a,x).mean()),5) for x in b]
        assert diffs[idx]==min(diffs) and diffs[idx]<6
        checks.append(dict(blend_frame=n,vs_frames_000_031_063=diffs,hash=sha(F/f'verify_{n:03}.png')))
    print(checks);save(F/'playback_check.json',checks)
if __name__=='__main__':
    cv2.setNumThreads(3)
    stats();playback()
    if 'video' in sys.argv:
        series('motion',960,540,'M03_S4_WB.mp4')
        series('reel',1920,1080,'M03_S4_1080p.mp4')
