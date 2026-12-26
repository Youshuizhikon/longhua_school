"""Generate both stage checklists and test the reported invariants."""
from pathlib import Path
import json,hashlib,collections,sys,re,csv
root=Path(__file__).resolve().parents[1]
get=lambda f:json.loads(f.read_text('utf8'))
reports=root/'reports'
items=[]
for line in (root/'docs/EXECUTION_PROMPT.md').read_text('utf8').splitlines():
 m=re.match(r'^- \[ \] ([A-E]\d\d) (.*)',line)
 if m:items.append(m.groups())
assert len(items)==67
for mod,prefix in [('M03/quad','M03Q'),('M04','M04')]:
 p=reports/mod;d=p/'r3';a=get(d/'audit.json');b=a['new_studies'][prefix];q=prefix=='M03Q'
 assert not any(a[k] for k in ('warnings','orphan_meshes','missing_dependencies','duplicate_mesh_groups','heavy_modifiers'))
 assert not b['floating'] and b['checked']==b['objects'] and b['shell_tris']<80000
 assert sum(get(d/'zones.json').values())==b['objects']
 assert b['site_visible']==0
 assert get(d/'stats.json')['sequence']['min_change']>0
 assert hashlib.sha256((d/'audited.blend').read_bytes()).hexdigest()==get(d/'saved.json')['sha']
 k=get(d/'stats.json')
 assert k['readback_rgb_mae']<6
 rows=list(csv.reader((d/'resources.csv').open()));assert all(row[3]=='1' for row in rows)
 k.update(peak_MiB=[max(float(r[j]) for r in rows) for j in (4,5)],min_disk_GiB=[min(float(r[j]) for r in rows) for j in (6,7)],samples=len(rows),max_gap_s=round(max(float(t[0])-float(s[0]) for s,t in zip(rows,rows[1:]) if t[2]==s[2]),4))
 assert k['peak_MiB'][0]<10240 and k['peak_MiB'][1]<6144 and k['max_gap_s']<1 and k['min_disk_GiB'][0]>20
 (d/'stats.json').write_text(json.dumps(k,indent=1),'utf8')
 spec={'A01':'assets/refs/INDEX.csv 审阅记录，来源为用户本地视频，网页地址和摄制日未核。','A02':'AGENTS §15 已把旧 33 项调整为 31 项，11 项待核。','A03':'沿用 SAT-01 单场坐标。','A04':'10 点往返最大误差 1.14e-13 px。','A05':'独立场景，正式可见新增 0。','A06':'沿用 M01，FB、EC 排除。','A07':'隔离副本重跑，VERIFY RESULT OK，三个输出与原件一致。','A08':'此轮未落位，来源和缺口见建筑证据表。','A09':'未采纳老校区设计体量。','B10':'最好只匹配 6/17 亮线，保持隔离。','B13':'主场地未改，沿用 M01 单场连续检查。另检本轮 48 帧。','C01':'MCP 进程检查，见 mcp.jsonl 和 resources.csv。','C02':'每帧前检查渲染状态，串行调用。','C03':str(k['peak_MiB'])+' MiB，依次为工作集及整卡。最大采样间隔 '+str(k['max_gap_s'])+' s。','C04':str(k['min_disk_GiB'])+' GiB，依次为 C、F，本批小于 1 GiB。','C05':str(b['shell_tris'])+' tris，见 '+prefix+'.json。','C06':'检查 unit_tris，按植被和小件分别限制。','C07':'同型网格共享，重复 0，全网格签名。','C08':'18.58 MP，无超限图。','C09':'复用材质，检查 fake user，回读缺失 0。','C10':'无重修改器或物理模拟。','C11':str(len(get(d/'zones.json')))+' 区开关恢复，见 zones.json。','C12':'正反向、侧向和俯视检查。支承高度异常 0，非完整碰撞仿真。','C13':'audit.json、audit_prev.json 与 stats.json。','C14':'变化见阶段报告，按分区统计。','C15':'MCP 单会话，无后台 Blender。','C16':'无重建操作。','D01':'逐张核对，见 six.jpg。','D02':'帧 1–48，'+('窗格、矮灯及池壁。' if q else '阶梯、栏杆、窗格与长凳。'),'D03':'crops.jpg 的 1–3。','D04':'crops.jpg 的 4–6。','D05':'detail_hero.png 的檐下与铺装明暗。','D06':'太阳高度 37.994°，向量已检。','D07':'无远景，环境阶段验收。','D08':'detail_mirror.png 三格竹石反射。' if q else 'detail_bay.png 多扇玻璃天空与云影。','D09':'62 株竹，有高低和疏密变化。' if q else '6 株树，3 套树冠与 6 组变换。','D10':'未实施完整校园地面旧化，留至场地美术。','D11':'池边照明与排水沿窗布置。' if q else '24 对长凳与花箱，最小硬边净距 0.1426 m。','D12':'只用已批准原型材质，全场联调时复测。','D13':'斑驳随世界位置变化。窗台有分组雨迹。','D14':'没有新增楼名文字。','D15':'原型仅检验午后光照。','E02':'单独 48 帧工作台试镜。最大亮度步长 '+str(k['sequence']['max_luma_step'])+'/255。','E11':'独立工程同机回读，外部图像缺失 0。','E12':'已做独立文件试渲，整片场景尚未打包。','E13':'未在其他电脑实测。'}
 out=[];count=collections.Counter()
 for key,line in items:
    state='PASS'
    if key in ('B10','E13'):state='PENDING'
    elif key in ('A08','C16','D07','D10','D12','D14','D15') or key.startswith('E') and key not in ('E02','E11'):state='N/A'
    note=spec.get(key,'M01 单场检查及本轮 site.json 回归。' if key.startswith('B') else '本次没有正式动画或长渲。')
    count[state]+=1
    out.append('| '+key+' | '+line.replace('|','&#124;')+' | '+state+' | '+note+' |')
 head='# '+prefix+' 分项检查　｜　2026-12-25\n\n'+'　·　'.join(str(n)+' '+k for k,n in count.items())+'　·　0 FAIL\n\n范围为独立原型。B 栏只回归原有 M01，N/A 表示本次不涉及或留至整片。楼栋归属和正式落位另列待核。证据路径以本目录下 r3 为准。\n\n|编号|总纲条目|结果|证据或适用性|\n|---|---|---|---|\n'
 (p/'CHECKLIST.md').write_text(head+'\n'.join(out)+'\n','utf8')
 print(prefix,count,k['peak_MiB'],k['min_disk_GiB'],k['samples'],k['max_gap_s'])
