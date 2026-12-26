"""M01 serial MCP runner and per-second sampler. Run from project root."""
from site_common import ROOT, OUT
OUT=OUT/"single/blender"
OUT.mkdir(exist_ok=True,parents=True)
import sys,psutil,socket,subprocess,json,time,threading,datetime
import ctypes as ct
nv=ct.WinDLL('nvml.dll')
dev=ct.c_void_p()
assert nv.nvmlInit_v2()==0 and nv.nvmlDeviceGetHandleByIndex_v2(0,ct.byref(dev))==0
def processes():
    return [p for p in psutil.process_iter(['name']) if (p.info['name'] or '').lower()=='blender.exe']
ps=processes()
def sample():
    if not all(p.is_running() for p in ps): raise RuntimeError("Lost Blender")
    m=(ct.c_uint64*3)()
    assert nv.nvmlDeviceGetMemoryInfo(dev,ct.byref(m))==0
    gpu=int(m[2]/2**20)
    ram=sum(p.memory_info().rss for p in ps)/2**20
    with (OUT/'resources.csv').open('a') as f:
        print(time.time(),job,len(ps),round(ram,2),gpu,sep=',',file=f)
    if len(ps)!=1 or gpu>6144 or ram>10240 or __import__("shutil").disk_usage('C:/').free<20*2**30:
        raise RuntimeError((len(ps),gpu,ram))
def loop():
    while not end.wait(.85):
        try: sample()
        except Exception as e:
            errors.append(str(e)); break
def call(code):
    if errors: raise RuntimeError(errors)
    with socket.create_connection(('127.0.0.1',9876),5) as s:
        s.settimeout(8 if job=="probe" else 120)
        s.sendall(json.dumps(dict(type='execute_code',params=dict(code=code))).encode())
        data=b''
        while True:
            packet=s.recv(65536)
            if not packet: raise EOFError(data[-200:])
            data+=packet
            try: result=json.loads(data);break
            except json.JSONDecodeError: continue
    with (OUT/'mcp.jsonl').open('a',encoding='utf8') as f:
        print(json.dumps([datetime.datetime.now().isoformat(),job,code,result]),file=f)
    print(str(result)[-1700:],flush=True)
    if result['status']!='success' or result['result'].get('executed')==False or 'Traceback' in str(result): raise RuntimeError('MCP failed')
if __name__=='__main__':
    job=sys.argv[1]
    errors=[];end=threading.Event()
    sample();threading.Thread(target=loop,daemon=True).start()
    pre=f"""import bpy,sys,runpy,pathlib
root=pathlib.Path({str(ROOT)!r})
assert pathlib.Path(bpy.data.filepath)==root/'longhua_school.blend' and bpy.context.scene.name=='LonghuaHighSchool'
assert not bpy.app.is_job_running('RENDER')
if str(root/'scripts') not in sys.path:sys.path.insert(0,str(root/'scripts'))
sys.modules.pop('site_common',None)
"""
    try:
        if job=='inspect':
            call(pre+"""import json
d=bpy.data
sc=bpy.context.scene
print(sc.get('M01'),sc.camera.name,sc.frame_current,sc.render.engine,sc.render.resolution_x,sc.render.resolution_y,bpy.context.mode)
print([(o.name,o.type,tuple(round(t,3) for t in o.location),len(o.data.vertices) if o.type=='MESH' else None) for o in d.objects if 'Pool' not in o.name])
print([m.name for m in d.materials if m.name.startswith('M01_')])
print([x.name for x in d.images])""")
        elif job=='probe':
            call(pre+"print(bpy.app.version,bpy.data.filepath,bpy.data.is_dirty,len(bpy.data.objects),len(bpy.data.materials),len(bpy.data.collections),bpy.context.scene.render.engine)")
        elif job in ('build','audit','verify','six','detail','motion','crops','extra','refine','manifest','zones','wear'):
            script={'zones':'check_m01_zones','refine':'refine_site_materials','manifest':'site_manifest','build':'m01_site','verify':'test_site_geometry','audit':'audit_scene'}.get(job,'render_six_views')
            for i in (range(int(sys.argv[2]),int(sys.argv[3])) if len(sys.argv)>2 else [0]):
                call(pre+f"runpy.run_path(str(root/'scripts/{script}.py'),init_globals={{'scope':'SAT01_single','job':'{job}','idx':{i}}},run_name='m01_job')")
    finally: end.set()
    sample()
    assert len(processes())==1
    if errors: raise RuntimeError(errors)

