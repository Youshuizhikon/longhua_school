from site_common import *
OUT=ROOT/'reports/M02' if __name__=='m02_job' else OUT/'single/blender'
OUT.mkdir(exist_ok=True,parents=True)
import bpy
from mathutils import Vector
D=bpy.data
def obj(k):return D.objects['M01_'+k]
def extent(k):
    v=[obj(k).matrix_world@p.co for p in obj(k).data.vertices]
    return [x for a in zip(*v) for x in (min(a),max(a))]
checks={}
def test(k,v,limit):
    checks[k]=v
    assert v<=limit,(k,v)
for k in ['CT-1','CT-2','CT-A','FIELD','TRACK_A']:
    t=bounds(k) if k!='TRACK_A' else [-22.32,22.32,-48.72,48.72]
    test(k,max(abs(x-y) for x,y in zip(extent(k),t)),.02)
test('gap',abs(extent('CT-A')[2]-extent('CT-2')[3]-2.4),.02)
assert obj('CT-A').data==obj('CT-1').data==obj('CT-2').data
assert len({o.data for o in D.collections['SITE_TreePits'].objects if 'Pool' in o.name})==1
assert not set(features).intersection({'FB','EC'})
assert not any(o.name.startswith(('M01_FB','M01_EC')) for o in D.objects)
assert len([k for k in features.values() if k['geom']['type']=='track'])==1
board=satellite_board()
worst=0
for o in D.objects:
    if o.type!='MESH' or not o.get('made_by')=='M01':continue
    for v in o.data.vertices:
        x,y,_=o.matrix_world@v.co
        for (u,w),(p,q) in zip(board,board[1:]+board[:1]):
            worst=max(worst,((x-u)*(q-w)-(y-w)*(p-u))/math.hypot(p-u,q-w))
test('outside_board_m',worst,.0001)
# East edge notch, sample CT-1 Buffer against triangulated plaza interior
from mathutils.geometry import intersect_point_tri_2d
pl=obj('PLAZA_N').data
pl.calc_loop_triangles()
for tri in pl.loop_triangles:
    if tri.polygon_index!=0: continue
    a,b,c=[pl.vertices[j].co.xy for j in tri.vertices]
    for x in (-29.99,-28,-25.21):
        for y in (-57.49,-51,-45.01):
            assert not intersect_point_tri_2d(Vector((x,y)),a,b,c)
checks['CT1_plaza_overlap_samples']=0
for k in ['NW_STRIP','BLUE_CT']: assert obj(k).users_collection[0].name=='00_SITE_ESTIMATED'
m=obj('TRACK_A').data
n=len(stadium(15))
assert len(m.materials)==2 and len(m.polygons)==14*n
r=[m.vertices[i*n].co.x for i in range(14)]
test('stripes',max(abs(b-a-.05) for a,b in zip(r[::2],r[1::2])),.00001)
test('lane_pitch',max(abs((r[2*i]+r[2*i+1])/2-15-i*1.22) for i in range(1,6)),.00001)
points=[m.vertices[i].co for i in range(n*13+97,n*14)]
errors=[]
for i in range(25):
    x=-12.33+24.66*i/24
    a,b=next((a,b) for a,b in zip(points,points[1:]) if a.x<=x<=b.x)
    errors.append(abs(a.y+(b.y-a.y)*(x-a.x)/(b.x-a.x)+26.4+math.sqrt(22.32**2-x*x)))
test('north_arc_25',max(errors),.02)
for k,z in [('Base',0),('Campus_inferred',.06),('PLAZA_N',.08),('ROAD_E',.08),('Pool00',.09),('TRACK_A',.1),('FIELD',.12),('CT-2',.1)]:
    a,b=extent(k)[-2:];test('height_'+k,max(abs(a),abs(b-z)),.001)
assert .5<=obj('Camera').data.clip_start<=1
for v in [*D.materials,*D.images]:
    if v.name.startswith('M01_'): assert v.use_fake_user,v.name
for img in D.images:
    if img.name.startswith('M01_'):
        assert img.filepath.startswith('//') and 0<max(img.size)<=2048
assert len(D.materials)>=23
if bpy.context.scene.get('M01')=='B | SAT01_single':
    nt=D.materials['M01_Track'].node_tree
    bs=next(v for v in nt.nodes if v.type=='BSDF_PRINCIPLED')
    mix=bs.inputs['Base Color'].links[0].from_node
    assert mix.type=='MIX_RGB'
    inputs=[pin.links[0].from_node.image.name for pin in list(mix.inputs)[:3]]
    assert inputs==['M01_Start','M01_Rubber','M01_Start'],inputs
    assert mix.inputs[0].links[0].from_socket.name=='Alpha'
    assert nt.nodes.active.image.name=='M01_Track'
    checks['track_print_sources']=inputs
    for road in ['ROAD_M','ROAD_E']:
        me=obj(road).data
        assert me.materials[0].name=='M01_'+road
        for axis in (0,1):
            u=[v.uv[axis] for v in me.uv_layers['SiteUV'].data]
            test(road+'_uv_'+str(axis),max(abs(min(u)),abs(max(u)-1)),1e-5)
s=D.objects['SUN_Day'].matrix_world.to_quaternion()@Vector((0,0,1))
assert s.y>s.x>0
test('sun_degrees_error',abs(math.degrees(math.asin(s.z))-38),1)
(OUT/'geometry.json').write_text(json.dumps(checks,indent=2))
print(checks)
