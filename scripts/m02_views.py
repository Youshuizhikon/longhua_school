"""Render only the independent study. Restore camera and scene settings on exit."""
from site_common import ROOT
import bpy,time,math,csv,json
from mathutils import Vector
s=bpy.data.scenes['M02_P2_Study']
assert bpy.data.scenes['LonghuaHighSchool'].get('M02')==rev
folder=ROOT/'reports/M02'/rev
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
        for key,eye,w in [('front',(14.5,-63,11),46.5),('back',(14.5,84,11),46.5),('left',(-64,8.9,11),46.5),('right',(94,8.9,11),46.5),('top',(14.5,8.9,91),45.5),('45',(-38,-43.6,63.5),86)]:
            shoot(key,eye,(14.5,8.9,11),width=w)
    if job in ('test','detail','extra','compare'):
        views=[('hero',(-19,-40,8.85),(12,4,10.65),33),
               ('sun',(-23,55,10.6),(12,13,10.65),34),
               ('bridge',(4.8,-14,3.1),(10.4,2.7,6.95),35),
               ('windows',(1.8,-10,9.05),(10.2,.4,11.7),52),
               ('roof',(-16,-16,49),(14,8.9,19),32),
               ('walk',(1.4,2.71,5.52),(16.75,1.6,5.25),27),
               ('tower',(-14,-5,14),(-1,2.9,12),44),
               ('shade',(2.93,-3.88,1.59),(8.1,7.8,2.35),32),
               ('rear',(49,42,8),(21.8,14,10.88),28),
               ('flowers',(8.93,-1.5,1.13),(10.17,1.04,.55),45),
               ('motto',(13.8,-17.75,3.04),(16.8,1.5,4.87),37),
               ('passage',(10.3,16,5.45),(1,18.1,5.19),30),
               ('court',(1.3,-26,1.7),(13.5,1.5,8.32),26),
               ('garden',(10,15,23.3),(20,7,20.4),29),
               ('threshold',(-9.15,28.8,2.69),(6.2,16.1,5.85),34)]
        k=idx+(6 if job=='extra' else 0)
        key,eye,at,lens=views[k]
        shoot(job+'_'+key,eye,at,lens)
    if job in ('motion','reel'):
        for i in (range(idx*8,idx*8+8) if job=='motion' else [idx]):
            t=(i%48)/47
            # Smooth last few metres of the gallery path, before the grazing column.
            d=3.32*(t+.18*t*(1-t))
            eye,at,lens=[((-16+6*t,-37,6.5+1.4*t),(12.3,3,10.37),30),((2+d,2.68,5.5),(14+d,1.16,5.33),27),
                         ((-23+4.5*t,52,16+4*t),(12.7,11,10.42),31)][i//48]
            shoot(job+'/%03d'%i,eye,at,lens)
finally:
    for a,b,v in keep:setattr(a,b,v)
    s.view_layers[0].update()