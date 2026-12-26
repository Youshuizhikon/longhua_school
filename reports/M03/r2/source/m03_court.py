"""Local mock-up of the filmed curtain wall and paving. All dimensions inferred."""
from math import sin,cos,pi,atan2,hypot
from m02_mesh import Mesh
import random

def path(inset=0,steps=4):
    # Clockwise from one open return to the other. Left normal faces the bed.
    points=[(inset,14.4-i*1.35) for i in range(9)]
    radius=3.6-inset
    for i in range(1,steps+1):
        t=pi+i*pi*.5/steps
        points.append((3.6+radius*cos(t),3.6+radius*sin(t)))
    points.extend((3.6+i*1.35,inset) for i in range(1,9))
    for i in range(1,steps+1):
        t=1.5*pi+i*pi*.5/steps
        points.append((14.4+radius*cos(t),3.6+radius*sin(t)))
    points.extend((18-inset,3.6+i*1.35) for i in range(1,9))
    return points

def ribbon(m,a,b,z,h,key,steps=28):
    l,r=path(a,steps),path(b,steps)
    m.poly(l+r[::-1],z,h,key)

def window(w,style):
    m=Mesh()
    m.box(.018,-.046,.105,w-.036,.041,3.865,'Glass')
    m.box(.02,-.084,0,w-.04,.162,.106,'Gutter')
    m.box(.02,-.089,3.907,w-.04,.175,.093,'Frame')
    if style in ('doorL','doorR'):
        m.box(.028,-.065,.09,w-.056,.136,.103,'Frame')
        for x in (.036,w-.085):m.box(x,-.063,.167,.049,.125,2.45,'Frame')
        x=.22 if style=='doorR' else w-.22
        for h in (.82,1.67):m.box(x-.015,.01,h,.030,.119,.031,'Al')
        m.cyl(x,.136,.74,.021,1.04,'Al',12)
        for i in range(13):
            m.box(.105+i*.091,.0001,1.21,.042,.002,.03,'Frit')
        m.box(.035,.004,2.388,.051,.025,.17,'Violet')
    else:
        m.box(.02,-.065,1.102,w-.04,.137,.051,'Frame')
        m.box(.025,.073,1.139,w-.05,.014,.009,'Al')
    m.box(.022,-.077,2.555,w-.044,.154,.063,'Frame')
    if style=='vent':
        for i in range(14):m.box(.03,.001,2.635+.09*i,w-.06,.035,.058,'Frame')
    return m

def architecture(put):
    points=path()
    post=Mesh();post.box(-.033,-.119,.006,.066,.208,3.994,'Frame')
    post.box(-.014,.089,.02,.028,.009,3.98,'Steel')
    for i,(a,b) in enumerate(zip(points,points[1:])):
        dx,dy=b[0]-a[0],b[1]-a[1]
        w=hypot(dx,dy);angle=atan2(dy,dx)
        style={4:'doorL',5:'doorR',7:'vent',23:'vent',27:'doorL',28:'doorR'}.get(i,'plain')
        key=('Arc' if w>1.36 else 'Bay')+'_'+style
        put('Facade',key,window(w,style),(*a,0),angle)
        put('Facade','Mullion',post,(*a,-.006),angle)
    put('Facade','Mullion',post,(*points[-1],-.006),angle)
    roof=Mesh()
    ribbon(roof,-1.45,.88,4,.12,'Soffit')
    ribbon(roof,-1.45,.92,4.12,1.405,'Fascia')
    ribbon(roof,-1.45,.902,5.525,.019,'Seal')
    ribbon(roof,-1.474,.94,5.544,.045,'BedCap')
    ribbon(roof,.815,.848,3.994,.006,'Gutter')
    ribbon(roof,-1.46,-1.43,0,4,'Pier')
    put('Canopy','Ribbon',roof)
    # Last mullion returns and opaque spandrels close the study ends.
    end=Mesh();end.box(-1.43,-.044,0,1.35,.087,4,'Pier')
    put('Canopy','End',end,(0,14.4,0));put('Canopy','End',end,(18,14.4,0),pi)
    pier=Mesh();pier.cyl(0,0,.11,.237,3.84,'Pier',32)
    pier.cyl(0,0,0,.25,.11,'Gutter',32);pier.cyl(0,0,3.95,.246,.05,'Seal',32)
    for x in (.5,17.5):
        put('Canopy','RoundPier',pier,(x,13.62,0))
    # Glazed return threshold and discreet lighting, no unverified lettering.
    door=Mesh()
    door.box(0,.10,0,2.7,.258,.017,'Al')
    for i in range(5):door.box(0,.127+i*.042,.017,2.7,.007,.003,'Steel')
    door.box(.006,.088,.013,.041,.012,3.84,'Violet')
    for i in [4,27]:
        put('Entries','Threshold',door,(*points[i],0),-pi/2 if i==4 else pi/2)
    lamp=Mesh()
    lamp.box(.21,.38,-.034,.93,.058,.034,'Frame')
    lamp.box(.23,.383,-.038,.89,.052,.004,'Light')
    for i in (1,4,6,12,15,18,24,27,30):
        put('Entries','SoffitLight',lamp,(*points[i],4),-pi/2 if i<8 else 0 if i<20 else pi/2)

def paving(put):
    tiles=Mesh()
    tiles.box(0,0,-.15,3,3,.142,'Seal')
    for j in range(5):
        for i in range(3):
            x,y=i+.0018,.60*j+.0018
            tiles.box(x,y,-.008,.9964,.5964,.008,'Paving')
    for i in range(-1,7):
        for j in range(-1,5):
            put('Walk','Flags',tiles,(i*3,j*3,0))
    grate=Mesh()
    grate.box(0,-.083,0,1.35,.166,.0021,'Steel')
    for y in (-.08,.059):grate.box(0,y,.0021,1.35,.021,.004,'Gutter')
    for i in range(32):grate.box(.005+i*1.35/32,-.059,.0021,.022,.118,.003,'Gutter')
    edge=path(.61)
    for j,(a,b) in enumerate(zip(edge,edge[1:])):
        dx,dy=b[0]-a[0],b[1]-a[1]
        put('Drain','Grate',grate,(*a,0),atan2(dy,dx),(hypot(dx,dy)/1.35,1,1))
    # A few uneven windrows of dry bamboo leaves, away from door thresholds.
    rng=random.Random(463)
    for k in range(3):
        leaves=Mesh()
        for _ in range(9+k*2):
            x,y=rng.uniform(-.46,.46),rng.uniform(-.19,.19)
            a=rng.random()*2*pi;w=rng.uniform(.006,.015);L=rng.uniform(.04,.093)
            u,v=cos(a),sin(a)
            p=(x-u*L,y-v*L,0);q=(x+u*L,y+v*L,.0015)
            leaves.face([p,(x+v*w,y-u*w,.0035),q,(x-v*w,y+u*w,.005)],'Dry')
        for x,y,t in [[(7.36,10.6,-2.14),(13.2,7.23,2.25)],[(8.09,11.62,.9),(12.1,3.10,.04)],[(3.43,5.61,1.3),(6.24,8.7,.98)]][k]:
            put('Walk','Drift%d'%k,leaves,(x,y,0),t)

def grove(put):
    from m03_bamboo import bamboo
    rng=random.Random(12)
    for i,(x,y,n,h) in enumerate([(6.6,5.45,9,1.05),(9.25,6.1,8,.94),(10.3,7.55,7,.76),(8.7,8.45,5,.66),(11.55,5.05,7,1.06)]):
        for j in range(n):
            k=(i*3+j)%6
            a=2*pi*(j/n+.038*rng.random());rad=.44*rng.uniform(.31,1)
            w=rng.uniform(.92,1.19)*h
            put('Bamboo','Bamboo%d'%k,bamboo(k),(x+rad*cos(a),y+rad*sin(a),.32),a+rng.uniform(-.3,.3),(w,w,h*rng.uniform(.82,1.18)))

        # Layer in smaller, spreading culms round the foot of each tall clump.
        for j in range((5,6,5,4,6)[i]):
            k=(i+j*5)%6
            a=j*2.39996+i*.92
            rad=rng.uniform(.22,.48)
            w=rng.uniform(.49,.83)
            put('Bamboo','Bamboo%d'%k,bamboo(k),(x+rad*cos(a),y+rad*sin(a),.32),a+.07,(w,w,rng.uniform(.32,.71)))
