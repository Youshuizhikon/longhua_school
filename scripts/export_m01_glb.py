"""Portable model, independent of a running Blender. Coordinates in meters."""
from site_geometry import *
import struct, numpy as np
from collections import defaultdict
folder=OUT/'single'
folder.mkdir(exist_ok=True)
target=folder/'M01_single.glb'
def triangles(points,face):
    if len(face)<=4:
        for i in range(1,len(face)-1):yield (face[0],face[i],face[i+1])
        return
    ids=list(face)
    xy=np.asarray(points)[:,:2]
    def side(a,b,c):
        return (b[0]-a[0])*(c[...,1]-a[1])-(b[1]-a[1])*(c[...,0]-a[0])
    if all(side(xy[ids[i-2]],xy[ids[i-1]],xy[ids[i]])>0 for i in range(len(ids))):
        for i in range(1,len(ids)-1): yield ids[0],ids[i],ids[i+1]
        return
    while len(ids)>3:
        for i in range(len(ids)):
            t=ids[i-2],ids[i-1],ids[i]
            a,b,c=xy[list(t)]
            if side(a,b,c)<=1e-9:continue
            q=xy[[j for j in ids if j not in t]]
            if ((side(a,b,q)>=-1e-8)&(side(b,c,q)>=-1e-8)&(side(c,a,q)>=-1e-8)).any():continue
            yield t
            ids.pop(i-1)
            break
        else: raise ValueError('Invalid polygon')
    yield tuple(ids)
def export():
    buf=bytearray()
    doc=dict(asset=dict(version='2.0',generator='Longhua M01 / SAT-01'),scene=0,scenes=[dict(nodes=[])],
             nodes=[],meshes=[],materials=[],images=[],textures=[],accessors=[],bufferViews=[])
    def add(k,data):
        doc[k].append(data)
        return len(doc[k])-1
    def block(data):
        buf.extend(bytes(-len(buf)%4))
        start=len(buf);buf.extend(data)
        return add('bufferViews',dict(buffer=0,byteOffset=start,byteLength=len(data)))
    def accessor(arr,kind):
        a=np.array(arr,dtype='<u2' if kind=='SCALAR' else '<f4')
        assert np.isfinite(a).all()
        return add('accessors',dict(bufferView=block(a.tobytes()),componentType=5123 if kind=='SCALAR' else 5126,
                     count=len(a),type=kind,min=a.reshape(len(a),-1).min(0).tolist(),max=a.reshape(len(a),-1).max(0).tolist()))
    materials={}
    solid={'leaf':[.35,.16,.038,1],'leaf2':[.21,.23,.049,1],'blue':[.085,.18,.35,1],'base':[.19,.24,.22,1]}
    def mat(k):
        if k in materials:return materials[k]
        p=dict(metallicFactor=0,roughnessFactor={'Pavers':.68,'Turf':.95,'Soil':.99,'Track':.85}.get(k,.78))
        if k in solid:p['baseColorFactor']=solid[k]
        else:
            idx=add('images',dict(name=k,mimeType='image/png',bufferView=block((TEX/(k+'.png')).read_bytes())))
            p['baseColorTexture']=dict(index=add('textures',dict(source=idx)))
        materials[k]=add('materials',dict(name=k,pbrMetallicRoughness=p))
        return materials[k]
    geom={};meshes={}
    for o in geometry():
        g=o.data
        if g.name not in geom:
            byslot=defaultdict(list)
            for f,k in zip(g.faces,g.slots):
                for t in triangles(g.vertices,f):byslot[k].extend(t)
            pos=accessor([(x,z,-y) for x,y,z in g.vertices],'VEC3')
            uv=accessor([(x,1-y) for x,y in g.uv],'VEC2')
            geom[g.name]=[(k,accessor(v,'SCALAR'),dict(POSITION=pos,TEXCOORD_0=uv)) for k,v in byslot.items()]
        key=g.name,o.override
        if key not in meshes:
            prim=[dict(indices=ix,attributes=attr,material=mat(o.override or g.materials[k])) for k,ix,attr in geom[g.name]]
            meshes[key]=add('meshes',dict(name=o.name,primitives=prim))
        x,y,z=o.location
        idx=add('nodes',dict(name='M01_'+o.name,mesh=meshes[key],translation=[x,z,-y],scale=[1,1,o.sy],
              extras=dict(collection=o.collection,estimated=o.collection=='00_SITE_ESTIMATED',estimatedFarEnd=o.far_end)))
        doc['scenes'][0]['nodes'].append(idx)
    doc['buffers']=[dict(byteLength=len(buf))]
    buf.extend(bytes(-len(buf)%4))
    meta=json.dumps(doc,separators=(',',':')).encode();meta+=b' '*(-len(meta)%4)
    target.write_bytes(struct.pack('<4sIII4s',b'glTF',2,28+len(meta)+len(buf),len(meta),b'JSON')+meta+struct.pack('<I4s',len(buf),b'BIN\0')+buf)
    print(target,target.stat().st_size)
if __name__=='__main__':export()
