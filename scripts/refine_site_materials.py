"""Only touch the M01 runway print and two road materials. Run through MCP."""
from site_common import *
import bpy,runpy,time,importlib,site_geometry
importlib.reload(site_geometry)
D=bpy.data
assert bpy.context.scene.get('M01')=='B | SAT01_single' and bpy.context.mode=='OBJECT'
assert Path(D.filepath)==ROOT/'longhua_school.blend'
dest=OUT/'single/blender/pass1'
dest.mkdir(exist_ok=True,parents=True)
assert 'FINISHED' in bpy.ops.wm.save_as_mainfile(filepath=str(dest/f'live_{time.time_ns()}.blend'),copy=True,relative_remap=True)
def texture(k):
    name='M01_'+k
    v=D.images.get(name)
    if v:
        assert Path(bpy.path.abspath(v.filepath)).resolve()==(TEX/(k+'.png')).resolve()
        v.reload()
    else:
        v=D.images.load(str(TEX/(k+'.png')))
        v.name=name
        v.filepath=bpy.path.relpath(str(TEX/(k+'.png')))
    v.use_fake_user=True
    return v
nt=D.materials['M01_Track'].node_tree
preview=next(n for n in nt.nodes if n.type=='TEX_IMAGE' and n.image.name=='M01_Track')
preview.image=texture('Track');preview.label='Workbench';preview.location=(-550,810)
texture('Start')
mix=next(n for n in nt.nodes if n.type=='MIX_RGB')
assert mix.inputs[1].links[0].from_node==preview
base=nt.nodes.new('ShaderNodeTexImage');base.location=(-550,180)
base.image=texture('Rubber');nt.links.new(base.outputs[0],mix.inputs[1])
nt.nodes.active=preview
m=D.materials['M01_Asphalt']
old=D.images['M01_Asphalt']
for o in site_geometry.geometry():
    if o.name not in ('ROAD_M','ROAD_E'):continue
    ob=D.objects['M01_'+o.name]
    assert ob.data.materials[0]==m
    material=m.copy() if o.name=='ROAD_M' else m
    material.name='M01_'+o.name;material.use_fake_user=True
    node=next(n for n in material.node_tree.nodes if n.type=='TEX_IMAGE')
    node.image=texture(o.name)
    material.node_tree.nodes.active=node
    ob.data.materials[0]=material
    uv=ob.data.uv_layers['SiteUV']
    for loop in ob.data.loops:uv.data[loop.index].uv=o.data.uv[loop.vertex_index]
if old.users==int(old.use_fake_user):D.images.remove(old)
bpy.context.view_layer.update()
runpy.run_path(str(ROOT/'scripts/test_site_geometry.py'),run_name='m01_job')
assert 'FINISHED' in bpy.ops.wm.save_as_mainfile(filepath=D.filepath)
