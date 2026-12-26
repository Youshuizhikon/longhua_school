# M01 自检记录 · 2026-12-19

PASS 44 · FAIL 0 · PENDING 3 · N/A 20

范围以甲方更正为准。未带路径的渲染图和 Blender 数据位于 blender/。check.json、paint.json 位于本目录，docs/ 和 scripts/ 相对项目根目录。通过项只覆盖本模块已制作内容。

|编号|总纲条目|状态|证据与限制|
|---|---|---|---|
| A01 | 新图台账登记率 100%，来源、日期、用途、体块齐全。 | PASS | 无新增外部参考，生成图按文件夹和帧号登记于 blender/evidence.json |
| A02 | 基线 33 要素、11 待核，增减有修订记录。 | PASS | 33→31，11 项待核。docs/site_features.json 修订与 AGENTS §15 |
| A03 | TRACK_A 原点，+Y 南、−Y 北、−X 东、+X 西。 | PASS | TRACK_A 中心为零，+Y 南、−X 东。docs/SITE_PLAN.md |
| A04 | 10 个像素点经单应往返误差 ≤0.01 px。 | PASS | 10 点最大 1.14e−13 px。docs/M01_MEASUREMENTS.md |
| A05 | 正式集合未重测暂定体块为 0。 | PASS | 本次新增正式建筑 0，候选线与蓝面在独立集合。blender/inventory.json |
| A06 | FB、EC、NW_STRIP 独立隔离标记。 | PASS | 按甲方更正排除 FB、EC，NW_STRIP 仅定位。blender/geometry.json 与 inventory.json |
| A07 | 总图三文件同版且 VERIFY RESULT OK。 | PASS | 31 项，11 待核。../plan.log 的 VERIFY RESULT OK |
| A08 | 每栋正式建筑 ≥1 来源及 ≥1 定位依据。 | N/A | M02 首栋建筑 |
| A09 | 2018 图用于现校区体量或定位的记录为 0。 | PASS | 本轮仅用 SAT-01 和视频核对，2018 用于定位 0 次。docs/M01_MEASUREMENTS.md |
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
| B12 | 场地相机 clip_start=0.5–1.0 m。 | PASS | 0.75 m。inventory.json、geometry.json |
| B13 | 俯视、45 度和低空连续 48 帧，闪面、漂浮、穿插为 0。 | PASS | 三段各 48 帧，目检未见所列异常。motion0–2.jpg、stats.json |
| B14 | GROVE 为铺装与树池，无整片草坪。 | PASS | 铺装与 24 个推定树池。top.png、detail_pits.png |
| C01 | Blender 进程 ≤1。 | PASS | 作业前后检查单实例。resources.csv |
| C02 | 并发渲染 ≤1。 | PASS | 按次同步，渲染前检查无运行中任务。mcp.jsonl |
| C03 | 每秒采样记录，显存峰值 ≤6 GB、内存峰值 ≤10 GB。 | PENDING | 制作采样整卡最高 4746 MiB，Blender RSS 两轮最高 765.66 MiB。约 0.85 s 轮询，有间隔超过 1 s，不能认定无漏采。resources.csv |
| C04 | C: 剩余 ≥20 GB，F: 可用量超过本批估算的 1.2 倍。 | PASS | 打包前 C 57.957、F 17.324 GiB。本批按 1 GiB 留量，超过 1.2 倍。evidence.json |
| C05 | 单栋外壳按求值后三角面合计 ≤80k。 | N/A | M02 建筑外壳 |
| C06 | 道具 ≤5k、植被原型 ≤3k tris。 | PASS | 落叶合并 880 tris，树池 18 tris/个。audit.json。植被原型 M10 |
| C07 | 同型数量 >3 时共享 mesh，独立重复副本为 0。 | PASS | 三球场及 24 树池各共享一份网格，重复组 0。inventory.json |
| C08 | 贴图默认最长边 ≤2048，未经批准超限为 0。 | PASS | 15 张外部图均 ≤2048。inventory.json、audit.json |
| C09 | 新材质、贴图组、节点组 use_fake_user=True，重开后缺失为 0。 | PASS | M01 材质与图像均检查 fake user，无新增节点组。重开缺失 0。scripts/test_site_geometry.py、audit.json |
| C10 | 未缓存高开销修改器、物理毛发、流体均为 0。 | PASS | 高开销修改器 0，无毛发或流体。audit.json、scripts/m01_site.py |
| C11 | 各空间分区单独切换，其他区域依赖缺失为 0。 | PASS | 9 组分别隐藏，剩余对象集合和材质引用正常，恢复 41 个可见网格对象。zones.json |
| C12 | 另选 3 个机位，缺背面、单镜删面、悬空为 0。 | PASS | plaza、south、wear_road 三机位，地表未发现镜头删面或悬空。保留早期 road.png 边界诊断 |
| C13 | 每次重要改动保留独立 JSON 与七项差值。 | PASS | audit_prev.json 与 audit.json 含七项差值，见 REPORT.md |
| C14 | 未计划 tris、体积或加载耗时增长 >20% 时有对象级归因和处理证据。 | PASS | 跑道 5432 tris，落叶 880。最终修订几何增量 0，重开时间降 0.03 s。audit.json |
| C15 | MCP 操作有记录，后台运行时 GUI 数量为 0。 | PASS | MCP 单会话记录见 mcp.jsonl，未启动后台 Blender |
| C16 | 骨架重建有授权且 .bak 可读取。 | N/A | 未重建，若另行授权重建时适用。骨架存于 ../base |
| D01 | 正背左右俯视和45度共六张 960×540 实渲图。 | PASS | 六张逐一核图，六张尺寸为 960×540。six.jpg、evidence.json |
| D02 | 每镜 ≥2 类尺度参照，标注帧号和对象。 | PASS | 诊断镜头尺度参照按三段列在 REPORT.md。正式镜头从 M12 复验 |
| D03 | 每阶段 ≥3 处不同成因的材质变化，有裁切图。 | PASS | 草带、铺砖与石边、沥青修补，见 wear.jpg、details.jpg |
| D04 | 每阶段 ≥3 处使用痕迹，表现模块按更高门槛执行。 | PASS | 转身鞋印、门前踩踏、弯道磨白、落叶。wear.jpg 01–04 |
| D05 | 同图可辨直接光、软影、间接光或环境色渗三类现象。 | N/A | M12 光影总检，M01 仅检日照角，未评价建筑阴影与间接光 |
| D06 | 下午影向 ΔY<0、ΔX<0、&#124;ΔY&#124;>&#124;ΔX&#124;，太阳目标 38°，测量容差 1°。 | PASS | 影向 −X、−Y，南北分量大，38° 偏差 0.00557°。geometry.json |
| D07 | 远中近三处同类表面对比逐级降低，远景灰蓝，附取样。 | N/A | M12 空气透视取样 |
| D08 | 玻璃主体镜头 ≥3 块窗面可辨天空、树或对楼。 | N/A | M02 窗墙 |
| D09 | 相邻五树 ≥3 种尺度或冠形组合，连续同变换 ≤2。 | N/A | M10 树阵 |
| D10 | 地面有 ≥4 类可定位使用痕迹，附俯视与低机位裁切。 | PASS | 四类痕迹逐组高低视角对照。wear.jpg 01–04 |
| D11 | 每组道具有使用动作和相邻关系说明，漂浮堵路为 0。 | N/A | M11 道具 |
| D12 | 混凝土、涂料、玻璃、金属、塑胶、草地有可区分的材质参数。 | PASS | M01 铺砖、塑胶、草地粗糙度 0.68、0.85、0.95。scripts/m01_site.py。建筑材质 M02 复核 |
| D13 | 同图连续三次相同污渍图案为 0。 | PASS | 未见同污渍连续三次出现，ROAD_M、ROAD_E 单次铺图，UV 端点偏差 0。geometry.json、wear_road.png |
| D14 | 校名校训逐字匹配，缺字镜像错字为 0。 | N/A | M09 标识首次入镜时复核 |
| D15 | 前五镜下午，末镜渐亮，非设计性单帧明灭为 0。 | N/A | M12 六镜照明 |
| E01 | 六段与主提示词逐帧一致。 | N/A | M12 正式时间线 |
| E02 | 每镜 ≥48 帧连续回放，跳切、穿模、异常抖动为 0。 | N/A | M13 正式六镜，M01 三条测试见 B13 |
| E03 | 预览 960×540、24fps、1440 帧、60 秒。 | N/A | M13 全长预览 |
| E04 | 每镜 ≥3 张 EEVEE 1080p 图，采样 ≥64。 | N/A | M13 逐镜中检，当前 15 张为场地检查 |
| E05 | Cycles 仅 3–5 张关键帧，OPTIX、tile 128、采样 ≤256。 | N/A | M13 如启用关键帧 |
| E06 | 长渲范围、耗时和存储计划有甲方确认记录。 | N/A | M14 长渲授权 |
| E07 | 每批 ≤300 帧，清单无重叠遗漏，检查点可读。 | PASS | 三段按 8 帧拆为 18 批，000–143，缺帧与重复图像均 0。evidence.json、mcp.jsonl |
| E08 | EXR 0001–1440，1920×1080，颜色通道 HALF，逐张可解码。 | N/A | M14 EXR |
| E09 | AgX，EXR 保留场景线性数据，观看版只应用一次显示变换。 | N/A | M14 线性输出。M01 EEVEE 使用 AgX |
| E10 | 成片 1920×1080、24fps、1440 帧、60 秒，无坏帧。 | N/A | M14 成片 |
| E11 | 依赖打包或相对路径，missing_dependencies 为 0。 | PASS | 15 张相对路径图像，缺失 0。inventory.json、audit.json |
| E12 | 脱离原目录重开，成功渲染 S1、S4、S6 各一帧。 | N/A | M14 脱离原路径测试正式镜头 |
| E13 | 异机打开并试渲，附日志与图片，未测标 PENDING。 | PENDING | M14 异机实测尚未进行 |
