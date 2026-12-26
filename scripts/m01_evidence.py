"""Compile paired crops from existing EEVEE inspections and validate delivery frames."""
from site_common import OUT,ROOT,json
from PIL import Image,ImageDraw,ImageFont
import hashlib,csv,shutil,statistics
b=OUT/'single/blender'
sheet=Image.new('RGB',(1540,1920),'#122429')
d=ImageDraw.Draw(sheet)
def label(pos,s,n=24,c='#f9f3e7'):
    d.text(pos,s,font=ImageFont.truetype('C:/Windows/Fonts/msyh.ttc',n),fill=c)
label((40,22),'龙华高级中学    /    场地使用痕迹',37)
label((1190,35),'M01   •   B    /    EEVEE',24,'#abcebf')
label((40,92),'垂直俯视',22,'#abcebf')
label((780,92),'低机位',22,'#abcebf')
for i,(key,title,u,v,w) in enumerate([
    ('paint','篮球场    罚球线两侧的转身鞋印',.56,.65,.73),
    ('goal','足球场    门前反复踩踏的黄斑',.59,.54,.56),
    ('turn','跑道    内圈弯道磨损褪色',.55,.46,.52),
    ('pits','北广场    沿树池边缘聚集的落叶',.65,.48,.49),
    ('road','校内道路    沥青补丁与接缝',.42,.46,.44)]):
    y=138+350*i
    for j,(img,x,z) in enumerate([('over_'+key,.5,u),(('wear_' if key=='road' else 'detail_')+key,v,w)]):
        a=Image.open(b/(img+'.png'))
        assert a.size==(1920,1080)
        x=max(0,min(480,int(x*1920)-720))
        z=max(0,min(504,int(z*1080)-288))
        sheet.paste(a.crop((x,z,x+1440,z+576)).resize((720,288),Image.Resampling.LANCZOS),(40+j*740,y))
    label((40,y+298),'%02d    '%(i+1)+title)
sheet.save(b/'wear.jpg',quality=95)
files={p.stem:p for p in (b/'motion').glob('*.png')}
assert set(files)=={f'{i:03}' for i in range(144)}
times={k:(float(t),int(z)) for k,t,z in csv.reader((b/'times.csv').open())}
hashes={}
for name,(seconds,size) in times.items():
    path=b/(name+'.png')
    assert path.stat().st_size==size
    with Image.open(path) as im:
        im.load()
        assert im.size==((960,540) if name in ['front','back','left','right','top','45'] or name.startswith('motion/') else (1920,1080))
        hashes[name]=hashlib.sha256(im.tobytes()).hexdigest()
assert len(set(hashes.values()))==len(hashes)==165
rows=list(csv.reader((b/'resources.csv').open()))
cut=next(i for i,r in enumerate(rows) if r[1]=='refine')
meta={}
for name,seq in [('pass1',rows[1:cut]),('final',rows[cut:])]:
    meta[name]=dict(samples=len(seq),gpu_MiB=max(int(r[4]) for r in seq),rss_MiB=max(float(r[3]) for r in seq),blender=max(int(r[2]) for r in seq))
meta['initial_probe_MiB']=int(rows[0][4])
meta['disk_free_GiB']={k:round(shutil.disk_usage(k+':/').free/2**30,3) for k in 'CF'}
meta['EEVEE_mean_seconds']=statistics.mean(t for k,(t,_) in times.items() if k not in ['front','back','left','right','top','45'] and not k.startswith('motion/'))
print(meta,len(hashes))
(b/'evidence.json').write_text(json.dumps(dict(stats=meta,decoded_RGB_SHA256=hashes),indent=2),'utf8')