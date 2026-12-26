"""Unassigned teaching wing study, local metres only. No change to site volumes."""
from m02_mesh import Mesh,rounded
from math import pi,cos,sin
from mathutils import Vector
import bpy,json
W=33.6;H=3.9;bay=8.4;depth=13.2;base=.90;Z=base+H*5
def screen(width):
    m=Mesh();b=m.box
    for x in (.035,width-.085):b(x,-.41,0,.05,.45,2.32,'Frame')
    b(0,-.42,2.27,width,.455,.064,'Frame')
    b(0,-.39,-.042,width,.437,.056,'Frame')
    for j in range(3):b(.1,-.46+.11*j,2.34,width-.2,.064,.029,'Sill')
    return m
def fins():
    m=Mesh();b=m.box
    for i in range(14):b(.032+i*.132,0,0,.044,.18,2.75,'Frame')
    for z in (.12,2.58):b(0,.18,z,1.85,.044,.054,'Steel')
    return m
def ac():
    m=Mesh();b=m.box
    b(0,0,.132,1.08,.44,.79,'Frost')
    b(.046,-.023,.197,.66,.024,.666,'Dark')
    for i in range(15):b(.052,-.047,.212+i*.043,.65,.024,.013,'Sill')
    for x in (.14,.84):b(x,-.05,0,.126,.57,.132,'Sill')
    b(.78,-.009,.72,.21,.01,.056,'Frame')
    return m
def bench():
    m=Mesh()
    for x in (.10,1.90):m.box(x,.04,0,.17,.41,.37,'Pier')
    for j in range(6):m.box(0,.083*j,.37,2.18,.076,.079,'Wood')
    for j in range(3):m.box(0,.005,.19+.063*j,2.18,.038,.059,'Wood')
    return m
def notice(i):
    m=Mesh();b=m.box
    b(0,-.033,0,.473,.035,.667,'Frost')
    b(.01,-.042,.01,.453,.01,.647,'Soffit')
    b(.024,-.045,.195,.425,.004,.433,('Olive','Transom','Clay')[i])
    for j in range(i+3):
        b(.041+.078*j,-.049,.217,.052,.005,.096+(j*3+i)%5*.049,'Path')
    for j in range(4):b(.042,-.047,.053+.029*j,.259+.034*(j%3),.005,.006,'Pier')
    return m
def treads():
    m=Mesh();b=m.box
    for i in range(6):
        y=-2.04+.34*i;z=.15*(i+1)
        b(0,y,0,15.90,.34,z,'Stone')
        b(.012,y+.03,z,15.876,.038,.004,'Sill')
    for x in (.12,3.91,7.5,8.4,11.99,15.78):
        for i in (0,2,5):m.cyl(x,-1.89+.34*i,.15*(i+1),.028,.92,'Frost',12)
        m.beam((x,-2.02,1.01),(x,-.04,1.884),.061,.061,'Steel')
    return m
def led():
    m=Mesh()
    m.box(-.94,-.07,-.049,1.88,.14,.05,'Frame')
    m.box(-.91,-.058,-.063,1.82,.116,.014,'Light')
    return m
def build(E):
    D=bpy.data
    s,c=E['init']('M02_P2_Study')
    create=E['obj'];tag=E['tag']
    for nm in ('M02_Afternoon','M02_CourtyardBounce'):s.collection.objects.link(D.objects[nm])
    E['focus'](s.camera,(46,-40,7.6),(17,3,10.2),31)
    zones={k:E['collection'](c,k) for k in ['Apricot','Gallery','Returns','Screens','Soffit','Roof','Access','Props','Planting','Court','Stage']}
    mats={m.name[4:]:m for m in D.materials if m.name.startswith('M02_')}
    mats['Light']=D.materials['M03_Light']
    cache={'Drift%d'%i:D.meshes['M03_Drift%d'%i] for i in range(3)}
    def put(g,k,p,fn=None,a=0,sc=(1,1,1),contact=None):
        if k not in cache:
            cache[k]=D.meshes['M02_'+k] if fn is None else E['data_mesh'](k,fn(),mats)
        o=create(zones[g],k,cache[k],p,a,sc)
        o['support_z']=float(p[2] if contact is None else contact)
        return o
    def use(o,slot,mat):
        t=o.material_slots[slot];t.link='OBJECT';t.material=mats[mat]
    def box(g,k,x,y,z,w,d,h):
        assert min(w,d,h)>0
        o=put(g,'Cuboid',(x+w/2,y+d/2,z),sc=(w,d,h));use(o,0,k);return o
    # Stagger open fanlights and curtains, maintain 8.4 m centre cadence.
    for row in range(4):
        z=base+(row+1)*H
        for i in range(4):
            x=i*bay
            for back in (False,True):
                place=(W-x,depth,z) if back else (x,0,z)
                a=pi if back else 0;g='Gallery' if back else 'Apricot'
                if back and i==2:
                    put(g,'Bay_4.200_0',place,a=pi)
                    box(g,'Lime',x-8.4,depth-.57,z,1.35,.57,H-.008)
                    box(g,'Lime',x-5.55,depth-.57,z,1.35,.57,H-.008)
                    box(g,'Lime',x-7.05,depth-.57,z+2.61,1.5,.57,H-2.618)
                    put(g,'Access',(x-6.3,depth-.064,z),a=-pi/2)
                    put('Gallery','Balustrade',(W-x,depth+2.14,z),a=pi)
                    continue
                o=put(g,'Bay_8.400_%d'%((row+2*i+int(back))%3),place,a=a)
                if not back:
                    for j,t in enumerate(o.material_slots):
                        if t.material==mats['Lime']:use(o,j,'Apricot')
                    put('Screens','Brise',(x+.43,0,z+.83),lambda:screen(7.54))
                    put('Apricot','Runoff_%d'%((row+i)%4),place,contact=z+.808)
                else:
                    put('Gallery','Balustrade',(W-x,depth+2.14,z),a=pi)
            # Ceiling ties and shallow expansion joints
            box('Gallery','Soffit',x+.001,.57,z-.006,bay-.002,depth-1.14,.21)
        # Each end has two half-depth groups with a contrasting narrow vertical service bay.
        for side in (0,1):
            for seq in range(2):
                x=W if side else 0;y=.57+seq*6.03
                key='Bay_4.200_0'
                put('Returns',key,(x,y if side else depth-y,z),a=pi/2 if side else -pi/2,sc=(1.0,1,1))
                y0=y+4.2 if side else depth-y-6.03
                box('Returns','Pier',W-.55 if side else .01,y0,z,.54,1.83,H-.008)
                put('Screens','Fins',(W+.21 if side else -.21,y0 if side else y0+1.83,z+.62),fins,a=pi/2 if side else -pi/2,sc=(1.83/1.85,1,1))
        def slab():
            m=Mesh()
            m.poly(rounded([(0,0),(W,0),(W,2.48),(0,2.48)],.29,8),-.26,.26,'Stone')
            return m
        put('Gallery','Deck',(0,depth-.03,z),slab)
        for x in (.042,W-.042):
            put('Gallery','EndRail',(x,depth+.045,z),a=pi/2,sc=(2.095/4,1,1))
    # Soffit, dark square pilotis, internal round supports and a shaded public crossing.
    box('Soffit','Soffit',0,0,base+H-.34,W,depth,.33)
    box('Soffit','Apricot',0,-.018,base+H-.33,W,.108,.33)
    for j in range(5):
        x=.42+j*(W-.84)/4
        for y in [1.08,depth-1.1]:
            box('Soffit','Pier',x-.33,y-.33,base,.66,.66,H-.34)
            box('Soffit','Sill',x-.355,y-.355,base,.71,.71,.12)
            if y<2:put('Props','Notice%d'%(j%3),(x-.237,y-.332,base+1.1),lambda:notice(j%3))
        put('Soffit','Column',(x,6.68,base),sc=(1,1,(H-.34)/(7.8-.43)))
        box('Soffit','RoundPier',x-.22,.05,base+H-.52,.44,depth-.10,.18)
    for j in range(4):
        for i in range(5):put('Soffit','Luminaire',(4.2+8.4*j,1.28+2.57*i,base+H-.34),led)
    # Exposed warm-white ceiling fins above the forecourt
    for j in range(23):
        box('Soffit','Soffit',.012,.11+.128*j,base+H-.411,W-.024,.036,.071)
    box('Access','Stone',0,0,0,W,depth,base)
    put('Access','Steps',(8.85,0,0),treads)
    for x in (0,W-8.43):
        box('Access','Stone',x,-.46,.05,8.43,.49,.87)
        box('Access','Sill',x,-.48,.92,8.43,.51,.038)
    # Roof screed, drip edge, stone copings, vent screens and service plant
    box('Roof','Seal',0,0,Z-.009,W,depth,.21)
    for y in (0,depth-.2):
        box('Roof','Apricot',0,y,Z+.201,W,.2,.82)
        box('Roof','Sill',-.02,y-.026,Z+1.021,W+.04,.252,.058)
    for x in (0,W-.2):
        box('Roof','Lime',x,.2,Z+.201,.2,depth-.4,.82)
        box('Roof','Sill',x-.02,.226,Z+1.021,.24,depth-.452,.058)
    for i in range(8):
        put('Roof','Compressor',(2.74+i*1.37,3.98,Z+.201),ac)
        if i<7:put('Roof','Fins',(2.06+i*1.85,3.09,Z+.201),fins,sc=(1,1,.46))
    for x in (2.3,16.47,31):
        box('Roof','Stone',x,8.15,Z+.201,1.93,2.15,.65)
        box('Roof','Frost',x-.06,8.09,Z+.851,2.05,2.27,.055)
    # Courtyard review ground and lived-in elements, not a campus terrain edit.
    box('Stage','Pavement',-115,-119,-.14,265,255,.14)
    from study_trees import tree,tub
    for j,(x,y,h) in enumerate([(-2.05,-1.25,1.08),(4.74,-4.32,.88),(29.18,-4.82,.94),(35.61,-.83,1.13),(-2.26,10.34,.83),(36.2,11.95,.95)]):
        put('Planting','Tub',(x,y,0),tub)
        put('Planting','ShadeTree%d'%(j%3),(x,y,.402),lambda:tree(728+j%3),a=j*2.29,sc=(h,h,h))
        for b in range(4):
            put('Planting','Sedum%d'%((b+j)%3),(x-1.04+b*.69,y-.56,.402),a=(b+j)*2.399,sc=(.71,.71,.95))
    for x in (2.98,6.405,27.195,30.57):
        put('Props','Bench',(x-.7848,-1.54,0),bench,sc=(.72,1,1))
    for i,x in enumerate((.82,4.75,8.06,25.57,28.82,32.78)):
        put('Planting','Flowers%d'%(i%4),(x,-1.081,0),sc=(.80,.93,1))
        put('Planting','Scatter%d'%(i%2),(x,-1.61,-.001),contact=0)
    for n,x in enumerate([5.,10.,14.,21.,28.]):
        put('Court','Drift%d'%(n%3),(x,-3.72-.23*n,0),a=1.1*n)
    (E['folder']/'parameters.json').write_text(json.dumps(dict(H=H,bay=bay,width=W,depth=depth,datum=base,visible_upper_bands=4,roof=Z,source='C026,028,031.5,061; B025,165; A011',status='local facade study; not placed'),indent=1),'utf8')
