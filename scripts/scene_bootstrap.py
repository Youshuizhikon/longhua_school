"""scene_bootstrap.py — 生成龙华高中项目工程骨架（只建结构与预设，不建模型）

用法：
    blender --background --python scripts/scene_bootstrap.py -- --out longhua_school.blend

产出：
  - 模块化集合结构（场地/建筑原型/建筑实例/景观/相机/灯光/道具/运镜/渲染）
  - EEVEE 1080p 渲染预设（24fps、1920x1080、色彩管理 AgX）
  - 四台相机预设：总览 / 主轴 / 校门 / 图书馆
  - 三套灯光预设：日 / 黄昏 / 夜
  - 8 个基础材质（混凝土、涂料、玻璃、红砖、沥青、草地、广场砖、金属）
  - 一块占位地面（后续由真实场地替换）

兼容 Blender 4.x / 5.x。
"""

import bpy
import sys
import os
import math
import argparse

COLLECTIONS = [
    ("00_SITE", "场地与地面"),
    ("10_BUILDING_PROTO", "建筑原型（教学楼/图书馆/实验楼/宿舍/风雨操场）"),
    ("11_BUILDING_INSTANCE", "建筑实例（链接复制，不复制网格数据）"),
    ("20_LANDSCAPE", "植被与绿化"),
    ("30_CAMERAS", "相机预设"),
    ("40_LIGHTS", "灯光预设"),
    ("50_PROPS", "室外道具"),
    ("60_CAMERAS_ANIM", "运镜（相机动画）"),
    ("90_RENDER", "渲染输出与后期"),
]

def _argv():
    if "--" in sys.argv:
        return sys.argv[sys.argv.index("--") + 1:]
    return []

def _set(node, name, value):
    if node and name in node.inputs:
        try:
            node.inputs[name].default_value = value
        except Exception:
            pass

def _principled(mat):
    try:
        nt = mat.node_tree
        if nt is None:
            return None
        for n in nt.nodes:
            if n.type == "BSDF_PRINCIPLED":
                return n
    except Exception:
        pass
    return None

def _mat(name, color, rough=0.7, metallic=0.0):
    m = bpy.data.materials.get(name) or bpy.data.materials.new(name)
    # 零用户材质存盘会被丢弃，必须打 fake_user（2026-12-19 实测：修前 .blend 里材质数为 0）
    m.use_fake_user = True
    b = _principled(m)
    _set(b, "Base Color", (color[0], color[1], color[2], 1.0))
    _set(b, "Roughness", rough)
    _set(b, "Metallic", metallic)
    return m

def _setup_render(sc):
    avail = [e.identifier for e in
             bpy.types.RenderSettings.bl_rna.properties["engine"].enum_items]
    for e in ("BLENDER_EEVEE_NEXT", "BLENDER_EEVEE"):
        if e in avail:
            sc.render.engine = e
            break
    sc.render.resolution_x = 1920
    sc.render.resolution_y = 1080
    sc.render.resolution_percentage = 100
    sc.render.fps = 24
    sc.frame_start = 1
    sc.frame_end = 1440
    sc.render.film_transparent = False
    sc.render.image_settings.file_format = "PNG"
    sc.render.image_settings.color_mode = "RGB"
    sc.render.filepath = "//render/frames/"
    for attr, val in (("taa_render_samples", 64), ("use_raytracing", True),
                      ("use_shadows", True), ("shadow_ray_count", 2)):
        try:
            setattr(sc.eevee, attr, val)
        except Exception as e:
            print("EEVEE_SET_WARN:", attr, e)
    vs = sc.view_settings
    try:
        names = [v.identifier for v in
                 vs.bl_rna.properties["view_transform"].enum_items]
    except Exception:
        names = []
    for cand in ("AgX", "Filmic", "Standard"):
        if cand in names:
            vs.view_transform = cand
            break
    vs.exposure = 0.0
    vs.gamma = 1.0
    for attr, val in (("device", "GPU"), ("use_adaptive_sampling", True),
                      ("use_denoising", True), ("tile_size", 128),
                      ("max_bounces", 8)):
        try:
            setattr(sc.cycles, attr, val)
        except Exception:
            pass

def _setup_world(sc):
    world = bpy.data.worlds.get("World") or bpy.data.worlds.new("World")
    sc.world = world
    try:
        world.use_nodes = True
    except Exception:
        pass
    nt = world.node_tree
    if nt is None:
        return
    nt.nodes.clear()
    out = nt.nodes.new("ShaderNodeOutputWorld")
    bg = nt.nodes.new("ShaderNodeBackground")
    try:
        sky = nt.nodes.new("ShaderNodeTexSky")
    except Exception:
        sky = None
    if sky:
        # 5.x 起 NISHITA 被 SINGLE/MULTIPLE_SCATTERING 取代；写死 NISHITA 会静默退到 HOSEK_WILKIE
        for st in ("MULTIPLE_SCATTERING", "NISHITA", "HOSEK_WILKIE", "PREETHAM"):
            try:
                sky.sky_type = st
                break
            except Exception:
                continue
        for attr, val in (("sun_elevation", math.radians(35)),
                          ("sun_rotation", math.radians(200)),
                          ("sun_disc", True)):
            try:
                setattr(sky, attr, val)
            except Exception:
                pass
        nt.links.new(sky.outputs["Color"], bg.inputs["Color"])
    else:
        bg.inputs["Color"].default_value = (0.35, 0.5, 0.78, 1.0)
    bg.inputs["Strength"].default_value = 1.0
    nt.links.new(bg.outputs["Background"], out.inputs["Surface"])

def _setup_cameras(col):
    specs = [
        ("CAM_Overview_总览", (120, -120, 95), (1.20, 0.0, 0.79), 32),
        ("CAM_Axis_主轴", (0, -90, 6), (1.50, 0.0, 0.0), 24),
        ("CAM_Gate_校门", (10, -60, 3.2), (1.42, 0.0, 0.15), 35),
        ("CAM_Lib_图书馆", (-30, -40, 8), (1.35, 0.0, -0.5), 28),
    ]
    out = []
    for name, loc, rot, lens in specs:
        cd = bpy.data.cameras.new(name)
        cd.lens = lens
        cd.clip_start = 0.1
        cd.clip_end = 2000
        ob = bpy.data.objects.new(name, cd)
        col.objects.link(ob)
        ob.location = loc
        ob.rotation_euler = rot
        out.append(ob)
    return out

def _setup_lights(col):
    presets = []
    d = bpy.data.lights.new("SUN_Day", type="SUN")
    d.energy = 3.5
    try:
        d.angle = 0.02
    except Exception:
        pass
    o = bpy.data.objects.new("SUN_Day", d)
    col.objects.link(o)
    o.location = (0, 0, 60)
    o.rotation_euler = (math.radians(50), math.radians(12), math.radians(30))
    presets.append(o)

    d2 = bpy.data.lights.new("SUN_Dusk", type="SUN")
    d2.energy = 2.2
    d2.color = (1.0, 0.72, 0.45)
    try:
        d2.angle = 0.03
    except Exception:
        pass
    o2 = bpy.data.objects.new("SUN_Dusk", d2)
    col.objects.link(o2)
    o2.location = (0, 0, 50)
    o2.rotation_euler = (math.radians(74), 0, math.radians(250))
    presets.append(o2)

    d3 = bpy.data.lights.new("SUN_Night", type="SUN")
    d3.energy = 0.15
    d3.color = (0.6, 0.7, 1.0)
    o3 = bpy.data.objects.new("SUN_Night", d3)
    col.objects.link(o3)
    o3.location = (0, 0, 50)
    o3.rotation_euler = (math.radians(60), 0, 0)
    presets.append(o3)
    return presets

def _setup_materials():
    _mat("MAT_Concrete_浅灰混凝土", (0.72, 0.72, 0.70), 0.75)
    _mat("MAT_WhiteWall_白色涂料", (0.88, 0.88, 0.86), 0.85)
    _mat("MAT_Glazing_玻璃", (0.55, 0.68, 0.75), 0.08, 0.0)
    _mat("MAT_Red_红砖与标识", (0.55, 0.16, 0.13), 0.7)
    _mat("MAT_Asphalt_沥青", (0.10, 0.10, 0.11), 0.9)
    _mat("MAT_Grass_草地", (0.24, 0.38, 0.16), 0.95)
    _mat("MAT_Paving_广场砖", (0.62, 0.60, 0.57), 0.8)
    _mat("MAT_Metal_金属栏杆", (0.45, 0.46, 0.48), 0.35, 0.9)

def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("--out", default="longhua_school.blend")
    ap.add_argument("--force", action="store_true", help="覆盖已存在的 .blend")
    args, _unknown = ap.parse_known_args(_argv())

    out = os.path.abspath(args.out)
    if os.path.exists(out) and not args.force:
        print("BOOTSTRAP_SKIP: 已存在 %s（加 --force 才会覆盖）" % out)
        return

    bpy.ops.wm.read_factory_settings(use_empty=True)
    sc = bpy.context.scene
    sc.name = "LonghuaHighSchool"

    cols = {}
    for name, note in COLLECTIONS:
        c = bpy.data.collections.new(name)
        sc.collection.children.link(c)
        try:
            c["note"] = note
        except Exception:
            pass
        cols[name] = c

    _setup_render(sc)
    _setup_world(sc)
    _setup_materials()

    bpy.ops.mesh.primitive_plane_add(size=400, location=(0, 0, 0))
    g = bpy.context.active_object
    g.name = "SITE_Ground_Placeholder"
    for c in list(g.users_collection):
        c.objects.unlink(g)
    cols["00_SITE"].objects.link(g)

    _setup_cameras(cols["30_CAMERAS"])
    _setup_lights(cols["40_LIGHTS"])
    sc.camera = bpy.data.objects.get("CAM_Overview_总览")

    d = os.path.dirname(out)
    if d:
        os.makedirs(d, exist_ok=True)
    bpy.ops.wm.save_as_mainfile(filepath=out)
    print("BOOTSTRAP_SAVED:", out)

if __name__ == "__main__":
    main()
