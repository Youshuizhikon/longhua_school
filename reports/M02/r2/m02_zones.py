"""Read back and temporarily isolate study sub-collections on the session layer."""
import bpy,json
from site_common import ROOT
D=bpy.data;main=D.scenes['LonghuaHighSchool'];s=D.scenes['M02_P2_Study']
assert main.get('M02')==rev and not bpy.app.is_job_running('RENDER')
L=s.view_layers[0]
def listed():
    L.update()
    return {o.name for o in L.objects if o.type=='MESH' and o.visible_get(view_layer=L)}
start=listed()
results={}
for x in L.layer_collection.children['M02_P2_Assembly'].children:
    old=x.hide_viewport
    keys={o.name for o in x.collection.all_objects}
    assert keys and keys.issubset(start)
    try:
        x.hide_viewport=True
        rest=listed()
        assert rest==start-keys
        for k in rest:
            o=L.objects[k]
            assert o.data and all(slot.material for slot in o.material_slots) and not o.constraints
            assert not o.parent or o.parent.name in rest
        results[x.name]=[len(keys),len(rest)]
    finally:
        x.hide_viewport=old
        assert start==listed()
from mathutils import Vector
import math
sun=D.objects['M02_Afternoon']
v=sun.matrix_world.to_quaternion()@Vector((0,0,1))
assert v.y>v.x>0 and abs(math.degrees(math.asin(v.z))-38)<1
assert D.objects['SUN_Day'].data!=sun.data
assert len(results)==9
paths=[]
for i in D.images:
    if not i.filepath or i.packed_file:continue
    assert i.filepath.startswith('//')
    from pathlib import Path
    path=Path(bpy.path.abspath(i.filepath)).resolve()
    assert path.is_file()
    paths.append(path.relative_to(ROOT).as_posix())
assert len(set(paths))==15
r=dict(zones=results,visible_mesh_count=len(start),images=sorted(paths),scene=s.name,site=main.name,frame=main.frame_current,daylight=dict(vector=list(v),altitude=math.degrees(math.asin(v.z)),energy=sun.data.energy,angle=sun.data.angle),engine=s.render.engine,raytracing=s.eevee.use_raytracing,samples=s.eevee.taa_render_samples,clip=s.camera.data.clip_start,view=s.view_settings.view_transform)
(ROOT/'reports/M02'/rev/'zones.json').write_text(json.dumps(r,indent=2),'utf8')
print(r)