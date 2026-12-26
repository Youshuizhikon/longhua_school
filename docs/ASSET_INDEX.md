# 龙华高级中学 3D 项目 · 资产清单与交接说明

> 新会话从 [START_HERE.md](START_HERE.md) 启动，按 [EXECUTION_PROMPT.md](EXECUTION_PROMPT.md) 执行。第 6、7、9、10 节旧后台交互说明与旧解释器路径已停用，操作通道遵循 AGENTS.md §14，Python 路径以本文 §0.1 为准。

> 用途：把本项目移交给另一个智能体（ChatGPT）或另一个人时，先读这一份，再读 AGENTS.md。
> 写法：路径均相对 F:\codexworkspace\longhua_school\。所有事实都经过实测，数字带单位。
> 最后更新：2026-12-19 15:50（总图批准后、M01 开工前；工程已迁移到 F:\codexworkspace\longhua_school）

---

## 0. 一页纸

| 项 | 内容 |
|---|---|
| 项目 | 深圳市龙华高级中学（民治街道华玺路 9 号）校园 3D 复刻 |
| 交付 | ① 可编辑 Blender 工程 longhua_school.blend ② 60 秒 1920x1080 / 24fps / 1440 帧 EEVEE 漫游片 |
| 范围 | 只做室外与公共区域：室外建筑、连廊、庭院、操场、风雨操场外景、宿舍外立面、图书馆室外、道路绿化、围墙旗杆。室内一律不做（无实拍资料） |
| 不追求 | 4K 成片、Cycles 照片级写实、考据级复原。这是设计复原，不是考古复原 |
| 平面依据 | 卫星图 SAT-01.png（单应变换量测）+ 视频航拍 BV19M4y1i7TC（立面体量）+ 教育局/南方+ 官方图（设计语言） |
| 当前阶段 | 总图已获用户批准；M01 场地建模尚未开工（脚本未写） |
| 工程状态 | longhua_school.blend 仍是骨架：8 个对象 / 2 tris / 集合结构 + 4 相机 + 3 灯 + 8 个材质 |
| 磁盘 | F: 剩约 18 GB，C: 剩约 54 GB（2026-12-19 15:50 实测）；工程与资产放 F 盘，渲染帧放 render\frames\ 每批 ≤300 帧 |

---

## 0.1 迁移记录

2026-12-19 15:47：工程从 F:\minimaxworkspace\longhua_school 整体迁移到 F:\codexworkspace\longhua_school（旧目录已删除，同一 F 卷直接移动，未额外占用空间）；工程内全部绝对路径已同步更新。工程根目录 = F:\codexworkspace\longhua_school，父目录 F:\codexworkspace 下只放这一个项目子目录。Python 解释器实际路径是 F:\anacoda3\python.exe（目录名少一个 n，别去「纠正」）。

## 0.2 操作通道：Blender MCP（默认，已连通）

2026-12-19 15:53 实测：Blender GUI 打开 longhua_school.blend 后，插件 blender_mcp_addon 2.9 自动起 socket localhost:9876，8.2 秒连上，protocol 22，Blender 5.3.1，addon up_to_date。

- 启动：python scripts/start_blender_mcp.py（封装了「先探测端口 → 无实例才启动 GUI → 轮询到通 → 打印场景信息」）
- 能力：execute_code（跑 bpy 代码）、get_scene_info、get_object_info、list_scene_items、get_viewport_screenshot、pick_viewport_object、bpy_api_lookup、describe_node_type、get_world_state_snapshot；外加 look / generate_3d / generate_image / import_asset / search_assets 等上层工具
- 通道规则：建模、改几何与材质、查场景、逐视角看图、六视角出图、快速 A/B 试验 → 走 MCP；批量渲染与需要独立进程的批处理 → 走命令行 blender.exe --background --python，且渲染前必须关掉 GUI（同时只允许 1 个 Blender 进程，显存峰值 ≤6 GB）
- 已验证可用：get_scene_info 返回场景 LonghuaHighSchool（8 对象：1 网格 + 4 相机 + 3 灯）；look 模式 viewport 出图成功（EEVEE 速渲 1.9 s）
- 断线排查：端口 9876 不通 → 查 GUI 是否存活 → 插件侧边栏 MCP for Blender → Connect to MCP server；不许默默改用命令行

## 1. 目录与资产清单

顶层：F:\codexworkspace\longhua_school\

| 路径 | 体积 | 内容 | 状态 |
|---|---|---|---|
| AGENTS.md | 8.0 KB | 项目强制规则（唯一规则源），13 节 + 已知坑清单 | 现行有效 |
| docs/ | 9 文件 80 KB | 方案、世界设定书、总图说明、要素数据库、实拍清单、分镜 | 现行有效 |
| scripts/ | 7 文件 70 KB | 环境检测、骨架生成、体检、总图生成、教学楼原型、一键脚本 | 现行有效 |
| reports/ | 11 文件 9.5 MB | 总图 PNG/JSON、体检 JSON、参考图索引页、运行日志 | 现行有效 |
| assets/refs/ | 112 文件 94 MB | 卫星图 1 + 视频抽帧 106 + 网络图 17 + 2 个视频 + INDEX.csv | 已登记（111 行台账） |
| tmp/ | 566 文件 153 MB | 量测中间产物：卫星图裁切/放大/探针图 + 探针脚本 + 视频抽帧 | 草稿区，可删可重生成 |
| longhua_school.blend | 90 KB | 工程骨架 | 待 M01 写入 |
| render/ | 空 | 渲染帧输出目录 | 未使用 |

scripts/ 逐个说明

| 脚本 | 作用 | 怎么用 |
|---|---|---|
| scripts/scene_bootstrap.py | 生成工程骨架：集合 00_SITE / 10_BUILDING_PROTO / 11_BUILDING_INSTANCE / 20_LANDSCAPE / 30_CAMERAS / 40_LIGHTS / 50_PROPS / 60_CAMERAS_ANIM / 90_RENDER；EEVEE 参数；4 相机；3 灯；8 个材质 | blender.exe --background --python scripts/scene_bootstrap.py。默认不覆盖已有 blend，重建加 --force（自动留 .bak） |
| scripts/audit_scene.py | 场景体检：物体数、面数、重复网格、实例化率、贴图总量、工程体积、加载耗时 | blender.exe --background --python scripts/audit_scene.py -- --out reports/audit.json。每次重要改动后必跑，并与上一版 JSON 对比 |
| scripts/env_check.py | 环境检测与渲染链路验证（出测试图 + JSON 报告） | blender.exe --background --python scripts/env_check.py |
| scripts/make_site_plan.py | 由 docs/site_features.json 生成总图 reports/site_plan.png + site_plan.json + docs/SITE_PLAN.md | F:\anacoda3\python.exe scripts/make_site_plan.py --verify --crops（--crops 另出证据裁切图） |
| scripts/prototype_teaching.py | 教学楼主原型 + 实例化立面示范（M02 用） | blender.exe --background --python scripts/prototype_teaching.py |
| scripts/run_all.ps1 | 一键串联上面几个脚本 | 必须 UTF-8 BOM，否则 PowerShell 5.1 按 GBK 解析报 ParserError |

tmp/ 里可复用的量测工具（建议一并复制给接手方，见第 12 节打包清单）

| 脚本 | 作用 |
|---|---|
| tmp/sat_view.py | 按地面坐标重采样卫星图出裁切图，参数 X0 X1 Y0 Y1 出图路径 [noclahe] |
| tmp/sat_px.py | 像素空间放大 + 网格/竖线叠加，用于定位像素位置 |
| tmp/sat_probe.py | 剖面颜色分段 probe、白线峰值 peaks、点位 points（注意：map 分支有 NameError，不要用） |
| tmp/sat_regions.py | 地面网格颜色分类 + 连通域，用于量边界 |
| tmp/sat_zone_probe.py、tmp/sat_south.py、tmp/sat_blue2.py | 分区专用探针（球场段 / 南端 / 北侧蓝场） |
| tmp/sat_blue3.py | 本轮新增：地面坐标 0.25 m 网格采样，输出蓝面逐行边界、白线得分峰值、0.5 m/字符线型图 |
| tmp/sat_blue4.py | 本轮新增：线型增强图（左原始配色 + 右 V 通道 top-hat）+ 5 m 网格 + 饱和蓝面范围 |
| tmp/sat_h7.json | 卫星图→地面单应矩阵 h7（量测基准，必须随工程一起保留） |

---

## 2. 数据资产（最重要）

### 2.1 docs/site_features.json —— 场地的唯一真值源

33 个要素，schema：

    { id, name, style, status, note, geom:{type, ...} }

geom.type 取值：track{center,R,S,lanes,lane_w} / rect{pts} / poly{pts} / line{pts} / base_line{pts,depth,roof_edge?,roof_north?}

要素清单与状态（status 里的可信度分级就是可信度）

| id | 名称 | 类型 | 可信度 |
|---|---|---|---|
| TRACK_A | 田径场 A（200 m，6 道） | track | 锚点，单应拟合基准（rms 0.22 m） |
| FIELD | 内场足球场 57.4×26.8 m | rect | 原生分辨率复测 ±0.3 m |
| FB | 东侧第二田径场 | track | 粗略推定 ±10 m（仅视频 f_103） |
| CT-1 / CT-2 / CT-A | 篮球场 1/2/3 | rect | 复测 ±0.5 m（CT-A 右端为推定） |
| EC | 东侧球场 | rect | 粗略推定 ±8 m（仅视频 f_103） |
| BLUE_CT | 北侧蓝色球场 | rect | 复测 ±0.5 m，但线型/朝向仍有疑问（见第 6 节） |
| WH | 球场间小楼 | rect | 影像范围，高度待核 |
| T1 / B2 / LONG_A | 南端宿舍区三栋 | base_line / poly | 暂定，待 M05 前用 3D 投影拟合法重测 |
| CANOPY / PERGOLA | 粉色雨棚、廊架 | rect / line | 视频判读 |
| P / P1 / P2 | 裙楼与教学楼屋顶 | rect | 目测 ±3 m / 影像范围 |
| WG1–WG4 | 西侧四栋（棕褐/青绿/浅色/深色屋顶） | rect | 影像范围 |
| ROAD_M / ROAD_E / ROAD_S | 三条道路带 | rect / poly | 影像判读（ROAD_S 原多边形已被实测推翻） |
| YARD / S_EDGE / NW_STRIP | 庭院、南缘带、北区斜条 | rect / line | 待核 |
| NB_A1 / NB_A2 / NB_B / N2 | 北区四栋 | rect | 影像范围 |
| PLAZA_N / GROVE | 跑道北端广场、树阵 | rect | 影像判读 |

meta 里含 crs / units / satellite（卫星图信息）/ oblique_model（斜视模型）/ sun（太阳高度角 38°，阴影投向 −Y 略偏 −X；北≈−Y）/ decisions / revisions。顶层还有 open_questions 列表（11 条待核项）。

### 2.2 量测基准（换算错了整套数据都会错）

卫星图 assets/refs/SAT-01.png，1467×1051，地面分辨率约 0.18 m/px。

    像素 → 地面：
      den = h[6]*x + 1
      X = (h[0]*x + h[1]*y + h[2]) / den
      Y = (h[3]*x + h[4]*y + h[5]) / den
    h = [-0.018638264298306183, 0.1809919984143918, -52.216084900673366,
         0.17282008690670062, 0.023472373403358837, -125.37288910153137, 0.00022512745916679813]

    地面 → 像素：Hm = [[h0,h1,h2],[h3,h4,h5],[h6,0,1]]，取 np.linalg.inv(Hm)
    重采样：T = [[0,1/spp,X0],[1/spp,0,Y0],[0,0,1]]；M = inv(Hm) @ T
    cv2.warpPerspective(img, M, (W,H), flags=INTER_CUBIC|WARP_INVERSE_MAP)

方向约定：+Y 为南（宿舍端），−Y 为北，−X 为东（球场/第二田径场侧），+X 为西（教学楼侧）。
像素竖直线对应地面方向 (0.181, 0.0235)，即地面 X 轴在像素里倾斜约 7.75°。
斜视位移模型：D = h/(H−h)·(P−N)，天底点 N=(39,150)、相机高 H=258，影像向远离 N 的方向位移。
探针颜色分类（OpenCV HSV）：K(v<70) / W(s<50,v>170) / Y(s<50) / G(h35–85) / B(h86–130) / R(h≤10 或 ≥168) / O(h11–34) / ?(h131–167)。注意 B 类会把浅蓝灰一起算进去，蓝色面边界必须结合白线位置判断。

### 2.3 关键实测尺寸（已写回 site_features.json 并据此重出总图）

- FIELD 内场足球场：X[−13.65, 13.15]、Y[−27.6, 29.8]，即 57.4×26.8 m，中圈半径 5.05 m，罚球区 18.1×12.0 m，球门区 9.3×1.8 m
- CT-1 篮球场：X[−43.3, −28.3]、Y[−50.9, −22.9]，28×15 m；红色外圈 X[−48, −25.2]
- CT-2：Y[4.8, 33.2]；红色外圈 X[−44.2, −27.8]
- CT-A：左底线 35.6、罚球线 41.4、中线 49.6 → 右底线推定 63.6（Y>59.5 被 T1 屋顶遮挡）
- TRACK_A：R=15、直段 52.8、6 道×1.22 m；外缘 X=±22.32、Y=±48.72；内缘线实测 X≈15.2 / −15.3
- 跑道北弯外缘切角：|X|<12.34 处 Y_arc = −26.4 − √(22.32² − X²)
- 北广场：X=0 处浅色铺装 Y[−108.6, −89.9] 与 Y[−53.7, −45]；树阵带 Y≈−88.5..−54（是铺装 + 树池，不是草坪）
- 南端：Y 79–87.3 灰带、87.4–93.6 暗带、93.7–97.3 灰色道路带、Y>97.4 蓝色带（水体或阴影，未证实）

### 2.4 参考资料台账

assets/refs/INDEX.csv（111 行，列含文件名 / 来源 URL / 日期 / 用途 / 对应体块）。
构成：卫星图 1 张；视频抽帧 106 张（VID1080_*.jpg 为 1080p 关键帧，VID_BILI_*.jpg 为 360p 全片抽帧）；网络公开图 17 张（WEB_SZEB_01..11 深圳市教育局、WEB_NFPLUS_01..10 南方+、WEB_SZNEWS_01..07 深圳新闻网）；2 个原始视频（B 站 BV19M4y1i7TC 360p 14 MB、公众号视频 60 MB）。
规则：不用来源不明图片；新增参考图必须同时登记 INDEX.csv。

---

## 3. 规范与设计文档

| 文件 | 作用 | 注意 |
|---|---|---|
| AGENTS.md | 强制规则：环境预算、实例化、面数上限、贴图上限、资料纪律、每阶段六视角、真实感自检 10 条、子 Agent 交叉审查、渲染分级、已知坑 | 接手后第一个要读的文件 |
| docs/VISION.md | 世界设定书：学校气质、目标画面参数、空间清单、资料分级表、真实感锚点、镜头表 | 已获用户认可，是建模的审美基准 |
| docs/PLAN.md | 实施方案：模块分解 M01–M12、性能预算、里程碑、风险 | M07 螺旋楼梯、M08 书院大台阶已取消 |
| docs/SITE_PLAN.md | 总图说明（由 make_site_plan.py 生成） | 与 site_plan.png 配套 |
| docs/shotlist.md | 60 秒 6 镜分镜与运镜 | 与 VISION 配套 |
| docs/photo_brief.md / .csv | 需要学生补拍/补录的室外点位清单 | 用户侧素材需求 |
| docs/setup.md | 装好 Blender 后的执行顺序 | 环境已就绪，仅作历史参考 |
| docs/GPT_PROMPT_BRIEF.md | 向 GPT 索取「执行提示词」的提问稿 | 2026-12-19 新增：把项目交给别的模型去写执行提示词 |
| docs/HANDOFF.md | 另一份通用交接提示词（针对本项目的完整工作法） | 内容比本文件更偏方法论，本文件更偏资产清单 |

---

## 4. 工程状态（M01 开工前）

longhua_school.blend（骨架）
- 集合：00_SITE、10_BUILDING_PROTO、11_BUILDING_INSTANCE、20_LANDSCAPE、30_CAMERAS、40_LIGHTS、50_PROPS、60_CAMERAS_ANIM、90_RENDER
- 材质（已命名，Workbench 预览需给 diffuse_color）：MAT_Concrete_浅灰混凝土 等 8 个（2026-12-19 修复：原先这些材质零用户、存盘即丢，.blend 里实测为 0；已在 scene_bootstrap.py 加 `use_fake_user = True`，经 MCP 重跑并存盘后实测 8 个）
- 相机 4 个、灯 3 个、1 个 400 m 的 SITE_Ground_Placeholder 平面占位
- reports/audit.json 与 audit_prev.json 是当前基线（骨架，8 对象 / 2 tris）；M01 跑完后必须与基线对比

### 4.1 M01（场地）设计已定但尚未落盘

坐标：Blender (x, y, z) = (X, Y, z)。校园板 X[−56, 100] × Y[−121, 92.5]（推定边界，脚本里要标注为推定）。
集合：全部入 00_SITE；推定要素（FB 第二田径场、EC 球场、NW_STRIP 斜条）入子集合 00_SITE_ESTIMATED。

Z 分层（顶面高度，单位 m）

    0.00  基底大平面
    0.03  南侧道路
    0.06  校园铺装
    0.08  广场 / 道路带 / 球场外圈
    0.09  草坪 / 绿化
    0.10  球场面 / 跑道 / 内场
    0.12  足球场面
    每层板厚向下延伸到 0（避免悬空）

跑道：13 条同心 stadium 环带（7 条 5 cm 白线 + 6 条 1.22 m 道），同一个 mesh 两个材质，不叠层；内场是 R<15 的 stadium 多边形草地。
贴图（生成式，脚本 scripts/make_site_textures.py，用 F:\anacoda3\python.exe + PIL，输出到 assets/textures/，Blender 侧用相对路径）：篮球场 1024×2048（共享 mesh 三实例）、足球场约 960×2048、网球场约 1024×976。
共享模块 scripts/site_common.py：读 site_features.json、几何助手、树池位置。
相机 clip_start 要调到 0.5–1.0，否则 2 cm 层间距会 z-fighting。
新脚本：scripts/m01_site.py（建模）、scripts/render_six_views.py（Workbench 960x540 六视角，材质要设 diffuse_color，color_type='TEXTURE'）、scripts/make_contact_sheet.py。
流程：建模 → audit_scene.py（对比骨架基线）→ 六视角渲染 → 读图检查 → 汇报。

---

## 5. 已完成且已获用户批准的决定

1. 世界设定书 docs/VISION.md 已认可：光线「下午斜阳 + 黄昏收尾」，文字「校名 + 校训」，6 镜剪辑。
2. 总图 reports/site_plan.png 已批准，作为建模依据（VERIFY RESULT OK，PNG 4.85 MB / JSON 166 KB / SITE_PLAN.md 11.5 KB）。
3. 宿舍区按视频的两栋板楼做（T1、B2）。经复核这就是卫星图里的 T1 与 B2：T1 约 20×13 m、高约 64 m；B2 约 63×11 m、高约 40 m、东端圆角。早期问卷里的「45×18 m」是视频目测值，已作废。
4. 卫星图拍摄年份按 2023 处理。
5. 篮球场 CT-2 与 CT-A 底线间距 2.4 m；三片球场 X 向对齐取 [−43.3, −28.3]。
6. 树阵 GROVE 是铺装 + 树池，不是草坪。
7. M07 螺旋楼梯、M08 书院大台阶取消（1080p 全片未出现 / 证实为图书馆室内）。

---

## 6. 未决问题（按优先级）

1. BLUE_CT 线型与朝向未定。最新探针（tmp/sat_blue3.py，0.25 m 网格）结果：含蓝灰外圈的整体范围 X[−38, −12.5]、Y[−121, −92.5]（约 25.5×28.5 m）；饱和蓝面主体 X[−36, −13]、Y[−116, −93.5]；内部有 3 条沿 X 的长线，Y ≈ −115.5、−113、−103.5（随 X 漂移 2 m，整体相对地面 X 轴偏转约 7–8°），以及 2 条较短的横向线。候选判读：两片 18×9 m 排球场地并排，或两片长轴沿 X 的网球场（23.77×10.97 m），或一片长轴沿 Y 的网球场。线型增强图 tmp/sat_blue_enh.jpg 已生成但尚未判读。定论后要改 site_features.json 的 BLUE_CT 并重出总图。
2. 校园边界、北侧（Y<−118）、东/西侧外围、卫星图范围以外的内容未知。南侧灰色带是道路还是滨水步道、Y>97.4 蓝色带是水体还是阴影，都未证实。ROAD_S 原多边形已被实测推翻，需要重建。
3. 宿舍区（T1/B2/LONG_A）位置、长度、朝向待 M05 前用 3D 投影拟合法重测。B2 基线在 X>28 段比立面影像边界偏南最多约 7.5 m；白色窗格立面在 X≈20–39 由约 11 m 收窄到约 6 m（对应约 30 m 与约 18 m 两种体量）；各栋走向不平行（板楼北段约 −15°、T1 段约 −7°、板楼南段 0°、LONG_A 约 +23°）。
4. FB（东侧第二田径场）与 EC（东侧球场）仅视频 f_103 可见，±8–10 m，可能与现有球场冲突。
5. S_EDGE、CANOPY、PERGOLA、WH 及各建筑本体不在 M01 建模范围。
6. Blender MCP 当前未连接（localhost:9876 不通，无 Blender 进程），所有 Blender 操作走 blender.exe --background。

---

## 7. 下一步工作（接手方从这里开始）

M01 场地建模，按第 4.1 节的设计落地：

1. 先定 BLUE_CT（第 6 节第 1 条），改 site_features.json，跑 make_site_plan.py --verify --crops 重出总图。
2. 写 scripts/make_site_textures.py（篮球场/足球场/网球场贴图）→ assets/textures/。
3. 写 scripts/site_common.py + scripts/m01_site.py，在后台 Blender 里跑。
4. 跑 scripts/audit_scene.py 与 reports/audit_prev.json（骨架基线）对比：物体数、面数、重复网格、实例化率、体积、加载耗时。
5. 写 scripts/render_six_views.py，出六视角 Workbench 960x540（正/背/左右/俯视/45 度），拼 contact sheet，自己读图检查，再向用户汇报。
6. 汇报要带：渲了什么图、实测数字（对象数/面数/体积/耗时）、发现的问题、下一步。
M01 之后：M02/M03/M04 建筑原型 → M05 宿舍（先做第 6 节第 3 条的重测）→ M06 风雨操场 → M09 门楼围墙 → M10 植被实例化 → M11 道具 → M12 灯光相机。

---

## 8. 环境与硬约束速查

- Blender 5.3.1（Steam）：F:\SteamLibrary\steamapps\common\Blender\blender.exe
- Python：F:\anacoda3\python.exe（cv2 4.11.0、PIL、scipy）
- Cycles 后端 OPTIX（RTX 4060 Laptop 8GB）；EEVEE 枚举名 BLENDER_EEVEE
- 实测单帧（960x540，64 采样，测试场景）：Workbench 1.46 s / EEVEE 6.2 s / Cycles 8.97 s
- 硬规则：同时 ≤1 个 Blender 进程、≤1 个渲染任务；显存峰值 ≤6 GB、内存峰值 ≤10 GB；同一原型物体数 >3 必须实例化；建筑外壳单栋 ≤80k tris、小道具 ≤5k、植被原型 ≤3k、贴图 ≤2048；资产必须脱离相机独立可用；禁止物理模拟毛发/流体与未缓存高开销修改器；每阶段渲六视角；参考图必须登记 INDEX.csv；最终 .blend 必须打包或用相对路径
- Shell：Windows PowerShell 5.1（不支持 && 与 ||）；长跑用后台任务 + 检查点
- 渲染分级：Workbench 960x540 → EEVEE 1080p → Cycles 仅 3–5 张关键帧；输出 16bit 半精度 OpenEXR；AgX；第一遍成片必须 1080p

---

## 9. 已知坑（踩过的，别再踩）

1. PowerShell 5.1 读无 BOM 的 .ps1 会按 GBK 解析，含中文即 ParserError → 所有 .ps1 必须 UTF-8 BOM。
2. 重建骨架会覆盖工程 → 默认不覆盖，重建要显式 --force / -ForceBootstrap（自动留 .bak）。
3. 下载走本机 curl：服务端阅读器对 pic.nfapp.southcn.com 返回 403；Invoke-WebRequest 对 szeb.sz.gov.cn 的 HTTPS 会挂起 → 用 curl.exe 加 UA，政府站加 -k。
4. B 站未登录最高 360p，立面细部不可用。
5. 本项目没有可用地理参照：卫星图定位失败，Overpass / OSM / 百度 / 高德接口不可用，Google Maps 的 POI 位置错误 → 不要再尝试地理定位。
6. Blender 5.3.1 事实：Sky Texture 无 NISHITA（用 MULTIPLE_SCATTERING）；EEVEE 无 use_gtao / use_bloom；GUI 会话 Cycles compute_device_type 为 NONE，要在后台脚本里设 OPTIX。
7. 同一回合一次读多张大图会超内联媒体预算 → 先拼总览图或分批读。
8. Blender MCP socket 只在 GUI 模式自动启动，background 不起 → 本轮全部用命令行后台方式。
9. 卫星图量测里，cv2.remap 的输出宽高必须小于 SHRT_MAX，且地图坐标数组要二维（ravel 后会触发断言）。
10. 目测读图比数值探针偏（实测偏差可达 20 px）→ 边界与线位一律以数值探针为准。

---

## 10. 历史启动提示词（已废止，请勿执行）

    你接手一个已经配好环境、已完成总图、正在做 M01 场地建模的 Blender 项目。工作目录 F:\codexworkspace\longhua_school\。
    先读 docs/ASSET_INDEX.md（本文件，资产清单 + 实测数据 + 未决问题 + 下一步）、AGENTS.md（强制规则）、docs/VISION.md（世界设定书）、docs/site_features.json（场地唯一真值源）。
    环境：Blender 5.3.1 = F:\SteamLibrary\steamapps\common\Blender\blender.exe；Python = F:\anaconda3\python.exe；所有 Blender 操作用 blender.exe --background --python，不要试图连 MCP。
    硬规则（摘要见本文件第 8 节，完整见 AGENTS.md）：同时只开 1 个 Blender 进程、1 个渲染任务；重复物体必须实例化；面数与贴图上限；每阶段渲六视角并跑 scripts/audit_scene.py 对比上一版 JSON；汇报必须带截图、实测数字、问题、下一步。
    第一件事：读第 6 节第 1 条（BLUE_CT 线型未定论），定论后改 site_features.json 并用 scripts/make_site_plan.py --verify --crops 重出总图，然后按第 7 节做 M01。
    分工：用户负责创意与审美决策、外部素材与任何花钱的事；你负责全部技术实现。常规技术问题自己解决，不要频繁回来问。
    涉及删改建筑体量、改变气质或配色、付费渲染、拿 AI 图当真拍、开始全片长渲，必须先问用户。

---

## 11. 交接建议

- 把本文件 + AGENTS.md + docs/ + scripts/ + assets/refs/INDEX.csv + assets/refs/SAT-01.png + reports/site_plan.png 打包给 ChatGPT（reports/handover_chatgpt.zip 已生成，约 12 MB）。
- tmp/ 566 个文件是草稿，只有第 1 节列出的 sat_* 探针脚本与 sat_h7.json 值得带；其余可以重生成。
- 工程骨架 longhua_school.blend 很小（90 KB），一并带上。
- ChatGPT 拿不到本机 Blender 时，仍可用 site_features.json + 总图 + VISION.md 完成设计决策与脚本编写，真正的建模执行仍在本机由 MCode/其他带 Blender 的智能体跑。
