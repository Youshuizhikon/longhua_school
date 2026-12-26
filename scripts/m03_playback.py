"""Verify the separate .blend via a temporary embedded scene without changing the active campus."""
import bpy,hashlib,json,csv
from mathutils import Euler, Vector
from site_common import ROOT
d=bpy.data
f=ROOT/'reports/M03'/rev
source=f/'M03_Court.blend'
manifest=json.loads((f/'standalone.json').read_text('utf8'))
assert manifest['sha256']==hashlib.sha256(source.read_bytes()).hexdigest()
assert 'S4_Camera_Review' not in d.scenes
buckets=[d.scenes,d.objects,d.meshes,d.cameras,d.actions,d.materials,d.images,d.lights,d.collections,d.worlds,d.node_groups,d.lightprobes]
saved={i.as_pointer() for group in buckets for i in group}
checks=[]
try:
    with d.libraries.load(str(source),link=False) as (a,b):
        b.scenes=['S4_Camera_Review']
    scene=b.scenes[0]
    introduced=[v for group in buckets for v in group if v.as_pointer() not in saved]
    assert scene and scene.frame_start==1 and scene.frame_end==64 and scene.render.fps==24
    assert len(scene.timeline_markers)==1
    assert sum(o.type=='LIGHT_PROBE' for o in scene.objects)==3 and not manifest['images']
    assert scene.render.engine=='BLENDER_EEVEE'
    curves={}
    for obj in (scene.camera,scene.camera.data):
        a=obj.animation_data
        for fc in a.action.layers[0].strips[0].channelbag(a.action_slot).fcurves:
            curves[fc.data_path,fc.array_index]=fc
            assert len(fc.keyframe_points)==64
            assert all(v.interpolation=='LINEAR' for v in fc.keyframe_points)
    assert len(curves)==7
    rows={int(row[0].split('/')[1]):[float(t) for t in row[4:]] for row in csv.reader((f/'times.csv').open()) if row[0].startswith('reel/')}
    for off in range(64):
        def value(key):return [curves[key,j].evaluate(off+1) for j in range(3)]
        loc=Vector(value('location'))
        rot=Euler(value('rotation_euler'))
        assert (loc-Vector(rows[off][2:5])).length<.0001
        assert (rot.to_quaternion()@Vector((0,0,-1))).dot((Vector(rows[off][5:8])-loc).normalized())>.99999
        assert abs(curves['lens',0].evaluate(off+1)-rows[off][0])<.0001
    for k,fr in enumerate([1,32,64]):
        scene.frame_start=fr;scene.frame_end=fr
        scene.frame_set(fr)
        scene.render.filepath=str(f/'verify_###.png')
        assert 'FINISHED' in bpy.ops.render.render(scene=scene.name,animation=True)
        checks.append(dict(frame=fr,camera=scene.camera.name,lens_mm=curves['lens',0].evaluate(fr)))
        print(checks[-1])
finally:
    if 'introduced' in globals():
        d.batch_remove(ids=introduced)
assert len(d.objects)==json.loads((f/'saved.json').read_text())['objects'] and bpy.context.scene.name=='LonghuaHighSchool' and len(d.scenes)==3
(f/'playback.json').write_text(json.dumps(dict(keys_per_curve=64,curves=7,cuts=[],renders=checks,restored_objects=len(d.objects),dirty=d.is_dirty),indent=2),'utf8')
print('restored campus',len(d.objects),d.is_dirty)