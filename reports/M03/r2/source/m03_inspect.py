import bpy,hashlib,json
from site_common import ROOT
d=bpy.data;s=bpy.context.scene
print(bpy.app.version,d.filepath,d.is_dirty,len(d.objects),s.name,s.frame_current,s.get('M01'),s.get('M02'),s.get('M03'),[a.name for a in d.scenes],bpy.context.mode)
print('sha',hashlib.sha256((ROOT/'longhua_school.blend').read_bytes()).hexdigest())
print('probes',d.lightprobes.bl_rna,dir(bpy.types.LightProbePlane) if hasattr(bpy.types,'LightProbePlane') else '-', [x for x in dir(s.eevee) if 'ray' in x or 'probe' in x])
for k in ('LightProbe','LightProbePlane'):
 if hasattr(bpy.types,k):print(k,list(getattr(bpy.types,k).bl_rna.properties.keys()))
print([o.name for o in d.objects if o.name.startswith('M03_')][:6])
print(s.view_settings.look,[o.name for o in s.collection.children])