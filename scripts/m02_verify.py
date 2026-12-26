"""Check archived R4 source, EEVEE replay, contact sheets and encoded review videos offline."""
import hashlib,json
from pathlib import Path
import cv2
from PIL import Image
from site_common import ROOT

folder=ROOT/'reports/M02/r4'
def read(filename):return json.loads((folder/filename).read_text('utf8'))
def sha(path):return hashlib.sha256(path.read_bytes()).hexdigest()
def verify():
    source=read('standalone.json')
    assert source['sha256']==sha(folder/'M02_P2.blend')
    assert source['source_sha256']==sha(ROOT/'longhua_school_M02_r4.blend')
    assert source['images']==['M02_Motto'] and source['scenes']==['P2_Camera_Review']
    assert all((ROOT/path).is_file() for path in read('zones.json')['images'])
    audit=read('audit.json')
    assert not any(audit[key] for key in ('missing_dependencies','warnings','orphan_meshes','duplicate_mesh_groups'))
    assert audit['teaching']==read('geometry.json')
    pb=read('playback.json')
    assert pb['curves']==7 and pb['keys_per_curve']==144 and not pb['dirty']
    result={'source_sha256':source['source_sha256'],'standalone_sha256':source['sha256'],'still_images':{},'renders':[],'video':{}}
    names=['front','back','left','right','top','45']
    details=sorted(x.stem for x in folder.glob('detail_*.png'))
    assert len(details)==15
    for stem in names+details:
        file=folder/(stem+'.png')
        with Image.open(file) as image:
            image.load()
            assert image.size==((960,540) if stem in names else (1920,1080))
            result['still_images'][file.name]=[image.width,image.height,sha(file)]
    for i,row in enumerate(pb['renders']):
        n=row['frame']
        assert n==24+48*i and row['lens_mm']==[30,27,31][i]
        still=folder/f'verify_{n:03}.png'
        a=cv2.imread(str(still))
        assert a.shape==(1080,1920,3)
        differences=[]
        for k in (23,71,119):
            b=cv2.imread(str(folder/f'reel/{k:03}.png'))
            differences.append(round(float(cv2.absdiff(a,b).mean()),6))
        assert differences[i]==min(differences) and differences[i]<1 and min(v for j,v in enumerate(differences) if j!=i)>10
        result['renders'].append(dict(**row,reference_png=n-1,mean_abs_RGB8_differences_vs_023_071_119=differences,sha256=sha(still)))
    for name,subdir,w,h in [('M02_P2_1080p.mp4','reel',1920,1080),('M02_WB.mp4','motion',960,540)]:
        path=folder/name
        cap=cv2.VideoCapture(str(path))
        assert cap.isOpened() and abs(cap.get(cv2.CAP_PROP_FPS)-24)<.001
        frames=0
        unique=set()
        expected=read(subdir+'_check.json')['images']
        assert len(set(expected))==len(expected)==144
        compression=[]
        while True:
            ok,video=cap.read()
            if not ok:break
            assert video.shape==(h,w,3)
            original=cv2.imread(str(folder/subdir/f'{frames:03}.png'))
            assert hashlib.sha256(original.tobytes()).hexdigest()==expected[frames]
            compression.append(float(cv2.absdiff(video,original).mean()))
            unique.add(hashlib.sha256(video.tobytes()).hexdigest())
            frames+=1
        cap.release()
        assert frames==len(unique)==144 and max(compression)<10
        result['video'][name]=dict(frames=frames,unique=len(unique),fps=24,width=w,height=h,duration=frames/24,sha256=sha(path),max_mean_abs_RGB8_error=round(max(compression),5))
    print(result['renders'],result['video'])
    (folder/'playback_check.json').write_text(json.dumps(result,indent=2),'utf8')
if __name__=='__main__':verify()