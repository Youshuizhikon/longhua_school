# M03 自检记录 · 2026-12-25

52 PASS　｜　0 FAIL　｜　2 PENDING　｜　13 N/A

本表针对局部构造与试镜。场地未改，B 栏尺寸经 r2/site.json 复核，沿用图像证据和 check.json、paint.json 等记录见 reports/M01/single 及其 blender 目录。待定位条件见 docs/M03_LIBRARY.md。

|编号|总纲条目|状态|证据与限制|
|---|---|---|---|
| A01 | 新图台账登记率 100%，来源、日期、用途、体块齐全。 | PASS | 四张来源在 assets/refs/INDEX.csv，详见 docs/M03_LIBRARY.md。新增外部参考 0。 |
| A02 | 基线 33 要素、11 待核，增减有修订记录。 | PASS | 33→31，11 项待核。docs/site_features.json 修订与 AGENTS §15 |
| A03 | TRACK_A 原点，+Y 南、−Y 北、−X 东、+X 西。 | PASS | TRACK_A 中心为零，+Y 南、−X 东。docs/SITE_PLAN.md |
| A04 | 10 个像素点经单应往返误差 ≤0.01 px。 | PASS | 10 点最大 1.14e−13 px。docs/M01_MEASUREMENTS.md |
| A05 | 正式集合未重测暂定体块为 0。 | PASS | 正式场地新增待核建筑 0。r2/geometry.json 的 site_visible 为 0。 |
| A06 | FB、EC、NW_STRIP 独立隔离标记。 | PASS | FB、EC 排除，NW_STRIP 保持 M01 状态。scripts/test_site_geometry.py。 |
| A07 | 总图三文件同版且 VERIFY RESULT OK。 | PASS | M01 定版的 31 项与 11 待核沿用，未变更总图三件。reports/M01/plan.log。 |
| A08 | 每栋正式建筑 ≥1 来源及 ≥1 定位依据。 | PASS | 没有新增落位。145、148 秒及报道图支持局部构造，定位缺口见 docs/M03_LIBRARY.md。 |
| A09 | 2018 图用于现校区体量或定位的记录为 0。 | PASS | 未用 2018 图确定现址或体量。docs/M03_LIBRARY.md。 |
| B01 | R=15、直段 52.8、6 道×1.22 m，误差 ≤0.02 m。 | PASS | 15、52.8、6×1.22 m，道距最大偏差 0.00000054 m。r2/site.json 与 scripts/site_geometry.py |
| B02 | 外缘 X=±22.32、Y=±48.72 m，误差 ≤0.02 m。 | PASS | 外缘 ±22.32、±48.72 m，最大偏差 0.00000123 m。r2/site.json |
| B03 | &#124;X&#124;<12.34 时 Y=-26.4-sqrt(22.32²-X²)，25 点最大误差 ≤0.02 m。 | PASS | 最大偏差 0.003204 m。r2/site.json |
| B04 | 13 环、7 条 0.05 m 白线、6 道、1 mesh、2 材质，无叠面。 | PASS | 13 环、7 线、单网格双材质，共边，线宽误差 ≤0.00000115 m。r2/site.json、detail_turn.png |
| B05 | FIELD X[-13.65,13.15]、Y[-27.6,29.8]，57.4×26.8 m，误差 ≤0.02 m。 | PASS | 26.8×57.4 m，边界最大偏差 0.00000077 m。r2/site.json、check.json |
| B06 | 中圈半径 5.05 m，罚球区 18.1×12.0 m，球门区 9.3×1.8 m，映射误差 ≤2 texels。 | PASS | 半径 5.05，区宽深 18.1×12、9.3×1.8 m。共 28 处线位，最大 0.3429 texel。paint.json、check.json |
| B07 | 三篮球场 X[-43.3,-28.3]，误差 ≤0.02 m。 | PASS | 共用网格，X −43.3 至 −28.3，三场最大偏差 0.00000153 m。r2/site.json |
| B08 | CT-1、CT-2、CT-A 的 Y 依次 [-50.9,-22.9]、[4.8,33.2]、[35.6,63.6]，右端推定标记保留。 | PASS | 三组 Y 坐标与左栏一致。CT-A 南端推定。check.json、docs/ASSUMPTIONS.md |
| B09 | 后两场间距 2.4 m，误差 ≤0.02 m。 | PASS | 净距 2.4 m，偏差 0.00000229 m。r2/site.json |
| B10 | 蓝场专属划线有线型证据、残差和重测记录。 | PENDING | 最佳 6/17，RMS 1.11 m，依总纲保留中性无划线面。docs/M01_MEASUREMENTS.md |
| B11 | 基底、南路、校园铺装、广场道路带及外圈、绿化、球场跑道及内场、足球场顶面 Z=0/0.03/0.06/0.08/0.09/0.10/0.12 m，误差 ≤0.001 m，各板底至 0。 | PASS | 抽测 8 对象，最大误差 <0.000001 m。无旧南路，不设 0.03 m 板。r2/site.json |
| B12 | 场地相机 clip_start=0.5–1.0 m。 | PASS | 场地 0.75 m，庭院 0.50 m。r2/site.json、r2/site.json。 |
| B13 | 俯视、45 度和低空连续 48 帧，闪面、漂浮、穿插为 0。 | PASS | M01 俯视、45°、低空各 48 帧沿用，见 reports/M01/single/blender/motion0–2.jpg。本次重跑场地几何检测。 |
| B14 | GROVE 为铺装与树池，无整片草坪。 | PASS | 铺装与 24 个推定树池。top.png、detail_pits.png |
| C01 | Blender 进程 ≤1。 | PASS | 各批前后核单实例，批内追踪同一 PID，r2/resources.csv。 |
| C02 | 并发渲染 ≤1。 | PASS | 同步调用前检查渲染空闲。scripts/m03_mcp.py、r2/mcp.jsonl。 |
| C03 | 每秒采样记录，显存峰值 ≤6 GB、内存峰值 ≤10 GB。 | PASS | R2 采样最大批内间隔 0.4732 s，整卡峰值 5344 MiB、工作集 1425.93 MiB，R1 工作集 1513.35 MiB。r2/stats.json。 |
| C04 | C: 剩余 ≥20 GB，F: 可用量超过本批估算的 1.2 倍。 | PASS | 最低 C 56.181 GiB、F 11.746 GiB，本批按 1 GiB 预留。r2/stats.json。 |
| C05 | 单栋外壳按求值后三角面合计 ≤80k。 | PASS | 外壳求值合计 9440 tris，含窗墙、檐与入口。r2/geometry.json。 |
| C06 | 道具 ≤5k、植被原型 ≤3k tris。 | PASS | 植物最高 2816 tris，矮灯 380、单块景石 812，整体花池 4700。r2/geometry.json。 |
| C07 | 同型数量 >3 时共享 mesh，独立重复副本为 0。 | PASS | 41 份网格、345 个实例，337 个重复使用共享网格，重复组 0。r2/instances.json、audit.json。 |
| C08 | 贴图默认最长边 ≤2048，未经批准超限为 0。 | PASS | 未新增外部贴图，尺寸超限 0。r2/audit.json。 |
| C09 | 新材质、贴图组、节点组 use_fake_user=True，重开后缺失为 0。 | PASS | 31 个新增材质均核 fake user。无新增贴图及独立节点组，重开后依赖缺失 0。scripts/test_library.py。 |
| C10 | 未缓存高开销修改器、物理毛发、流体均为 0。 | PASS | 庭院对象无修改器，无毛发或流体，r2/audit.json。 |
| C11 | 各空间分区单独切换，其他区域依赖缺失为 0。 | PASS | 九组分别切换并恢复 345 个网格，其他组材质与引用正常。r2/zones.json。 |
| C12 | 另选 3 个机位，缺背面、单镜删面、悬空为 0。 | PASS | 额外机位 detail_reverse、detail_column、detail_over，未见镜头删面。345 对象支承高度检查未见悬空。背部为临时封边。 |
| C13 | 每次重要改动保留独立 JSON 与七项差值。 | PASS | R0–R2 逐版保留体检 JSON，见 REPORT.md 差值表和 r2/stats.json。 |
| C14 | 未计划 tris、体积或加载耗时增长 >20% 时有对象级归因和处理证据。 | PASS | R1 新增 176568 tris，R2 新增 26 株共享矮竹共 72100 tris，网格数不变。r1、r2 的 geometry.json。 |
| C15 | MCP 操作有记录，后台运行时 GUI 数量为 0。 | PASS | MCP 单通道，未启动后台 Blender，r1、r2 的 mcp.jsonl。 |
| C16 | 骨架重建有授权且 .bak 可读取。 | N/A | 沿用 M01 骨架。仅在未来另行授权重建时适用。 |
| D01 | 正背左右俯视和45度共六张 960×540 实渲图。 | PASS | 两轮各六张实渲，已逐图检查。r2/six.jpg、times.csv。 |
| D02 | 每镜 ≥2 类尺度参照，标注帧号和对象。 | PASS | 000–063 以横竖窗格、花池压顶、排水沟和檐下灯为尺度参照，r2/reel.jpg。 |
| D03 | 每阶段 ≥3 处不同成因的材质变化，有裁切图。 | PASS | 檐口雨痕、景石根部湿色、池壁灰缝。r2/crops.jpg 01–03。 |
| D04 | 每阶段 ≥3 处使用痕迹，表现模块按更高门槛执行。 | PASS | 门扇拉手与防撞点、路口矮灯、干竹叶。r2/crops.jpg 04–06。 |
| D05 | 同图可辨直接光、软影、间接光或环境色渗三类现象。 | PASS | detail_column 和 detail_reverse 同图可辨日照、柔边投影、檐下环境补光，启用快速全局照明。 |
| D06 | 下午影向 ΔY<0、ΔX<0、&#124;ΔY&#124;>&#124;ΔX&#124;，太阳目标 38°，测量容差 1°。 | PASS | 37.9944°，影向 −X、−Y，南北分量大。r2/geometry.json。 |
| D07 | 远中近三处同类表面对比逐级降低，远景灰蓝，附取样。 | N/A | M12 空气透视取样 |
| D08 | 玻璃主体镜头 ≥3 块窗面可辨天空、树或对楼。 | PASS | r2/detail_mirror.png 连续至少三格可辨竹、石、白檐，已回读验证三探针。r2/zones.json。 |
| D09 | 相邻五树 ≥3 种尺度或冠形组合，连续同变换 ≤2。 | N/A | M10 树阵 |
| D10 | 地面有 ≥4 类可定位使用痕迹，附俯视与低机位裁切。 | PASS | M01 四类地面使用痕迹沿用，见 reports/M01/single/blender/wear.jpg。另有本次池边落叶。 |
| D11 | 每组道具有使用动作和相邻关系说明，漂浮堵路为 0。 | N/A | M11 道具 |
| D12 | 混凝土、涂料、玻璃、金属、塑胶、草地有可区分的材质参数。 | PASS | 混凝土柱 0.72、白檐 0.75、玻璃粗糙度由节点变化，深色金属 0.43。原塑胶 0.85、草地 0.95。scripts/m03_materials.py、m01_site.py。 |
| D13 | 同图连续三次相同污渍图案为 0。 | PASS | 使用世界坐标噪声与变化的落叶组，实渲未见同污渍连续三次。r2/details.jpg、crops.jpg。 |
| D14 | 校名校训逐字匹配，缺字镜像错字为 0。 | PASS | 本轮无新增文字，沿用 M02 校训核对。r2/teaching.json、scripts/test_teaching.py。 |
| D15 | 前五镜下午，末镜渐亮，非设计性单帧明灭为 0。 | N/A | M12 六镜照明 |
| E01 | 六段与主提示词逐帧一致。 | N/A | M12 正式时间线 |
| E02 | 每镜 ≥48 帧连续回放，跳切、穿模、异常抖动为 0。 | PASS | 庭院试镜 64 帧一镜到底，未见异常跳切、穿模或抖动。r2/reel.jpg、reel_check.json。 |
| E03 | 预览 960×540、24fps、1440 帧、60 秒。 | N/A | M13 全长预览 |
| E04 | 每镜 ≥3 张 EEVEE 1080p 图，采样 ≥64。 | PASS | S4 局部 15 张静帧和 64 帧连续实渲均为 1080p 64 采样。正式六镜 M13 复验。 |
| E05 | Cycles 仅 3–5 张关键帧，OPTIX、tile 128、采样 ≤256。 | N/A | M13 如启用关键帧 |
| E06 | 长渲范围、耗时和存储计划有甲方确认记录。 | N/A | M14 长渲授权 |
| E07 | 每批 ≤300 帧，清单无重叠遗漏，检查点可读。 | PASS | 两种输出各 64 帧，000–063，无缺漏和重复。r2/motion_check.json、reel_check.json。 |
| E08 | EXR 0001–1440，1920×1080，颜色通道 HALF，逐张可解码。 | N/A | M14 EXR |
| E09 | AgX，EXR 保留场景线性数据，观看版只应用一次显示变换。 | N/A | M14 线性 EXR 输出。M03 观看片为 AgX 显示图。 |
| E10 | 成片 1920×1080、24fps、1440 帧、60 秒，无坏帧。 | N/A | M14 成片 |
| E11 | 依赖打包或相对路径，missing_dependencies 为 0。 | PASS | 主文件 15 张相对路径贴图和内嵌横幅。独立工程无外部图片，缺失依赖 0。r2/zones.json、standalone.json。 |
| E12 | 脱离原目录重开，成功渲染 S1、S4、S6 各一帧。 | N/A | M14 脱离原路径测试正式镜头 |
| E13 | 异机打开并试渲，附日志与图片，未测标 PENDING。 | PENDING | 同机回读抽渲通过，未换机。r2/playback_check.json。 |
