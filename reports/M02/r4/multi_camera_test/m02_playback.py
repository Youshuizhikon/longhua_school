"""Verify the separate .blend via a temporary embedded scene without changing the active campus."""
import bpy,hashlib,json,csv
from site_common import ROOT
d=bpy.data
f=ROOT/'reports/M02'/rev
source=f/'M02_P2.blend'
manifest=json.loads((f/'standalone.json').read_text('utf8'))
assert manifest['sha256']==hashlib.sha256(source.read_bytes()).hexdigest()
assert 'P2_Camera_Review' not in d.scenes
buckets=[d.scenes,d.objects,d.meshes,d.cameras,d.actions,d.materials,d.images,d.lights,d.collections,d.worlds,d.node_groups]
saved={i.as_pointer() for group in buckets for i in group}
checks=[]
try:
    with d.libraries.load(str(source),link=False) as (a,b):
        b.scenes=['P2_Camera_Review']
    scene=b.scenes[0]
    introduced=[v for group in buckets for v in group if v.as_pointer() not in saved]
    assert scene and scene.frame_start==1 and scene.frame_end==144 and scene.render.fps==24
    assert len(scene.timeline_markers)==3
    assert any(t.name.startswith('M02_Motto') and t.packed_file for t in d.images if t.as_pointer() not in saved)
    assert scene.render.engine=='BLENDER_EEVEE'
    for k,fr in enumerate([24,72,120]):
        scene.frame_set(fr)
        scene.render.filepath=str(f/('playback_%03d.png'%fr))
        assert 'FINISHED' in bpy.ops.render.render(scene=scene.name,write_still=True)
        checks.append([fr,scene.camera.name,scene.camera.data.lens])
        print(checks[-1])
finally:
    if 'introduced' in globals():
        d.batch_remove(ids=introduced)
assert len(d.objects)==444 and bpy.context.scene.name=='LonghuaHighSchool' and len(d.scenes)==2
(f/'playback.json').write_text(json.dumps(checks,indent=2),'utf8')
print('restored campus',len(d.objects),d.is_dirty)