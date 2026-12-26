"""Pure metric M01 mesh source for Blender and portable GLB."""
from site_common import *
from types import SimpleNamespace
def geometry():
    objects=[]
    land,sport,court,plaza,tree,roads,est=('SITE_Paving','SITE_Track_A','SITE_Basketball','SITE_Plaza','SITE_TreePits','SITE_Roads','00_SITE_ESTIMATED')
    def link(name,me,c):
        o=SimpleNamespace(name=name,data=me,collection=c,location=(0,0,0),sy=1,override=None,far_end=False)
        objects.append(o)
        return o
    def mesh(name,c,pts,faces,materials,uv):
        me=SimpleNamespace(name=name,vertices=pts,faces=faces,materials=materials,slots=[0]*len(faces),
                           uv=[uv(x,y) for x,y,z in pts])
        return link(name,me,c)
    def slab(name,c,poly,z,k,tile=0):
        n=len(poly)
        pts=[(x,y,h) for h in ([z,0] if z else [0]) for x,y in poly]
        faces=[tuple(range(n))]
        if z:faces+=[(i,i+n,(i+1)%n+n,(i+1)%n) for i in range(n)]
        xs,ys=zip(*poly)
        a,b=min(xs),min(ys)
        return mesh(name,c,pts,faces,[k],lambda x,y:((x-a)/(tile or max(xs)-a),(y-b)/(tile or max(ys)-b)))
    def plate(name,c,box,z,k,tile=0):
        x,X,y,Y=box
        return slab(name,c,[(x,y),(X,y),(X,Y),(x,Y)],z,k,tile)
    slab('Base','SITE_Base',satellite_board(),0,'base')
    slab('Campus_inferred',land,satellite_board(),.06,'Pavers',16)
    for k in ['ROAD_M','ROAD_E']:plate(k,roads,bounds(k) if k=='ROAD_M' else (-44,-37,64.8,86),.08,'Asphalt',7)
    # North plaza follows outer arc up to its y=-45 intercept.
    arc=[p for p in stadium(22.32) if p[1]<-45][::-1]
    a,b=next((a,b) for a,b in zip(stadium(22.32),stadium(22.32)[1:]) if a[1]<-45<=b[1])
    cut=a[0]+(b[0]-a[0])*(-45-a[1])/(b[1]-a[1])
    poly=[(-30,-93),(22,-93),(22,-45),(cut,-45)]+arc+[(-cut,-45),(-25.2,-45),(-25.2,-57.5),(-30,-57.5)]
    slab('PLAZA_N',plaza,poly,.08,'Pavers',9)
    # Shared stone ring with inset soil, top only at 0.09 and continuous returns to grade
    p=[(-1,-1),(1,-1),(1,1),(-1,1)]
    pts=[(x*r,y*r,z) for r,z in [(1,.09),(.85,.09),(1,0)] for x,y in p]
    faces=[(i,(i+1)%4,(i+1)%4+4,i+4) for i in range(4)]+[(4,5,6,7)]+[(i,i+8,(i+1)%4+8,(i+1)%4) for i in range(4)]
    first=mesh('Pool00',tree,pts,faces,['Edging','Soil'],lambda x,y:((x+1)/2,(y+1)/2));first.data.slots[4]=1
    for i,(x,y) in enumerate(pools()):
        o=link('Pool%02d'%i,first.data,tree) if i else first;o.location=(x,y,0)
    # Scattered dry leaves along one sheltered side of selected pits.
    import random
    rng=random.Random(991)
    pts=[];faces=[]
    for x,y in pools()[::3]:
        for j in range(rng.randint(8,22)):
            u=x+rng.uniform(-1.2,1.2);v=y-1-rng.uniform(.1,.48)
            a=rng.uniform(0,6.28);size=rng.uniform(.04,.087)
            m=len(pts)
            for dx,dy,h in [(-1,0,0),(-.6,-.23,.001),(-.15,-.31,.002),(.44,-.21,.002),(1,.09,.001),(.36,.25,.003),(-.15,.33,.002),(-.66,.18,.001),(0,0,.006)]:
                pts.append((u+size*(dx*math.cos(a)-dy*math.sin(a)),v+size*(dx*math.sin(a)+dy*math.cos(a)),.0803+h))
            faces.extend((m+i,m+(i+1)%8,m+8) for i in range(8))
    litter=mesh('LeafLitter',tree,pts,faces,['leaf','leaf2'],lambda x,y:(x,y))
    litter.data.slots=[(i//8)%2 for i in range(len(faces))]
    # 7 inset stripes, intervening lane surfaces, shared boundaries
    radii=[15,15.05]+[r+d for j in range(1,6) for r in [15+1.22*j] for d in (-.025,.025)]+[22.27,22.32]
    n=len(stadium(15))
    pts=[(x,y,.1) for r in radii for x,y in stadium(r)]+[(x,y,0) for x,y in stadium(22.32)]
    faces=[(i*n+j,(i+1)*n+j,(i+1)*n+(j+1)%n,i*n+(j+1)%n) for i in range(14) for j in range(n)]
    tr=mesh('TRACK_A',sport,pts,faces,['Track','Stripe'],lambda x,y:(x/44.64+.5,y/97.44+.5))
    tr.data.slots=[int(i//n%2==0) for i in range(len(faces))]
    grass=slab('Infield',sport,stadium(15),.1,'Turf',8)
    plate('FIELD','SITE_Football',bounds('FIELD'),.12,'FIELD')
    for key,box in [('CT-1',(-48,-25.2,-57.5,-16.5)),('CT-2',(-44.2,-27.8,-3.8,34.4)),('CT-A',(-44.2,-27.8,34.4,64.8))]:
        plate(key+'_Buffer',court,box,.08,'Clay',6)
        a,b,c,d=bounds(key)
        if key=='CT-1': shared=plate(key,court,(-7.5,7.5,-14,14),.1,key);ob=shared
        else: ob=link(key,shared.data,court)
        ob.location=((a+b)/2,(c+d)/2,0);ob.sy=(d-c)/28
        ob.override=key
        if key=='CT-A':ob.far_end=True
    assert not {'FB','EC'}.intersection(features)
    plate('BLUE_CT',est,bounds('BLUE_CT'),.1,'blue')
    return objects
