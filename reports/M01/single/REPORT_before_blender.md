# M01 · 卫星图内单操场场地 | 方案 B

**状态为独立几何检查通过，Blender 模块验收待完成。** 本目录全部数据对应甲方更正后的范围。上一级目录旧六图、帧序列和 audit.json 仍为更正前的双场测试，不可用于本版验收。

## 本次交付

- M01_single.glb 为米制场地模型，内嵌 12 张 PNG，40 个网格节点共用 15 组几何数据，按实例展开 7,575 个三角面。树池共享网格，三片篮球场共用顶点和索引，各用独立底色及磨损图。GLB 使用基础色、粗糙度与贴图，不包含 Blender 专用的凹凸节点、额外道次遮罩、灯光、相机或辅助定位线。
- top.png 和 sport.png 是从 GLB 导出结果解码并栅格化的无光照俯视检查图。图上方为 −X，右侧为 +Y。校内建筑预留区域暂为铺装，不能据此判断最终地表或建筑分布。
- 依据 docs/site_features.json 中 31 个要素、11 条待核及 docs/M01_MEASUREMENTS.md。校界为推定板与 SAT-01 影像投影范围的交集。FB 和 EC 已排除，BLUE_CT 保留无专属划线的中性蓝面，南侧旧路不建。CT-A 南端继续标记推定。
- scripts/site_geometry.py 提供单一几何定义，scripts/m01_site.py 与 scripts/export_m01_glb.py 共用。scripts/check_m01_glb.py 从文件头、缓冲区、网格、实例变换和嵌入贴图读回检查，数据见 check.json。验证没有依赖本机 Blender 进程。

## 存盘结果核验

| 项目 | 实测 | 结论 |
|---|---|---|
| 田径场 | 仅 TRACK_A，六道七白线 | PASS |
| 跑道外廓 | 44.64 × 97.44 m | PASS |
| 北弯外缘 25 点最大误差 | 0.003204 m | PASS |
| 白线宽度与道距最大偏差 | 0.00000115 m 以内 | PASS |
| 足球场 | 26.8 × 57.4 m | PASS |
| 三篮球场长轴 | 28、28.4、28 m | PASS |
| CT-2 与 CT-A 底线间距 | 2.40 m | PASS |
| 北广场与 CT-1 缓冲区同高交叠 | 从 60 m² 降至 0 m² | PASS |
| 生成顶点超出板边最大距离 | 浮点舍入 0.00000012 m | PASS |
| 分层顶面抽检 | 0、0.06、0.08、0.09、0.10、0.12 m | PASS |
| 重开主文件、audit_scene.py 与七项差值 | MCP 未响应 | PENDING |
| 新版六图、EEVEE 中检、3 × 48 帧与资源峰值 | 旧版本数据不沿用 | PENDING |

几何误差只表示模型与数据库坐标的差异。卫星图单应拟合 RMS 约 0.225 m，球场实景测量的不确定性另计。

## 续接

磁盘主工程仍为双场检查点，SHA-256 为 52B1E4C844289811CF5B9D608B5E18743CE6D1E70A6A853BCC26566ECD98C983。已核对 reports/M01/v2/before_restart.blend 同版。现有进程的本地 9876 可建立 TCP 连接，get_scene_info 多次超时。本次未操作桌面、未重启或新开 Blender。

恢复 MCP 后先核场景、未保存状态和对象改动。仅使用包含 SAT01_single 范围标记的新版 monitor_resources.py，旧排队请求无法触发新版写入。依次完成 build、audit、six、detail、motion 0 18，核实新图时间与范围再执行 make_contact_sheet.py。需要保留第一版骨架和更正前检查点。正式验收完成前暂停进入 M02。