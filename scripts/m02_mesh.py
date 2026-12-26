"""Reusable indexed mesh primitives. Local front is -Y, grade Z=0."""
import math
from math import sin,cos,pi
class Mesh:
    def __init__(self):
        self.v=[];self.f=[];self.m=[];self.smooth=[]
    def face(self,pts,m,smooth=False):
        i=len(self.v);self.v.extend(pts)
        self.f.append(tuple(range(i,i+len(pts))));self.m.append(m);self.smooth.append(smooth)
    def poly(self,points,z,h,m):
        a=len(points);i=len(self.v)
        if sum(x*v-u*y for (x,y),(u,v) in zip(points,points[1:]+points[:1]))<0:points=points[::-1]
        self.v.extend((x,y,t) for t in (z,z+h) for x,y in points)
        self.f.extend([tuple(range(i+a-1,i-1,-1)),tuple(range(i+a,i+2*a))])
        self.f.extend((i+j,i+(j+1)%a,i+a+(j+1)%a,i+a+j) for j in range(a))
        self.m.extend([m]*(a+2));self.smooth.extend([False]*(a+2))
    def box(self,x,y,z,w,d,h,m):
        assert min(w,d,h)>0,(w,d,h)
        self.poly([(x,y),(x+w,y),(x+w,y+d),(x,y+d)],z,h,m)
    def cyl(self,x,y,z,r,h,m,n=16):
        self.poly([(x+r*cos(2*pi*i/n),y+r*sin(2*pi*i/n)) for i in range(n)],z,h,m)
        self.smooth[-n:]=[True]*n
    def beam(self,a,b,w,h,m):
        x,y,z=a;u,v,t=b
        dx,dy=u-x,v-y
        L=math.hypot(dx,dy);ox=-dy/L*w/2;oy=dx/L*w/2
        self.poly([(x-ox,y-oy),(u-ox,v-oy),(u+ox,v+oy),(x+ox,y+oy)],z,h,m)
        if t!=z:
            for i in (-7,-6,-3,-2):
                r,s,q=self.v[i];self.v[i]=(r,s,q+t-z)
    def tilt(self,start,y,z,a):
        for i in range(start,len(self.v)):
            x,b,c=self.v[i]
            self.v[i]=(x,y+(b-y)*cos(a)-(c-z)*sin(a),z+(b-y)*sin(a)+(c-z)*cos(a))
def rounded(poly,r=.65,n=5):
    p=[]
    for i,(x,y) in enumerate(poly):
        a,b=poly[i-1];c,d=poly[(i+1)%len(poly)]
        f=min(.39,r/math.hypot(a-x,b-y));g=min(.39,r/math.hypot(c-x,d-y))
        for j in range(n+1):
            t=j/n;p.append((x+(a-x)*f*(1-t)**2+(c-x)*g*t*t,y+(b-y)*f*(1-t)**2+(d-y)*g*t*t))
    return p
