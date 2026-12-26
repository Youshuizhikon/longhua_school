"""Export the study and the actual 144-frame review camera. Never switch workspaces or overwrite the campus."""
import bpy,csv,json,math,hashlib
from mathutils import Vector
from site_common import ROOT
d=bpy.data
s=d.scenes['M02_P2_Study']
folder=ROOT/'reports/M02'/rev
output=folder/'M02_P2.blend'
if output.exists():
    assert any(t.exists() and output.read_bytes()==t.read_bytes() for t in [folder/p/output.name for p in ['multi_camera_test','first_single_camera']]), 'Use a new revision for re-export'
assert not bpy.app.is_job_running('RENDER')
assert d.images['M02_Motto'].packed_file and s.render.engine=='BLENDER_EEVEE'
frames={int(row[0].split('/')[1]):[float(t) for t in row[4:]] for row in csv.reader((folder/'times.csv').open()) if row[0].startswith('reel/')}
assert sorted(frames)==list(range(144))
before=hashlib.sha256((ROOT/'longhua_school.blend').read_bytes()).hexdigest()
trial=s.copy()
trial.name='P2_Camera_Review'
trial.frame_start=1
trial.frame_end=144
trial.render.fps=24
trial.render.filepath='//preview/P2_'
cams=[];actions=[]
try:
    cam=d.objects.new('P2_ReviewTrack',d.cameras.new('P2_ReviewOptics'))
    cams.append(cam)
    trial.collection.objects.link(cam)
    cam.data.clip_start=.55;cam.data.clip_end=500
    trial.camera=cam
    for k in range(144):
        row=frames[k]
        cam.data.lens=row[0]
        cam.location=row[2:5]
        cam.rotation_euler=(Vector(row[5:8])-cam.location).to_track_quat('-Z','Y').to_euler()
        cam.keyframe_insert(data_path='location',frame=k+1)
        cam.keyframe_insert(data_path='rotation_euler',frame=k+1)
        cam.data.keyframe_insert(data_path='lens',frame=k+1)
    for i,name in enumerate(['Court','Gallery','Lift']):
        trial.timeline_markers.new(name,frame=i*48+1)
    from mathutils import Euler
    curves={}
    for obj in (cam,cam.data):
        a=obj.animation_data
        actions.append(a.action.name)
        for fc in a.action.layers[0].strips[0].channelbag(a.action_slot).fcurves:
            curves[fc.data_path,fc.array_index]=fc
            for pt in fc.keyframe_points:pt.interpolation='LINEAR'
            for k in (47,95):fc.keyframe_points[k].interpolation='CONSTANT'
            fc.update()
    assert len(curves)==7
    for offset in range(144):
        def value(key):return [curves[key,j].evaluate(offset+1) for j in range(3)]
        loc=Vector(value('location'))
        rot=Euler(value('rotation_euler'))
        assert (loc-Vector(frames[offset][2:5])).length<.0001
        assert (rot.to_quaternion()@Vector((0,0,-1))).dot((Vector(frames[offset][5:8])-loc).normalized())>.99999
        assert abs(curves['lens',0].evaluate(offset+1)-frames[offset][0])<.0001
    cam.location=frames[0][2:5]
    cam.rotation_euler=(Vector(frames[0][5:8])-cam.location).to_track_quat('-Z','Y').to_euler()
    cam.data.lens=frames[0][0]
    trial.frame_set(1);trial.view_layers[0].update()
    d.libraries.write(str(output),{trial},path_remap='RELATIVE_ALL',compress=True)
finally:
    d.scenes.remove(trial)
    for obj in cams:
        lens=obj.data
        d.objects.remove(obj,do_unlink=True)
        if lens.users==0:d.cameras.remove(lens)
    for name in set(actions):
        action=d.actions.get(name)
        if action and action.users==0:d.actions.remove(action)
with d.libraries.load(str(output),link=False) as (r,t):
    manifest={k:list(getattr(r,k)) for k in ('scenes','cameras','actions','images','meshes','objects','collections','materials')}
assert len(manifest['scenes'])==1 and 1<=len(manifest['actions'])<=2 and 'M02_Motto' in manifest['images']
assert not any(o.startswith('M01_') for o in manifest['objects'])
assert before==hashlib.sha256((ROOT/'longhua_school.blend').read_bytes()).hexdigest()
manifest.update(sha256=hashlib.sha256(output.read_bytes()).hexdigest(),source_sha256=before)
(folder/'standalone.json').write_text(json.dumps(manifest,indent=2),'utf8')
print(output,output.stat().st_size,len(manifest['objects']),manifest['scenes'],manifest['cameras'],manifest['images'])