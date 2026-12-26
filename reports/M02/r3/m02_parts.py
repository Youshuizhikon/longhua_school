from m02_mesh import *
import random
def bay(w,H,panes,variant=0,accent=True):
    """Deep punched opening with a transom strip and a deliberately off-centre pier."""
    m=Mesh();b=m.box
    a=min(.51,w*.102);z=.9;h=H*.558;head=z+h;split=z+h*.707
    iw=w-2*a
    b(0,0,.008,w,.57,z-.008,'Lime')
    b(0,0,head,w,.57,H-head-.008,'Lime')
    b(0,0,z,a,.57,h,'Lime');b(w-a,0,z,a,.57,h,'Lime')
    b(0,.04,-.008,w,.51,.016,'Seal')
    b(a-.03,-.091,z-.055,iw+.06,.588,.087,'Sill')
    b(a-.027,-.042,head-.041,iw+.054,.534,.051,'Frame')
    for x in [a,w-a-.044]:b(x,-.04,z+.032,.044,.48,h-.073,'Frame')
    b(a,.485,z,iw,.072,h,'Dark')
    for t,h0 in [(z+.032,.071),(split,.082),(head-.119,.088)]:b(a+.044,.34,t,iw-.088,.128,h0,'Frame')
    x=a+.044
    stripe=.557 if accent else 0
    unit=(iw-.088-stripe-.064)/panes
    for j in range(panes):
        if accent and j==round(panes*.29):
            b(x,.072,z+.032,stripe,.25,h-.073,'Apricot')
            x+=stripe
        b(x,.358,z+.034,.064,.102,h-.075,'Frame')
        kind='Shade' if (j+variant*2)%9==3 else 'Glass'
        if (j+variant*3)%10 in (0,1,8):kind='Curtain'
        b(x+.064,.414,z+.103,unit-.064,.049,split-z-.103,kind)
        # The tilted top lights pivot at their upper edge.
        T=split+.083;G=head-.12-T;q=x+.065;bw=unit-.066
        start=len(m.v)
        b(q,.352,T,bw,.04,G,'Transom')
        b(q,.32,T,bw,.032,.041,'Frame')
        if variant==1 and j in (1,2,3,7) or variant==2 and j in (5,6):
            for u in (q,q+bw-.036):b(u,.32,T+.041,.036,.032,G-.041,'Frame')
            m.tilt(start,.37,T+G,-.42)
        x+=unit
    b(x,.355,z+.034,.064,.108,h-.075,'Frame')
    return m
def stains(w,seed):
    m=Mesh();rng=random.Random(seed)
    for j in range(13):
        a=rng.choice([.51,w-.51,w*.36]);x=a+rng.uniform(-.14,.14)
        l=rng.uniform(.029,.39);t=rng.uniform(.006,.024)
        m.face([(x-t,-.0013,.846),(x-t*.3,-.0013,.846-l),(x+t*.4,-.0013,.846-l*.81),(x+t,-.0013,.846)],'Rain')
    return m
def rail(w):
    m=Mesh();b=m.box
    n=round(w/1.35);p=w/n
    b(0,-.038,1.105,w,.076,.063,'Frost')
    b(0,-.021,.135,w,.042,.041,'Sill')
    for j in range(n):
        x=j*p
        b(x,-.025,0,.046,.05,1.105,'Frost')
        b(x+.07,-.009,.178,p-.092,.017,.749,'Olive')
        b(x+.046,-.019,.926,p-.046,.038,.031,'Frost')
        b(x-.012,-.056,0,.078,.112,.052,'Steel')
    return m
def tower(H):
    m=Mesh();b=m.box
    # Tower x -4.6..0, y -1.1..5.55. Two different aperture rhythms.
    left=-4.6;bottom=-1.1;rc=1.0;cx=left+rc;cy=bottom+rc
    arc=[(cx+rc*cos(pi+i*pi/24),cy+rc*sin(pi+i*pi/24)) for i in range(13)]
    for j in range(6):
        z=j*H;hh=H if j<5 else 2.17
        q='Coral' if j else 'BaseCoral'
        m.poly([*arc,(cx,cy)],z+.012,hh-.024,q)
        for i in range(len(m.smooth)-len(arc)-1,len(m.smooth)-2):m.smooth[i]=True
        b(left+1,bottom+1,z+.012,3.6,5.65,hh-.024,q)
        # Offset slit on front
        u=-2.55 if j%2 else -2.14;w=.82 if j<5 else 1.44
        lo=.87 if j<5 else .48;hi=2.95 if j<5 else 1.56
        for x,a in [(-3.6,u+3.6),(u+w,-u-w)]:b(x,bottom,z+.012,a,1,hh-.024,q)
        b(u,bottom,z+.012,w,1,lo-.012,q);b(u,bottom,z+hi,w,1,hh-hi-.012,q)
        b(u,bottom+.42,z+lo,w,.06,hi-lo,'Shade');b(u,bottom+.37,z+lo,.052,.05,hi-lo,'Frame')
        b(u,bottom,z+lo,w,.42,.033,'Sill')
        # Horizontal openings on the track face
        Y=1.12;d=2.31;l=1.4 if j<5 else .49;h=.99 if j<5 else .83
        b(left,cy,z+.012,1,Y-cy,hh-.024,q);b(left,Y+d,z+.012,1,5.55-Y-d,hh-.024,q)
        b(left,Y,z+.012,1,d,l-.012,q);b(left,Y,z+l+h,1,d,hh-l-h-.012,q)
        b(left+.49,Y,z+l,.05,d,h,'Shade');b(left+.45,Y+1.14,z+l,.04,.05,h,'Frame')
        b(left,Y,z+l,.5,d,.026,'Stone')
        if j:m.poly([*[(x+.013,y+.013) for x,y in arc],(-.01,-1.087),(-.01,5.54),(-4.587,5.54)],z-.012,.024,'Seal')
    top=H*5+2.17
    m.poly([*arc,(0,bottom),(0,5.55),(left,5.55)],top-.012,.073,'Stone')
    b(-4.29,-.58,top+.061,3.93,5.8,.04,'Pier')
    for i in range(4):
        b(-3.52,.3+i*1.38,top+.101,1.43,.68,.41,'Frost')
        b(-3.55,.26+i*1.38,top+.511,1.49,.76,.044,'Sill')
    return m
def roof(W,D,Z):
    m=Mesh();b=m.box
    b(0,0,Z,W,D,.113,'Path')
    for x,y,w,d in [(0,0,W,.18),(0,D-.18,W,.18),(0,.18,.18,D-.36),(W-.18,.18,.18,D-.36)]:
        b(x,y,Z+.113,w,d,.98,'Lime')
        b(x-.012,y-.012,Z+1.093,w+.024,d+.024,.046,'Sill')
    islands=[[(.55,.54),(W-1.3,.54),(W-2,3.68),(21,3.32),(10,6.25),(4,3.86),(.55,4.67)],
             [(.52,11.25),(5.79,12.2),(12.8,15.82),(22.93,14.84),(W-.59,9.97),(W-.59,D-.54),(.52,D-.54)],
             [(6.2,8.61),(10.52,8.98),(20.52,5.41),(25.67,6.62),(24.7,10.31),(19.58,12.35),(12.8,13.51)]]
    for j,ps in enumerate(islands):
        vs=rounded(ps,.88,5)
        m.poly(vs,Z+.113,.21,'Bed' if j==2 else 'Moss')
        for a,c in zip(vs,vs[1:]+vs[:1]):
            m.beam((*a,Z+.114),(*c,Z+.114),.19,.296,'Stone')
    # Roof access volume on the return to the next wing
    b(W-5.4,1.1,Z+.323,4.43,4.71,2.83,'BaseCoral')
    b(W-5.55,.95,Z+3.153,4.73,5.01,.145,'Stone')
    b(W-5.3,1.18,Z+3.298,4.22,4.48,.022,'Pier')
    b(W-5.48,3.95,Z+.113,.08,1.31,2.29,'Frame')
    b(W-5.51,4.02,Z+.121,.03,1.17,2.209,'Frost')
    for j in range(6):b(W-5.52,4.15,Z+.32+j*.067,.01,.91,.029,'Sill')
    return m
def outlet(h):
    # Local y=0 at pipe riser above the public gallery, attached to pilotis at y=.75 below.
    m=Mesh()
    path=[(.75,.071),(.75,6.18)]
    path.extend((.59+.16*cos(i*pi/12),6.18+.16*sin(i*pi/12)) for i in range(1,7))
    path.extend((.16-.16*sin(i*pi/12),6.5-.16*cos(i*pi/12)) for i in range(7))
    path.append((0,h+.88))
    n=12
    for i,(y,z) in enumerate(path):
        u,v=path[max(0,i-1)];q,r=path[min(len(path)-1,i+1)]
        t=math.atan2(q-u,r-v)
        for j in range(n):
            a=2*pi*j/n
            m.v.append((.067*cos(a),y+.067*sin(a)*cos(t),z-.067*sin(a)*sin(t)))
        if i:
            for j in range(n):
                a=(i-1)*n+j;b=(i-1)*n+(j+1)%n
                m.f.append((a,b,b+n,a+n));m.m.append('Frost');m.smooth.append(True)
    for z in (.34,1.95,4.78,6.10,7.52,9.25,11.45,13.6,15.74,17.99,19.97):
        y=.75 if z<6.18 else 0
        m.cyl(0,y,z,.077,.045,'Sill',12)
        m.box(-.029,y+.053,z+.006,.058,.126,.033,'Sill')
    m.cyl(0,.75,.001,.104,.21,'Pier',12)
    m.box(-.18,.586,.001,.36,.258,.016,'Sill')
    for j in range(7):m.box(-.153+.044*j,.605,.017,.025,.1,.003,'Dark')
    m.box(-.135,-.035,h+.72,.27,.195,.31,'Frost')
    return m
def landingDoor():
    m=Mesh()
    m.box(-.064,-.75,0,.064,1.50,2.61,'Frame')
    for y in [-.694,.026]:
        m.box(-.086,y,.077,.022,.668,2.47,'Frost')
        m.box(-.108,y+.062,.838,.022,.544,1.57,'Glass')
        m.box(-.134,y+.295,.92,.026,.058,.47,'Steel')
        for j in range(6):m.box(-.104,y+.062,.18+.073*j,.02,.544,.03,'Frame')
    m.box(-.29,-.78,0,.226,1.56,.048,'Stone')
    return m

def cloth(w):
    m=Mesh();n=96;h=10;m.uv=[]
    for j in range(h+1):
        v=j/h
        for i in range(n+1):
            u=i/n
            s=sin(u*4*pi)**2
            y=.268-.07*(1-v)-(.036*sin(51*u+v)+.019*cos(119*u+v*3))*(.27+1-v)-.035*s
            z=1.046-w*176/2048*(1-v)-s*.046-(1-v)*sin(u*28)*.018
            m.v.append((u*w,y,z));m.uv.append((u,v))
            if i*j:
                k=len(m.v)-1
                m.f.append((k-n-2,k-n-1,k,k-1));m.m.append('Cloth');m.smooth.append(True)
    return m
