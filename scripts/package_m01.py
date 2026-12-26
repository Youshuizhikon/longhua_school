"""Package the verified M01 snapshot without starting Blender or changing source files."""
from site_common import ROOT,OUT,json
from zipfile import ZipFile,ZIP_STORED
from hashlib import sha256
import re
from pathlib import Path
s=OUT/'single'
b=s/'blender'
info=json.loads((b/'inventory.json').read_text('utf8'))
assert len(set(info['images']))==15 and not info['dirty']
blend=ROOT/'longhua_school.blend'
assert sha256(blend.read_bytes()).hexdigest() in (s/'REPORT.md').read_text('utf8')
files=[blend]+[ROOT/p for p in info['images']]
files += [ROOT/p for p in ['docs/M01_MEASUREMENTS.md','docs/ASSUMPTIONS.md','docs/site_features.json','docs/SITE_PLAN.md','reports/site_plan.png','reports/site_plan.json','reports/M01/plan.log']]
files += [s/p for p in ['REPORT.md','CHECKLIST.md','check.json','paint.json','sport.png','M01_single.glb']]
files += [b/p for p in ['audit.json','audit_prev.json','stats.json','inventory.json','zones.json','resources.csv','times.csv','geometry.json','mcp.jsonl','evidence.json','M01_checks.mp4','pass1/detail_line.png']]
files += list(b.glob('*.png'))+list(b.glob('*.jpg'))
assert all((s/link).resolve() in files for link in re.findall(r'\]\(([^)]+)\)',(s/'REPORT.md').read_text('utf8')))
target=s/'Longhua_M01.zip'
def hashbytes(data):return sha256(data).hexdigest()
manifest={p.relative_to(ROOT).as_posix():hashbytes(p.read_bytes()) for p in files}
assert len(manifest)==len(files)
listing=''.join(h+'  '+p+'\n' for p,h in sorted(manifest.items()))
with ZipFile(target,'x',compression=ZIP_STORED) as z:
    for name in sorted(manifest): z.write(ROOT/name,name)
    z.writestr('SHA256SUMS',listing)
with ZipFile(target) as z:
    assert z.testzip() is None
    assert listing==z.read('SHA256SUMS').decode()
    for name,h in manifest.items(): assert hashbytes(z.read(name))==h
digest=hashbytes(target.read_bytes())
target.with_suffix('.zip.sha256').write_text(digest+'  '+target.name+'\n','ascii')
print(len(files),target.stat().st_size,digest)