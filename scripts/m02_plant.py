"""Small flowerbox cultivars, runners and roof planting islands."""
from m02_mesh import Mesh,cos,sin,pi
import random
def sprig(m,p,r,width,droop,flowers):
    x,y,z=p;a=r.uniform(-2.5,5)
    dx=cos(a)*width;dy=sin(a)*width
    last=p
    for i in range(1,6):
        t=i/5
        X=x+t*dx;Y=y+t*dy;Z=z+.14*t+.14*sin(t*2.05)-droop*t*t
        m.face([last,(last[0]+.009,last[1]+.004,last[2]),(X+.009,Y+.004,Z),(X,Y,Z)],'Wood');last=X,Y,Z
        for j in (-1,1):
            u=a+j*r.uniform(.4,2.2);l=r.uniform(.08,.136)
            U=cos(u)*l;V=sin(u)*l;v=r.uniform(-.045,.065)
            c=r.choice(['LeafA','LeafB','LeafC','LeafA'])
            A=(X,Y,Z);B=(X+U*.45-V*.35,Y+V*.45+U*.35,Z+.015)
            C=(X+U,Y+V,Z+v);D=(X+U*.45+V*.35,Y+V*.45-U*.35,Z+.015)
            E=(X+U*.79-V*.22,Y+V*.79+U*.22,Z+.01+v*.66)
            F=(X+U*.79+V*.22,Y+V*.79-U*.22,Z+.01+v*.66)
            m.face([A,D,F,C],c);m.face([A,C,E,B],c)
        if flowers and i>3:
            for k in range(3):
                u=2*pi*k/3+a;xx=cos(u)*.052;yy=sin(u)*.052
                m.face([(X,Y,Z),(X+xx*.49+yy*.5,Y+yy*.49-xx*.5,Z+.028),(X+xx*.82+yy*.37,Y+yy*.82-xx*.37,Z+.05),(X+xx,Y+yy,Z+.065),(X+xx*.79-yy*.36,Y+yy*.79+xx*.36,Z+.047),(X+xx*.45-yy*.46,Y+yy*.45+xx*.46,Z+.021)],r.choice(['PetalA','PetalB','PetalC']))
            m.face([(X-.006,Y-.007,Z+.018),(X+.006,Y-.007,Z+.019),(X,Y+.008,Z+.022)],'Chalk')
def box(seed):
    m=Mesh();r=random.Random(seed)
    m.box(-.81,-.245,0,1.62,.49,.07,'Pier')
    m.box(-.85,-.275,.07,1.7,.55,.4,'Stone')
    m.box(-.8,-.225,.47,1.60,.45,.009,'Bed')
    for i in [-1,1]:
        m.box(-.872,i*.265-.019,.45,1.744,.038,.047,'Sill')
        m.box(i*.852-.02,-.247,.45,.04,.494,.047,'Sill')
    for _ in range(25):
        x=r.uniform(-.76,.76);y=r.uniform(-.19,.19)
        sprig(m,(x,y,.478),r,r.uniform(.18,.52),r.uniform(-.37,.32),r.random()<.71)
    return m
def tuft(seed):
    r=random.Random(seed);m=Mesh()
    for i in range(32):
        a=r.uniform(0,2*pi);l=r.uniform(.16,.48)
        x,y=r.uniform(-.3,.3),r.uniform(-.24,.24)
        u,v=cos(a)*l,sin(a)*l
        m.face([(x-.2*v,y+.2*u,0),(x+.2*v,y-.2*u,0),(x+u,y+v,l*.65)],r.choice(['LeafA','LeafC','LeafB']))
    return m