"""Single reversible satellite coverage maquette. No master scene placement writes."""
import bpy,math,random,json
from math import pi,sin,cos,atan2,hypot
from mathutils import Matrix,Vector
from site_common import ROOT,features,satellite_board,pools
from m02_mesh import Mesh,rounded
D=bpy.data
R=random.Random(827)
zones={};cache={}
def zone(name):
    if name not in zones:
        c=D.collections.new('TEST_'+name);s.collection.children.link(c);zones[name]=c
        c['status']='Provisional. Visual comparison only.' if name!='01_M01' else 'Source geometry'
    return zones[name]
def add(c,n,o,loc=(0,0,0),ang=0,scale=(1,1,1)):
    if isinstance(o,str):o=D.meshes[o]
    a=D.objects.new('Q_'+n,o);zone(c).objects.link(a)
    a.location=loc;a.rotation_euler.z=ang;a.scale=scale
    return a
def mat(key,color,rough=.8,metal=0):
    m=D.materials.new('Q_'+key);m.use_fake_user=True;m.diffuse_color=(*color,1)
    m.use_nodes=True;bs=m.node_tree.nodes.get('Principled BSDF')
    bs.inputs['Base Color'].default_value=(*color,1);bs.inputs['Roughness'].default_value=rough
    bs.inputs['Metallic'].default_value=metal;palette[key]=m
def make(n,b):
    if n in cache:return cache[n]
    me=D.meshes.new('Q_'+n);me.from_pydata(b.v,[],b.f);me.update()
    assert not me.validate(verbose=True),n
    keys=list(dict.fromkeys(b.m))
    for k in keys:me.materials.append(palette[k])
    for p,k,t in zip(me.polygons,b.m,b.smooth):p.material_index=keys.index(k);p.use_smooth=t
    cache[n]=me
    return me
def part(c,n,b,*args):return add(c,n,make(n,b),*args)
def box(c,n,x,y,z,w,d,h,k,ang=0):
    if 'Unit' not in cache:
        b=Mesh();b.box(0,0,0,1,1,1,'Lime');make('Unit',b)
    a=add(c,n,cache['Unit'],(x,y,z),ang,(w,d,h))
    a.material_slots[0].link='OBJECT';a.material_slots[0].material=palette[k]
    return a
def transform(x,y,a,u,v,z):return (x+u*cos(a)-v*sin(a),y+u*sin(a)+v*cos(a),z)
def assembly(source,c,x,y,z,a,skip=()):
    sc=D.scenes[source];sc.view_layers[0].update()
    tr=Matrix.Translation((x,y,z))@Matrix.Rotation(a,4,'Z')
    for ob in list(sc.view_layers[0].objects):
        if ob.type!='MESH' or any(q.name in skip for q in ob.users_collection):continue
        if source=='LonghuaHighSchool' and (not ob.name.startswith('M01_') or ob.name in ('M01_NW_STRIP','M01_BLUE_CT')):continue
        cp=ob.copy();zone(c).objects.link(cp);cp.name='Q_'+ob.name
        cp.matrix_world=tr@ob.matrix_world;cp['original']=ob.name
def plant(x,y,z=.06,t=1,c='40_Planting',kind='tree'):
    if kind=='tree':
        key='M04_ShadeTree'+str(R.randrange(3))
    elif kind=='flowers':key='M02_Flowers'+str(R.randrange(4))
    else:key='M02_Sedum'+str(R.randrange(3))
    return add(c,kind,D.objects[key].data,(x,y,z),R.random()*2*pi,(t,t*R.uniform(.83,1.13),t*R.uniform(.89,1.16)))
def start():
    global s,palette
    palette={m.name[4:]:m for m in D.materials if m.name.startswith('M02_')}
    for k,rgb in [('Ground',(.077,.127,.153)),('Edge',(.23,.255,.24)),('Asphalt',(.125,.143,.153)),('Lawn',(.082,.168,.04)),('Hedge',(.055,.135,.018)),('Ochre',(.665,.325,.15)),('Amber',(.98,.245,.043)),('Ink',(.023,.047,.057)),('Fawn',(.38,.37,.314)),('Roof',(.395,.418,.395)),('Snow',(.8,.807,.72)),('Cream',(.66,.65,.57)),('BlueCourt',(.065,.236,.37)),('Blue',(.036,.15,.35)),('Claret',(.32,.033,.041))]:mat(k,rgb)
    mat('Pane',(.048,.123,.155),.18,.51);mat('Panel',(.049,.092,.135),.28,.58)
    mat('Al',(.27,.31,.32),.38,.65)
    s=D.scenes.new('Longhua_Campus_Comparison');s.use_fake_user=True
    s['status']='NOT SURVEYED. No proposed building is approved. Satellite-limited visual experiment.'
    s.world=D.scenes['M02_P2_Study'].world
    s.view_settings.view_transform='AgX';s.view_settings.look='AgX - Medium High Contrast'
    s.view_settings.exposure=D.scenes['M02_P2_Study'].view_settings.exposure
    s.render.engine='BLENDER_EEVEE';s.render.resolution_percentage=100
    s.render.resolution_x=1920;s.render.resolution_y=1080;s.render.fps=24
    s.render.filepath='//preview/';s.eevee.use_shadows=True;s.eevee.shadow_ray_count=4
    s.eevee.use_fast_gi=True;s.eevee.fast_gi_distance=2.2
    s.eevee.use_raytracing=True;s.eevee.taa_render_samples=64
    zone('99_Light').objects.link(D.objects['M02_Afternoon'])
    cam=add('99_Light','Camera',D.cameras.new('Q_Lens'));cam.data.clip_start=.6;cam.data.clip_end=1400
    s.camera=cam
    assembly('LonghuaHighSchool','01_M01',0,0,0,0)
    assembly('M02_P2_Study','10_P2',30.4,-3.4,.06,0,['M02_ReviewOnly'])
    assembly('M04_Lab_Study','11_WG',29.6,-46,.06,0,['M04_Stage','M04_Planting'])
    assembly('M03_Quad_Study','12_Quad',60.5,-25.7,.075,pi/2)
    b=Mesh();b.poly(satellite_board(),-2.1,2.09,'Edge')
    part('00_Base','Edge',b)
    box('00_Base','Studio',-750,-750,-2.3,1500,1500,.19,'Ground')
    return s

def modules():
    # Grid with recesses, grille panels and cloth lines. 3.6m x 3.2m native bay.
    for i in (0,1,2,3,5):
        b=Mesh()
        b.box(0,0,0,3.6,1.08,.66,'Lime')
        b.box(0,0,.66,.21,1.08,2.54,'Lime')
        b.box(2.18,.018,.66,.12,.92,2.54,'Cream')
        b.box(.17,.88,.64,3.43,.07,2.56,('Pane','Transom','Ink','Glass','Pane','Transom')[i])
        for x in [1.22,2.89]:b.box(x,.8,.66,.05,.085,2.54,'Frame')
        b.box(.16,.1,1.06,3.43,.05,.047,'Al')
        b.box(.16,.23,2.86,3.43,.045,.047,'Steel')
        if i in (0,1,3,4):
            b.box(2.43,.16,.67,.94,.52,.62,'Frost')
            b.box(2.51,.15,.77,.54,.025,.38,'Al')
        if i in (0,2,3):
            for j in range(1+int(i==0)):
                x=.46+j*.78;b.box(x,.24,1.63,.52,.055,1.2,('Blue','Snow','Snow','Claret')[i+j])
                b.box(x-.11,.226,2.37,.74,.085,.38,('Snow','Blue','Snow','Snow')[i+j])
        make('DormBay'+str(i),b)
    b=Mesh();b.box(0,0,0,3.6,1.7,.15,'Steel')
    for j in range(3):
        b.box(.05+1.19*j,.07,.15,1.13,1.54,.08,'Panel')
    b.tilt(0,0,0,.18);make('Collector',b)
    # Rounded glazed corner on each exposed end.
    b=Mesh();p=rounded([(0,0),(4.8,0),(4.8,14),(0,14)],2.25,7)
    b.poly(p,0,3.2,'Pane')
    b.poly([(2.4+(u-2.4)*1.032,7+(v-7)*1.012) for u,v in p],0,.72,'Lime')
    for u,v in p[::2]:b.box(u-.025,v-.025,.72,.05,.05,2.48,'Al')
    make('Arc',b)
def dorm(c,x,y,a,w,h0,rows,n,cap):
    # all dimensions are sandbox hypotheses only
    h=h0+3.2*rows;d=14
    def pos(u,v,z):return transform(x,y,a,u,v,z+.06)
    def wall(key,u,v,z,W,D,H,k):return box(c,key,*pos(u,v,z),W,D,H,k,a)
    start=3.7 if cap<0 else 0
    L=w-(3.7 if cap else 0)
    wall('Base',start,.8,0,L,d-1.6,h0,'Ink')
    wall('BaseBand',start,.03,h0-1.5,L,13.94,1.5,'Ochre')
    wall('Rooms',start,1.05,h0,L,11.9,h-h0,'Dark')
    for i in range(n+1):
        u=start+i*L/n
        wall('Pier',u-.21,.23,0,.42,13.54,h0-1.5,'Pier')
        if i<n:
            for j in range(2):
                wall('Sill',u,.53,(h0-1.5)*j*.5,L/n,.24,.42,'Sill')
                wall('GlassLobby',u+.21,.74,(h0-1.5)*j*.5+.42,L/n-.42,.08,(h0-1.5)*.5-.42,'Pane')
    for j in range(rows):
        for i in range(n):
            sc=(L/n/3.6,1,1)
            for u,v,t in [(start+i*L/n,0,a),(start+(i+1)*L/n,d,a+pi)]:
                add(c,'Balcony',cache['DormBay'+str(R.choice([0,1,2,3,5]))],pos(u,v,h0+3.2*j),t,sc)
    wall('End',start,0,h0,.22,d,h-h0,'Cream')
    wall('End',start+L-.22,0,h0,.22,d,h-h0,'Cream')
    if cap:
        u=0 if cap<0 else w-4.8
        wall('Return',u+1.2,1,0,2.4,12,h0,'Pier')
        for j in range(rows):add(c,'Corner',cache['Arc'],pos(u,0,h0+j*3.2),a)
        wall('Stair',u+1.6,3,0,2.48,8,h+2.6,'Coral')
    wall('Fascia',0,0,h,w,d,1.16,'Lime')
    wall('Roof',.19,.19,h+1.16,w-.38,d-.38,.055,'Roof')
    for v in (.02,d-.2):wall('Parapet',0,v,h+1.16,w,.18,.96,'Cream')
    for u in (.02,w-.2):wall('Parapet',u,.19,h+1.16,.18,d-.38,.96,'Cream')
    wall('Service',1.1,5.2,h+1.21,4,3.6,2.62,'Lime')
    wall('Conduit',1,4.7,h+1.22,w-2,.31,.2,'Claret')
    for i in range(int((w-1)/3.65)):
        for v in (1.,2.94,9.5,11.45):add(c,'Panel',cache['Collector'],pos(.7+3.65*i,v,h+1.215),a)
    for i in range(int((w-6)/1.5)):add(c,'Vent',D.objects['M04_Compressor'].data,pos(5.7+i*1.5,7.2,h+1.215),a)
def residence():
    modules()
    dorm('20_T1',-26.1,66.4,.078,19.6,5.1,17,4,-1)
    a=-.121;x=-3.55;y=65.65
    dorm('21_Elbow',x,y,a,27,11,10,7,0)
    u,v,_=transform(x,y,a,27,0,0)
    dorm('22_B2',u+3.85,v+.08,.106,36,11,10,9,1)
    # Deep open common landing between the two grids.
    b=Mesh();p=[(u,v),(u+3.85,v+.08),(u+3.85-14*sin(.106),v+.08+14*cos(.106)),(u-14*sin(a),v+14*cos(a))]
    b.poly(p,.06,11,'Ochre')
    for j in range(11):
        b.poly(p,11.06+3.2*j,.42,'Roof')
        b.beam((u,v+.06,11.45+3.2*j),(u+3.84,v+.14,11.45+3.2*j),.13,.7,'Sill')
    b.box(u+1.7,v+4,11.06,.63,6.6,33.5,'Cream')
    part('21_Elbow','Landing',b)
    # small circulation joint
    box('20_T1','Core',-7.96,68,.06,5.02,10,45,'Coral')
    for j in range(13):box('20_T1','Vent',-6.9,67.92,4+j*3.16,2.6,.1,1.1,'Ink')

def wing(c,x,y,w,d,a,n,floors,green=False):
    def pos(u,v,z):return transform(x,y,a,u,v,z+.06)
    def wall(k,u,v,z,W,D,H,m):box(c,k,*pos(u,v,z),W,D,H,m,a)
    z0=4.3;h=z0+3.9*floors
    wall('Wing',.56,.56,z0,w-1.12,d-1.12,h-z0,'Cream')
    wall('Entry',.8,3,0,w-1.6,d-6,z0,'Pane')
    for i in range(n+1):
        for v in [1,d-1.7]:wall('Pier',.12+(w-.86)*i/n,v,0,.62,.62,z0,'Pier')
    for j in range(floors):
        z=z0+3.9*j
        for i in range(n):
            for u,v,ang in [(i*w/n,0,a),((i+1)*w/n,d,a+pi)]:
                add(c,'Window',D.meshes['M02_Bay_8.400_'+str((j+i)%3)],pos(u,v,z),ang,(w/n/8.4,1,1))
        for u,g in [(0,1),(w,-1)]:
            add(c,'End',D.meshes['M02_Bay_8.400_'+str(j%3)],pos(u,d-.6 if g==1 else .6,z),a-g*pi/2,((d-1.2)/8.4,1,1))
    wall('Soffit',-.04,-.16,z0-.43,w+.08,d+.32,.43,'Lime')
    wall('Roof',-.035,-.15,h,w+.07,d+.3,.44,'Lime')
    for v in [0,d-.2]:wall('Wall',0,v,h+.44,w,.2,.86,'Lime')
    for u in [0,w-.2]:wall('Wall',u,.2,h+.44,.2,d-.4,.86,'Cream')
    if green:
        wall('Garden',.23,.23,h+.44,w-.46,d-.46,.12,'Moss')
        b=Mesh()
        pts=[(1.38,d*.5),(w*.21,d*.2),(w*.34,d*.74),(w*.56,d*.48),(w*.71,d*.8),(w-1.25,d*.31)]
        for i,((u,v),(l,m)) in enumerate(zip(pts,pts[1:])):
            b.beam((u,v,.005*i),(l,m,.005*i),2.05,.075,'Path')
            b.cyl(u,v,.005*i-.005,1.028,.079,'Path',24)
        part(c,'SkyWalk_'+c,b,pos(0,0,h+.56),a)
        for i in range(int(w/.84)):
            u=R.uniform(1,w-1);v=R.choice([1.03,d-1.05,1.54,d-1.64])
            plant(*pos(u,v,h+.56),R.uniform(.65,1.48),c,'sedum')
        wall('Head',w*.44,d-5,h+.56,5.4,4.5,2.87,'Apricot')
        wall('Coping',w*.44-.15,d-5.15,h+3.43,5.7,4.8,.16,'Lime')
        wall('Vent',w*.44+.67,d-5.06,h+1.35,3.22,.07,1.24,'Steel')
        for i in range(15):
            wall('Fin',w*.44+.7+i*.21,d-5.12,h+1.35,.052,.12,1.24,'Frame')
    else:wall('RoofSkin',.25,.25,h+.44,w-.5,d-.5,.035,'Roof')
def extras():
    wing('13_P1',65,16.2,72,17,-pi/2,8,4,True)
    wing('14_North',-35,-102,94,15.5,.052,12,3)
    wing('15_Link',65,-55.92,32,16,-pi/2,4,3,True)
    c='14_North'
    for u,w,k in [(.9,23.6,'BlueCourt'),(56,36,'BlueCourt')]:
        p=lambda i,v,z:transform(-35,-102,.052,i,v,z)
        box(c,'Unmarked',*p(u,.42,16.54),w,14.66,.041,k,.052)
        for v in [.45,15.02]:
            for j in range(1+int(w/3)):
                box(c,'Post',*p(u+j*3,v,16.58),.09,.09,4.3,'Steel',.052)
            for h in (17.7,19.3,20.76):box(c,'Rail',*p(u,v,h),w,.057,.061,'Steel',.052)
    box(c,'Link',58.8,-91.87,4.08,13,4,12,'Lime')
    for j in range(3):box(c,'Ribbon',59.03,-87.92,5.2+j*3.7,5.94,.08,2.35,'Pane')
    c='16_CourtHut'
    box(c,'Kiosk',-48.35,-18.92,.06,16.19,8.76,3.72,'Pier')
    box(c,'WHRoof',-48.5,-19,3.78,16.5,9,.38,'Lime')
    for i in range(4):
        for v in [-19,-10.16]:box(c,'Pane',-47.6+3.9*i,v,.98,3.15,.13,2.06,'Pane')
    # Small roof and entry, kept independent from main mass.
    c='17_NB_Unassigned'
    b=Mesh()
    b.poly(rounded([(-6,-2.9),(6,-2.9),(6,2.9),(-6,2.9)],2.45,8),0,3.6,'Pane')
    for u in (-5,-2,2,5):b.cyl(u,-2.88,0,.17,3.65,'Pier')
    b.poly(rounded([(-8,-4.15),(8,-4.15),(8,4.15),(-8,4.15)],3.6,8),3.6,1.04,'Cream')
    b.poly(rounded([(-8.08,-4.2),(8.08,-4.2),(8.08,4.2),(-8.08,4.2)],3.6,8),4.63,.115,'Sill')
    part(c,'NB_A2_Study',b,(-41.2,-66,.06))
    box(c,'Service',-50,-89,.06,14,9,4.14,'Pier')
    box(c,'Top',-50.3,-89.25,4.2,14.6,9.5,.28,'Snow')
def garden():
    c='24_Garden'
    box(c,'Court',34,25,.061,46,31,.019,'Path')
    box(c,'Lawn',35,26,.08,25.5,28,.062,'Moss')
    for i in range(3):
        for j in range(3):
            x,y=38.25+i*8,29.52+j*8.34
            box(c,'Lightwell',x,y,.14,3.45,3.45,.65,'Sill')
            box(c,'Glass',x+.09,y+.09,.79,3.27,3.27,1.51,'Pane')
            box(c,'Cap',x-.16,y-.16,2.30,3.77,3.77,.23,'Lime')
            add(c,'Seat',D.objects['M04_Bench'].data,(x+.6,y-.85,.142))
            plant(x-1.1,y+3.79,.14,.75,c,'flowers')
    for i in range(4):
        for j in range(3):plant(36.1+7.66*i,28.05+j*10.3,.142,R.uniform(.42,.72),c)
    box(c,'Service',64,27,.08,15.1,24,.24,'Edge')
    for i in range(4):
        for j in range(8):add(c,'Solar',cache['Collector'],(64.35+3.68*i,27.6+j*2.06,.32))
        for j in range(2):add(c,'Condenser',D.objects['M04_Compressor'].data,(64.6+i*3.66,45.5+j*2.8,.32),0,(2.25,3.8,2.2))
    c='23_Pergola'
    pts=[(27.5,5.9),(27.5,15.7),(24.9,32.4),(24.9,48),(26,61.7)]
    for i,((x,y),(u,v)) in enumerate(zip(pts,pts[1:])):
        a=atan2(v-y,u-x)
        L=hypot(u-x,v-y);n=round(L/3)
        def pos(s,t,z):return transform(x,y,a,s,t,z)
        box(c,'Bridge',*pos(-.22,-2.54,4.32+i*.012),L+.47,5.08,.47,'Pier',a)
        for k in [-2.44,2.3]:
            for h in [4.8,5.8,8.48]:box(c,'Stringer',*pos(-.22,k,h+i*.012),L+.44,.17,.18,'Amber',a)
            for j in range(n):
                box(c,'Frame',*pos(j*L/n,k,4.8),.155,.18,3.85,'Amber',a)
        for j in range(n):
            box(c,'TopBar',*pos(j*L/n,-2.49,8.64),.15,4.98,.13,'Ochre',a)
        for j in [0,L*.54]:
            for k in [-1.96,1.51]:
                box(c,'Column',*pos(j,k,.06),.46,.45,4.33,'Pier',a)
    box(c,'Landing',25.2,5.4,4.33,5.65,1.95,.43,'Pier')
    box(c,'EndDeck',23.5,60.5,4.33,5.58,2.32,.46,'Pier')
    box(c,'Lintel',23.55,62.15,4.81,5.34,.31,3.96,'Pane')

def activity():
    c='30_Sport'
    b=Mesh()
    b.box(-.59,-.94,-.016,1.18,1.96,.646,'Hedge');b.box(-.12,-.06,.63,.24,.24,3.33,'Hedge')
    b.beam((0,.07,3.52),(0,2.58,3.12),.17,.19,'Hedge')
    b.box(-.91,2.54,2.86,1.82,.095,1.07,'Frost')
    b.box(-.55,2.64,3,1.1,.044,.55,'Pane')
    for i in range(14):
        u=i*pi/7;v=u+pi/7
        b.beam((.235*cos(u),2.88+.235*sin(u),3.05),(.235*cos(v),2.88+.235*sin(v),3.05),.028,.034,'Amber')
    for k in ('CT-1','CT-2','CT-A'):
        pts=features[k]['geom']['pts']
        for sign in (1,-1):
            y=min(y*sign for x,y in pts)*sign
            if (k,sign) in [('CT-2',-1),('CT-A',1)]:continue
            part(c,'Goal',b,(-35.8,y-sign*1.46,.09),0 if sign==1 else pi)
    import copy
    head=copy.deepcopy(b)
    head.f=b.f[12:];head.m=b.m[12:];head.smooth=b.smooth[12:]
    head.v=b.v[16:];head.f=[tuple(j-16 for j in face) for face in head.f]
    part(c,'Goal',b,(-35.8,34.4,.09),0)
    part(c,'ReturnHoop',head,(-35.8,34.4,.09),pi)
    b=Mesh()
    for x in [-2.48,2.48]:
        for v in (0,1.2):b.cyl(x,v,0,.048,2,'Snow',10)
        b.box(x-.046,0,1.98,.092,1.2,.092,'Snow')
    for v in (0,1.2):b.box(-2.48,v,1.98,4.96,.085,.092,'Snow')
    for i in range(24):b.box(-2.45+i*.211,1.2,0,.018,.019,2,'Cream')
    for j in range(1,10):b.box(-2.48,1.2,.2*j,4.96,.02,.016,'Cream')
    for y,a in [(-27.6,pi),(29.8,0)]:part(c,'Net',b,(-.25,y,.12),a)
    b=Mesh()
    b.box(-5,-2,0,10,3.7,.73,'Cream')
    for i in range(4):b.box(-2,1.69+i*.32,0,4,.321,.71-.17*i,'Claret')
    for u in (-2.8,0,2.8):
        b.cyl(u,-.57,.72,.18,.38,'Sill');b.cyl(u,-.57,1.1,.067,11.5 if u else 12.65,'Al')
    part(c,'FlagBase',b,(0,-52,.08))
def parks():
    c='40_Planting'
    for x,y in pools():plant(x,y,.086,R.uniform(.85,1.18))
    for x,ya,yb,step in [(-51,-57,84,5.6),(-24,-55,60,6),(95,-100,46,5.1),(85,-99,67,5.2)]:
        for i in range(round((yb-ya)/step)):
            y=ya+step*i
            if x==85 and y<-90:continue
            if x==-24 and (-14<y<-5 or 24<y<36):continue
            plant(x+R.uniform(-.38,.38),y+R.uniform(-.53,.53),.103 if x in (85,-51,-24) and not (x==-51 and y<-54) else .061,R.uniform(.82,1.28))
    for x in range(-47,85,5):
        plant(x,88+R.uniform(-.35,.35),.105,R.uniform(.85,1.14))
        plant(x,-105+R.uniform(-.45,.45),.06,R.uniform(.78,1.03))
    for x,y,w,d in [(84,-98,7,165),(-54,-55,5.3,140),(-49,86,136,5),(-25,-57,1.57,116),(19,-84,5,28),(24,-74,37,14),(32,56,29,4)]:
        box(c,'Verge',x,y,.06,w,d,.045,'Lawn')
    for x in range(27,61,5):
        for y in (-71,-63):plant(x+R.uniform(-1,1),y,.105,R.uniform(.95,1.32))
    for x in range(35,59,5):plant(x,57.6,.105,R.uniform(.74,.99))
    for y in range(-83,-53,6):plant(21,y,.105,R.uniform(.94,1.13))
    for x,y in [(26,-44),(26,-38),(26,-31),(20,44),(16,48.1),(5,56),(3,58),(-10,59),(-18,51),(-19,-48),(-28,-63),(-23,-70),(-22,-81)]:
        plant(x,y,.08,R.uniform(.85,1.36))
    for x,y,w,d in [(24.45,-43,2.9,12),(34,-5.2,24,.9),(31,-50,23,1.6),(19.65,41,1.45,11),(-30,-72,9,3)]:
        for i in range(int(max(w,d)/1.6)):plant(x+(i*1.6 if w>d else 0),y+(0 if w>d else i*1.6),.065,R.uniform(.69,1.34),c,'flowers')
    b=Mesh()
    for u,v in zip(satellite_board(),satellite_board()[1:]+satellite_board()[:1]):
        b.beam((*u,0),(*v,0),.19,.57,'Cream')
        for z in [.75,1.68]:b.beam((*u,z),(*v,z),.08,.091,'Steel')
        n=int(hypot(v[0]-u[0],v[1]-u[1])/3.2)
        for j in range(n):b.box(u[0]+(v[0]-u[0])*j/n-.08,u[1]+(v[1]-u[1])*j/n-.08,.57,.16,.16,1.22,'Steel')
    part('00_Base','BoundaryGuide',b)
    b=Mesh();b.cyl(0,0,0,.16,.32,'Pier');b.cyl(0,0,.32,.072,5.6,'Al')
    b.beam((0,0,5.6),(.82,0,5.95),.08,.095,'Al');b.box(.6,-.15,5.89,.72,.3,.14,'Sill')
    for x,ys in [(-22.92,[-38,-20,0,20,38]),(23.47,[-43,-27,-11,5]),(33,[26,40,53]),(63.55,[-68,-49,-21,18,45])]:
        for j,y in enumerate(ys):part('31_Lamps','Post',b,(x,y,.065),pi if x>0 else 0)
def build():
    start();residence();extras();garden();activity();parks();finishing()
    s.view_layers[0].update()
    p=satellite_board()
    for ob in s.objects:
        if not ob.name.startswith('Q_tree'):continue
        for q in range(3):
            pts=[ob.matrix_world@Vector(b) for b in ob.bound_box]
            worst=0
            for (x,y),(u,v) in zip(p,p[1:]+p[:1]):
                L=hypot(u-x,v-y)
                d=max(((i-x)*(v-y)-(j-y)*(u-x))/L for i,j,k in pts)
                if d>worst:
                    worst=d;delta=Vector((-(v-y)/L,(u-x)/L,0))
            if worst<.0003:break
            ob.location+=delta*(worst+.17);s.view_layers[0].update()
    return s

def finishing():
    # Round planted islands at the end of the sports walk. Keep track clear.
    c='41_Understorey'
    for i,(x,y,w,d) in enumerate([(12,52.1,13,6),(-15,55,10,11),(72,58,20,8),(14,-96,17,5),(49,-67,25,9),(-14,84,18,3)]):
        p=rounded([(-w/2,-d/2),(w/2,-d/2),(w/2,d/2),(-w/2,d/2)],3,8)
        b=Mesh();b.poly(p,0,.29,'Stone');b.poly([(u*.955,v*.92) for u,v in p],.29,.065,'Hedge')
        part(c,'Island'+str(i),b,(x,y,.06))
        for j in range(int(w/1.54)):
            plant(x-w*.39+j*1.36,y+R.uniform(-d*.24,d*.24),.406,R.uniform(.78,1.64),c,'flowers' if j%5==1 else 'sedum')
    for x,y in [(8,51),(10,52),(14,51),(-13,54),(-17,57),(67,57),(72,59),(77,57)]:
        plant(x,y,.41,R.uniform(.85,1.35),c)
    # Glazed entrances and low canopy under the ochre lobby band.
    c='25_LobbyStudy'
    for x,y,a in [(31,62.7,.106),(42.8,63.98,.106),(53.4,65.1,.106)]:
        pos=lambda u,v,z:transform(x,y,a,u,v,z)
        box(c,'Jamb',*pos(0,-.56,.06),8.4,1.64,5.1,'Pier',a)
        for j in range(6):
            box(c,'Doors',*pos(.38+j*1.29,-.67,.47),1.19,.16,3.91,'Pane',a)
            box(c,'Push',*pos(.57+j*1.29,-.76,1.43),.81,.08,.07,'Al',a)
        for j in range(3):box(c,'Stair',*pos(-.05,-.66-(j+1)*.38,.06),8.5,.39,.43-j*.14,'Stone',a)
        box(c,'Canopy',*pos(-.38,-2.28,4.46),9.16,2.67,.23,'Sill',a)
        for j in range(5):box(c,'Frame',*pos(.22+j*1.96,-2.31,4.68),.092,2.54,.074,'Al',a)
    c='32_Fences'
    b=Mesh()
    b.box(0,0,0,.085,.085,3.52,'Steel')
    for j in range(21):b.box(.09+j*.186,.025,.16,.013,.018,3.23,'Al')
    for j in range(12):b.box(0,.025,.15+j*.296,4,.018,.016,'Al')
    for j in [.13,3.4]:b.box(0,0,j,4,.055,.055,'Steel')
    for y in [-55,-51,-47,-43,-39,-35,-31,-27,-23,1,5,9,13,17,21,25,29,33,37,41,45,49,53,57,61]:
        part(c,'BallStop',b,(-45.3,y,.07),pi/2)
    c='23_Pergola'
    b=Mesh()
    for h in (.1,.28,.46,.64,.82):b.box(0,0,h,2.37,.046,.045,'Frame')
    for y in [6.05,8.43,10.81,13.19,32.55,34.93,37.31,39.69,42.07,44.45]:
        for x in ([-2.36,2.39]):part(c,'Rail',b,((27.5 if y<16 else 24.9)+x,y,4.89),pi/2)
    c='14_North'
    for j in range(6):
        for i in range(2):
            add(c,'Solar',cache['Collector'],transform(-35,-102,.052,27.1+j*3.8,5.27+2.35*i,16.535),.052)
    # planted margins along the tracks, benches at rest points
    for y in [-42,-29,-18,6,16,37,47]:
        add('31_Lamps','Bench',D.objects['M04_Bench'].data,(-23.01,y,.066),pi/2)
