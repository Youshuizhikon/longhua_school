"""Low polygon layered street tree for local light/scale tests."""
from m02_mesh import Mesh
from math import pi,cos,sin,sqrt
from random import Random
from mathutils import Vector
def tree(seed):
    rng=Random(seed);m=Mesh()
    def wood(a,b,r,t,n):
        a,b=Vector(a),Vector(b)
        axis=(b-a).normalized();u=axis.orthogonal().normalized();v=axis.cross(u)
        def ring(pos,radius):
            return [tuple(pos+radius*(u*cos(2*pi*i/n)+v*sin(2*pi*i/n))) for i in range(n)]
        A=ring(a,r);B=ring(b,t)
        for i in range(n):m.face([A[i-1],A[i],B[i],B[i-1]],'Wood')
        m.face(B,'Wood')
    root=(.036,.07,1.55);tip=(-.1,.04,3.9)
    wood((0,0,0),root,.157,.102,9);wood(root,tip,.103,.036,8)
    for i in range(13):
        a=i*2.39996+rng.uniform(-.24,.24);L=(1.65-i*.054)*rng.uniform(.84,1.15)
        z=1.68+i*.165;h=z+rng.uniform(.84,1.44)
        mid=(L*.55*cos(a),L*.55*sin(a),(z+h)/2)
        c=(L*cos(a),L*sin(a),h)
        p=Vector(root).lerp(Vector(tip),(z-1.55)/2.35)
        wood(p,mid,.058,.034,5);wood(mid,c,.036,.012,4)
        for j in range(2):
            b=a+(-1 if j else 1)*.62
            e=(c[0]+.52*cos(b),c[1]+.52*sin(b),c[2]+rng.uniform(-.06,.55))
            wood(mid,e,.019,.007,3)
            # Crossed leaf sprays at multiple tilts instead of a billboard.
            for k in range(41):
                th=rng.random()*2*pi;r=.86*sqrt(rng.random())
                center=Vector(e)+Vector((cos(th)*r,sin(th)*r,rng.uniform(-.32,.33)+.29-r*.37))
                a0=th+rng.uniform(-1.1,1.1)
                u=Vector((cos(a0),sin(a0),rng.uniform(-.69,.52)))*rng.uniform(.165,.29)
                v=Vector((-sin(a0),cos(a0),rng.uniform(-.65,.95)))*rng.uniform(.065,.165)
                m.face([tuple(center-u),tuple(center-v),tuple(center+u),tuple(center+v)],rng.choice(['LeafC','LeafA','LeafA','LeafB']))
    assert sum(len(f)-2 for f in m.f)<=3000
    return m
def tub():
    m=Mesh()
    m.box(-1.52,-1.05,0,3.04,2.1,.38,'Stone')
    m.box(-1.48,-1.01,.38,2.96,2.02,.022,'Bed')
    for sign in [-1,1]:
        m.box(sign*1.465-.055,-1.05,.38,.11,2.1,.078,'Sill')
        m.box(-1.41,sign*.995-.055,.38,2.82,.11,.078,'Sill')
    return m
