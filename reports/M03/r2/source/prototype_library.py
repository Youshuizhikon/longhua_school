"""Isolated Library/Court study in the current campus. MCP only, no site placement."""
import bpy,runpy,math,hashlib,json,shutil
from site_common import ROOT
from mathutils import Vector
import m03_court,m03_materials,m03_island
from m02_materials import sky
D=bpy.data
NAME='M03_Library_Study'
def build():
    main=bpy.context.scene
    assert scope=='M03_Library' and main.name=='LonghuaHighSchool' and main.get('M02')=='r4'
    assert main.get('M01')=='B | SAT01_single' and bpy.context.mode=='OBJECT'
    assert not bpy.app.is_job_running('RENDER')
    f=ROOT/'reports/M03'/rev
    assert not (f/'saved.json').exists()
    assert not D.is_dirty,'Save point required'
    disk=ROOT/'longhua_school.blend'
    sha=lambda path:hashlib.sha256(path.read_bytes()).hexdigest()
    base=sha(disk)
    if not main.get('M03'):
        assert base==sha(f.parent/'baseline/longhua_school.blend') and len(D.objects)==444
    else:
        prior=f.parent/main['M03']
        saved=json.loads((prior/'saved.json').read_text())['sha256']
        if base!=saved:
            record=json.loads((prior/'resume.json').read_text())
            assert base==record['latest']==sha(prior/'resumed.blend') and saved==record['source']
            assert not record['removed'] and not any(k=='ME' for k,n in record['changed'])
    if not (f/'before.blend').exists():shutil.copy2(disk,f/'before.blend')
    assert sha(f/'before.blend')==base
    for src in [*ROOT.glob('scripts/m03_*.py'),ROOT/'scripts/prototype_library.py',ROOT/'scripts/test_library.py']:
        (f/'source').mkdir(exist_ok=True);shutil.copy2(src,f/'source'/src.name)
    if main.get('M03'):
        assert D.scenes[NAME].get('owner')=='M03'
        D.scenes.remove(D.scenes[NAME])
        for items in [D.objects,D.collections,D.meshes,D.cameras,D.lightprobes,D.materials,D.worlds,D.lights]:
            for item in list(items):
                if item.get('owner')=='M03':items.remove(item,do_unlink=True)
    assert NAME not in D.scenes
    def tag(v):v['owner']='M03';return v
    s=tag(D.scenes.new(NAME))
    s['status']='Local inferred facade and garden. No approved site coordinates.'
    s.render.engine='BLENDER_EEVEE';s.eevee.taa_render_samples=64;s.eevee.use_raytracing=True
    s.eevee.use_shadows=True;s.eevee.shadow_ray_count=4
    s.eevee.use_fast_gi=True;s.eevee.fast_gi_distance=1.3
    s.render.resolution_percentage=100;s.render.resolution_x=1920;s.render.resolution_y=1080
    s.render.fps=24;s.view_settings.view_transform='AgX';s.view_settings.look='AgX - Medium High Contrast'
    s.world=tag(sky(main.world));s.world.name='M03_CourtSky';s.view_settings.exposure=-.27
    s.render.filepath='//preview/Court_';s.render.image_settings.file_format='PNG'
    def col(parent,k):
        c=tag(D.collections.new('M03_'+k));parent.children.link(c);return c
    host='11_BUILDING_INSTANCE'
    assembly=col(D.collections[host],'LibraryCourt')
    main.view_layers[0].layer_collection.children[host].children[assembly.name].exclude=True
    s.collection.children.link(assembly)
    lighting=col(s.collection,'Lighting')
    def light(k,data):
        obj=tag(D.objects.new('M03_'+k,tag(data)))
        lighting.objects.link(obj);return obj
    sun=light('Sun',D.objects['SUN_Day'].data.copy());sun.data.name='M03_Sun'
    sun.matrix_world=D.objects['SUN_Day'].matrix_world.copy()
    sun.data.energy=5.4;sun.data.angle=.034;sun.data.use_shadow=True
    sun.data.color=(1,.903,.77)
    lamp=light('SkyFill',D.lights.new('M03_SkyFill',type='AREA'))
    lamp.location=(8.6,8,13);lamp.data.shape='DISK';lamp.data.size=12
    lamp.data.energy=370;lamp.data.specular_factor=.0;lamp.data.color=(.84,.92,1)
    for i,(pt,n,w) in enumerate([((9,0,2),(0,1,0),11.2),((0,9,2),(1,0,0),11.2),((18,9,2),(-1,0,0),11.2)]):
        pr=light('Mirror%d'%i,D.lightprobes.new('M03_Proxy%d'%i,'PLANE'))
        pr.location=Vector(pt)+Vector(n)*.25;pr.rotation_euler=Vector(n).to_track_quat('Z','Y').to_euler()
        pr.scale=(w*.5,2.0,1);pr.data.influence_distance=1.3;pr.data.clip_start=.02
    cam=light('S4_Study',D.cameras.new('M03_Lens'))
    cam.location=(9.05,15.92,1.47);cam.rotation_euler=(Vector((8.92,5.7,2.02))-cam.location).to_track_quat('-Z','Y').to_euler()
    cam.data.clip_start=.5;cam.data.clip_end=250;cam.data.lens=23;s.camera=cam
    mats=m03_materials.palette(tag);cache={};listing=[];zones={}
    def put(zone,key,mesh,loc=(0,0,0),angle=0,scale=(1,1,1)):
        if zone not in zones:zones[zone]=col(assembly,zone)
        if key not in cache:
            data=tag(D.meshes.new('M03_'+key))
            data.from_pydata(mesh.v,[],mesh.f);data.update()
            assert not data.validate(verbose=True),key
            keys=list(dict.fromkeys(mesh.m))
            for k in keys:data.materials.append(mats[k])
            for p,k,sm in zip(data.polygons,mesh.m,mesh.smooth):
                p.material_index=keys.index(k);p.use_smooth=sm
            cache[key]=data
        ob=tag(D.objects.new('M03_'+key,cache[key]));zones[zone].objects.link(ob)
        ob.location=loc;ob.rotation_euler.z=angle;ob.scale=scale
        ob['module']=key
        listing.append([ob.name,zone,key,loc,angle,scale])
        return ob
    m03_court.architecture(put);m03_court.paving(put)
    m03_island.build(put);m03_court.grove(put)
    for layer in (main.view_layers[0],s.view_layers[0]):layer.update()
    main['M03']=rev
    (f/'instances.json').write_text(json.dumps(dict(columns=['name','zone','module','location','angle','scale'],instances=listing),indent=1),'utf8')
    runpy.run_path(str(ROOT/'scripts/test_library.py'),init_globals={'report_target':str(f)},run_name='m03_job')
    assert sha(disk)==base
    assert 'FINISHED' in bpy.ops.wm.save_as_mainfile(filepath=str(disk))
    (f/'saved.json').write_text(json.dumps(dict(sha256=sha(disk),previous=base,objects=len(D.objects),meshes=len(D.meshes),site_frame=main.frame_current),indent=2),'utf8')
    print('SAVED',rev,len(D.objects),len(listing),len(cache))
if __name__=='m03_job':build()
