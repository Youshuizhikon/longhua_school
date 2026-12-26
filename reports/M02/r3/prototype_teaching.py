"""M02 courtyard teaching-wing prototype. Entry via m02_mcp.py only.
Original M01 demonstration preserved in reports/M02/baseline.
"""
import bpy,sys,math,json,runpy,importlib,random
from site_common import ROOT
from m02_mesh import Mesh,pi
import m02_parts as parts,m02_materials as finish,m02_plant as plant
importlib.reload(parts)
D=bpy.data
FLOOR_H=3.9
FLOORS=5
BAY=8.4
DEPTH=18.94
STUDY='M02_P2_Study'
def build_teaching_block(bay=BAY,H=FLOOR_H,depth=DEPTH):
    assert globals().get('scope')=='M02_P2' and bpy.context.mode=='OBJECT'
    main=bpy.context.scene
    assert main.name=='LonghuaHighSchool' and main.get('M01')=='B | SAT01_single'
    assert not bpy.app.is_job_running('RENDER')
    assert main.get('M02') or len(D.objects)==50
    target=ROOT/'reports/M02'/rev
    assert not (target/'saved.json').exists(),'use a new revision'
    if D.is_dirty or main.get('M02'):
        import time
        live=target/('before_%d.blend'%time.time_ns())
        assert 'FINISHED' in bpy.ops.wm.save_as_mainfile(filepath=str(live),copy=True,relative_remap=True)
        assert live.stat().st_size>100000
    # Work only on objects tagged by this builder.
    if main.get('M02'):
        assert D.scenes[STUDY].get('owner')=='M02'
        D.scenes.remove(D.scenes[STUDY])
        for items in [D.objects,D.collections,D.meshes,D.cameras,D.materials,D.worlds,D.lights,D.images]:
            for item in list(items):
                if item.get('owner')=='M02':items.remove(item,do_unlink=True)
    def tag(v):
        v['owner']='M02';return v
    assert STUDY not in D.scenes
    runpy.run_path(str(ROOT/'scripts/test_site_geometry.py'),run_name='m02_job')
    s=tag(D.scenes.new(STUDY))
    main['M02']=rev
    s['status']='P2 proportional study only. Local coordinates, no site placement.'
    s.render.engine='BLENDER_EEVEE';s.eevee.taa_render_samples=64;s.eevee.use_raytracing=True
    s.render.resolution_percentage=100;s.render.resolution_x=1920;s.render.resolution_y=1080
    s.render.fps=24;s.view_settings.view_transform='AgX';s.view_settings.look='AgX - Medium High Contrast'
    s.world=tag(finish.sky(main.world));s.view_settings.exposure=-.2
    sun=tag(D.objects['SUN_Day'].copy())
    sun.data=tag(sun.data.copy());sun.name='M02_Afternoon';sun.data.name='M02_Afternoon'
    sun.data.energy=5.3;sun.data.angle=.052;sun.data.use_shadow=True
    s.collection.objects.link(sun)
    # Broad reflection from sunlit courtyard paving. Local to the prototype.
    from mathutils import Vector
    bounce=tag(D.lights.new('M02_CourtyardBounce',type='AREA'))
    bounce.shape='RECTANGLE';bounce.size=30;bounce.size_y=11
    bounce.energy=4700;bounce.color=(1,.883,.73)
    lamp=tag(D.objects.new('M02_CourtyardBounce',bounce))
    lamp.location=(12,-12,5.6)
    lamp.rotation_euler=(Vector((16,5,7.2))-lamp.location).to_track_quat('-Z','Y').to_euler()
    s.collection.objects.link(lamp)
    s.eevee.use_shadows=True;s.eevee.shadow_ray_count=4
    def col(parent,k):
        c=tag(D.collections.new('M02_'+k));parent.children.link(c);return c
    master=col(D.collections['10_BUILDING_PROTO'],'P2_Modules')
    assembly=col(D.collections['11_BUILDING_INSTANCE'],'P2_Assembly')
    for name,c in [('10_BUILDING_PROTO',master),('11_BUILDING_INSTANCE',assembly)]:
        main.view_layers[0].layer_collection.children[name].children[c.name].exclude=True
    s.collection.children.link(assembly)
    zones={x:col(assembly,x) for x in ['Court','South','Ends','Pilotis','Bridge','Stair','Roof','Weather','Planters']}
    stage=col(s.collection,'ReviewOnly')
    mats=finish.palette()
    for mat in mats.values():tag(mat)
    cache={};listing=[]
    def place(name,fn,group,loc=(0,0,0),angle=0,scale=(1,1,1)):
        if name not in cache:
            m=fn();me=tag(D.meshes.new('M02_'+name))
            me.from_pydata(m.v,[],m.f);me.update()
            assert not me.validate(verbose=True),name
            keys=list(dict.fromkeys(m.m))
            for k in keys:me.materials.append(mats[k])
            for p,k,sm in zip(me.polygons,m.m,m.smooth):
                p.material_index=keys.index(k);p.use_smooth=sm
            if hasattr(m,'uv'):
                uv=me.uv_layers.new(name='PrintUV')
                for lp in me.loops:uv.data[lp.index].uv=m.uv[lp.vertex_index]
            cache[name]=me
        me=cache[name]
        zone=stage if group=='Review' else zones[group]
        ob=tag(D.objects.new('M02_'+name,me));zone.objects.link(ob)
        ob.location=loc;ob.rotation_euler.z=angle;ob.scale=scale
        ob['module']=name
        listing.append((ob.name,group,me.name,[round(a,4) for a in loc],round(angle,5),scale))
        return ob
    def box(x,y,z,w,d,h,k,group):
        def make():
            m=Mesh();m.box(-.5,-.5,0,1,1,1,'Lime');return m
        ob=place('Cuboid',make,group,(x+w/2,y+d/2,z),0,(w,d,h))
        ob.material_slots[0].link='OBJECT';ob.material_slots[0].material=mats[k]
        ob.name='M02_'+group+'_'+k
        listing[-1]=(ob.name,*listing[-1][1:],k)
        return ob
    W=4*bay;Z=H*FLOORS;D0=depth
    # Main three occupied upper levels. Full-depth returns on all four sides.
    for j in range(2,5):
        z=H*j
        for side,widths in [('Court',[2.52,bay,bay,bay*.49,W-2.52-bay*2.49]),
                            ('South',[bay,bay,bay,bay*.5,bay*.5])]:
            x=0
            for i,w in enumerate(widths):
                panes=10 if w>7 else (6 if w>4.5 else (4 if w>3 else 2))
                v=(i+2*j+(side=='South'))%3 if w>7 else 0
                pos=(x,0,z) if side=='Court' else (W-x,D0,z)
                a=0 if side=='Court' else pi
                place('Bay_%.3f_%d'%(w,v),lambda:parts.bay(w,H,panes,v,w>7),side,pos,a)
                if w>7:place('Runoff_%d'%((i+j)%4),lambda:parts.stains(w,931+(i+j)%4),'Weather',pos,a)
                x+=w
            assert abs(x-W)<1e-5
        box(0,.57,z,.37,D0-1.14,H-.015,'Lime','Ends')
        box(.025,.57,z+H-.015,.32,D0-1.14,.015,'Seal','Ends')
        for q in range(2):
            width=(D0-1.14)/2
            place('Return_%d'%q,lambda:parts.bay(width,H,11,q,True),'Ends',(W,.57+q*width,z),pi/2)
        box(.38,.58,z,W-1,D0-1.16,.195,'Soffit','Ends')
        # Open landing at the stair core.
        box(-2.13,5.55,z,2.13,3.65,.22,'Stone','Stair')
        box(-2.13,5.55,z+.22,.15,3.65,.89,'Lime','Stair')
        box(-1.98,9.05,z+.22,1.98,.15,.89,'Lime','Stair')
        box(-2.15,5.55,z+1.11,.19,3.68,.053,'Sill','Stair')
        box(-1.96,9.035,z+1.11,1.97,.19,.053,'Sill','Stair')
        box(-.05,5.59,z+.22,.05,2.73,2.67,'Shade','Stair')
    place('StairTower',lambda:parts.tower(H),'Stair')
    place('Garden',lambda:parts.roof(W,D0,Z),'Roof')
    rng=random.Random(258)
    for i in range(60):
        x=rng.uniform(1,W-6.35);y=rng.uniform(1.1,2.48) if i%2 else rng.uniform(16.7,18.)
        place('Sedum%d'%(i%3),lambda:plant.tuft(121+i%3),'Roof',(x,y,Z+.323),rng.uniform(-3,3),(1,1,rng.uniform(.65,1.36)))
    # Double-height shaded public route, square columns forward, round supports behind.
    box(.001,.001,H*2-.43,W-.002,D0-.002,.43,'Soffit','Pilotis')
    box(0,-.018,H*2-.36,W,.15,.35,'Lime','Pilotis')
    box(0,D0-.14,H*2-.36,W,.16,.35,'Lime','Pilotis')
    for i in range(5):
        x=.42+(W-.84)*i/4
        for y in [1.04,D0-1.04]:
            box(x-.33,y-.33,0,.66,.66,H*2-.43,'Pier','Pilotis')
            box(x-.37,y-.37,0,.74,.74,.15,'Sill','Pilotis')
        def column():
            m=Mesh();m.cyl(0,0,0,.338,H*2-.43,'RoundPier',24);m.cyl(0,0,0,.37,.19,'Sill',24);m.cyl(0,0,H*2-.57,.39,.14,'Stone',24);return m
        for y in [5.92,12.89]:place('Column',column,'Pilotis',(x,y,0))
        box(x-.23,.21,H*2-.75,.46,D0-.42,.32,'RoundPier','Pilotis')
    # Two gallery runs and a transverse link over an open passage.
    for k,y in enumerate([.29,D0-4.45]):
        box(0,y,H-.59,W,4.16,.59,'Pier','Bridge')
        box(0,y-.009,H-.115,W,4.178,.115,'Stone','Bridge')
        for row in [y+.08,y+4.08]:
            for j in range(4):
                if j==3 and row==y+4.08 and k==0 or j==3 and row==y+.08 and k==1:continue
                place('Balustrade',lambda:parts.rail(bay),'Bridge',(j*bay,row,H))
        for i in range(8):
            x=(i+.5)*W/8
            for level in [H-.59,2*H-.43]:
                box(x-.65,y+1.85,level-.057,1.3,.21,.057,'Frame','Bridge')
                box(x-.61,y+1.88,level-.065,1.22,.15,.008,'Tube','Bridge')
    box(3*bay,4.45,H-.59,bay,D0-8.9,.59,'Stone','Bridge')
    for x in [3*bay,W-.05]:
        place('LinkRail',lambda:parts.rail(D0-8.9),'Bridge',(x,4.45,H),pi/2)
    # Approved motto. Outside the handrail, no text on the reverse.
    width=bay*2-.9
    place('Motto',lambda:parts.cloth(width),'Bridge',(bay+.45,0,H))
    for k in range(5):
        x=bay+.45+k*width/4
        box(x-.009,.259,H+1.026,.018,.013,.161,'Chalk','Bridge')
        box(x-.009,.258,H+1.174,.018,.137,.013,'Chalk','Bridge')
    # Compact solid base at the interface to the courtyard wing.
    box(W-8.15,5.28,0,7.35,8.3,H-.59,'BaseCoral','Pilotis')
    for i in range(3):
        box(W-8.25,6.25+i*2.01,1.54,.11,1.26,.85,'Frame','Pilotis')
        box(W-8.28,6.31+i*2.01,1.6,.03,1.14,.73,'Shade','Pilotis')
    # Pipes jog back under the soffit and are strapped against the four end piers.
    for x in (.42,W-.42):
        for y in (-.142,D0+.142):
            place('Outlet',lambda:parts.outlet(Z),'Weather',(x,y,0),0 if y<0 else pi)
    for j in (0,1):
        place('Access',parts.landingDoor,'Stair',(0,2.42,j*H),pi)
    for j in range(2,5):
        place('Access',parts.landingDoor,'Stair',(-.05,7.32,j*H+.22),0)
    for x,y in [(W-.045,.37),(W-.045,D0-4.37),(.045,D0-4.37)]:
        place('EndRail',lambda:parts.rail(4),'Bridge',(x,y,H),pi/2)
    for i in range(4):
        for y in [1.57,15.97]:
            # Brass movement joints at the bay rhythm on the public passage.
            box(i*bay+4.2,y-.9,H,.016,3.48,.002,'Sill','Bridge')
    for i in range(29):
        x=rng.uniform(12.6,21.2);y=rng.uniform(9.09,11.6)
        place('Sedum%d'%(i%3),lambda:plant.tuft(121+i%3),'Roof',(x,y,Z+.323),rng.uniform(-3,3),(1.4,1.35,rng.uniform(.78,1.82)))
    for i,(x,y,z) in enumerate([(-2.98,-1.56,0),(-1.13,-1.56,0),(2.08,.99,0),(10.19,1.17,0),(29.07,1.08,0),(31.06,1.05,0),(3,1.08,H),(13,1.01,H),(14.86,1.0,H),(6.66,D0-1.12,H),(3.42,D0-1.18,0),(5.35,D0-1.18,0),(28.3,D0-1.02,0),(30.26,D0-1.02,0),(15,D0-1.12,H),(22.9,D0-1.16,0),(-5.19,.21,0)]):
        place('Flowers%d'%(i%4),lambda:plant.box(100+i%4),'Planters',(x,y,z),pi/2 if x<-4 else 0)
    for i in range(6):
        def litter():
            m=Mesh();r=random.Random(210+i%2)
            for j in range(22):
                u,v=r.uniform(-1.,1.),r.uniform(-.43,.43)
                a=r.uniform(-pi,pi);dx=math.cos(a)*.063;dy=math.sin(a)*.063
                m.face([(u-dx,v-dy,.001),(u+.38*dy,v-.38*dx,.004),(u+dx,v+dy,.001),(u-.38*dy,v+.38*dx,.004)],'Dry' if j%3 else 'PetalB')
            return m
        place('Scatter%d'%(i%2),litter,'Planters',[(2.04,.26,0),(-2.3,-2.35,0),(10,.39,0),(14,1.84,H),(30,.35,0),(23,D0-.61,0)][i],i*.31)
    # Full module library with shared data only. Never linked into the study as extra geometry.
    for name,me in cache.items():
        src=tag(D.objects.new('M02_SRC_'+name,me));master.objects.link(src)
    box(-115,-115,-.16,270,270,.16,'Pavement','Review')
    cam=tag(D.objects.new('M02_ReviewCam',tag(D.cameras.new('M02_Lens'))));stage.objects.link(cam)
    from mathutils import Vector
    cam.location=(-23,55,10.6);cam.rotation_euler=(Vector((12,13,10.65))-cam.location).to_track_quat('-Z','Y').to_euler()
    cam.data.lens=34;cam.data.clip_start=.55;cam.data.clip_end=500;s.camera=cam
    main['M02']=rev
    for layer in s.view_layers:layer.update()
    for layer in main.view_layers:layer.update()
    (target/'instances.json').write_text(json.dumps(dict(rev=rev,parameters=dict(floor=H,bay=bay,length=W,depth=D0,roof=Z,stories=5),columns=['object','zone','mesh','position','angle','scale','override'],instances=listing),indent=1),'utf8')
    runpy.run_path(str(ROOT/'scripts/test_teaching.py'),init_globals={'rev':rev},run_name='m02_job')
    assert 'FINISHED' in bpy.ops.wm.save_as_mainfile(filepath=D.filepath)
    (target/'saved.json').write_text(json.dumps(dict(rev=rev,objects=len(D.objects),meshes=len(D.meshes))),encoding='utf8')
if __name__=='m02_job':build_teaching_block()
