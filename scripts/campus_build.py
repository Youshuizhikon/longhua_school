import bpy,sys,runpy,json,hashlib,math,time
from site_common import ROOT
from mathutils import Matrix, Vector
D=bpy.data
disk=ROOT/'longhua_school.blend'
out=ROOT/'reports/CAMPUS'/rev
def write(key,data):
    (out/key).write_text(json.dumps(data,ensure_ascii=False,indent=2),encoding='utf8')
def info(o):
    v=[o.matrix_world@Vector(p) for p in o.bound_box]
    return [[round(min(ax),3),round(max(ax),3)] for ax in zip(*v)]
if job=='inspect':
    for s in D.scenes:s.view_layers[0].update()
    details={s.name:{o.name:[info(o),[c.name for c in o.users_collection],o.data.name] for o in s.view_layers[0].objects if o.type=='MESH'} for s in D.scenes}
    write('inspection.json',{'scenes':details,'materials':[m.name for m in D.materials],'collections':[c.name for c in D.collections]})
    print('dirty',D.is_dirty,'scenes',{k:len(v) for k,v in details.items()},'lights',[o.name for o in D.objects if o.type=='LIGHT'])

else:
    import shutil
    from campus_render import camera,render
    target=out/'Campus.blend'
    digest=lambda p:hashlib.sha256(p.read_bytes()).hexdigest()
    main_hash=digest(disk)
    assert not D.is_dirty and main_hash=='e869a91a0ee61e5fdaac8b4e35e37834aaa458783a5de396a5a8fbbf76fac258'
    def deps(s):
        mats={a.material for o in s.objects if o.type=='MESH' for a in o.material_slots if a.material}
        return dict(mat=sorted(m.name for m in mats),images=sorted(set(n.image.name for m in mats if m.node_tree for n in m.node_tree.nodes if n.type=='TEX_IMAGE' and n.image)),groups=sorted(set(n.node_tree.name for m in mats if m.node_tree for n in m.node_tree.nodes if n.type=='GROUP' and n.node_tree)),fonts=sorted(o.data.font.name for o in s.objects if o.type=='FONT'),libraries=sorted(m.library.name for m in mats if m.library),objects=len(s.objects))
    try:
        if job=='build':
            assert not target.exists()
            import campus_geometry
            scene=campus_geometry.build()
            camera(scene,'hero');scene.view_layers[0].update()
            # A second, fully editable camera for the independent 48-frame lift.
            default=scene.camera
            lift=default.copy();lift.data=default.data.copy();lift.name='Q_Lift_48f'
            D.collections['TEST_99_Light'].objects.link(lift);scene.camera=lift
            scene.frame_start=1;scene.frame_end=48;scene.render.fps=24
            for i in range(48):
                scene.frame_set(i+1);camera(scene,'approach',i/47)
                lift.keyframe_insert('location',frame=i+1)
                lift.keyframe_insert('rotation_euler',frame=i+1)
            scene.frame_set(1);scene.camera=default
            scene['second_camera']='Q_Lift_48f | alternate camera | 1-48 | 24 fps'
            scene.view_layers[0].update()
            before=deps(scene)
            write('before.json',before)
            write('instances.json',[dict(name=o.name,mesh=o.data.name,zone=next(c.name for c in o.users_collection if c.name.startswith('TEST_')),bounds=info(o),matrix=[round(n,6) for row in o.matrix_world for n in row]) for o in scene.objects if o.type=='MESH'])
            stage_path=out/'assembly.blend'
            D.libraries.write(str(stage_path),{scene},path_remap='RELATIVE_ALL',fake_user=True,compress=True)
            bpy.ops.wm.open_mainfile(filepath=str(stage_path))
            for m in [*D.materials,*D.node_groups]:m.use_fake_user=True
            for im in D.images:
                if im.source=='FILE':im.use_fake_user=True
                if im.source=='FILE' and im.filepath and not im.packed_file:im.pack()
            assert 'FINISHED' in bpy.ops.wm.save_as_mainfile(filepath=str(target),compress=True,relative_remap=True)
            bpy.ops.wm.open_mainfile(filepath=str(target))
            scene=bpy.context.scene
            after=deps(scene);write('after.json',after)
            assert before==after and scene.name=='Longhua_Campus_Comparison'
            print(scene.name,after['objects'],len(after['mat']),target.stat().st_size)
        elif job=='audit':
            past=out.parent/('r'+str(int(rev[1:])-1))/'audit.json'
            shutil.copy2(past if past.exists() else ROOT/'reports/audit.json',out/'audit_prev.json')
            runpy.run_path(str(ROOT/'scripts/audit_scene.py'))['audit'](str(target),str(out/'audit.json'))
            sc=bpy.context.scene
            from collections import Counter
            groups=Counter()
            for o in sc.objects:
                if o.type=='MESH':
                    groups[o.users_collection[0].name]+=sum(len(p.vertices)-2 for p in o.data.polygons)
            assert len(D.scenes)==1
            scene_data={o.name:o for o in sc.objects}
            assert 'Q_M01_TRACK_A' in scene_data and not any(n.startswith(('Q_M01_FB','Q_M01_EC')) for n in scene_data)
            trees=[];mov=[];clearances={};fake=[];zones={}
            for ob in sc.objects:
                if ob.type!='MESH':continue
                if ob.name.startswith('Q_tree'):trees.append([ob.data.name,*ob.scale,ob.rotation_euler.z])
                if ob.data.name.startswith('Q_'):mov.append(ob.data.name)
            for mat in D.materials:
                if mat.name.startswith('Q_') and not mat.use_fake_user:fake.append(mat.name)
            vl=sc.view_layers[0];allobs={o.name for o in vl.objects}
            for lay in vl.layer_collection.children:
                col=lay.collection
                expected={o.name for o in col.all_objects}
                lay.exclude=True;vl.update()
                zones[lay.name]=[len(expected),len(({o.name for o in vl.objects} ^ (allobs-expected)))]
                lay.exclude=False;vl.update()
                assert {o.name for o in vl.objects}==allobs
            write('toggle.json',dict(zones=zones,trees=trees,fake_user_missing=fake,packed=[i.name for i in D.images if i.packed_file],meshes={m.name:sum(len(p.vertices)-2 for p in m.polygons) for m in D.meshes}))
            lens=scene_data['Q_Lift_48f']
            poses=[]
            for i in range(48):
                sc.frame_set(i+1);vl.update()
                poses.append([*lens.matrix_world.translation,*lens.matrix_world.to_euler(),lens.data.lens])
            write('lift.json',poses)
            ray=D.objects['M02_Afternoon'].matrix_world.to_quaternion()@Vector((0,0,-1))
            write('zones.json',dict(tris=groups,sun=list(ray),elevation=math.degrees(math.asin(-ray.z)),missing=[i.name for i in D.images if i.filepath and not i.packed_file],source=main_hash,copy=digest(target),samples=sc.eevee.taa_render_samples,raytracing=sc.eevee.use_raytracing,clip_start=sc.camera.data.clip_start))
        elif job=='export':
            dest=ROOT/'tmp'/('campus_portability_'+rev)/'Campus.blend'
            dest.parent.mkdir(exist_ok=True,parents=True)
            assert not dest.exists()
            shutil.copy2(target,dest)
            assert digest(dest)==digest(target)
            bpy.ops.wm.open_mainfile(filepath=str(dest))
            sc=bpy.context.scene
            assert len(D.scenes)==1 and not [i for i in D.images if i.filepath and not i.packed_file]
            render(sc,out,job,idx)
        else:
            bpy.ops.wm.open_mainfile(filepath=str(target))
            sc=bpy.context.scene
            assert sc.name=='Longhua_Campus_Comparison'
            if job=='measure':
                import numpy as np
                from site_common import satellite_board,bounds
                poly=satellite_board()
                sampled=0;exceptions={};road={};lane={};coverage={};site={}
                for ob in sc.objects:
                    if ob.type!='MESH' or ob.name.startswith(('Q_Edge','Q_Studio','Q_Boundary')):continue
                    vs=np.empty(len(ob.data.vertices)*3,np.float32)
                    ob.data.vertices.foreach_get('co',vs)
                    A=np.array(ob.matrix_world)
                    x,y,z=(vs.reshape(-1,3)@A[:3,:3].T+A[:3,3]).T
                    sampled+=len(x)
                    worst=max(float(np.max(((x-u)*(b-v)-(y-v)*(a-u))/math.hypot(a-u,b-v))) for (u,v),(a,b) in zip(poly,poly[1:]+poly[:1]))
                    if worst>.001:exceptions[ob.name]=worst
                    if ob.name.startswith('Q_M01_'):
                        k=ob.name[6:]
                        if k in ('CT-1','CT-2','CT-A','FIELD','TRACK_A'):
                            wanted=list(bounds(k)) if k!='TRACK_A' else [-22.32,22.32,-48.72,48.72]
                            actual=[float(x.min()),float(x.max()),float(y.min()),float(y.max())]
                            site[k]=dict(actual=actual,err=max(abs(a-b) for a,b in zip(actual,wanted)),z=float(z.max()))
                        continue
                    a=(x>25)&(x<62)&(y>17)&(y<23)&(z<4)
                    if a.any():road[ob.name]=int(a.sum())
                    r=np.hypot(x,np.maximum(0,abs(y)-26.4))
                    a=(r<22.319)&(r>15.001)&(z<2.2)
                    if a.any():lane[ob.name]=int(a.sum())
                    for ct in ('CT-1','CT-2','CT-A'):
                        u,a,v,b=bounds(ct)
                        mask=(x>u)&(x<a)&(y>v)&(y<b)&(z<2.2)
                        if mask.any():coverage[ob.name]=int(mask.sum())
                report=dict(vertices=sampled,outside=exceptions,road_low=road,track_low=lane,courts_low=coverage,site=site)
                write('extent.json',report);print(report)
            else:render(sc,out,job,idx)
    finally:
        bpy.ops.wm.open_mainfile(filepath=str(disk))
        assert digest(disk)==main_hash and not D.is_dirty
