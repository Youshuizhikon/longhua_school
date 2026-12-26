"""M01, run via MCP only. Replace only owned generated data."""
from site_common import *
import bpy
from mathutils import Vector
assert globals().get('scope')=='SAT01_single', 'Expired pre-correction build request'
D=bpy.data
sc=bpy.context.scene
assert sc.name=='LonghuaHighSchool' and Path(D.filepath)==ROOT/'longhua_school.blend'
assert not sc.get('M01') or not D.is_dirty, 'unsaved changes'
prefix='M01_'
for o in list(D.objects):
    if o.get('made_by')=='M01': D.objects.remove(o,do_unlink=True)
for group in [D.meshes,D.cameras,D.materials,D.images]:
    for v in list(group):
        if v.name.startswith(prefix) and v.users==int(v.use_fake_user): group.remove(v)
site=D.collections['00_SITE']
def col(name,parent=site):
    if name in D.collections:return D.collections[name]
    c=D.collections.new(name);parent.children.link(c);return c
est=col('00_SITE_ESTIMATED')
land=col('SITE_Paving')
sport=col('SITE_Track_A')
court=col('SITE_Basketball')
plaza=col('SITE_Plaza')
tree=col('SITE_TreePits',plaza)
roads=col('SITE_Roads')
test=col('M01_Review',D.collections['30_CAMERAS'])
old=D.objects['SITE_Ground_Placeholder']
old.hide_render=True;old.hide_viewport=True
def mat(name,rgb,tex=None,rough=.8):
    m=D.materials.new(prefix+name);m.use_fake_user=True;m.diffuse_color=(*rgb,1)
    m.use_nodes=True
    nt=m.node_tree
    bs=nt.nodes.get('Principled BSDF')
    bs.inputs['Base Color'].default_value=(*rgb,1)
    bs.inputs['Roughness'].default_value=rough
    if tex:
        a=nt.nodes.new('ShaderNodeTexImage');a.location=(-520,220)
        img=D.images.load(str(TEX/(tex+'.png')),check_existing=True)
        img.name=prefix+tex;img.filepath=bpy.path.relpath(str(TEX/(tex+'.png')));img.use_fake_user=True
        a.image=img
        if tex in ("CT-A","CT-1","CT-2","FIELD"):a.extension="EXTEND"
        nt.links.new(a.outputs[0],bs.inputs['Base Color'])
        nt.nodes.active=a
        noise=nt.nodes.new('ShaderNodeTexNoise');noise.location=(-620,-160)
        coord=nt.nodes.new('ShaderNodeTexCoord');coord.location=(-850,-160)
        nt.links.new(coord.outputs['Object'],noise.inputs[0]);noise.inputs['Scale'].default_value=16
        bump=nt.nodes.new('ShaderNodeBump');bump.location=(-300,-130)
        bump.inputs['Strength'].default_value=.21;bump.inputs['Distance'].default_value=.006
        nt.links.new(noise.outputs['Fac'],bump.inputs['Height']);nt.links.new(bump.outputs[0],bs.inputs['Normal'])
    return m
M={key:mat(key,color,key,rough) for key,color,rough in [
 ('Pavers',(.44,.41,.35),.68),('Clay',(.45,.1,.07),.75),('Track',(.39,.07,.06),.85),
 ('Stripe',(.9,.84,.7),.8),('Turf',(.13,.24,.08),.95),('Soil',(.15,.09,.045),.99),
 ('Edging',(.58,.54,.45),.69),('ROAD_E',(.21,.21,.2),.89),('ROAD_M',(.21,.21,.2),.89),('FIELD',(.16,.32,.11),.88),
 *[(k,(.07,.35,.27),.65) for k in ('CT-1','CT-2','CT-A')]]}
M['leaf']=mat('Ochre',(.35,.16,.038))
M['leaf2']=mat('Olive',(.21,.23,.049))
M['blue']=mat('Blue_pending',(.085,.18,.35))

M['base']=mat('Context',(.19,.24,.22))
def link(name,mesh,c,loc=(0,0,0)):
    o=D.objects.new(prefix+name,mesh);c.objects.link(o);o.location=loc
    o['made_by']='M01';o['estimated']=c==est
    return o
import site_geometry,importlib
importlib.reload(site_geometry)
col('SITE_Base')
col('SITE_Football')
cache={}
for item in site_geometry.geometry():
    g=item.data
    group=D.collections[item.collection]
    if g.name not in cache:
        me=D.meshes.new(prefix+g.name)
        me.from_pydata(g.vertices,[],g.faces);me.update()
        for k in g.materials: me.materials.append(M[k])
        for f,i in zip(me.polygons,g.slots): f.material_index=i
        layer=me.uv_layers.new(name='SiteUV')
        for loop in me.loops:layer.data[loop.index].uv=g.uv[loop.vertex_index]
        cache[g.name]=me
    ob=link(item.name,cache[g.name],group,item.location)
    ob.scale.y=item.sy
    if item.override:
        ob.material_slots[0].link='OBJECT';ob.material_slots[0].material=M[item.override]
    if item.far_end:ob['far_end']='estimated'
tr=D.objects[prefix+'TRACK_A']
# High density decal inside existing material, no new geometry.
uv2=tr.data.uv_layers.new(name='StartUV')
for loop in tr.data.loops:
    x,y,z=tr.data.vertices[loop.vertex_index].co
    uv2.data[loop.index].uv=((x-15)/7.32,(y+25.75)/2.44)
tr.data.uv_layers.active_index=0
tr.data.uv_layers[0].active_render=True
nt=M['Track'].node_tree
preview=nt.nodes.active
base=nt.nodes.new('ShaderNodeTexImage');base.location=(-550,180)
preview.location=(-550,810);preview.label="Workbench"
rubber=D.images.load(str(TEX/'Rubber.png'));rubber.name=prefix+'Rubber'
rubber.filepath=bpy.path.relpath(str(TEX/'Rubber.png'));rubber.use_fake_user=True
base.image=rubber
extra=nt.nodes.new('ShaderNodeTexImage');extra.location=(-540,520)
img=D.images.load(str(TEX/'Start.png'));img.name=prefix+'Start';img.use_fake_user=True
img.filepath=bpy.path.relpath(str(TEX/'Start.png'));extra.image=img;extra.extension='CLIP'
coord=nt.nodes.new('ShaderNodeUVMap');coord.uv_map='StartUV';coord.location=(-830,530)
mix=nt.nodes.new('ShaderNodeMixRGB');mix.location=(-240,370)
nt.links.new(coord.outputs[0],extra.inputs[0]);nt.links.new(extra.outputs[1],mix.inputs[0])
nt.links.new(base.outputs[0],mix.inputs[1]);nt.links.new(extra.outputs[0],mix.inputs[2])
nt.links.new(mix.outputs[0],nt.nodes.get('Principled BSDF').inputs['Base Color'])
nt.nodes.active=preview
guide=D.meshes.new(prefix+'NW_STRIP')
guide.from_pydata([(x,y,.081) for x,y in features['NW_STRIP']['geom']['pts']],[(0,1)],[])
link('NW_STRIP',guide,est).hide_render=True
cam=link('Camera',D.cameras.new(prefix+'Cam'),test,(85,-89,121))
cam.rotation_euler=(Vector((10,-11,0))-cam.location).to_track_quat('-Z','Y').to_euler()
cam.data.lens=17;cam.data.clip_start=.75;cam.data.clip_end=1000
sc.camera=cam
for o in sc.objects:
    if o.type=='CAMERA':o.data.clip_start=.75
    if o.type=='LIGHT':o.hide_render=o.name!='SUN_Day'
sun=D.objects['SUN_Day']
sun.rotation_euler=Vector((.2,.98,math.tan(math.radians(38)))).to_track_quat('Z','Y').to_euler()
sun.data.energy=3.0;sun.data.angle=.045;sun.data.color=(1,.88,.74)
for node in sc.world.node_tree.nodes:
    if node.type=='TEX_SKY':
        node.sun_elevation=math.radians(38);node.sun_rotation=math.atan2(.2,.98)
        if hasattr(node,'sun_disc'):node.sun_disc=False
    if node.type=='BACKGROUND':node.inputs['Strength'].default_value=.105
sc.render.engine='BLENDER_EEVEE';sc.eevee.taa_render_samples=64;sc.eevee.use_raytracing=True
sc.view_settings.view_transform='AgX';sc.view_settings.look='AgX - Medium High Contrast';sc.view_settings.exposure=-.38
sc['M01']='B | SAT01_single'
bpy.context.view_layer.update()
import runpy
runpy.run_path(str(ROOT/'scripts/test_site_geometry.py'),run_name='m01_job')
print(len(D.objects),len(D.materials),len(D.images))
bpy.ops.wm.save_as_mainfile(filepath=D.filepath)
