"""Sensitivity of the inner lip to four-corner image silhouettes. No metric recovery."""
from pathlib import Path
import ast,numpy as np,cv2 as cv,math,json
import m03_island
root=Path(__file__).resolve().parents[1]
out=root/'reports/M03/quad/r3'
p=ast.parse((root/'scripts/m03_quad.py').read_text('utf8'))
a={s.targets[0].id:ast.literal_eval(s.value) for s in p.body if isinstance(s,ast.Assign) and s.targets[0].id in ('Q','R')}
c=np.array([(x-.157*math.cos(t),y-.157*math.sin(t)) for x,y,t in m03_island._outline(a['Q'],a['R'])],np.float32)[:,None,:]
d=cv.approxPolyDP(c,cv.arcLength(c,True)*.045,True)[:,0]
assert len(d)==4
def calc(target):
    # Convert to image handedness, constrain to rotation, translation and uniform scale.
    pts=np.float64(d)*[1,-1]
    z=pts[:,0]+1j*pts[:,1];z-=z.mean()
    goal=np.array(target)@[1,1j];goal-=goal.mean()
    options=[]
    for i in range(4):
        g=np.roll(goal,i);pred=z*(np.vdot(z,g)/np.vdot(z,z))
        err=abs(pred-g);options.append([float(np.sqrt(np.mean(err**2))),float(err.max())])
    return min(options)
stats={}
for entry in json.loads((root/'reports/VIDEO_REVIEW/shape.json').read_text())['measurements']:
    if entry['gray_lt']!=52:continue
    p=entry['vertices_px'][1]
    err=calc(p)
    stats[entry['frame']]=dict(rms_px=round(err[0],3),max_px=round(err[1],3),extent=entry['box_xywh'][2:])
print(stats)
(out/'contours.json').write_text(json.dumps(dict(model=d.tolist(),alignment=stats),indent=1),'utf8')