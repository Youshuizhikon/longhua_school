"""Versioned scope-limited report. Run after campus_verify.py."""
from site_common import ROOT
from pathlib import Path
import re,collections,json,hashlib,csv
base=ROOT/'reports/CAMPUS'
d=base/'r4'
get=lambda path:json.loads(path.read_text('utf8'))
k=get(d/'stats.json')
sha=lambda p:hashlib.sha256(p.read_bytes()).hexdigest()
items=re.findall(r'^- \[ \] ([A-E]\d\d) (.*)',(ROOT/'docs/EXECUTION_PROMPT.md').read_text('utf8'),re.M)
assert len(items)==67
notes={
'A01':'沿用原参考台账与补充视频帧。本次没有导入新外部图片，视频原发布地址和日期仍有缺项。',
'A02':'按 AGENTS §15 更新基线。31 要素与 11 待核，未改库。',
'A03':'沿用 M01 单场坐标，extent.json 重读。',
'A04':'10 点最大误差 %.3g px。'%k['control'],
'A05':'全部试摆保留在独立文件内。主文件哈希相同。',
'A06':'AGENTS §15 排除 FB、EC，另排除 NW_STRIP。',
'A07':'比对 VIDEO_REVIEW/roof/recheck 三文件哈希相同，原隔离运行 VERIFY RESULT OK。',
'A08':'未向主工程落位。宿舍三组轮廓投影均超限，身份未核。',
'A09':'无 2018 年影像定位。',
'B10':'三模板最优只解释 6/17。独立屋顶色块保留素面。',
'B12':'两机近裁剪沿用 0.6 m。',
'B13':'俯视、45° 为单张，连续 48 帧仅检整校抬升。M01 另有单场检查，未做三条独立新轨迹。',
'B14':'保留 24 处树池与原铺装。',
'C01':'MCP 单进程，PID 19004。调用前后均核对。',
'C02':'单连接命令串行等待，逐作业查 RENDER 状态。',
'C03':'工作集与整卡峰值 %s MiB。采样最大间隔 %.4f 秒。'%(k['peak_MiB'],k['max_gap_s']),
'C04':'C、F 盘最低 %s GiB。本次独立批次预算小于 1 GiB。'%k['min_disk_GiB'],
'C05':'P2 总计 76,760。四边院外壳 9,440 沿用 M04/r3/M03Q.json。折段加直翼及门厅 58,808。',
'C06':'树 2,660，花箱最高 1,854，新小件最高不超过 2,892。原型面数见 toggle.json。',
'C07':'0 组重复网格，覆盖率 98.62%。',
'C08':'18.58 MP，超 2048 为 0。',
'C09':'重开清单一致，16 图内嵌，新增材质假用户缺失 0。',
'C10':'audit.json 无重修改器。',
'C11':'22 组逐一切换，清单差异 0。',
'C12':'反向、侧向与斜俯检查。解决步道悬空，未做所有表面和构件的支承分析。',
'C13':'各版 audit.json 及 audit_prev.json，另见 stats.json。',
'C14':'r1 植被和重复构件面数增量见 zones.json，r2 增加 18.59 MiB 主要为 15 张外链贴图内嵌。',
'C15':'每次调用记录在 mcp.jsonl，全程无后台 Blender。',
'C16':'未重建骨架。',
'D01':'逐一查看 front、back、left、right、top、45。',
'D02':'抬升 1–48 帧有篮球场、行道树和立面开间。',
'D03':'crops.jpg 01–03，种植土、草皮色带、深窗与塔面。',
'D04':'crops.jpg 04–06，晾晒、检修设备、花箱与长凳。',
'D05':'fromTrack.png 草坪直射、廊架投影和塔下天光。',
'D06':'37.994°，影向 X、Y 均负，Y 绝对值更大。',
'D07':'台面试摆未加入校外远山或远景雾化。',
'D08':'尚未在整校试摆对三块玻璃逐块验证反射。',
'D09':'234 株乔木，三种冠形。逐五株检查连续缩放与角度。',
'D10':'地面仍沿用 M01，四类痕迹近景取证未齐。',
'D11':'两片场地共用支架，跑道、三球场和主路低位顶点未侵入。座椅和连廊接口待现场复核。',
'D12':'沿用原型涂料、玻璃、塑胶、混凝土与草皮。新增金属和深窗的粗糙度、金属度分开设置。',
'D13':'未完成整校近景重复污渍检查。',
'D14':'未新增文字，原型校训被角度遮挡，正式标识待独立检查。',
'D15':'仅午后抬升试镜，无黄昏灯光段。',
'E02':'本次试镜有 48 帧，六段正式镜头未制作完毕。',
'E04':'本轮为 8 张 1080p 检查图和一条试镜。未达到六镜验收范围。',
'E09':'使用 AgX 和 64 采样，试镜使用显示输出 PNG，未生产 EXR。',
'E11':'16 张内嵌贴图，无外部依赖缺失。',
'E12':'已脱离当前文件夹在 tmp/campus_portability_r4 重开渲染总览。尚无 S1、S4、S6 成片。',
'E13':'仅同机换目录，异机尚未测。'}
states=collections.Counter();table=[]
pending='A01 A08 B10 B13 C12 D08 D10 D11 D13 D14 E02 E04 E12 E13'.split()
for key,line in items:
    status='PENDING' if key in pending else 'N/A' if key in ('C16','D07','D15') or (key.startswith('E') and key!='E11') else 'PASS'
    states[status]+=1
    text=notes.get(key,'继承 M01 单场与 M04/r3/site.json 检测，场地未改。另查 extent.json。' if key.startswith('B') else '不在本次试摆授权范围，未启动长渲。')
    table.append('| '+key+' | '+line.replace('|','&#124;')+' | '+status+' | '+text+' |')
trees=get(d/'toggle.json')['trees']
assert len(trees)==234 and min(len({tuple(t[1:]) for t in trees[i:i+5]}) for i in range(len(trees)-4))>=3
tot='，'.join(a+' '+str(v) for a,v in states.items())
(d/'CHECKLIST.md').write_text('# 独立鸟瞰试摆检查清单\n\n'+tot+'。仅评估试摆，未验收正式 M05。红线与清单冲突时应用 AGENTS §15 单场更正。\n\n|编号|检查项|状态|证据与范围|\n|---|---|---|---|\n'+'\n'.join(table),'utf8')
prev=get(base/'r3/stats.json')
numbers=['对象','求值三角面','网格数据块','重复组','历史实例化率','共享对象占比','贴图 MP','文件 MiB','加载秒','显存峰值 MiB','进程内存峰值 MiB','六视角秒/帧','光影中检秒/帧','Workbench 连续秒/帧','C 盘最低 GiB','F 盘最低 GiB']
def vals(k):return k['current']+k['peak_MiB'][::-1]+[k['six'][1],k['detail'][1],k['motion'][1]]+k['min_disk_GiB']
rows=['| %s | %s | %s | %+.5g |'%(n,a,b,b-a) for n,a,b in zip(numbers,vals(prev),vals(k))]
print(tot)

report=f"""# 龙华高级中学整校鸟瞰　r4

2026-12-25　方案 B　SAT-01 单场　独立空间试摆

[工程](Campus.blend) · [1080p 抬升短镜头](Campus_1080p.mp4) · [正交总览](hero.png) · [空中透视](aerial.png) · [跑道视点](fromTrack.png) · [庭院](garden.png)

![校园](hero.png)

## 本轮结论

单场教学楼、竹石庭院、宿舍与架空廊可以在同一份模型中检查。跑道中段的明暗分界、粉塔和暖色连廊都可辨。建议用空中透视解释校区轮廓，再从跑道看向粉塔和庭院。俯视时北翼色块仍较空，宿舍首层偏暗。近看外机与衣物是简化几何，后续需要单独优化。没有启动 60 秒全片，未付费。

**定位仅用于比较。** 两段高楼与转折的外墙脚还无法测准。T1、A、B2 的六点试算 RMS 为 15.05、33.01、47.66 px，最大为 25.63、78.89、79.85 px。每组只有四个屋顶轮廓和两个疑似底边点，未达到六个可靠点和 3 px 的门槛。A 只代表折角区域，不将其认定为 LONG_A。校门、食堂、风雨操场和图书馆用途未锁定。高度与位置不写入主库，不作 M05 放样依据。

[证据和参数](../../../docs/CAMPUS_STUDY.md) · [投影叠图](oblique.png) · [投影数值](oblique.json) · [参考视频记录](../../VIDEO_REVIEW/REMEASURE.md) · [原始场地检测](../../M04/r3/site.json)

## 验收及差值

[逐项检查](CHECKLIST.md) 共 67 项，{tot}。PASS 限定在本次范围内。PENDING 含定位、蓝场线型、反射和异机测试等。N/A 包含本次未授权的长渲环节。

|项目|r3|r4|差值|
|---|---:|---:|---:|
""" + '\n'.join(rows) + f"""

使用 Blender MCP 唯一会话 19004，单渲染任务。记录 {k['samples']} 次，批内采样间隔最高 {k['max_gap_s']} 秒。显存按整卡计，内存为 Blender 工作集。内嵌 16 幅贴图。全场数据中 3,004 / 3,046 个网格对象共享网格。模型分区共 22 组，开关前后无清单偏差。太阳高度 37.994°，光线方向约 (−0.158, −0.772, −0.616)。

- r1 相对多场景主档，试摆文件增加 858,274 三角面。植被分区占 666,962，含树、花、草，使用共享网格。独立文件只带试摆涉及的原型，统计范围不同。r1 至 r2 消除 DormBay1 与 DormBay4 的重复网格，内嵌原外链的 15 张场地图，体积增加 18.59 MiB。
- r3 至 r4 只调整镜头。复测 2,007,736 个顶点，排除展示底板、裁切边和边界导线。未发现越界顶点，跑道和篮球场 2.2 m 以下、主路 ROAD_M 4 m 以下无新增侵入顶点。顶点测试不涵盖跨越区域的整面或所有连接件。运动地面锚点包围范围最大偏差 0.00000153 m。跑道只保留 A，CT-2 跨度为 28.4 m。
- 对应原型与新构件的三角面合计分别为 P2 76,760、中翼 48,494、后翼 54,660、北翼 56,940、端塔 29,080、折角和直翼加入口 58,808。四边庭院含植物与铺装共 263,912，原型外壳为 9,440。234 株乔木使用 3 种共享冠形。
- [同机回读总览](readback.png) 平均通道差 {k['readback_rgb_mae']}。复制到 tmp/campus_portability_r4 后[异目录试渲](portable.png)平均通道差 {k['portable_mae']:.7f}/255。尚未在第二台机器验证。

## 镜头和检查图

[六视角](six.jpg) · [八个光影机位](detail.jpg) · [材质裁切](crops.jpg) · [修复对照](revision.jpg) · [48 帧接触表](contact.jpg) · [Workbench 预览](preview.mp4)

- 逐张查看正、背、左、右、顶和 45°，960×540。调整步道缓存、两片场地之间的篮架底座、路边灯柱、越界树冠与摄像机。俯视可见上部屋顶步道已收回边界。反向及两侧复核没有发现大块缺面。
- 光影机位均为 1920×1080，EEVEE，64 采样，AgX，光追开启。fromTrack 画面中部可辨连廊遮光、跑道和塔下灰空间。garden 左下是绿屋顶花床，右下是空调外机与设备。arc 左上转角显示阳台晾晒与扇窗。六处裁切见 crops.jpg。
- 静态鸟瞰为默认相机。可选 Q_Lift_48f 以 27 mm 镜头从 142 m 抬升至 165 m。1–48 帧均有可编辑变换。Workbench 与 EEVEE 各完成一段 24 fps 的 2 秒预览。两段均已逐帧解码。EEVEE 平均 {k['lift_s']} 秒/帧，原始 PNG 共 {k['lift_mib']} MiB。47 对相邻帧最大平均亮度跳变 {k['luma']}/255，绝对差范围 {k['frame_diff'][0]:.3f}–{k['frame_diff'][1]:.3f}，编码后各帧与原图最大平均通道差 {k['MAEmax']}/255。未见整帧明灭、跳切或近端截角。不能据此推算全片六镜成本。

## 复核与回退

[体检](audit.json) · [上版](audit_prev.json) · [统计](stats.json) · [分区](zones.json) · [切换与贴图](toggle.json) · [边界测量](extent.json) · [实例](instances.json) · [相机](lift.json) · [资源](resources.csv) · [帧时](times.csv) · [操作记录](mcp.jsonl) · [校验清单](SHA256SUMS.txt)

新增 scripts/campus_projection.py、campus_mcp.py、campus_build.py、campus_geometry.py、campus_render.py、campus_review.py、campus_verify.py、campus_report.py，另有 docs/CAMPUS_STUDY.md 与 reports/CAMPUS 各版产物。未改主文件、总图、原型和场地数据库。回退直接打开 longhua_school.blend，SHA-256 为 {get(d/'zones.json')['source']}。使用 Campus.blend 编辑试摆，勿用装配过程文件 assembly.blend 替代。下一步优先核实宿舍的墙脚、标高与转角对应，细化廊下可见接口，再决定各分区能否纳入正式工程。
"""
(d/'REPORT.md').write_text(report,encoding='utf8')
files=[f for f in sorted(d.rglob('*')) if f.is_file() and 'review' not in f.parts and f.name!='SHA256SUMS.txt']
(d/'SHA256SUMS.txt').write_text(''.join(sha(f)+'  '+f.relative_to(d).as_posix()+'\n' for f in files),encoding='utf8')
