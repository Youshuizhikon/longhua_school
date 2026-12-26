# -*- coding: utf-8 -*-
"""把 MCP 通道约定与材质 fake_user 修复记录写进规范文档。"""
ROOT = 'F:/codexworkspace/longhua_school/'
BT = chr(96)


def patch(rel, old, new):
    p = ROOT + rel
    t = open(p, encoding='utf-8').read()
    if old not in t:
        print('MISS', rel)
        return False
    open(p, 'w', encoding='utf-8', newline='').write(t.replace(old, new, 1))
    print('OK  ', rel)
    return True


A_OLD = ('- **截图与读图**：浏览器 ' + BT + 'run_script' + BT + ' 内 ' + BT + 'page.screenshot()' + BT +
         ' 截 WebGL 地图为空白，用 MCP 的 ' + BT + 'screenshot' + BT +
         ' 动作；同一回合一次读多张大图会超内联媒体预算，先拼总览图或分批读。')
A_NEW = (A_OLD + '\n- **零用户数据块存盘即丢**：' + BT + 'scene_bootstrap.py' + BT +
         ' 建的 8 个材质没有被任何物体引用，Blender 存盘时会把零用户数据块丢掉，导致 .blend 里材质数为 0'
         '（2026-12-19 经 MCP 实测发现）。已在 ' + BT + '_mat()' + BT + ' 里加 ' + BT +
         'm.use_fake_user = True' + BT + ' 修好；此后新建的材质、贴图组、节点组都要照做，'
         '否则会出现「脚本里有、文件里没有」。')

I_OLD = '- 材质（已命名，Workbench 预览需给 diffuse_color）：MAT_Concrete_浅灰混凝土 等 8 个'
I_NEW = (I_OLD + '（2026-12-19 修复：原先这些材质零用户、存盘即丢，.blend 里实测为 0；'
         '已在 scene_bootstrap.py 加 ' + BT + 'use_fake_user = True' + BT +
         '，经 MCP 重跑并存盘后实测 8 个）')

patch('AGENTS.md', A_OLD, A_NEW)
patch('docs/ASSET_INDEX.md', I_OLD, I_NEW)
