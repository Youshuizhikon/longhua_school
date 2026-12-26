"""Diagnostic only. Native SAT-01 pixel picks from x=900 crop, no master data writes."""
from site_common import ROOT,db
import numpy as np, json, sys
from PIL import Image,ImageDraw
from scipy.optimize import least_squares
p=ROOT/'reports/CAMPUS'/sys.argv[1]
p.mkdir(exist_ok=True,parents=True)
im=Image.open(ROOT/'assets/refs/SAT-01.png').convert('RGB')
draw=ImageDraw.Draw(im)
H=np.array(db['meta']['satellite']['homography']+[0,1]).reshape(3,3)
N=np.array([39.,150.])
def project(a,H):
    b=np.c_[a,np.ones(len(a))]@H.T
    return b[:,:2]/b[:,2:]
def to_px(xy,z):return project(N+(xy-N)*258/(258-z),np.linalg.inv(H))-[900,0]
def point(q):return tuple(np.round(np.asarray(q)+[900,0]).astype(int))
def report(a):
    d=np.linalg.norm(a,axis=1)
    return dict(n=len(d),rms=float(np.sqrt(np.mean(d**2))),max=float(d.max()))
results={}
def solve(key,roof,base,zinit):
    # Native image edges traced at endpoints. Two roof sections and visible parapets.
    # The two rear base picks are possible silhouettes rather than surveyed corners.
    b=np.array(roof,dtype=float)
    q=project(b+[900,0],H)
    p0=N+(q-N)*(258-zinit)/258
    v=p0[1]-p0[0]
    a=np.arctan2(v[1],v[0])
    x0=[*p0[0],a,np.linalg.norm(v),np.linalg.norm(p0[2]-p0[1]),zinit]
    def rect(x):
        u=np.array([np.cos(x[2]),np.sin(x[2])]);w=np.array([-u[1],u[0]])
        return x[:2]+np.array([[0,0],[x[3],0],[x[3],x[4]],[0,x[4]]])@np.array([u,w])
    def res(x):
        v=rect(x)
        calc=to_px(v,x[-1])
        r=np.array([calc[0]-b[0],calc[1]-b[1],calc[2]-b[2],calc[3]-b[3]])
        return np.vstack([r,to_px(v[[3,2]],0)-base])
    sol=least_squares(lambda x:res(x).ravel(),x0,bounds=([-60,30,-1,8,6,25],[90,90,1,80,30,80]),loss="soft_l1",f_scale=4)
    x=sol.x;v=rect(x);rp=to_px(v,x[-1]);gp=to_px(v,0)
    for poly,col in [(rp,'#50faec'),(gp,'#facf55')]:draw.line([point(r) for r in list(poly)+[poly[0]]],fill=col,width=2)
    for j,(pix,calc) in enumerate(zip([*b,*base],[*rp,*gp[[3,2]]])):
        px,py=point(pix);draw.line([point(calc),point(pix)],fill='#ff6855',width=2)
        draw.ellipse([px-3,py-3,px+3,py+3],fill='white',outline='black')
        draw.text((px+4,py-11),key+str(j+1),fill='white',stroke_fill='black',stroke_width=2)
    results[key]=dict(source='SAT-01.png',xy_crop_origin=[900,0],roof_clicks=roof,possible_base=base,solver='soft_l1, f_scale=4. corners 0..3 on roof + possible foot points 3,2. silhouettes uncertain',parameters=x.tolist(),ground=v.tolist(),errors=res(x).tolist(),**report(res(x)),accepted=False)
solve('T1',[[94,72],[90,241],[233,251],[243,94]],[[403,202],[396,364]],59)
solve('A',[[117,309],[57,545],[195,583],[255,352]],[[357,419],[256,680]],45)
solve('B2',[[57,545],[49,847],[186,817],[195,583]],[[256,680],[242,920]],45)
for name,d in results.items():
    print(name, np.round(d['parameters'],2),d['rms'],d['max'])
im.crop((886,25,1370,975)).save(p/'oblique.png')
(p/'oblique.json').write_text(json.dumps(results,indent=2),'utf8')
