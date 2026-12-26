# 龙华高级中学 · M01 场地、跑道与球场

**方案 B　｜　2026-12-19　｜　单操场版，提交阶段验收**

已通过 Blender MCP 保存并重开审核主文件。仅按 SAT-01 影像与推定校园板的交集施工，隔壁学校 FB、图外 EC 均已排除。场内仅一座田径场，含一片足球场，另有三片篮球场。大面积铺装为后续建筑的预留地。未变更建筑、未付费、未启动全片预览或长渲。

[六视角](blender/six.jpg)　[材质中检](blender/details.jpg)　[俯视与低机位裁切](blender/wear.jpg)　[6 秒检查视频](blender/M01_checks.mp4)　[逐项清单](CHECKLIST.md)　[审计](blender/audit.json)　[网格回读](blender/geometry.json)

## 交付和核对范围

- 项目根目录 longhua_school.blend，Blender 5.3.1，场景 LonghuaHighSchool。15 张相对路径 PNG 在 assets/textures/site/single。Longhua_M01.zip 按根目录结构收录工程、贴图、资料、检查图和清单，解压后保持目录结构。包内 SHA256SUMS 用于核对文件。
- [M01_single.glb](M01_single.glb) 为便携模型。40 节点、15 组几何、7,575 tris、13 张内嵌图。省略隐藏的两三角面占位板、定位线、灯光相机和 Blender 专用节点。起跑编号烘焙入色图。[解码检查](check.json) 和 [正射检查](sport.png) 仅用于几何对照。
- [复测记录](../../../docs/M01_MEASUREMENTS.md)　[推定清单](../../../docs/ASSUMPTIONS.md)　[现行总图](../../site_plan.png)　[验证日志](../plan.log)。数据库 33→31 个要素、11 条待核，VERIFY RESULT OK。
- 工程变更含 AGENTS.md、docs 下的场地库、推定、复测、总图说明、VISION 与 shotlist 范围说明，以及 reports/site_plan.png、site_plan.json。主要脚本包括 remeasure_site、make_site_plan、site_common、site_geometry、make_site_textures、m01_site、refine_site_materials、test_site_geometry、audit_scene、render_six_views、monitor_resources、make_contact_sheet、check_site_paint、site_manifest、check_m01_zones、export_m01_glb、check_m01_glb、m01_evidence。所有改动限定 M01。
- 主要输入为 SAT-01、tmp/sat_h7.json、VID1080_103s、已批准总图和设定书。坐标单位米，原点在 TRACK_A，+Y 南、−X 东。10 点单应往返最大 1.14×10⁻¹³ px。**模型与数据库的差值不代表现场精度**，卫星拟合 RMS 约 0.225 m。

## 复测、修复及保留项

|对象|处理与证据|
|---|---|
|TRACK_A|R 15 m，直段 52.8 m，6 道×1.22 m，外廓 44.64×97.44 m。单网格 13 环双材质、7 条 5 cm 嵌线。北弧 25 点最大偏差 3.204 mm，小于 20 mm。|
|FIELD、CT|足球场 26.8×57.4 m。三篮球场共用网格，宽 15 m，长 28、28.4、28 m。三场及球场边界最大偏差 0.00000153 m。28 处线位从最大 1.8028 降至 0.3429 texel，见 [涂装检测](paint.json)。|
|CT-2、CT-A|阴影内亮峰不稳定，保留 CT-2 原测 Y 4.8–33.2 m，原测不确定性约 ±0.5 m。CT-A 从 35.6 起，净距 2.4 m，南端 63.6 m 为推定。|
|蓝场、南路|蓝场约偏转 7.55°，最优模板仅解释 6/17 峰，RMS 1.11 m。BLUE_CT 中性无专属划线，与 NW_STRIP 定位线隔离。旧 ROAD_S 边界作废，三剖面不足以确认路缘，未建实体。后续需无遮挡的蓝场与南侧路缘照片。|
|北广场|CT-1 缓冲区同高交叠由 60 m² 降至 0，见 [GLB 交集计算](check.json)。树池数量与布置暂拟，24 个共用网格，土面和石边留出中部通道。|
|起跑线|[首版](blender/pass1/detail_line.png) 编号底色成块且线条重印。[修订版](blender/detail_line.png) 以透明编号叠加无字底，Workbench 使用预烘焙版。材质接线已加入体检。|
|道路|重复图案改为两条路各用一张独立贴图，UV 两轴端点偏差 0。[原诊断视角](blender/road.png) 拍到地板边界，补拍 [道路透视](blender/wear_road.png) 复核。|

## 画面与运动

![场地材质](blender/details.jpg)

[正](blender/front.png)　[背](blender/back.png)　[左](blender/left.png)　[右](blender/right.png)　[俯](blender/top.png)　[45°](blender/45.png)。逐张核对 960×540 Workbench 图，四侧略俯以看清地表。EEVEE 1920×1080 共 15 张，含 6 张主中检、3 张辅助图、6 张补拍。64 采样、AgX、仅 SUN_Day，太阳高度误差 0.00557°，影向 −Y 为主、−X 为辅。建筑投影、树荫与远景空气感留到相应模块。

![五处地面痕迹](blender/wear.jpg)

|类别|图名与位置|成因或表现|
|---|---|---|
|使用 01|detail_paint 下中、over_paint 中央|罚球区小弧线模拟转身蹭痕|
|使用 02|detail_goal 中下、over_goal 门线前|守门区域反复踩踏产生不均匀黄斑|
|使用 03|detail_turn 中部、over_turn 最内道|高频弯道摩擦导致红色变浅|
|环境 04|detail_pits 左下、over_pits 石边外|干叶沿背风边散落，位置与数量为美术推定|
|材质 01|detail_oval 中场|交替修剪的草带呈不同明度|
|材质 02|detail_pits 左上与右侧|错缝铺砖、石边、土面有不同颗粒和粗糙度|
|材质 03|wear_road 左中、over_road 上中|沥青局部修补留下偏方形的接缝和色差|

连续测试 24 fps，000–143。各段独立，048 与 096 为预设切机。逐段看过 48 帧联系表。各段相邻帧灰度平均绝对差的最小值均大于 0，最大值低于段内中位数的两倍，目检未发现明显闪面、漂浮或穿插。该检查不能排除所有细小闪烁。

|帧号|路径与尺度参照|帧差最小 / 中位 / 最大|
|---|---|---|
|[000–047](blender/motion0.jpg)|俯视，足球场宽 26.8 m、篮球场宽 15 m|4.82 / 4.98 / 5.02|
|[048–095](blender/motion1.jpg)|斜掠，弯道半径 15 m、篮球场长 28–28.4 m|5.09 / 5.14 / 5.31|
|[096–143](blender/motion2.jpg)|低空，跑道道距 1.22 m、白线 0.05 m，侧方草地与跑道相接|3.40 / 3.53 / 4.85|

## 体检与预算

[首轮](blender/audit_prev.json)　[修订](blender/audit.json)　[资源原始数据](blender/resources.csv)　[帧时](blender/stats.json)　[解码与峰值](blender/evidence.json)　[分区切换](blender/zones.json)　[MCP 日志](blender/mcp.jsonl)

|指标|单场首轮|本版|差值|
|---|---:|---:|---:|
|对象|50|50|0|
|三角面|7,577|7,577|0|
|重复网格组|0|0|0|
|体检实例化率|4.8%|4.8%|0 个百分点|
|贴图 MP|15.35|18.22|+2.87|
|工程 MiB|0.29|0.30|+0.01|
|重开 s|0.12|0.09|−0.03|
|整卡显存峰值 MiB|4,411|4,746|+335|
|Blender 工作集峰值 MiB|765.66|547.39|−218.27|
|六图均值 s|0.0952|0.0622|−0.0330|
|同组 6 张 EEVEE 均值 s|1.3062|1.0349|−0.2713|
|连续帧均值 s|0.06407|0.06432|+0.00025|
|C / F 空余 GiB|未留同口径快照|57.957 / 17.324|无法计算|

从更正前 v2 到首轮已减 3 对象、5,696 tris。最早骨架为 8 对象、2 tris。现有 17 网格数据块、25 材质、5 相机、3 灯。体检实例化率分子为 2 份共享网格，分母为 42 个网格对象，实际共 27 个对象复用。贴图增长来自无字橡胶底及分路贴图。缺失依赖、重复组、孤立网格、警告均为 0。9 个分区逐一切换并恢复。全组 15 张 EEVEE 均值 1.0134 s，同机位主中检 P95 1.1485 s。渲染按单进程串行执行，未外推长片预算。

首次空闲探测整卡 7,488 MiB，超过 6 GiB，暂停作业。降至 2,256 MiB 后才继续。峰值按两轮实际作业采样统计，显存为整卡占用，内存仅统计 Blender 工作集。采样目标 0.85 秒，个别间隔超过 1 秒，任务间不连续。未将瞬时峰值保证写入结论。

**自检 67 项，44 PASS，0 FAIL，3 PENDING，20 N/A。** B10 缺判型证据，C03 缺完整逐秒采样，E13 未异机试渲。当前仅完成原目录重开和包内字节校验，未完成跨目录正式镜头或异机验证。详见 [逐条记录](CHECKLIST.md)。

## 检查点与续接

本版 SHA-256 为 5f34c258c1de09299e728876dbe28a71a13657005f1cce14b9f917a5a27f7fe0。回退优先把本版包解压到独立目录。若需比较首轮，将 blender/pass1/longhua_school.blend 与其 single/ 下贴图置于同一独立工程的根目录和 assets/textures/site/single/。../base 为原始骨架，../v2 为范围更正前快照，均保留作追溯。不要把旧双场版用作续建基础。

下一阶段待授权 M02 教学楼与连廊。拟核对视频和立面照片，复用 scripts/prototype_teaching.py，在独立原型集合制作白灰墙、鲑粉窗套、架空圆柱、连廊与花箱。保留 3.9 m 层高、8.4 m 柱网为推定。每个主要立面至少两张参考，单栋外壳 ≤80k tris，共享窗栏网格，定位不明只交原型。未开始建筑制作。
