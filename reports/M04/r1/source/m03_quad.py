"""Local four-sided alternative. Vertex order follows the B259.5 pool, not survey coordinates."""
import bpy,math,random,json
from mathutils import Vector
import m03_island as bed
Q=((4.25,3.14),(13.75,3.36),(13.75,11.86),(6.66,11.72))
R=.84
def inner():
    return [(x-.157*math.cos(a),y-.157*math.sin(a)) for x,y,a in bed._outline(Q,R)]
def clearance(x,y,poly):
    return min(((u-a)*(y-b)-(v-b)*(x-a))/math.hypot(u-a,v-b) for (a,b),(u,v) in zip(poly,poly[1:]+poly[:1]))
def build(env):
    d=bpy.data; old=d.scenes['M03_Library_Study'];s,c=env['init'](old.name)
    obj=env['obj'];col=env['collection']
    s.collection.children.link(d.collections['M03_Lighting'])
    env['focus'](s.camera,(3.25,15.45,1.48),(9.2,6.2,1.97),25)
    for label in ['Facade','Canopy','Entries','Drain','Bamboo']:
        c.children.link(d.collections['M03_'+label])
    herbs=col(c,'Understory')
    for o in d.collections['M03_Understory'].objects:
        if o.location.x<5.5:obj(herbs,o['module'],o.data,(5.48,4.47,.32),o.rotation_euler.z,o.scale)
        else:herbs.objects.link(o)
    walk=col(c,'Walk');isle=col(c,'Island');sh=col(c,'Shingle')
    drift=iter([(5.46,10.16),(14.26,7.7),(7.82,12.43),(12.1,2.7),(3.43,5.61),(5.16,8.91)])
    for o in d.collections['M03_Walk'].objects:
        k=o['module']
        if k=='Flags':walk.objects.link(o)
        else:obj(walk,k,o.data,(*next(drift),0),o.rotation_euler.z)
    m=bed._wall(Q,R)
    wall=env['data_mesh']('Pool',m,{k:d.materials['M03_'+k] for k in set(m.m)})
    obj(isle,'Pool',wall)
    for o in d.collections['M03_Island'].objects:
        k=o['module']
        if k=='CourtLamp':obj(isle,k,o.data,(7.12,11.05,.32))
        elif k=='Boulder2':obj(isle,k,o.data,(7.96,9.22,.32),.87,o.scale)
        elif k=='Boulder0':obj(isle,k,o.data,(9.93,9.04,.32),-.28,o.scale)
        elif k=='Boulder1':isle.objects.link(o)
    # Existing equilateral-ish pebble patches, staggered and clipped to the actual inner outline.
    rng=random.Random(303);poly=inner()
    w0=2*((12.6-.19*math.hypot(1,5.7/9.1)/(5.7/9.1))-3.69)*(5.7/9.1)/9
    h0=w0/(2*5.7/9.1)
    w,h=1.08,.88
    for j in range(9):
        for i in range(-1,10):
            x=4.51+(i+.5*(j%2))*w;y=3.56+j*h
            for x0,y0,a,sg in [(x,y,0,1),(x+1.5*w,y+h,math.pi,-1)]:
                if min(clearance(x0+sg*dx,y0+sg*dy,poly) for dx,dy in [(0,0),(w,0),(w/2,h)])<.012:continue
                k='PebbleTile%d'%rng.randrange(6)
                obj(sh,k,d.meshes['M03_'+k],(x0,y0,.32),a,(w/w0,h/h0,1))
    (env['folder']/'parameters.json').write_text(json.dumps(dict(vertices=Q,radius=R,pebbles=len(sh.objects),source='B066, B257..259.5; local scale provisional'),indent=1),'utf8')
