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

[浏览资源分支](https://github.com/Youshuizhikon/longhua_school/tree/resources) · [下载资源分支 ZIP](https://github.com/Youshuizhikon/longhua_school/archive/refs/heads/resources.zip) · [增量文件校验清单](https://github.com/Youshuizhikon/longhua_school/blob/resources/RESOURCE_SHA256.txt)

主分支包含可编辑工程、历史存档、脚本、贴图、参考照片、总图和制作文档。资源分支另外提供逐帧渲染、阶段工程、视频分析和测量资料，不含大型原视频。推荐单独下载到空目录，以免与本地制作文件重名。

~~~sh
git clone --depth 1 --single-branch --branch resources https://github.com/Youshuizhikon/longhua_school.git longhua_resources
cd longhua_resources

~~~

原始参考视频暂未发布。保留短动画预览、视频选帧和来源索引。

|目录|内容|
|---|---|
|assets/refs|参考图与来源台账|
|reports/M01 至 M04|阶段模型、实渲、审计和测试结果|
|reports/CAMPUS|整校试摆各版本、逐帧渲染和动画|
|reports/VIDEO_REVIEW|视频选帧、标注与复测|
|tmp|测量脚本、投影数据及中间图像|

第三方资料归原权利人所有，来源见 [参考资料台账](assets/refs/INDEX.csv)。资源分支略去本机日志、环境诊断、网页请求缓存、自动备份及重复归档。历史文档中的启动说明可能已过期。