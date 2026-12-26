"""Read-only MCP inventory for M01 persistence and portability checks."""
from site_common import *
import bpy
d=bpy.data
s=bpy.context.scene
target=OUT/'single/blender'
files=[]
for img in d.images:
    if img.name.startswith('M01_'):
        path=Path(bpy.path.abspath(img.filepath)).resolve()
        assert path.is_file() and img.filepath.startswith('//') and path.parent==TEX
        assert img.use_fake_user and max(img.size)<=2048
        files.append(str(path.relative_to(ROOT)).replace(chr(92),'/'))
assert len(set(files))==15
assert not any(o.name.startswith(('M01_FB','M01_EC')) for o in d.objects)
assert s.render.engine=='BLENDER_EEVEE' and s.eevee.use_raytracing and s.eevee.taa_render_samples>=64
groups={c.name:[o.name for o in c.objects] for c in d.collections}
inventory=dict(scene=s.name,dirty=d.is_dirty,images=files,collections=groups,
               materials=[m.name for m in d.materials],objects=len(d.objects),
               shared={m.name:m.users for m in d.meshes if m.users>1},lights=[o.name for o in s.objects if o.type=='LIGHT' and not o.hide_render],
               blender=bpy.app.version_string,engine=s.render.engine,samples=s.eevee.taa_render_samples,
               rt=s.eevee.use_raytracing,view=s.view_settings.view_transform,lens=s.camera.data.lens,
               clip=s.camera.data.clip_start)
(target/'inventory.json').write_text(json.dumps(inventory,ensure_ascii=False,indent=2),'utf8')
print(len(files),inventory['shared'],inventory['dirty'])
