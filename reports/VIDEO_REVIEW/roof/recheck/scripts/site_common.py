from pathlib import Path
import json, math
ROOT=Path(__file__).resolve().parents[1]
OUT=ROOT/'reports/M01'
TEX=ROOT/'assets/textures/site/single'
db=json.loads((ROOT/'docs/site_features.json').read_text('utf8'))
features={x['id']:x for x in db['features']}
def bounds(key):
    pts=features[key]['geom']['pts']
    return tuple(v for axis in zip(*pts) for v in (min(axis),max(axis)))
def stadium(r):
    return [(r*math.cos(a),s*26.4+r*math.sin(a)) for s,offset in [(1,0),(-1,math.pi)]
            for i in range(97) for a in [offset+i*math.pi/96]]
def satellite_board():
    # Sutherland-Hodgman clipping of the inferred campus by SAT coverage.
    h=db['meta']['satellite']['homography']
    def project(x,y):
        d=h[6]*x+1
        return ((h[0]*x+h[1]*y+h[2])/d,(h[3]*x+h[4]*y+h[5])/d)
    w,b=db['meta']['satellite']['size_px']
    poly=[project(x,y) for x,y in [(0,0),(0,b-1),(w-1,b-1),(w-1,0)]]
    for i,limit,side in [(0,-56,1),(0,100,-1),(1,-121,1),(1,92.5,-1)]:
        out=[]
        for a,z in zip(poly,poly[1:]+poly[:1]):
            da,dz=(a[i]-limit)*side,(z[i]-limit)*side
            if da>=0:out.append(a)
            if da*dz<0:out.append(tuple(u+(v-u)*da/(da-dz) for u,v in zip(a,z)))
        poly=out
    return poly
def pools():
    return [(x,y) for x in (-14,-8,8,14) for y in range(-85,-53,6)]
