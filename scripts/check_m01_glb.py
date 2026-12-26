"""Decode saved GLB and rasterize top surfaces in SAT-01 orientation for QA."""
from export_m01_glb import *
import cv2
from PIL import Image,ImageDraw,ImageFont
binary=target.read_bytes()
header,ver,total,n,kind=struct.unpack_from('<4sIII4s',binary)
assert header==b'glTF' and ver==2 and total==len(binary) and kind==b'JSON'
doc=json.loads(binary[20:20+n])
size,kind=struct.unpack_from('<I4s',binary,20+n)
assert kind==b'BIN\0' and size+n+28==total
def data(i):
    v=doc['bufferViews'][i];a=v['byteOffset'];b=a+v['byteLength']
    assert a%4==0 and b<=size
    return memoryview(binary)[28+n+a:28+n+b]
def read(i):
    a=doc['accessors'][i];v=np.frombuffer(data(a['bufferView']),dtype={5123:'<u2',5126:'<f4'}[a['componentType']])
    assert np.isfinite(v).all()
    return v.reshape(a['count'],-1)
tex={i['name']:cv2.imdecode(np.frombuffer(data(i['bufferView']),np.uint8),1) for i in doc['images']}
from check_site_paint import check
paint=check(tex)
assert paint['max_texel_error']<=2
assert all(t is not None and max(t.shape)<=2048 for t in tex.values())
P=16
canvas=np.full((164*P,222*P,3),(39,32,24),np.uint8)
def pixels(pt):return (pt[:,[1,0]]+[125,60])*P
objects={};faces=0;verts=0;outside=0;layers=[];links={}
edge=satellite_board()
for node in doc['nodes']:
    name=node['name'][4:];assert name not in objects
    mesh=doc['meshes'][node['mesh']]
    for prim in mesh['primitives']:
        attr=prim['attributes'];links[name]=attr['POSITION']
        xyz=read(attr['POSITION'])*node['scale']+node['translation']
        xyz=xyz[:,[0,2,1]]*[1,-1,1]
        uv=read(attr['TEXCOORD_0'])
        indices=read(prim['indices']).reshape(-1,3)
        assert indices.max()<len(xyz) and len(xyz)==len(uv)
        faces+=len(indices)
        material=doc['materials'][prim['material']]
        m=material['name']
        pbr=material['pbrMetallicRoughness']
        if 'baseColorTexture' in pbr:
            assert doc['images'][doc['textures'][pbr['baseColorTexture']['index']]['source']]['name']==m
        tri=xyz[indices]
        cross=np.cross(tri[:,1]-tri[:,0],tri[:,2]-tri[:,0])
        assert np.linalg.norm(cross,axis=1).min()>1e-9,name
        top=indices[cross[:,2]>0]
        layers.append((round(xyz[:,2].max(),5),name,m,xyz,uv,top,pbr))
    objects[name]=xyz
    verts+=len(xyz)
    for (a,b),(u,v) in zip(edge,edge[1:]+edge[:1]):
        outside=max(outside,float(((xyz[:,0]-a)*(v-b)-(xyz[:,1]-b)*(u-a)).max()/math.hypot(u-a,v-b)))
assert outside<.0001
assert not {'FB','FB_infield','EC'}&objects.keys()
assert [k for k in objects if k.startswith('TRACK')]==['TRACK_A']
assert len({links[k] for k in ('CT-1','CT-2','CT-A')})==1
assert len({links[k] for k in links if k.startswith('Pool')})==1
def box(k):
    a=objects[k]
    return [float(v) for ax in a.T[:2] for v in [ax.min(),ax.max()]]
errors={}
for k in ('CT-1','CT-2','CT-A','FIELD','TRACK_A'):
    t=bounds(k) if k!='TRACK_A' else (-22.32,22.32,-48.72,48.72)
    errors[k]=max(abs(a-b) for a,b in zip(box(k),t))
assert max(errors.values())<.02
gap=box('CT-A')[2]-box('CT-2')[3]
assert abs(gap-2.4)<.02
track=objects['TRACK_A']
n=len(stadium(15))
assert len(track)==n*15
r=track[:14*n:n,0]
stripe_err=float(abs(r[1::2]-r[::2]-.05).max())
lane_err=float(abs((r[2:12:2]+r[3:13:2])/2-np.arange(1,6)*1.22-15).max())
arc=track[n*13+97:n*14,:2]
xs=np.linspace(-12.33,12.33,25)
arc_err=float(abs(np.interp(xs,*arc.T)+26.4+np.sqrt(22.32**2-xs**2)).max())
assert stripe_err<.00001 and lane_err<.00001 and arc_err<.02
heights={k:float(objects[k][:,2].max()) for k in ['Base','Campus_inferred','PLAZA_N','ROAD_E','Pool00','TRACK_A','CT-2','FIELD']}
assert np.max(np.abs(np.array(list(heights.values()))-[0,.06,.08,.08,.09,.1,.1,.12]))<.001
overlap=0
for z,name,m,xyz,uv,top,pbr in sorted(layers,key=lambda x:(x[0],x[2]=='Stripe')):
    if name=='PLAZA_N':
        for t in top:
            overlap+=cv2.intersectConvexConvex(xyz[t,:2].astype('f'),np.float32([[-48,-57.5],[-25.2,-57.5],[-25.2,-16.5],[-48,-16.5]]))[0]
    pts=pixels(xyz)
    x,y,w,h=cv2.boundingRect(pts.astype('f'))
    ss=8 if name=='TRACK_A' else 1
    mask=np.zeros((h*ss,w*ss),np.uint8)
    for t in top:cv2.fillConvexPoly(mask,np.rint(((pts[t]-[x,y]+.5)*ss-.5)*16).astype('i'),255,shift=4)
    if ss>1:mask=cv2.resize(mask,(w,h),interpolation=cv2.INTER_AREA)
    dst=canvas[y:y+h,x:x+w]
    if m in tex:
        # All current ground UV layouts are planar.
        mat=np.linalg.lstsq(np.c_[pts-[x,y],np.ones(len(pts))],uv,rcond=None)[0]
        ih,iw=tex[m].shape[:2]
        inv=(mat*[iw,ih]).T
        sample=cv2.warpAffine(tex[m],inv,(w,h),flags=cv2.INTER_LINEAR|cv2.WARP_INVERSE_MAP,borderMode=cv2.BORDER_WRAP)
        if ss>1:
            alpha=mask[:,:,None].astype('f')/255
            dst[:]=(sample*alpha+dst*(1-alpha)).astype('uint8')
        else:cv2.copyTo(sample,mask,dst)
    else:dst[mask>0]=(np.asarray(pbr['baseColorFactor'][:3])[::-1]**(1/2.2)*255).astype('uint8')
assert overlap<.001,overlap
cv2.imwrite(str(folder/'top.png'),cv2.resize(canvas,None,fx=.5,fy=.5,interpolation=cv2.INTER_AREA))
# Close crop centered on sport surfaces, retaining the north plaza junction.
cv2.imwrite(str(folder/'sport.png'),canvas[10*P:85*P,65*P:192*P])
stats=dict(paint=paint,north_arc_25_error_m=arc_err,stripe_width_error_m=stripe_err,lane_pitch_error_m=lane_err,top_z_m=heights,nodes=len(objects),mesh_geometry_count=len(set(links.values())),triangles=faces,vertices_instanced=verts,textures=len(tex),outside_m=outside,plaza_CT1_overlap_m2=overlap,errors_m=errors,gap_m=gap,bounds={k:box(k) for k in errors})
(folder/'check.json').write_text(json.dumps(stats,indent=2))
print(stats)
