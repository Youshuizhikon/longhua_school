"""Temporary camera overrides restored even on failed renders."""
import bpy,time,math
from mathutils import Vector
from site_common import *
OUT=OUT/"single/blender"
OUT.mkdir(exist_ok=True,parents=True)
sc=bpy.context.scene
cam=bpy.data.objects['M01_Camera']
r=sc.render
settings=[(sc,'camera'),(cam,'matrix_world'),(cam.data,'type'),(cam.data,'lens'),(cam.data,'ortho_scale'),
          (r,'engine'),(r,'resolution_x'),(r,'resolution_y'),(r,'resolution_percentage'),(r,'filepath'),
          (r.image_settings,'file_format'),(r.image_settings,'color_depth'),(r.image_settings,'color_mode'),
          (sc.display.shading,'light'),(sc.display.shading,'color_type'),(sc.display.shading,'show_specular_highlight'),
          (sc.view_settings,'view_transform'),(sc.view_settings,'exposure'),(sc.view_settings,'look'),(sc.display,'render_aa')]
keep=[(a,b,getattr(a,b).copy() if b=='matrix_world' else getattr(a,b)) for a,b in settings]
def shoot(name,eye,at,width=0,lens=32):
    cam.location=eye
    cam.rotation_euler=(Vector(at)-Vector(eye)).to_track_quat('-Z','Y').to_euler()
    if name=='top':cam.rotation_euler=(0,0,math.pi/2)
    cam.data.type='ORTHO' if width else 'PERSP'
    cam.data.ortho_scale=width or 100;cam.data.lens=lens
    path=OUT/(name+'.png');path.parent.mkdir(exist_ok=True,parents=True)
    r.filepath=str(path);bpy.context.view_layer.update()
    t=time.perf_counter()
    assert 'FINISHED' in bpy.ops.render.render(write_still=True)
    with (OUT/'times.csv').open('a') as f: print(name,round(time.perf_counter()-t,4),path.stat().st_size,sep=',',file=f)
try:
    sc.camera=cam
    ee=job in ('detail','extra','wear')
    r.engine='BLENDER_EEVEE' if ee else 'BLENDER_WORKBENCH'
    r.resolution_x=1920 if ee else 960;r.resolution_y=1080 if ee else 540;r.resolution_percentage=100
    r.image_settings.file_format='PNG';r.image_settings.color_mode='RGB';r.image_settings.color_depth='8'
    if not ee:
        sc.display.shading.light='FLAT';sc.display.shading.color_type='TEXTURE'
        sc.display.shading.show_specular_highlight=False
        sc.display.render_aa='32';sc.view_settings.exposure=0;sc.view_settings.view_transform='Standard'
    if job=='six':
        for name,eye,at,w in [('front',(22,-225,94),(22,-11,0),186),('back',(22,203,94),(22,-11,0),186),
                            ('left',(-218,-11,101),(0,-11,0),249),('right',(218,-11,101),(0,-11,0),249),
                            ('top',(22,-14,260),(22,-14,0),288),('45',(142,-134,169.705627),(22,-14,0),345)]:
            shoot(name,eye,at,w,26)
    if job in ['detail','crops']:
        for name,eye,at,lens in [('oval',(46,-69,57),(-12,0,0),31),('paint',(-32,-51,5),(-36,-43,0),38),('turn',(7,54,4),(1,42,0),36),('goal',(-7,-33,5),(0,-26,0),32),('pits',(-12,-88,1.5),(-14,-86,0),35),('line',(18,-29,4),(18,-24,0),26)]:
            shoot(job+'_'+name,eye,at,0,lens)
    if job=='extra':
        shoot('road',(27,19,3),(36,20,0),34)
        shoot('plaza',(-16,-78,16),(-19,-49,0),26)
        shoot('south',(-45,74,18),(-31,35,0),28)
    if job=='wear':
        assert sc.get('M01')=='B | SAT01_single'
        shoot('wear_road',(28,19.5,2.2),(35.4,21.4,0),lens=39)
        for key,x,y,w in [('paint',-35.8,-45.1,7),('goal',0,-26.3,10),('turn',0,42.1,12),('pits',-14,-85.67,4.8),('road',35.4,21.2,10)]:
            shoot('over_'+key,(x,y,14),(x,y,0),width=w)
    if job=='motion':
        for i in range(idx*8,idx*8+8):
            t=(i%48)/47
            eye,at,w=[((0,-16+32*t,170),(0,-16+32*t,0),188),
              ((49-30*t,-68,75),(-12,-9+18*t,0),0),
              ((19,-22+40*t,2.1),(16,-4+40*t,0),0)][i//48]
            shoot('motion/%03d'%i,eye,at,w,29)
finally:
    for a,b,v in keep:setattr(a,b,v)
    bpy.context.view_layer.update()
