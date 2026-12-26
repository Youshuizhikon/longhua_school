import bpy,math,csv,time
from mathutils import Vector
from site_common import satellite_board
views={'front':(0,-1,0),'back':(0,1,0),'left':(-1,0,0),'right':(1,0,0),'top':(0,0,1),'45':(-1,-.63,1.18),'hero':(-1,-.46,.83),'far':(-1,.55,1.18),'reverse':(.86,-.72,.86)}
details=['hero','aerial','fromTrack','garden','reverse','approach','far','arc']
def camera(s,k,t=0):
    cam=s.camera;cam.data.type='ORTHO'
    if k in views:
        eye=Vector(views[k]).normalized()
        cam.rotation_euler=(-eye).to_track_quat('-Z','Y').to_euler() if k!='top' else (0,0,-math.pi/2)
        inv=cam.rotation_euler.to_matrix().transposed()
        cloud=[(x,y,z) for x,y in satellite_board() for z in (0,-2.1)]
        for o in s.objects:
            if o.type!='MESH' or o.name.startswith('Q_Studio'):continue
            cloud.extend(o.matrix_world@Vector(v) for v in o.bound_box)
        p=[inv@Vector(v) for v in cloud]
        a,b=[(min(y),max(y)) for y in list(zip(*p))[:2]]
        cam.data.ortho_scale=max(a[1]-a[0],(b[1]-b[0])*16/9)*1.072
        cam.location=inv.transposed()@Vector((sum(a)*.5,sum(b)*.5,380))
    else:
        loc,at,lens={
        'aerial':((-191,-72,160),(17,-8,4),29),
        'fromTrack':((-21,-51,19),(23,14,13.4),23),
        'garden':((82,-17,53),(41,41,10),31),
        'approach':((-195+20*t,-80+24*t,142+23*t),(-6+2*t,-9+3*t,4),27),
        'arc':((-68,14,67),(3,68,30),33)
        }[k]
        cam.data.type='PERSP';cam.data.lens=lens;cam.location=loc
        cam.rotation_euler=(Vector(at)-Vector(loc)).to_track_quat('-Z','Y').to_euler()
    s.view_layers[0].update()
def render(s,out,job,idx):
    r=s.render
    r.image_settings.file_format='PNG';r.image_settings.color_mode='RGB';r.image_settings.color_depth='8'
    if job in ('six','motion'):
        r.engine='BLENDER_WORKBENCH';r.resolution_x=960;r.resolution_y=540
        sh=s.display.shading;sh.light='STUDIO';sh.color_type='TEXTURE';sh.show_cavity=True;sh.cavity_type='BOTH'
        sh.show_specular_highlight=False;s.display.render_aa='16';s.view_settings.exposure=0;s.view_settings.view_transform='Standard';s.view_settings.look='None'
    def shot(k,name,t=0):
        if job in ('motion','lift'):
            s.camera=bpy.data.objects['Q_Lift_48f'];s.frame_set(round(47*t)+1);s.view_layers[0].update()
        else:camera(s,k,t)
        p=out/(name+'.png');p.parent.mkdir(exist_ok=True,parents=True)
        r.filepath=str(p);start=time.perf_counter()
        assert 'FINISHED' in bpy.ops.render.render(scene=s.name,write_still=True)
        dt=round(time.perf_counter()-start,4)
        with (out/'times.csv').open('a',newline='') as f:csv.writer(f).writerow([name,dt,p.stat().st_size,r.engine,s.camera.data.lens,s.camera.data.ortho_scale,*s.camera.location,*s.camera.rotation_euler])
        print(name,dt)
    if job=='six':
        for k in list(views)[:6]:shot(k,k)
    elif job in ('motion','lift'):
        batch=4 if job=='lift' else 8
        for i in range(batch*idx,batch*(idx+1)):shot('approach',job+'/%03d'%i,i/47)
    elif job=='detail':shot(details[idx],details[idx])
    elif job=='readback':shot('hero','readback')
    elif job=='export':shot('hero','portable')
