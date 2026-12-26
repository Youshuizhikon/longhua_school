"""Test visibility and repeatability on the study layer. Preserve the live campus."""
import bpy,json,hashlib,math
from pathlib import Path
from site_common import ROOT
from mathutils import Vector
d=bpy.data
main=d.scenes['LonghuaHighSchool'];s=d.scenes['M03_Library_Study'];layer=s.view_layers[0]
f=ROOT/'reports/M03'/rev
assert main.get('M03')==rev and not bpy.app.is_job_running('RENDER')
def visible():
    layer.update()
    return {o.name for o in layer.objects if o.type=='MESH' and o.visible_get(view_layer=layer)}
start=visible();tests={}
for group in layer.layer_collection.children['M03_LibraryCourt'].children:
    names={o.name for o in group.collection.all_objects}
    assert names and names.issubset(start)
    before=group.hide_viewport
    try:
        group.hide_viewport=True
        others=visible()
        assert others==start-names
        for k in others:
            o=layer.objects[k]
            assert o.data and all(slot.material for slot in o.material_slots) and not o.constraints
            assert not o.parent or o.parent.name in others
        tests[group.name]=[len(names),len(others)]
    finally:
        group.hide_viewport=before
        assert visible()==start
assert len(tests)==9
files=[];packed=[]
for i in d.images:
    if i.packed_file:packed.append(i.name);continue
    if not i.filepath:continue
    assert i.filepath.startswith('//')
    a=Path(bpy.path.abspath(i.filepath)).resolve()
    assert a.is_file()
    files.append(a.relative_to(ROOT).as_posix())
assert len(set(files))==15 and 'M02_Motto' in packed
rays={}
for i,(axis,origin) in enumerate([((0,1,0),(9,0,2)),((1,0,0),(0,9,2)),((-1,0,0),(18,9,2))]):
    m=s.objects['M03_Mirror%d'%i];n=m.matrix_world.to_quaternion()@Vector((0,0,1))
    offset=(m.matrix_world.translation-Vector(origin)).dot(n)
    assert n.dot(Vector(axis))>.9999 and .05<offset<.4 and m.data.clip_start<offset
    rays[m.name]=[offset,m.data.clip_start,m.data.influence_distance]
def bounds(key):
    items=[d.objects[k] for k in start if d.objects[k]['module']==key]
    pts=[o.matrix_world@Vector(a) for o in items for a in o.bound_box]
    return [[min(v[j] for v in pts),max(v[j] for v in pts)] for j in range(3)]
bounds_map={key:bounds(key) for key in ['Ribbon','IslandWall','CourtLamp','RoundPier','Boulder0','Boulder1','Boulder2']}
from m03_path import shot,N
eyes=[Vector(shot(i)[0]) for i in range(N)]
step=[(x-y).length for x,y in zip(eyes,eyes[1:])]
# Distance from camera to the infinite side line is a lower bound on
# horizontal separation from the near edge of the convex bed.
normal=Vector((9.1,-5.7,0)).normalized()
clearance=min((Vector((3.3,3.5,0))-v).dot(normal) for v in eyes)
assert clearance>s.camera.data.clip_start
assert not set(start).intersection(o.name for o in main.view_layers[0].objects)
r=dict(study=s.name,main=main.name,frame=main.frame_current,visible=len(start),zones=tests,images=sorted(files),packed=packed,probe_offset_clip_range=rays,bounds=bounds_map,path_m=sum(step),min_step=min(step),max_step=max(step),min_bed_clearance_m=clearance)
(f/'zones.json').write_text(json.dumps(r,indent=2),'utf8')
print('zones',len(tests),'visible',len(start),'path',sum(step),'clearance',clearance,'file modified',d.is_dirty)