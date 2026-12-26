"""Serial M03 work in the already authorized project session. No GUI input."""
from site_common import ROOT
import psutil,socket,ctypes as ct,threading,time,shutil,sys,json,csv,datetime,re
job=sys.argv[1]
rev=sys.argv[2] if len(sys.argv)>2 else "r1"
assert re.fullmatch(r'r[0-9]+',rev)
folder=ROOT/'reports/M03'/rev
folder.mkdir(exist_ok=True,parents=True)
scripts={'playback':'m03_playback','export':'m03_standalone','build':'prototype_library','check':'test_library','audit':'audit_scene','inspect':'m03_inspect','zones':'m03_zones'}
jobs=job.split('+')
assert all(t in [*scripts,'six','detail','extra','motion','test','compare','reel'] for t in jobs)
def pids():
    return [p.pid for p in psutil.process_iter(['name']) if (p.info['name'] or '').lower()=='blender.exe']
now=pids()
print('Blender',now,flush=True)
if len(now)!=1:sys.exit(2)
proc=psutil.Process(now[0])
nv=ct.WinDLL('nvml.dll');dev=ct.c_void_p()
assert nv.nvmlInit_v2()==0 and nv.nvmlDeviceGetHandleByIndex_v2(0,ct.byref(dev))==0
stop=threading.Event();err=[];batch=time.time_ns()
m=(ct.c_uint64*3)()
samples=[]
def sample():
    assert nv.nvmlDeviceGetMemoryInfo(dev,ct.byref(m))==0
    gpu=int(m[2]//2**20);ram=round(proc.memory_info().rss/2**20,2)
    ids=now if proc.is_running() else []
    free=[round(shutil.disk_usage(d+':/').free/2**30,3) for d in 'CF']
    row=(time.time(),job,batch,len(ids),ram,gpu,*free)
    with (folder/'resources.csv').open('a',newline='') as f:csv.writer(f).writerow(row)
    samples.append(row)
    if ids!=now or gpu>6144 or ram>10240 or free[0]<20 or free[1]<1.2:
        raise RuntimeError(row)
def monitor():
    while not stop.wait(.32):
        try:sample()
        except Exception as e:err.append(str(e));return
def run(i):
    if err:raise RuntimeError(err)
    if job in ('reel','motion','detail','playback','extra','six'):
        # Wait for space for one frame. The monitor continues independently.
        for _ in range(90):
            if err:raise RuntimeError(err)
            if samples[-1][5]<(4840 if job in ('detail','playback','extra','reel') else 5400):break
            time.sleep(.5)
        else:raise RuntimeError('render headroom, first outstanding frame '+str(i))
    code=f"""import bpy,runpy,sys,pathlib
root=pathlib.Path({str(ROOT)!r})
assert pathlib.Path(bpy.data.filepath)==root/'longhua_school.blend' and bpy.context.scene.name=='LonghuaHighSchool'
assert not bpy.app.is_job_running('RENDER')
if str(root/'scripts') not in sys.path: sys.path.insert(0,str(root/'scripts'))
for key in ['m03_materials','m02_mesh','m02_materials','m03_island','m03_path','m03_bamboo','site_common','m03_court']:sys.modules.pop(key,None)
runpy.run_path(str(root/'scripts/{scripts.get(job,"m03_views")}.py'),init_globals={{'scope':'M03_Library','job':'{job}','idx':{i},'rev':'{rev}'}},run_name='m03_job')"""
    with socket.create_connection(('127.0.0.1',9876),5) as sock:
        sock.settimeout(200)
        sock.sendall(json.dumps({'type':'execute_code','params':{'code':code}}).encode())
        b=b''
        while True:
            block=sock.recv(65536)
            if not block:raise RuntimeError(b[-900:])
            b+=block
            try:out=json.loads(b);break
            except (ValueError,UnicodeError):continue
    with (folder/'mcp.jsonl').open('a',encoding='utf8') as f:print(json.dumps([datetime.datetime.now().isoformat(),job,i,batch,code,out]),file=f)
    if job not in ('detail','reel','motion') or i%8==7 or out['status']!='success':print(str(out)[-280 if out['status']=='success' else -1600:],flush=True)
    assert out['status']=='success' and out['result'].get('executed')!=False and 'Traceback' not in str(out)
sample();t=threading.Thread(target=monitor,daemon=True);t.start()
try:
    for job in jobs:
        ids=range(int(sys.argv[3]),int(sys.argv[4])) if len(sys.argv)>4 and job in ('motion','reel','detail','extra','test') else [0]
        if job=='motion' and 'reel' in jobs:
            assert ids.start%8==ids.stop%8==0
            ids=range(ids.start//8,ids.stop//8)
        for i in ids:run(i)
finally:
    stop.set();t.join();sample()
    assert pids()==now
    print('peak MB',max(r[4] for r in samples),max(r[5] for r in samples),'max gap',max(b[0]-a[0] for a,b in zip(samples,samples[1:])))
if err:raise RuntimeError(err)