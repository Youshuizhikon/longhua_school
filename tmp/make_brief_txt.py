# -*- coding: utf-8 -*-
"""从 GPT_PROMPT_BRIEF.md 抽取提问正文，生成纯文本版；并重写精简版。"""
import os
import re

ROOT = 'F:/codexworkspace/longhua_school/docs'
md = open(ROOT + '/GPT_PROMPT_BRIEF.md', encoding='utf-8').read()
marker = '## 提问正文（从这里开始整段复制发给 GPT）'
body = md.split(marker, 1)[1].lstrip('\n')
body = '\n'.join((ln[4:] if ln.startswith('    ') else ln) for ln in body.split('\n'))
body = body.strip() + '\n'
open(ROOT + '/GPT_PROMPT_BRIEF.txt', 'w', encoding='utf-8', newline='').write(body)
print('GPT_PROMPT_BRIEF.txt written:', len(body.encode('utf-8')), 'bytes,', body.count('\n'), 'lines')

short = '''你是提示词工程专家。请先读我本机的项目目录，再为本项目写一份可直接投喂给「能调用本机工具的执行型智能体」的主提示词（2000-4000 字，两段式：第一段描述要创造的世界，第二段是自主迭代闭环）。

【第零步：先读目录，不要只凭我这段描述下笔】
工程根目录：F:\\codexworkspace\\longhua_school
按顺序读：AGENTS.md（强制规则与已知坑）→ docs/ASSET_INDEX.md（资产清单、实测数据、未决问题、M01 设计定稿，最重要）→ docs/VISION.md（世界设定书，审美基准）→ docs/site_features.json（场地唯一真值源，33 要素 + 11 待核）→ docs/SITE_PLAN.md 与 reports/site_plan.png（总图，图要真的看）→ docs/shotlist.md、docs/PLAN.md → assets/refs/INDEX.csv（111 行参考资料台账）→ reports/audit.json、reports/mcp_probe.json → scripts/ 目录（了解已有工具链，别重造轮子）。
读完先给我三句话再动笔：① 你理解的项目状态 ② 最容易出错的三处 ③ 你打算把「想象力」具体落在哪些位置。
没有本机文件访问权限就直接用下面这段，但要在开头注明「我无法读取目录，以下依据用户提供的摘要」，并列出需要从文件补的信息。

【项目】深圳市龙华高级中学（华玺路 9 号）室外校园 3D 复刻 + 60 秒 EEVEE 漫游片；只做室外与公共区域，室内不做；总图已获甲方批准。
【环境（原文照抄）】Blender 5.3.1 = F:\\SteamLibrary\\steamapps\\common\\Blender\\blender.exe；Python = F:\\anacoda3\\python.exe（目录名少一个 n）；工程根目录 F:\\codexworkspace\\longhua_school；16 GB 内存、RTX 4060 Laptop 8GB；F: 剩 18 GB / C: 剩 54 GB；Cycles=OPTIX，EEVEE 枚举名 BLENDER_EEVEE；实测单帧（960x540 / 64 采样）Workbench 1.46 s / EEVEE 6.2 s / Cycles 8.97 s。
【硬约束（数值不许改，只管资源与交付，不许用来压制创作）】同时最多 1 个 Blender 进程与 1 个渲染任务；显存 ≤6 GB、内存 ≤10 GB；同一原型物体数 >3 必须实例化；建筑外壳 ≤80k tris、小道具 ≤5k、植被原型 ≤3k、贴图 ≤2048；禁止物理模拟毛发/流体与未缓存高开销修改器；资产必须脱离相机独立可用；每次重要改动跑体检脚本并与上一版 JSON 对比；每阶段渲六视角（正/背/左右/俯视/45 度）；参考图登记 assets/refs/INDEX.csv；输出 1920x1080 / 24fps / 1440 帧 / 16bit 半精度 OpenEXR / AgX，第一遍必须 1080p；未获确认不得渲 4K 或全片长渲；不得凭空造出参考图里不存在的建筑。
【操作通道】交互式操作优先走 Blender MCP（GUI 常驻，插件自动起 socket localhost:9876，用 execute_code / get_scene_info / look 做建模、查场景、看图、出图）；只有批量渲染与需要独立进程的批处理才用命令行 blender.exe --background --python，且渲染前必须关 GUI。
【开工前必须按顺序读】AGENTS.md、docs/ASSET_INDEX.md、docs/VISION.md、docs/site_features.json。
【节奏】资料 → 世界设定书 → 总图 → 体量 → 材质 → 绿化与生活痕迹 → 灯光相机 → 预览片 → 成片。模块顺序 M01 场地 → M02/M03/M04 建筑原型 → M05 宿舍 → M06 风雨操场 → M09 门楼围墙 → M10 植被实例化 → M11 道具 → M12 灯光相机（M07、M08 已取消，不要出现）。
【必须先问甲方】删改建筑体量、改变整体气质或配色、付费渲染农场或任何花钱方案、拿 AI 图或公开图充当实拍素材、开始全片长渲。
【汇报格式】做了什么 + 渲了什么图 + 实测数字 + 发现的问题 + 下一步。

【本次重点：把执行模型放开】
· 不要把提示词写成「不许做 X」的 SOP。红线只圈定资源、规范与交付，创作层面必须给足空间。
· 主提示词里要有两张清单：「不可动的锚」（跑道与球场实测尺寸位置、要素库里标为锚点/复测的坐标、建筑体量与层数、日照方向与高度角 38°、六镜结构与 60 秒 1440 帧规格、资源与规范红线）与「可以放开的地方」（光线与时段氛围、材质污渍与磨损与色彩渐变、绿化树形组合与随机性、生活痕迹编排如晾晒校服/公告栏海报/自行车/羽毛球网/垃圾桶/横幅/指路牌/被踩出的路径、临时设施道具、镜头语言与节奏、色彩脚本与情绪曲线、空气感与远景）。
· 要写明冲突处理：想法与锚冲突时先按锚执行并写进汇报；只有审美拍板与花钱才回来问。
· 要写明反面清单：不要每步都请示；不要用「保守处理」「安全起见」压制发挥；不要做成没有生活痕迹的空壳场景；不要把建筑与绿化做成均质复制阵列。
· 细节密度要可核验：每阶段出图后必须能具体指出画面中的生活痕迹与材质痕迹各若干处并给出位置。
· 要要求执行模型方案先行：动手前给 2-3 个可选方向（画面感受 / 实现成本 / 风险），甲方挑一条再执行。
· M10 植被、M11 道具、预览片、成片这几个模块要给更宽松的创作空间与更高的细节密度要求。
· 想象的边界：只能想象「真实校园本来就该有的细节」，不得凭空新增建筑或改变场地用途。

【本项目已踩过的坑，写进提示词】没有任何可用地理参照（不要再尝试定位）；B 站未登录只有 360p；.ps1 必须 UTF-8 BOM；Blender 5.3 无 NISHITA / 无 use_gtao / 无 use_bloom、GUI 会话下 Cycles 设备为 NONE；重建骨架默认不覆盖（要 --force 并留 .bak）；零用户材质与贴图组存盘即丢（必须 use_fake_user）；地面层间距仅 2 cm，相机 clip_start 要调到 0.5-1.0；一切边界以数值探针实测为准，目测有最多 20 px 偏差。

【另外一并产出】① 分模块子提示词（M01-M14，每个含前置输入 / 具体动作 / 产出物 / 可量化验收 / 回退方案）② ≥15 条可判定的阶段自检清单 ③ 针对上述真实坑的风险与反脆弱条款 ④ 一条通用的「冲突消解协议」（实测与文档冲突以最新实测为准并回写数据库、重出总图，「暂定」数据进模块前先重测）。

【输出要求】Markdown；主提示词单独放代码块；禁止「尽可能」「高质量」「尽量」这类不可判定措辞；所有要求必须能被脚本或人核验；最后附 ≤200 字自检表，其中要自查一句：这份提示词有没有变成束缚执行模型的 SOP？
'''
open(ROOT + '/GPT_PROMPT_BRIEF_short.txt', 'w', encoding='utf-8', newline='').write(short)
print('GPT_PROMPT_BRIEF_short.txt written:', len(short.encode('utf-8')), 'bytes')
