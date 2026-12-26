"""Check actual geometry after building and after reopening."""
import bpy,json,collections
from site_common import ROOT
d=bpy.data
main=d.scenes['LonghuaHighSchool']
s=d.scenes['M02_P2_Study']
out=ROOT/'reports/M02'/main['M02']
c=d.collections['M02_P2_Assembly']
a=collections.Counter()
by=collections.Counter()
counts=collections.Counter()
group={}
layer=s.view_layers[0];layer.update()
with bpy.context.temp_override(scene=s,view_layer=layer):
    graph=bpy.context.evaluated_depsgraph_get()
    for o in c.all_objects:
        assert o.type=='MESH' and o.visible_get(view_layer=layer) and not o.hide_render
        assert not o.modifiers
        m=o.evaluated_get(graph).data
        tris=sum(len(p.vertices)-2 for p in m.polygons)
        k=o.users_collection[0].name
        a[k]+=tris
        by[o['module']]+=tris
        counts[o['module']]+=1
        assert o.data==group.setdefault(o['module'],o.data)
        assert all(slot.material and slot.material.use_fake_user for slot in o.material_slots)
        if k in ('M02_Planters',) or o['module'].startswith('Sedum'):assert tris<=3000
proto=d.collections['M02_P2_Modules']
assert set(group.values())=={o.data for o in proto.objects}
assert all(o.name not in main.view_layers[0].objects for o in [*c.all_objects,*proto.objects])
assert all(o.data.users>=2 for o in c.all_objects)
assert not any(n.name.startswith(('M01_FB','M01_EC')) for n in d.objects)
assert len(c.all_objects)==len(json.loads((out/'instances.json').read_text('utf8'))['instances'])-1
assert counts['Balustrade']==14
assert sum(v for k,v in counts.items() if k.startswith('Bay_'))==30
assert counts['Column']==10
assert all(m.use_fake_user for m in d.materials if m.name.startswith('M02_'))
assert s.eevee.use_raytracing and s.eevee.taa_render_samples>=64
assert s.camera.data.clip_start>=.5 and s.render.engine=='BLENDER_EEVEE'
if 'Motto' in counts:
    flag=next(o for o in c.all_objects if o.get('module')=='Motto')
    assert d.images['M02_Motto'].packed_file and d.images['M02_Motto'].use_fake_user
    assert all(p.normal.y<0 for p in flag.data.polygons)
    assert min((flag.matrix_world@v.co).z for v in flag.data.vertices)>3.4
    assert len(flag.data.uv_layers)==1
    assert flag.data.uv_layers[0].data[0].uv.x==0
n=sum(a.values());print('P2',n,dict(a))
assert n<=80000
r=dict(revision=main['M02'],study=s.name,site_visible_instances=0,assembly_mesh_objects=len(c.all_objects),evaluated_triangles=n,groups=a,by_module=by,instances=counts,modules=len(group),shared_objects=sum(x for x in counts.values() if x>1),materials=len([m for m in d.materials if m.name.startswith('M02_')]),max_plant_tris=max(by[k]//counts[k] for k in by if k.startswith(('Sedum','Flowers'))))
(__import__('pathlib').Path(report_target)/'teaching.json' if 'report_target' in globals() else out/'geometry.json').write_text(json.dumps(r,indent=2),'utf8')