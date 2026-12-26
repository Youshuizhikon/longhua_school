# 龙华高级中学校园三维研究

使用 Blender 制作的非官方校园空间与动画习作。范围限于本校，未纳入邻校操场。

![校园鸟瞰](reports/CAMPUS/r4/hero.png)

[1080p 抬升试镜](reports/CAMPUS/r4/Campus_1080p.mp4) · [从跑道望向教学楼](reports/CAMPUS/r4/fromTrack.png)

## 查看模型

使用 Blender 5.3.1 打开 [Campus.blend](reports/CAMPUS/r4/Campus.blend) 即可查看整校试摆。该文件已内嵌贴图。默认相机为静态鸟瞰，切换到 Q_Lift_48f 可查看 1–48 帧的抬升镜头，帧率 24 fps。

[主工程](longhua_school.blend) 包含实测场地和分场景建筑原型。请保留 assets/textures 目录与工程的相对位置。scripts 下是制作和验证脚本，部分依赖本地 Blender MCP、外部参考影像或阶段存档。查看工程无需运行脚本。

## 进度与限制

r4 是空间关系试验。校内导览将运动场列在 L2，图书馆和室内篮球馆列在 L1。模型尚未还原下层空间和出入口高差。宿舍高度、建筑位置、功能归属以及局部连接方式仍待核实。本模型仅供视觉研究。

## 项目资源

[下载 r4 全套资源](https://github.com/Youshuizhikon/longhua_school/releases/tag/resources-r4) · [逐文件索引](https://github.com/Youshuizhikon/longhua_school/releases/download/resources-r4/FILES.txt) · [压缩包校验值](https://github.com/Youshuizhikon/longhua_school/releases/download/resources-r4/SHA256SUMS.txt)

主分支包含可编辑工程、各阶段根目录存档、脚本、贴图、参考照片、总图和制作文档。较大的资源通过 Releases 分组提供。每个 ZIP 独立解压，所有分包解压到同一空目录即可合并。core 是发布前的主工程快照，配套文档更新以 main 为准。

|包名前缀|内容|
|---|---|
|core|主工程、阶段存档、脚本、贴图、总图和参考图|
|videos|参考视频原文件，共 3 包|
|M01 至 M04|各阶段模型、实渲、审计和测试结果|
|CAMPUS|整校试摆各版本、逐帧渲染和动画|
|VIDEO_REVIEW|参考视频选帧、标注与复测|
|measurements|测量脚本、投影数据及中间图像|

第三方素材归原权利人所有，来源见 [参考资料台账](assets/refs/INDEX.csv)。资源包省略运行日志、环境诊断、网页请求缓存、自动备份及重复归档。历史文档中的本机路径和启动说明可能已过期。
