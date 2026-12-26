# M02 教学楼与连廊 · 自检记录

2026-12-20　｜　P2 独立原型 R4　｜　PASS 52 · FAIL 0 · PENDING 2 · N/A 13

本表覆盖 M02 原型。A、B 栏涉及原场地的结论沿用 M01 单场检查点，本轮用体检脚本重验几何。表内场地的旧图、check.json、paint.json 及 inventory.json 见 reports/M01/single 及其 blender 目录。当前场地几何见本目录 geometry.json，P2 几何见 r4/geometry.json。正式落位待核，计入 [阶段报告](REPORT.md) 的未决项。

|编号|总纲条目|状态|证据与限制|
|---|---|---|---|
| A01 | 新图台账登记率 100%，来源、日期、用途、体块齐全。 | PASS | 外部新增 0。assets/refs/INDEX.csv、docs/M02_TEACHING.md 逐处定位。生成图见 r4/times.csv 和 playback_check.json。 |
| A02 | 基线 33 要素、11 待核，增减有修订记录。 | PASS | 33→31，11 项待核。docs/site_features.json 修订与 AGENTS §15 |
| A03 | TRACK_A 原点，+Y 南、−Y 北、−X 东、+X 西。 | PASS | TRACK_A 中心为零，+Y 南、−X 东。docs/SITE_PLAN.md |
| A04 | 10 个像素点经单应往返误差 ≤0.01 px。 | PASS | 10 点最大 1.14e−13 px。docs/M01_MEASUREMENTS.md |
| A05 | 正式集合未重测暂定体块为 0。 | PASS | 新增正式体块 0，独立 P2 在正式场地可见实例 0。r4/geometry.json。 |
| A06 | FB、EC、NW_STRIP 独立隔离标记。 | PASS | 图外 FB、EC 排除，NW_STRIP 未新增实体。scripts/test_site_geometry.py、test_teaching.py。 |
| A07 | 总图三文件同版且 VERIFY RESULT OK。 | PASS | M01 定版的 31 项与 11 待核沿用，未变更总图三件。reports/M01/plan.log。 |
| A08 | 每栋正式建筑 ≥1 来源及 ≥1 定位依据。 | PASS | 029、034、103、188、266 秒与 SAT-01 支持 P2 原型。正式建筑 0，缺柱脚定位，按 M02 规则隔离。见 projection.png、docs/M02_TEACHING.md。 |
| A09 | 2018 图用于现校区体量或定位的记录为 0。 | PASS | 未沿用 2018 旧址体量或布局。docs/M02_TEACHING.md。 |
| B01 | R=15、直段 52.8、6 道×1.22 m，误差 ≤0.02 m。 | PASS | 15、52.8、6×1.22 m，道距最大偏差 0.00000054 m。geometry.json 与 scripts/site_geometry.py |
| B02 | 外缘 X=±22.32、Y=±48.72 m，误差 ≤0.02 m。 | PASS | 外缘 ±22.32、±48.72 m，最大偏差 0.00000123 m。geometry.json |
| B03 | &#124;X&#124;<12.34 时 Y=-26.4-sqrt(22.32²-X²)，25 点最大误差 ≤0.02 m。 | PASS | 最大偏差 0.003204 m。geometry.json |
| B04 | 13 环、7 条 0.05 m 白线、6 道、1 mesh、2 材质，无叠面。 | PASS | 13 环、7 线、单网格双材质，共边，线宽误差 ≤0.00000115 m。geometry.json、detail_turn.png |
| B05 | FIELD X[-13.65,13.15]、Y[-27.6,29.8]，57.4×26.8 m，误差 ≤0.02 m。 | PASS | 26.8×57.4 m，边界最大偏差 0.00000077 m。geometry.json、check.json |
| B06 | 中圈半径 5.05 m，罚球区 18.1×12.0 m，球门区 9.3×1.8 m，映射误差 ≤2 texels。 | PASS | 半径 5.05，区宽深 18.1×12、9.3×1.8 m。共 28 处线位，最大 0.3429 texel。paint.json、check.json |
| B07 | 三篮球场 X[-43.3,-28.3]，误差 ≤0.02 m。 | PASS | 共用网格，X −43.3 至 −28.3，三场最大偏差 0.00000153 m。geometry.json |
| B08 | CT-1、CT-2、CT-A 的 Y 依次 [-50.9,-22.9]、[4.8,33.2]、[35.6,63.6]，右端推定标记保留。 | PASS | 三组 Y 坐标与左栏一致。CT-A 南端推定。check.json、docs/ASSUMPTIONS.md |
| B09 | 后两场间距 2.4 m，误差 ≤0.02 m。 | PASS | 净距 2.4 m，偏差 0.00000229 m。geometry.json |
| B10 | 蓝场专属划线有线型证据、残差和重测记录。 | PENDING | 最佳 6/17，RMS 1.11 m，依总纲保留中性无划线面。docs/M01_MEASUREMENTS.md |
| B11 | 基底、南路、校园铺装、广场道路带及外圈、绿化、球场跑道及内场、足球场顶面 Z=0/0.03/0.06/0.08/0.09/0.10/0.12 m，误差 ≤0.001 m，各板底至 0。 | PASS | 抽测 8 对象，最大误差 <0.000001 m。无旧南路，不设 0.03 m 板。geometry.json |
| B12 | 场地相机 clip_start=0.5–1.0 m。 | PASS | M01 0.75 m，审查相机 0.55 m。geometry.json、r4/zones.json。 |
| B13 | 俯视、45 度和低空连续 48 帧，闪面、漂浮、穿插为 0。 | PASS | M01 俯视、45°、低空各 48 帧沿用，见 reports/M01/single/blender/motion0–2.jpg。本次重跑场地几何检测。 |
| B14 | GROVE 为铺装与树池，无整片草坪。 | PASS | 铺装与 24 个推定树池。top.png、detail_pits.png |
| C01 | Blender 进程 ≤1。 | PASS | MCP 各批前后核对单实例。r4/resources.csv 第 4 列记录作业中受监测进程存活数。 |
| C02 | 并发渲染 ≤1。 | PASS | 渲染调用前核对 RENDER 为空，逐次同步等待。scripts/m02_mcp.py、r4/mcp.jsonl。 |
| C03 | 每秒采样记录，显存峰值 ≤6 GB、内存峰值 ≤10 GB。 | PASS | R4 共 868 点，批内最大间隔 0.3965 s。整卡 5602 MiB、进程 RSS 1759.59 MiB。R1 初次探测曾有 1.086 s 间隔，修正采样后复测。r4/stats.json。 |
| C04 | C: 剩余 ≥20 GB，F: 可用量超过本批估算的 1.2 倍。 | PASS | R4 最低 C 57.017 GiB、F 14.715 GiB。按单批预留 1 GiB 仍高于 1.2 倍。r4/resources.csv。 |
| C05 | 单栋外壳按求值后三角面合计 ≤80k。 | PASS | P2 全装配含植被 76,760 tris，余量 3,240。r4/geometry.json。 |
| C06 | 道具 ≤5k、植被原型 ≤3k tris。 | PASS | 植被最大 1,854 tris，横幅 1,920，散落物每组 44。r4/geometry.json。 |
| C07 | 同型数量 >3 时共享 mesh，独立重复副本为 0。 | PASS | 34 份源网格，350 个重复实例。30 组窗、14 段标准栏杆和 10 根圆柱按类型共享，重复网格组 0。r4/instances.json、scripts/test_teaching.py。 |
| C08 | 贴图默认最长边 ≤2048，未经批准超限为 0。 | PASS | 尺寸超限 0，新增横幅 2048×176。r4/audit.json、scripts/m02_banner.py。 |
| C09 | 新材质、贴图组、节点组 use_fake_user=True，重开后缺失为 0。 | PASS | 37 个 M02 材质与横幅图像检查 fake user，横幅已内嵌。无新增独立节点组。重开引用缺失 0。scripts/test_teaching.py。 |
| C10 | 未缓存高开销修改器、物理毛发、流体均为 0。 | PASS | P2 构件修改器 0，无毛发或流体。r4/audit.json、scripts/test_teaching.py。 |
| C11 | 各空间分区单独切换，其他区域依赖缺失为 0。 | PASS | 九区逐一隐藏再恢复，其他网格及材质引用正常。显示 357 个网格含审查地面。r4/zones.json。 |
| C12 | 另选 3 个机位，缺背面、单镜删面、悬空为 0。 | PASS | detail_rear、detail_threshold、detail_garden 三个附加机位未见缺背面、悬空和按镜删面。连接端封边标推定。 |
| C13 | 每次重要改动保留独立 JSON 与七项差值。 | PASS | R1–R4 保存前后 JSON。各版七项差值见 REPORT.md，实例化率使用未二次舍入的差值。 |
| C14 | 未计划 tris、体积或加载耗时增长 >20% 时有对象级归因和处理证据。 | PASS | R3 横幅图像块 377012 B、网格块 105312 B。R4 塔 +60、花箱合计 +64、源库 +80 tris。加载 +0.08 s，另测读盘解压 15 次。已排查对象，未确定加载波动原因。r4/size_check.json、REPORT.md。 |
| C15 | MCP 操作有记录，后台运行时 GUI 数量为 0。 | PASS | MCP 分批日志见 r1–r4/mcp.jsonl。没有 Blender 后台实例，无鼠标键盘或桌面操作。 |
| C16 | 骨架重建有授权且 .bak 可读取。 | N/A | 沿用 M01 骨架。仅在未来另行授权重建时适用。 |
| D01 | 正背左右俯视和45度共六张 960×540 实渲图。 | PASS | R4 六张 960×540，逐张看图。r4/six.jpg 与 r4/playback_check.json。 |
| D02 | 每镜 ≥2 类尺度参照，标注帧号和对象。 | PASS | 000–047 柱网和窗带，048–095 栏杆和花箱，096–143 平台、柱网与塔窗。r4/reel0–2.jpg。 |
| D03 | 每阶段 ≥3 处不同成因的材质变化，有裁切图。 | PASS | 窗台冲刷、塔身涂层风化、栏杆磨损。r4/crops.jpg 01–03 与 REPORT.md。 |
| D04 | 每阶段 ≥3 处使用痕迹，表现模块按更高门槛执行。 | PASS | 花箱落瓣、校训横幅、上悬窗与窗帘。r4/crops.jpg 04–06 与 REPORT.md。 |
| D05 | 同图可辨直接光、软影、间接光或环境色渗三类现象。 | PASS | detail_passage.png 可见直射地面、栏杆软边投影、檐下环境补光。暖色反弹为灯光近似。 |
| D06 | 下午影向 ΔY<0、ΔX<0、&#124;ΔY&#124;>&#124;ΔX&#124;，太阳目标 38°，测量容差 1°。 | PASS | 太阳 37.9944°，光源方向 (0.1576, 0.7722, 0.6156)，影向 −X、−Y，南北分量大。r4/zones.json。 |
| D07 | 远中近三处同类表面对比逐级降低，远景灰蓝，附取样。 | N/A | M12 空气透视取样 |
| D08 | 玻璃主体镜头 ≥3 块窗面可辨天空、树或对楼。 | PASS | detail_windows.png、detail_bridge.png 至少三格窗能辨云层。玻璃使用环境反射与程序云层，未虚构对楼。 |
| D09 | 相邻五树 ≥3 种尺度或冠形组合，连续同变换 ≤2。 | N/A | M10 树阵 |
| D10 | 地面有 ≥4 类可定位使用痕迹，附俯视与低机位裁切。 | PASS | 沿用 M01 俯视和低空的四类地面痕迹对照 reports/M01/single/blender/wear.jpg。本轮另有花箱边落瓣。 |
| D11 | 每组道具有使用动作和相邻关系说明，漂浮堵路为 0。 | N/A | M11 道具 |
| D12 | 混凝土、涂料、玻璃、金属、塑胶、草地有可区分的材质参数。 | PASS | 粗糙度基值为方柱 0.72、涂层 0.79、玻璃 0.12、钢 0.30、塑胶 0.85、草地 0.95。scripts/m02_materials.py、m01_site.py。 |
| D13 | 同图连续三次相同污渍图案为 0。 | PASS | 四种窗台流痕与四种花箱变化，逐图未见同一污渍三连。r4/detail_windows.png、detail_tower.png。 |
| D14 | 校名校训逐字匹配，缺字镜像错字为 0。 | PASS | 正面逐字核对「怀天下 行仁爱 向未来」，背面素布。无校名入镜。r4/detail_motto.png、scripts/test_teaching.py。 |
| D15 | 前五镜下午，末镜渐亮，非设计性单帧明灭为 0。 | N/A | M12 六镜照明 |
| E01 | 六段与主提示词逐帧一致。 | N/A | M12 正式时间线 |
| E02 | 每镜 ≥48 帧连续回放，跳切、穿模、异常抖动为 0。 | PASS | 三个诊断镜头各 48 帧，两处计划切镜。外廊修复后未见镜内跳切、穿模或异常抖动。r4/reel_check.json。正式镜头 M13 复验。 |
| E03 | 预览 960×540、24fps、1440 帧、60 秒。 | N/A | M13 全长预览 |
| E04 | 每镜 ≥3 张 EEVEE 1080p 图，采样 ≥64。 | PASS | 本轮三段各 48 帧 EEVEE 1080p、64 采样，另有 15 张静帧。正式六镜在 M13 复验。r4/times.csv、zones.json。 |
| E05 | Cycles 仅 3–5 张关键帧，OPTIX、tile 128、采样 ≤256。 | N/A | M13 如启用关键帧 |
| E06 | 长渲范围、耗时和存储计划有甲方确认记录。 | N/A | M14 长渲授权 |
| E07 | 每批 ≤300 帧，清单无重叠遗漏，检查点可读。 | PASS | 两种输出各 144 帧，按 000–143 唯一编号复核，048–095 用修复版。两片逐帧解码各得 144 张独立画面。r4/playback_check.json。 |
| E08 | EXR 0001–1440，1920×1080，颜色通道 HALF，逐张可解码。 | N/A | M14 EXR |
| E09 | AgX，EXR 保留场景线性数据，观看版只应用一次显示变换。 | N/A | M14 线性 EXR 输出。M02 观看片使用 AgX 显示图。 |
| E10 | 成片 1920×1080、24fps、1440 帧、60 秒，无坏帧。 | N/A | M14 成片 |
| E11 | 依赖打包或相对路径，missing_dependencies 为 0。 | PASS | 正式场地 15 张相对路径贴图。独立原型仅内嵌横幅，外部依赖缺失 0。r4/zones.json、standalone.json。 |
| E12 | 脱离原目录重开，成功渲染 S1、S4、S6 各一帧。 | N/A | M14 脱离原路径测试正式镜头 |
| E13 | 异机打开并试渲，附日志与图片，未测标 PENDING。 | PENDING | 异机打开与试渲尚未进行。同机独立文件回读记录见 r4/playback.json。 |
