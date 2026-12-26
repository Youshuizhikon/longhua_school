"""MCP only. Isolated local scenes and single camera per exercise."""
import bpy,time,math,csv,json
from mathutils import Vector
def run(env):
    folder=env['folder'];job=env['job'];idx=env['idx'];stage=env['stage']
    s=bpy.data.scenes[env['name']]
    quad=stage=='quad'
    if job=='export':
        path=folder/('M03_Quad.blend' if quad else 'M04_Facade.blend')
        bpy.data.libraries.write(str(path),{s},path_remap='RELATIVE_ALL',fake_user=True,compress=True)
        print(path,path.stat().st_size);return
    if job=='readback':
        path=folder/('M03_Quad.blend' if quad else 'M04_Facade.blend')
        assert not bpy.data.is_dirty
        try:
            bpy.ops.wm.open_mainfile(filepath=str(path))
            s=bpy.context.scene
            assert s.name==env['name'] and not [i for i in bpy.data.images if i.filepath and not i.packed_file]
            s.render.filepath=str(folder/'readback.png')
            s.render.image_settings.file_format='PNG';s.render.image_settings.color_mode='RGB';s.render.image_settings.color_depth='8'
            assert 'FINISHED' in bpy.ops.render.render(scene=s.name,write_still=True)
            print(s.name,len(s.objects))
        finally:bpy.ops.wm.open_mainfile(filepath=str(env['disk']))
        return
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
            spec=[('front',(9,54,2.72),26),('back',(9,-42,2.72),26),('left',(-50,6,2.72),22),('right',(52,6,2.72),22),('top',(9,6,60),34),('45',(33,38,27),38)] if quad else [('front',(16.8,-68,10),44),('back',(16.8,88,10),44),('left',(-64,7,10),44),('right',(94,7,10),44),('top',(16.8,7,91),49),('45',(-31,-43,56),77)]
            for k,p,w in spec:shoot(k,p,(9,6,2.72) if quad else (16.8,7,10),width=w)
        if job=='detail':
            a=[('hero',(3.25,15.45,1.48),(9.2,6.2,1.97),25),
               ('match',(9.05,15.92,1.47),(8.92,5.7,2.02),23),
               ('over',(16,22,20),(9,6.55,1.0),31),
               ('mirror',(10.7,3.47,1.52),(9.4,0,1.62),27),
               ('lamp',(5.53,12.81,.89),(8.9,9.26,.91),46),
               ('reverse',(3.97,1.22,1.71),(11.3,6.9,1.57),24),
               ('arc',(2.21,10.25,1.51),(3.84,1.88,2.34),26)] if quad else [
               ('hero',(46,-40,7.6),(17,3,10.2),31),
               ('court',(4,-28,1.61),(16,3,8.6),26),
               ('shade',(11,-9,2.05),(16,4.1,2.34),31),
               ('rear',(-13,44,11.8),(16,9,9.4),31),
               ('bay',(3.7,-8,9.1),(10.3,0,10.75),42),
               ('gallery',(1.44,14.41,6.39),(16.6,14.08,6.45),33),
               ('roof',(44,31,33),(18,6,15),32),
               ('life',(21,-6.75,1.4),(26.8,.48,1.58),36)]
            k,p,t,l=a[idx];shoot('detail_'+k,p,t,l)
        if job=='motion':
            for i in range(idx*8,idx*8+8):
                t=i/47
                if quad:
                    p=(3.25+.92*t,15.45-3.65*t,1.48+.08*t)
                    a=(9.2-.98*t,6.2+.31*t,1.97+.18*t)
                else:
                    p=(46-9*t,-40+1.8*t,7.6-1.2*t)
                    a=(17,3,10.2)
                shoot('motion/%03d'%i,p,a,25 if quad else 31)
    finally:
        for a,b,v in keep:setattr(a,b,v)
        s.view_layers[0].update()
