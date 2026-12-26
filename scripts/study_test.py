"""Evaluate both alternatives on their own layers, without touching prior reports."""
import bpy,math,collections,json
from pathlib import Path
from site_common import ROOT
from mathutils import Vector
D=bpy.data;main=D.scenes['LonghuaHighSchool'];metrics={}
out=Path(report_target)
def check(prefix,name,folder):
    s=D.scenes[name];layer=s.view_layers[0];layer.update()
    assert s.use_fake_user and s.get('owner')==prefix
    rows=json.loads((folder/'instances.json').read_text('utf8'))
    records={a['name']:a for a in rows}
    counts=collections.Counter();sizes={};zones=collections.Counter();group={};floating=[];minimum=1000;verified=0
    assert len(records)==len([o for o in s.objects if o.type=='MESH'])
    assert s.eevee.taa_render_samples>=64 and s.eevee.use_raytracing and s.render.engine=='BLENDER_EEVEE'
    assert s.camera.data.clip_start>=.499 and s.render.fps==24 and s.view_settings.view_transform=='AgX'
    if prefix=='M03Q':
        from m03_quad import inner,clearance,Q
        poly=inner()
        assert len(Q)==4
        assert not s.objects.get('M03_IslandWall')
        assert sum(o.type=='LIGHT_PROBE' for o in s.objects)==3
        assert all(D.scenes['M03_Library_Study'].objects.get(o.name) for o in s.objects if o.get('module','').startswith('Bamboo'))
    with bpy.context.temp_override(scene=s,view_layer=layer):
        graph=bpy.context.evaluated_depsgraph_get()
        for k,a in records.items():
            o=s.objects[k];key=a['module'];m=o.evaluated_get(graph).data
            assert k not in main.view_layers[0].objects and not o.hide_render and o.visible_get(view_layer=layer)
            assert not o.modifiers and o.data.name==a['mesh'] and o.data==group.setdefault(key,o.data)
            assert max(abs(n-v) for n,v in zip([x for row in o.matrix_world for x in row],a['matrix']))<.0001
            assert all(t.material and t.material.use_fake_user for t in o.material_slots),k
            n=sum(len(f.vertices)-2 for f in m.polygons);counts[key]+=1;sizes[key]=n;zones[a['zone']]+=n
            if key.startswith(('Bamboo','Sedge','Sedum','Flowers','Herb','ShadeTree')):assert n<=3000
            if key.startswith(('Pebble','Boulder','Pool','Bench','Notice','Compressor','Bin')):assert n<=5000
            heights=[(o.matrix_world@Vector(v)).z for v in o.bound_box]
            contact=o.get('support_z')
            if prefix=='M03Q':
                contact=4 if key=='SoffitLight' else 0
                if key.startswith(('Bamboo','Boulder','Sedge','Sheaths','Pebble','CourtLamp')):
                    contact=.32
                    pts=[o.location]
                    if key.startswith(('Boulder','Pebble','CourtLamp','Sheaths','Sedge')):
                        pts=[o.matrix_world@v.co for v in m.vertices]
                    val=min(clearance(p.x,p.y,poly) for p in pts)
                    minimum=min(minimum,val)
                    assert val>=-.001,(k,val)
            if contact is not None:
                verified+=1
                if not min(heights)-.0002<=contact<=max(heights)+.0002:floating.append([k,min(heights),max(heights),contact])
    assert not floating,floating[:4]
    gaps=[]
    if prefix=='M04':
        for o in s.objects:
            if o.get('module')!='Bench':continue
            for plan in s.objects:
                if not plan.get('module','').startswith('Flowers'):continue
                left=o.location.x;right=left+2.18*o.scale.x
                r=.872*plan.scale.x;x=plan.location.x
                gaps.append(max(left-x-r,x-r-right))
        assert len(gaps)==24 and min(gaps)>.10,min(gaps)
        assert counts['Access']==4 and counts['ShadeTree0']==counts['ShadeTree1']==counts['ShadeTree2']==2
    if prefix=='M03Q':
        shell=sum(v for k,v in zones.items() if k in ('M03_Facade','M03_Canopy','M03_Entries'))
        assert counts['Pool']==1 and counts['CourtLamp']==1 and sum(n for k,n in counts.items() if k.startswith('Bamboo'))==62
    else:
        shell=sum(v for k,v in zones.items() if k not in ('M04_Court','M04_Planting','M04_Props','M04_Stage'))
        assert counts['Balustrade']>3 and counts['Column']>=4
        assert all(D.meshes['M02_'+k]==group[k] for k in ('Balustrade','Column','Cuboid'))
        assert sum(n for k,n in counts.items() if k.startswith('Bay_'))>=18
        assert not any(o.get('owner')=='M04' for o in main.objects)
    assert 0<shell<=80000
    sun=next(o for o in s.objects if o.type=='LIGHT' and o.data.type=='SUN')
    v=sun.matrix_world.to_quaternion()@Vector((0,0,1))
    assert v.y>v.x>0 and abs(math.degrees(math.asin(v.z))-38)<1
    res=dict(bench_gap_m=min(gaps) if gaps else None,scene=name,shell_tris=shell,assembly_tris=sum(zones.values()),zones=zones,counts=counts,unit_tris=sizes,objects=len(rows),meshes=len(group),site_visible=0,checked=verified,floating=floating,margin_m=minimum if prefix=='M03Q' else None,sun_altitude=math.degrees(math.asin(v.z)))
    (out/(prefix+'.json')).write_text(json.dumps(res,indent=1),'utf8')
    metrics[prefix]=res
if main.get('M03Q'):check('M03Q','M03_Quad_Study',ROOT/'reports/M03/quad'/main['M03Q'])
if main.get('M04'):check('M04','M04_Lab_Study',ROOT/'reports/M04'/main['M04'])
