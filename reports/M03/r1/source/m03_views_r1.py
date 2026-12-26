"""Render only the independent study. Restore camera and scene settings on exit."""
from site_common import ROOT
import bpy,time,math,csv,json
from mathutils import Vector
s=bpy.data.scenes['M03_Library_Study']
assert bpy.data.scenes['LonghuaHighSchool'].get('M03')==rev
folder=ROOT/'reports/M03'/rev
cam=s.camera;r=s.render
attrs=[(cam,'matrix_world'),(cam.data,'type'),(cam.data,'lens'),(cam.data,'ortho_scale'),(r,'engine'),(r,'resolution_x'),(r,'resolution_y'),(r,'filepath'),(r.image_settings,'file_format'),(r.image_settings,'color_mode'),(r.image_settings,'color_depth'),(s.display,'render_aa'),(s.display.shading,'light'),(s.display.shading,'color_type'),(s.display.shading,'show_cavity'),(s.display.shading,'cavity_type'),(s.display.shading,'show_specular_highlight'),(s.view_settings,'view_transform'),(s.view_settings,'look'),(s.view_settings,'exposure')]
keep=[(a,b,getattr(a,b).copy() if b=='matrix_world' else getattr(a,b)) for a,b in attrs]
def shoot(key,eye,at,lens=34,width=0):
    cam.location=eye;cam.rotation_euler=(Vector(at)-cam.location).to_track_quat('-Z','Y').to_euler()
    if key=='top':cam.rotation_euler=(0,0,0)
    cam.data.type='ORTHO' if width else 'PERSP';cam.data.lens=lens;cam.data.ortho_scale=width or 55
    path=folder/(key+'.png');path.parent.mkdir(exist_ok=True,parents=True)
    r.filepath=str(path)
    s.view_layers[0].update()
    t=time.perf_counter()
    assert 'FINISHED' in bpy.ops.render.render(scene=s.name,write_still=True)
    elapsed=round(time.perf_counter()-t,4)
    with (folder/'times.csv').open('a',newline='') as f:csv.writer(f).writerow([key,elapsed,path.stat().st_size,s.render.engine,lens,width,*eye,*at])
    print(key,elapsed)
try:
    ee=job in ('test','detail','extra','compare','reel')
    r.engine='BLENDER_EEVEE' if ee else 'BLENDER_WORKBENCH'
    r.resolution_x=1920 if ee else 960;r.resolution_y=1080 if ee else 540
    r.image_settings.file_format='PNG';r.image_settings.color_mode='RGB';r.image_settings.color_depth='8'
    if not ee:
        sh=s.display.shading;sh.light='STUDIO';sh.color_type='MATERIAL';sh.show_cavity=True;sh.cavity_type='BOTH'
        sh.show_specular_highlight=False;s.display.render_aa='32';s.view_settings.exposure=0;s.view_settings.view_transform='Standard';s.view_settings.look='None'

    if job=='six':
        for key,eye,w in [('front',(9,54,2.72),26),('back',(9,-42,2.72),26),('left',(-50,6,2.72),22),('right',(52,6,2.72),22),('top',(9,6,60),34),('45',(33,38,27),38)]:
            shoot(key,eye,(9,6,2.72),32,w)
    if job in ('test','detail','extra','compare'):
        views=[
         ('hero',(9.05,14.86,1.49),(8.95,5.9,2.02),22),
         ('arc',(2.21,10.25,1.51),(3.84,1.88,2.34),26),
         ('bamboo',(4.54,7.38,1.5),(8.26,4.72,2.72),29),
         ('walk',(5.81,10.6,1.46),(8.47,5.32,1.88),28),
         ('eave',(1.21,7.33,1.5),(3.36,2.1,4.23),25),
         ('stone',(6.65,11.23,.93),(8.23,7.87,.89),42),
         ('doors',(3.15,4.36,1.46),(.16,7.27,1.55),29),
         ('mirror',(13.09,2.52,1.54),(9.74,.05,1.69),29),
         ('lamp',(10.23,12.29,.79),(8.42,9.43,.91),45),
         ('reverse',(3.97,1.22,1.71),(11.3,6.9,1.57),24),
         ('column',(16.03,14.71,1.42),(16.01,8.69,2.24),26),
         ('over',(17,22,17),(9,6.6,1.04),30),
         ('leaves',(3.9,4.07,1.37),(6.62,5.41,2.75),42),
         ('ground',(2.78,8.22,.73),(.64,5.44,.42),40),
         ('sun',(13.96,9.32,1.46),(10.76,1.15,2.08),27)]
        if job=='test':
            e=s.eevee;opts=e.ray_tracing_options
            print('config',[(k,getattr(e,k)) for k in dir(e) if 'gi_' in k or k=='ray_tracing_method' or k=='use_fast_gi'],[(k,getattr(opts,k)) for k in opts.bl_rna.properties.keys() if k!='rna_type'])
            def setval(a,k,v):
                keep.append((a,k,getattr(a,k)))
                setattr(a,k,v)
            for i,n in enumerate(((0,1,0),(1,0,0),(-1,0,0))):
                probe=s.objects['M03_Mirror%d'%i]
                keep.append((probe,'matrix_world',probe.matrix_world.copy()))
                probe.location-=Vector(n)*.077
                setval(probe.data,'influence_distance',.56)
                setval(probe.data,'clip_start',.2)
            if idx>=1:
                glass=bpy.data.materials['M03_Glass'].node_tree.nodes['Principled BSDF']
                setval(glass.inputs['Metallic'],'default_value',.96)
                setval(glass.inputs['Coat Weight'],'default_value',1.)
                setval(e,'use_fast_gi',True)
            if idx>=2:
                setval(s.objects['M03_SkyFill'].data,'energy',370)
                setval(e,'fast_gi_distance',1.3)
            if idx>=4:
                for field,values in [('Roughness',[(.022,)*3+(1,),(.035,)*3+(1,)]),('Base Color',[(.26,.34,.34,1),(.31,.37,.36,1)])]:
                    ramp=glass.inputs[field].links[0].from_node
                    for el,val in zip(ramp.color_ramp.elements,values):
                        keep.append((el,'color',tuple(el.color)))
                        el.color=val
                for i,n in enumerate(((0,1,0),(1,0,0),(-1,0,0))):
                    pr=s.objects['M03_Mirror%d'%i]
                    pr.location+=Vector(n)*(.067 if idx in (4,5) else .072)
                    pr.data.influence_distance=1.3
                    pr.data.clip_start=.33
                    if idx==6:pr.rotation_euler=(-Vector(n)).to_track_quat('Z','Y').to_euler()
                if idx==7:setval(opts,'screen_trace_quality',.7)
            key,eye,at,lens=views[0 if idx<3 or idx==4 else 1]
            if idx>=8:
                key,eye,at,lens=views[7 if idx<=10 else 0]
                for i,n in enumerate(((0,1,0),(1,0,0),(-1,0,0))):
                    pr=s.objects['M03_Mirror%d'%i]
                    pr.location+=Vector(n)*(-.009 if idx in (8,9,11) else .012)
                    if idx in (9,10,11,12):pr.scale=(11,5,1)
                    if idx==11:setval(pr.data,'parallax_distance',7)
            if idx>=13:
                for i,n in enumerate(((0,1,0),(1,0,0),(-1,0,0))):
                    pr=s.objects['M03_Mirror%d'%i]
                    pr.location=Vector([(9,0,2),(0,9,2),(18,9,2)][i])+Vector(n)*[-.32,.25,-.115,0,-.02][idx-13]
                    pr.data.clip_start=[.42,.02,.39,.1,.16][idx-13]
                    print(i,pr.location[:],tuple(pr.rotation_euler))
                key,eye,at,lens='project',(10.7,3.47,1.52),(9.4,0,1.62),27
            key+='_'+str(idx)
        else:
            key,eye,at,lens=views[idx]
        shoot(job+'_'+key,eye,at,lens)
    if job in ('motion','reel'):
        from m03_path import shot
        for i in (range(idx*8,idx*8+8) if job=='motion' else [idx]):
            eye,at,lens=shot(i)
            shoot(job+'/%03d'%i,eye,at,lens)
finally:
    for a,b,v in keep:setattr(a,b,v)
    s.view_layers[0].update()
