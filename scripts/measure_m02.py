"""M02 SAT-01 source-pixel profiles and sensitivity check, never writes the site database."""
from site_common import ROOT,features,db,json
import sys,cv2,numpy as np
sys.path.insert(0,str(ROOT/'tmp'))
from sat_blue3 import sample,g2p,h
assert h==db['meta']['satellite']['homography']
folder=ROOT/'reports/M02'
rows=[]
for x in (29,35,42,48,54,59):
    row={'x':x}
    for key,t in [('north',-9.7+.108*x),('south',10.6+.114*x)]:
        y=np.arange(t-.8,t+.81,.025)
        u,v=np.meshgrid(x+np.arange(-.6,.61,.1),y)
        values=sample(u,v).mean((1,2))
        i=values.argmax()
        row[key]=round(float(y[i]),3)
        row[key+'_uv']=[round(float(a),2) for a in g2p(x,y[i])]
        row[key+'_gray']=round(float(values[i]),1)
    rows.append(row)
X=np.array([r['x'] for r in rows])
slopes=[]
for key in ['north','south']:
    Y=np.array([r[key] for r in rows])
    p=np.polyfit(X,Y,1)
    slopes.append(dict(slope=p[0],intercept=p[1],degree=np.degrees(np.arctan(p[0])),rms=np.sqrt(np.mean((Y-np.polyval(p,X))**2))))
a,b=slopes
depth=np.mean([r['south']-r['north'] for r in rows])/np.hypot(1,(a['slope']+b['slope'])/2)
road=np.float32(features['ROAD_M']['geom']['pts'])
tests=[]
for z in (15.6,19.5,20.5):
    for H in (206.4,258,309.6):
        N=np.array([39,150])
        roof=np.array([[x,x*s['slope']+s['intercept']] for x,s in [(26,a),(62,a),(62,b),(26,b)]])
        base=N+(roof-N)*(1-z/H)
        area=cv2.intersectConvexConvex(road,np.float32(base))[0]
        tests.append(dict(z=z,H=H,corners=base.round(3).tolist(),depth=depth*(1-z/H),road_m2=area))
assert min(r['road_m2'] for r in tests)>0
out=dict(image='SAT-01.png',source='tmp/sat_h7.json',P2_envelope=features['P2']['geom']['pts'],profiles=rows,fit=slopes,apparent_depth=depth,candidates=tests)
(folder/'measurement.json').write_text(json.dumps(out,indent=2),'utf8')
print(slopes,depth,[(r['z'],r['H'],round(r['depth'],2),round(r['road_m2'],1)) for r in tests])
print(rows)
canvas=cv2.imread(str(folder/'grid.png'))
def px(x,y):return round((y+25)*15), round((x-10)*15)
for pts,col in [(road,(57,160,249)),(tests[4]['corners'],(82,228,147))]:
    cv2.polylines(canvas,[np.int32([px(x,y) for x,y in pts])],True,col,3,cv2.LINE_AA)
for r in rows:
    for k in ['north','south']:
        cv2.circle(canvas,px(r['x'],r[k]),5,(246,228,90),2,cv2.LINE_AA)
for i,(text,col) in enumerate([('SAT roof peaks',(246,228,90)),('19.5 m test',(82,228,147)),('ROAD_M',(57,160,249))]):
    cv2.putText(canvas,text,(760,130+i*36),0,.8,col,2,cv2.LINE_AA)
cv2.imwrite(str(folder/'projection.png'),canvas)