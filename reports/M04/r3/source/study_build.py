"""Versioned satellite-limited component studies. Invoked only by the serial MCP controller."""
from site_common import ROOT
import bpy,math,time,runpy,shutil,json,hashlib
from mathutils import Vector
D=bpy.data
site=D.scenes['LonghuaHighSchool']
disk=ROOT/'longhua_school.blend'
sha=lambda p:hashlib.sha256(p.read_bytes()).hexdigest()
def path(mod):return ROOT/('reports/M03/quad' if mod=='quad' else 'reports/M04')
def label(mod):return ('M03Q','M03_Quad_Study') if mod=='quad' else ('M04','M04_Lab_Study')
def tag(v):
    v['owner']=prefix
    return v
def collection(parent,key):
    c=tag(D.collections.new(prefix+'_'+key))
    parent.children.link(c)
    return c
def data_mesh(k,m,mats):
    me=tag(D.meshes.new(prefix+'_'+k))
    me.from_pydata(m.v,[],m.f);me.update()
    assert not me.validate(verbose=True),k
    keys=list(dict.fromkeys(m.m))
    for v in keys:me.materials.append(mats[v])
    for p,v,sm in zip(me.polygons,m.m,m.smooth):p.material_index=keys.index(v);p.use_smooth=sm
    return me
def obj(parent,key,mesh,loc=(0,0,0),angle=0,scale=(1,1,1)):
    ob=tag(D.objects.new(prefix+'_'+key,mesh));parent.objects.link(ob)
    ob.location=loc;ob.rotation_euler.z=angle;ob.scale=scale;ob['module']=key
    return ob
def focus(cam,eye,aim,lens):
    cam.location=eye;cam.rotation_euler=(Vector(aim)-Vector(eye)).to_track_quat('-Z','Y').to_euler()
    cam.data.type='PERSP';cam.data.lens=lens;cam.data.clip_start=.5
def init(base):
    global scene,assembly
    scene=tag(D.scenes.new(name));scene.use_fake_user=True
    source=D.scenes[base]
    scene.world=source.world
    scene.view_settings.look='AgX - Medium High Contrast'
    scene.view_settings.exposure=source.view_settings.exposure
    scene.eevee.use_shadows=True;scene.eevee.shadow_ray_count=4
    scene.eevee.use_fast_gi=True;scene.eevee.fast_gi_distance=1.3
    scene['status']='Isolated alternate study. No site coordinates or confirmed building assignment.'
    for c in list(scene.collection.children):scene.collection.children.unlink(c)
    for o in list(scene.collection.objects):scene.collection.objects.unlink(o)
    scene.render.filepath='//preview/'+prefix+'_'
    scene.render.resolution_percentage=100
    scene.render.resolution_x=1920;scene.render.resolution_y=1080
    scene.render.engine='BLENDER_EEVEE';scene.eevee.use_raytracing=True;scene.eevee.taa_render_samples=64
    scene.render.fps=24;scene.view_settings.view_transform='AgX'
    scene.render.image_settings.file_format='PNG'
    assembly=collection(scene.collection,'Assembly')
    cam=obj(scene.collection,'Camera',tag(D.cameras.new(prefix+'_Lens')))
    scene.camera=cam;cam.data.clip_end=300
    return scene,assembly
def save_records():
    scene.view_layers[0].update()
    rec=[dict(name=o.name,mesh=o.data.name,zone=o.users_collection[0].name,module=o.get('module'),matrix=[round(n,6) for row in o.matrix_world for n in row]) for o in scene.objects if o.type=='MESH']
    (folder/'instances.json').write_text(json.dumps(rec,ensure_ascii=False,indent=1),'utf8')
def test(where):
    return runpy.run_path(str(ROOT/'scripts/study_test.py'),init_globals={'report_target':str(where)})['metrics']
def build():
    assert not D.is_dirty and not (folder/'saved.json').exists()
    digest=sha(disk)
    checkpoint=ROOT/'longhua_school_M03_r2.blend'
    if site.get('M04'):checkpoint=path('lab')/site['M04']/'audited.blend'
    elif site.get('M03Q'):checkpoint=path('quad')/site['M03Q']/'audited.blend'
    if stage=='quad' and not site.get('M03Q') and digest!=sha(checkpoint):
        checkpoint=path('quad')/'resume/longhua_school.blend'
        identity=json.loads((path('quad')/'r0/difference.json').read_text())
        assert digest==identity['sha'] and not any(identity[k] for k in ('added','removed','changed'))
    assert digest==sha(checkpoint)
    assert not (stage=='quad' and site.get('M04'))
    if stage=='lab':assert site.get('M03Q')
    if not (folder/'before.blend').exists():shutil.copy2(disk,folder/'before.blend')
    assert sha(folder/'before.blend')==digest
    source=folder/'source';source.mkdir(exist_ok=True)
    for f in [*ROOT.glob('scripts/study_*.py'),*ROOT.glob('scripts/m03_quad.py'),*ROOT.glob('scripts/prototype_lab.py'),ROOT/'scripts/audit_scene.py',ROOT/'scripts/m03_island.py']:
        shutil.copy2(f,source/f.name)
    if site.get(prefix):
        if name in D.scenes:
            assert D.scenes[name]['owner']==prefix
            D.scenes.remove(D.scenes[name])
        else:assert prefix=='M03Q' and site[prefix]=='r2' and rev=='r3'
        for group in (D.objects,D.collections,D.meshes,D.cameras,D.lights,D.materials):
            for a in list(group):
                if a.get('owner')==prefix:group.remove(a,do_unlink=True)
    assert name not in D.scenes
    if stage=='quad':
        import m03_quad as mod
    else:
        import prototype_lab as mod
    mod.build(globals())
    site[prefix]=rev
    save_records();test(folder)
    assert sha(disk)==digest
    assert 'FINISHED' in bpy.ops.wm.save_as_mainfile(filepath=str(disk))
    shutil.copy2(disk,folder/'audited.blend')
    (folder/'saved.json').write_text(json.dumps(dict(sha=sha(disk),prior=digest,frame=site.frame_current,revision=rev,stage=stage),indent=1),'utf8')
    print('saved',name,len(D.objects))
if __name__=='study_job':
    prefix,name=label(stage);folder=path(stage)/rev
    assert bpy.context.scene==site and site['M03']=='r2' and site['M02']=='r4'
    if job=='inspect' and stage=='quad' and rev=='r0':
        assert not D.is_dirty
        def fingerprint():
            res={}
            for me in D.meshes:
                h=hashlib.sha256()
                for v in me.vertices:h.update(bytes(str(tuple(v.co)),'utf8'))
                for p in me.polygons:h.update(bytes(str((tuple(p.vertices),p.material_index)),'utf8'))
                res['ME '+me.name]=h.hexdigest()
            for o in D.objects:
                res['OB '+o.name]=(getattr(o.data,'name',None),[round(v,5) for row in o.matrix_world for v in row])
            return res
        cur=fingerprint()
        try:
            bpy.ops.wm.open_mainfile(filepath=str(ROOT/'longhua_school_M03_r2.blend'))
            before=fingerprint()
        finally:bpy.ops.wm.open_mainfile(filepath=str(disk))
        data=dict(sha=sha(disk),added=sorted(set(cur)-set(before)),removed=sorted(set(before)-set(cur)),changed=[k for k in before if k in cur and cur[k]!=before[k]],keys=len(cur))
        print(data)
        (folder/'difference.json').write_text(json.dumps(data,indent=1),'utf8')
        assert not data['removed'] and not data['added'] and not any(k.startswith('ME ') for k in data['changed'])
        runpy.run_path(str(ROOT/'scripts/audit_scene.py'))['audit'](str(disk),str(folder/'audit.json'))
        print(data)
    elif job=='inspect':print(D.is_dirty,site.frame_current,[s.name for s in D.scenes],sha(disk),[o.name for o in D.scenes['M02_P2_Study'].objects if o.type!='MESH'])
    elif job=='build':
        assert not D.is_dirty and D.filepath==str(disk)
        if site.get(prefix)==rev and not (folder/'saved.json').exists() and (folder/'before.blend').exists():
            assert sha(disk)==sha(folder/'before.blend')
            bpy.ops.wm.open_mainfile(filepath=str(disk))
            site=D.scenes['LonghuaHighSchool']
        try:build()
        except Exception:
            if (folder/'before.blend').is_file() and sha(disk)==sha(folder/'before.blend') and not (folder/'saved.json').exists():
                bpy.ops.wm.open_mainfile(filepath=str(disk))
            raise
    else:
        assert site[prefix]==rev
        if job=='audit':
            assert not D.is_dirty and sha(disk)==sha(folder/'audited.blend')
            if not (folder/'audit_prev.json').exists():
                prior=path(stage)/('r'+str(int(rev[1:])-1)) if rev!='r1' else (ROOT/'reports/M03/r2' if stage=='quad' else path('quad')/site['M03Q'])
                if stage=='quad' and rev in ('r2','r3') and not (prior/'audit.json').exists():prior=path(stage)/'r0'
                shutil.copy2(prior/'audit.json',folder/'audit_prev.json')
            audit=runpy.run_path(str(ROOT/'scripts/audit_scene.py'))['audit']
            a=audit(str(disk),str(folder/'audit.json'))
            print(a['delta'],a['warnings'])
            assert not a['warnings']
        elif job=='measure':
            test(folder)
            s=D.scenes[name];vl=s.view_layers[0];vl.update()
            start=set(o.name for o in vl.objects if o.type=='MESH')
            results={}
            for node in vl.layer_collection.children[prefix+'_Assembly'].children:
                names={o.name for o in node.collection.all_objects}
                assert names and not node.exclude
                try:
                    node.exclude=True;vl.update()
                    current={o.name for o in vl.objects if o.type=='MESH'}
                    assert current==start-names
                    results[node.name]=len(names)
                finally:node.exclude=False;vl.update()
                assert set(o.name for o in vl.objects if o.type=='MESH')==start
            print('zones',results,D.is_dirty)
            (folder/'zones.json').write_text(json.dumps(results,indent=1),'utf8')
        elif job in ('six','detail','motion','readback','export'):
            import study_render
            study_render.run(globals())
