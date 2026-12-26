"""Recheck the actual assembly on its own evaluated layer and verify the exclusion."""
import bpy,json,collections,math
from pathlib import Path
from mathutils import Vector
from site_common import ROOT
d=bpy.data;site=d.scenes['LonghuaHighSchool'];s=d.scenes['M03_Library_Study']
rev=site['M03'];folder=ROOT/'reports/M03'/rev
out=Path(globals().get('report_target',folder))
assembly=d.collections['M03_LibraryCourt'];layer=s.view_layers[0]
layer.update()
expected=json.loads((folder/'instances.json').read_text())['instances']
assert len(assembly.all_objects)==len(expected)
zones=collections.Counter();types=collections.Counter();sizes={};mesh={};contacts=collections.Counter()
floor_errors=[]
with bpy.context.temp_override(scene=s,view_layer=layer):
    deps=bpy.context.evaluated_depsgraph_get()
    for name,zone,key,loc,ang,scl in expected:
        o=assembly.all_objects[name]
        assert o.name not in site.view_layers[0].objects
        assert o.name not in d.scenes['M02_P2_Study'].view_layers[0].objects
        assert o.type=='MESH' and not o.modifiers and o.visible_get(view_layer=layer) and not o.hide_render
        assert o.data==mesh.setdefault(key,o.data)
        assert (o.location-Vector(loc)).length<.00001
        assert all(slot.material and slot.material.use_fake_user for slot in o.material_slots)
        m=o.evaluated_get(deps).data
        tris=sum(len(p.vertices)-2 for p in m.polygons)
        sizes[key]=tris;zones[zone]+=tris;types[key]+=1
        if zone in ('Bamboo','Understory'):assert tris<=3000
        if zone in ('Shingle','Entries','Island','Drain'):assert tris<=5000
        extents=[(o.matrix_world@Vector(p)).z for p in o.bound_box]
        low,high=min(extents),max(extents)
        contact=0
        if key=='SoffitLight':contact=4
        elif zone in ('Shingle','Understory','Bamboo') or (zone=='Island' and key!='IslandWall'):contact=.32
        if not low-.0001<=contact<=high+.0001:floor_errors.append([name,low,high,contact])
        contacts[str(contact)]+=1
assert not floor_errors,floor_errors[:4]
assert sum(v for k,v in types.items() if k.startswith(('Bay_','Arc_')))==32
assert types['RoundPier']==2 and types['Grate']==32
arches=sum(zones[k] for k in ('Facade','Canopy','Entries'))
assert arches<=80000 and not any(o.name.startswith(('M01_EC','M01_FB')) for o in d.objects)
sun=d.objects['M03_Sun'];v=sun.matrix_world.to_quaternion()@Vector((0,0,1))
alt=math.degrees(math.asin(v.z));assert v.y>v.x>0 and abs(alt-38)<1
assert s.eevee.use_raytracing and s.eevee.taa_render_samples>=64 and s.camera.data.clip_start>=.5
assert all(m.use_fake_user for m in d.materials if m.get('owner')=='M03')
assert all(not any(slot.material is None for slot in o.material_slots) for o in assembly.all_objects)
summary=dict(rev=rev,scene=s.name,site_visible=0,mesh_instances=len(expected),modules=len(mesh),shared_instances=sum(v for v in types.values() if v>1),zones=zones,counts=types,unit_tris=sizes,assembly_tris=sum(zones.values()),shell_tris=arches,max_plant_tris=max(v for k,v in sizes.items() if k.startswith(('Bamboo','Sedge'))),support_planes=contacts,floating=floor_errors,altitude=alt,sun_vector=list(v),lights=[o.name for o in s.objects if o.type=='LIGHT'],probes=[o.name for o in s.objects if o.type=='LIGHT_PROBE'],samples=s.eevee.taa_render_samples,clip=s.camera.data.clip_start,materials=sum(m.get('owner')=='M03' for m in d.materials),view=s.view_settings.view_transform)
(out/'geometry.json').write_text(json.dumps(summary,indent=2),'utf8')
print('M03',arches,sum(zones.values()),zones,summary['probes'])

def check_reflection_planes():
    # The zero and negative offsets failed to reflect the planter in R1.
    for i,(normal,origin) in enumerate([((0,1,0),(9,0,2)),((1,0,0),(0,9,2)),((-1,0,0),(18,9,2))]):
        pr=s.objects['M03_Mirror%d'%i]
        direction=pr.matrix_world.to_quaternion()@Vector((0,0,1))
        dist=(pr.matrix_world.translation-Vector(origin)).dot(direction)
        assert direction.dot(Vector(normal))>.9999
        assert pr.data.clip_start<dist<pr.data.influence_distance
    assert len(summary['probes'])==3
check_reflection_planes()
