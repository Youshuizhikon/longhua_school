"""Deliver an internal review copy. Original video source files stay in the project."""
from pathlib import Path
from zipfile import ZipFile,ZIP_DEFLATED
import hashlib,json,csv,re
R=Path(__file__).resolve().parents[1]
p=R/'reports/M04/Longhua_M03Q_M04_r3.zip'
items=set()
def include(*patterns):
    for g in patterns:
        for f in R.glob(g):
            if f.is_file():items.add(f)
include('longhua_school.blend','longhua_school_M03_r2.blend','longhua_school_M03_quad_r3.blend','longhua_school_M04_r3.blend','AGENTS.md','assets/textures/site/single/*.png','assets/textures/teaching/*.png','docs/M0*.md','docs/EXECUTION_PROMPT.md','docs/VISION.md','docs/site_features.json','docs/SITE_PLAN.md','assets/refs/INDEX.csv','assets/refs/SAT-01.png','assets/refs/VID1080*.jpg','assets/refs/WEB_SZNEWS*.jpg','tmp/sat_h7.json','tmp/sat_blue*.py','scripts/*.py','reports/audit*.json','reports/site_plan*','reports/M03/quad/*.md','reports/M04/*.md','reports/M03/quad/r0/*.json','reports/M03/r2/detail_hero.png','reports/M03/r2/top.png')
for d in ['reports/M03/quad/r3','reports/M04/r3']:
    for ext in ['jpg','png','json','csv','mp4','jsonl']:include(d+'/*.'+ext)
include('reports/M03/quad/r3/M03_Quad.blend','reports/M04/r3/M04_Facade.blend','reports/M04/r1/*.jpg','reports/M04/r2/*.jpg','reports/M04/r1/audit.json','reports/M04/r2/audit.json','reports/VIDEO_REVIEW/*.md','reports/VIDEO_REVIEW/*.csv','reports/VIDEO_REVIEW/*.json','reports/VIDEO_REVIEW/0*.jpg','reports/VIDEO_REVIEW/wings/matches.json','reports/VIDEO_REVIEW/wings/grid*.jpg','reports/VIDEO_REVIEW/wings/roof*.jpg','reports/VIDEO_REVIEW/wings/p2.jpg','reports/VIDEO_REVIEW/roof/recheck/*.log','reports/VIDEO_REVIEW/roof/recheck/docs/M01_MEASUREMENTS.md')
items.discard(R/'reports/M03/quad/r3/M04.json')
for row in csv.reader((R/'assets/refs/INDEX.csv').open(encoding='utf-8-sig')):
    if row[0].startswith('../../reports/VIDEO_REVIEW/'):include(row[0][6:])
include('reports/VIDEO_REVIEW/[ABC][01].jpg','reports/VIDEO_REVIEW/B028.jpg')
for f in list(items):
    if f.name not in ('REPORT.md','REMEASURE.md','M03_QUAD.md','M04_LAB.md'):continue
    for s in re.findall(r'\]\(([^)]+)\)',f.read_text('utf8')):
        a=(f.parent/s).resolve()
        if a.is_file() and a.is_relative_to(R) and a.suffix in ('.md','.jpg','.png','.json','.csv','.log','.py','.mp4','.blend','.jsonl'):items.add(a)
def sha(d):return hashlib.sha256(d).hexdigest()
info={}
with ZipFile(p,'w',compression=ZIP_DEFLATED,compresslevel=2) as z:
    for f in sorted(items):
        key=f.relative_to(R).as_posix()
        data=f.read_bytes();info[key]=sha(data);z.writestr(key,data)
    z.writestr('SHA256.json',json.dumps(info,indent=1))
    z.writestr('打开说明.txt','请解压到新目录，保留 assets 文件夹。主工程 longhua_school.blend，场景为 M03_Library_Study、M03_Quad_Study 及 M04_Lab_Study。也可直接打开 reports/M03/quad/r3/M03_Quad.blend 或 reports/M04/r3/M04_Facade.blend。两个 preview.mp4 为 48 帧工作台预览。参考片段仅作项目内部复核，原视频和批量渲染中间帧未打入包中。独立文件为静态样板。')
with ZipFile(p) as z:
    assert z.testzip() is None
    assert all(sha(z.read(k))==h for k,h in info.items())
    assert len(z.namelist())==len(set(z.namelist()))
    assert 'longhua_school.blend' in info and info['longhua_school.blend']==info['longhua_school_M04_r3.blend']
digest=sha(p.read_bytes())
Path(str(p)+'.sha256').write_text(digest+'  '+p.name+'\n','utf8')
print(p,len(info),p.stat().st_size,digest)