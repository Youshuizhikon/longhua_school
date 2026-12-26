"""prototype_teaching.py — 教学楼原型 + 实例化立面示范

用法：
    blender --background --python scripts/prototype_teaching.py -- --out longhua_school.blend

演示两条关键性能实践（对应卡神实测教训）：
  1. 建筑原型只做一份 mesh 数据，重复单元用 Linked Duplicate（共享数据）
  2. 门窗等重复构件做成一个 mesh + 链接复制，替代成千上万独立物体

本脚本产出的是「比例占位原型」，真实尺寸需按官方效果图与卫星图校准：
  层高 3.9m，标准层 4 层，单元开间 8.4m，进深 15m。
"""

import bpy
import sys
import os
import math
import argparse

FLOOR_H = 3.9
FLOORS = 4
BAY = 8.4
DEPTH = 15.0

def _argv():
    if "--" in sys.argv:
        return sys.argv[sys.argv.index("--") + 1:]
    return []

def _new_collection(name):
    c = bpy.data.collections.get(name)
    if c is None:
        c = bpy.data.collections.new(name)
        bpy.context.scene.collection.children.link(c)
    return c

def _move_to(ob, col):
    for c in list(ob.users_collection):
        c.objects.unlink(ob)
    col.objects.link(ob)

def _box(name, sx, sy, sz, loc, mat, col):
    bpy.ops.mesh.primitive_cube_add(size=1, location=loc)
    ob = bpy.context.active_object
    ob.name = name
    ob.scale = (sx, sy, sz)
    bpy.ops.object.transform_apply(location=False, rotation=False, scale=True)
    if mat:
        ob.data.materials.append(mat)
    _move_to(ob, col)
    return ob

def build_teaching_block(col, origin=(0, 0, 0)):
    """建一个 4 层教学单元原型：楼板 + 外墙 + 窗带 + 栏杆。"""
    mat_wall = bpy.data.materials.get("MAT_WhiteWall_白色涂料")
    mat_glass = bpy.data.materials.get("MAT_Glazing_玻璃")
    mat_metal = bpy.data.materials.get("MAT_Metal_金属栏杆")

    ox, oy, oz = origin
    W = BAY
    D = DEPTH
    H = FLOOR_H * FLOORS

    core = _box("PROTO_Teaching_Core", W, D, H, (ox, oy, oz + H / 2), mat_wall, col)

    # 窗带：每层一条薄板，共享同一 mesh 数据
    win_proto = None
    for f in range(FLOORS):
        z = oz + f * FLOOR_H + FLOOR_H * 0.62
        if win_proto is None:
            win_proto = _box("PROTO_WindowBand", W * 0.92, 0.12, 1.5,
                             (ox, oy - D / 2 - 0.06, z), mat_glass, col)
        else:
            dup = win_proto.copy()          # copy 不复制 mesh 数据
            dup.name = "PROTO_WindowBand_%d" % f
            dup.location = (ox, oy - D / 2 - 0.06, z)
            col.objects.link(dup)
        # 背面同理
        b = win_proto.copy()
        b.name = "PROTO_WindowBandBack_%d" % f
        b.location = (ox, oy + D / 2 + 0.06, z)
        col.objects.link(b)

    # 楼板分隔线（楼层线）
    for f in range(1, FLOORS):
        z = oz + f * FLOOR_H
        _box("PROTO_SlabLine_%d" % f, W + 0.12, D + 0.12, 0.12,
             (ox, oy, z), mat_wall, col)

    # 入口雨棚与台阶
    _box("PROTO_Canopy", W * 0.6, 3.0, 0.18, (ox, oy - D / 2 - 1.5, oz + 3.4),
         mat_wall, col)
    for s in range(4):
        _box("PROTO_Step_%d" % s, W * 0.6, 0.35, 0.17 * (s + 1),
             (ox, oy - D / 2 - 3.2 + s * 0.35, oz + 0.085 * (s + 1)), mat_wall, col)

    return core

def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("--out", default="longhua_school.blend")
    ap.add_argument("--instances", type=int, default=6)
    args, _unknown = ap.parse_known_args(_argv())

    # 若已有工程则打开，否则新建
    out = os.path.abspath(args.out)
    if os.path.exists(out):
        bpy.ops.wm.open_mainfile(filepath=out)
    else:
        bpy.ops.wm.read_factory_settings(use_empty=True)

    proto_col = _new_collection("10_BUILDING_PROTO")
    inst_col = _new_collection("11_BUILDING_INSTANCE")

    core = build_teaching_block(proto_col, origin=(0, 0, 0))

    # 实例化示范：复制对象（共享 mesh 数据），沿主轴排布
    for i in range(1, args.instances):
        dup = core.copy()
        dup.name = "INST_Teaching_%02d" % i
        dup.location = (0, -DEPTH - 4.0 * i, 0)   # 沿 Y 轴串联成教学楼群
        inst_col.objects.link(dup)

    bpy.ops.wm.save_as_mainfile(filepath=out)
    print("PROTOTYPE_SAVED:", out)
    print("OBJECTS:", len(bpy.data.objects), "MESHES:", len(bpy.data.meshes))

if __name__ == "__main__":
    main()
