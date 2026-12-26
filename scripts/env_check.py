"""env_check.py — 环境检测与渲染链路验证

用法（Blender 4.x / 5.x 通用）：
    blender --background --python scripts/env_check.py -- --out reports/env_check.json --workdir tmp

产出：JSON 报告 + EEVEE / Cycles 两张测试渲染图。
用于正式建模前确认：Blender 版本、渲染后端（OPTIX/CUDA/ONEAPI/METAL）、
显存/内存/磁盘余量，以及「建场景 -> 保存 -> 渲染」整条链路是否通。
"""

import bpy
import sys
import os
import json
import time
import shutil
import argparse

def _argv():
    """取 -- 之后的自定义参数。"""
    if "--" in sys.argv:
        return sys.argv[sys.argv.index("--") + 1:]
    return []

def _engines():
    """返回本版本真正可用的渲染引擎。

    静态枚举（bl_rna enum_items）对 engine 这类动态枚举是空的（5.3.1 实测只返回
    BLENDER_EEVEE），所以改为逐个试设。
    """
    sc = bpy.context.scene
    ok = []
    for e in ("BLENDER_EEVEE", "BLENDER_EEVEE_NEXT", "CYCLES", "BLENDER_WORKBENCH"):
        try:
            sc.render.engine = e
            ok.append(e)
        except Exception:
            pass
    return ok

def _pick_engine(preferred):
    """在可用引擎里挑一个；4.2+ 为 BLENDER_EEVEE_NEXT，5.x 回到 BLENDER_EEVEE。"""
    avail = _engines()
    for e in preferred:
        if e in avail:
            return e
    return None

def _disk(path):
    try:
        u = shutil.disk_usage(path)
        return {"total_gb": round(u.total / 2**30, 1), "free_gb": round(u.free / 2**30, 1)}
    except Exception as e:
        return {"error": str(e)}

def _ram():
    """物理内存（Windows 用 ctypes，其他平台退化到 psutil）。"""
    try:
        import ctypes
        class M(ctypes.Structure):
            _fields_ = [("dwLength", ctypes.c_ulong),
                        ("dwMemoryLoad", ctypes.c_ulong),
                        ("ullTotalPhys", ctypes.c_ulonglong),
                        ("ullAvailPhys", ctypes.c_ulonglong),
                        ("ullTotalPageFile", ctypes.c_ulonglong),
                        ("ullAvailPageFile", ctypes.c_ulonglong),
                        ("ullTotalVirtual", ctypes.c_ulonglong),
                        ("ullAvailVirtual", ctypes.c_ulonglong),
                        ("ullAvailExtendedVirtual", ctypes.c_ulonglong)]
        m = M()
        m.dwLength = ctypes.sizeof(M)
        ctypes.windll.kernel32.GlobalMemoryStatusEx(ctypes.byref(m))
        return {"total_gb": round(m.ullTotalPhys / 2**30, 1),
                "avail_gb": round(m.ullAvailPhys / 2**30, 1)}
    except Exception as e:
        try:
            import psutil
            vm = psutil.virtual_memory()
            return {"total_gb": round(vm.total / 2**30, 1),
                    "avail_gb": round(vm.available / 2**30, 1)}
        except Exception:
            return {"error": str(e)}

def _ps1_bom(scripts_dir):
    """检查 scripts/*.ps1 是否带 UTF-8 BOM。

    PowerShell 5.1 读无 BOM 的 .ps1 会按 GBK 解析，脚本里只要有中文就 ParserError，
    而且报错位置和真实原因对不上（2026-12 实测 run_all.ps1 因此从未跑通）。
    """
    out = {"dir": scripts_dir, "files": [], "ok": True}
    try:
        names = sorted(n for n in os.listdir(scripts_dir)
                       if n.lower().endswith(".ps1"))
    except Exception as e:
        return {"dir": scripts_dir, "error": str(e), "ok": False}
    for n in names:
        p = os.path.join(scripts_dir, n)
        try:
            with open(p, "rb") as f:
                head = f.read(3)
        except Exception as e:
            out["files"].append({"name": n, "error": str(e)})
            out["ok"] = False
            continue
        has = head == b"\xef\xbb\xbf"
        out["files"].append({"name": n, "has_bom": has})
        if not has:
            out["ok"] = False
    return out

def _cycles_devices():
    """枚举 Cycles 可用计算设备。"""
    out = {"backend": None, "devices": []}
    try:
        prefs = bpy.context.preferences.addons.get("cycles")
        if prefs is None:
            return {"error": "cycles addon not enabled"}
        cp = prefs.preferences
        found = False
        for backend in ("OPTIX", "CUDA", "HIP", "ONEAPI", "METAL"):
            try:
                cp.compute_device_type = backend
            except TypeError:
                continue
            except Exception:
                continue
            try:
                cp.get_devices_for_type(backend)
            except Exception:
                pass
            for d in cp.devices:
                if d.type == backend:
                    found = True
                    out["devices"].append({"name": d.name, "type": d.type,
                                           "use": bool(d.use)})
        if found:
            out["backend"] = out["devices"][0]["type"]
            # 探测循环会把 compute_device_type 留在最后一个能设上的后端（Windows 上常是
            # CUDA/METAL），必须改回首选后端，否则后面的 Cycles 基准测的并不是 OPTIX。
            try:
                cp.compute_device_type = out["backend"]
            except Exception:
                pass
            for d in cp.devices:
                d.use = True
        else:
            out["backend"] = "CPU"
            try:
                cp.compute_device_type = "NONE"
            except Exception:
                pass
        out["compute_device_type_final"] = cp.compute_device_type
    except Exception as e:
        out["error"] = str(e)
    return out

def _set_input(node, name, value):
    """安全设置 Principled BSDF 的输入（5.x 改名过 some sockets）。"""
    if not node:
        return False
    for key in (name,):
        if key in node.inputs:
            try:
                node.inputs[key].default_value = value
                return True
            except Exception:
                pass
    return False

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

def _build_test_scene():
    """低成本但有代表性的测试场景：细分几何 + 金属/粗糙材质 + 太阳光。"""
    bpy.ops.wm.read_factory_settings(use_empty=True)
    sc = bpy.context.scene

    bpy.ops.mesh.primitive_plane_add(size=40, location=(0, 0, 0))
    ground = bpy.context.active_object
    ground.name = "TestGround"
    mat = bpy.data.materials.new("TestMat")
    b = _principled(mat)
    _set_input(b, "Base Color", (0.55, 0.55, 0.52, 1.0))
    _set_input(b, "Roughness", 0.8)
    ground.data.materials.append(mat)

    bpy.ops.mesh.primitive_uv_sphere_add(radius=2, segments=64, ring_count=32,
                                        location=(0, 0, 2))
    ball = bpy.context.active_object
    ball.name = "TestBall"
    m2 = bpy.data.materials.new("GlossMat")
    b2 = _principled(m2)
    _set_input(b2, "Metallic", 0.6)
    _set_input(b2, "Roughness", 0.15)
    ball.data.materials.append(m2)

    bpy.ops.mesh.primitive_cube_add(size=3, location=(5, 2, 1.5))
    bpy.context.active_object.name = "TestBox"

    bpy.ops.object.light_add(type="SUN", location=(4, -4, 8))
    sun = bpy.context.active_object
    sun.data.energy = 4.0
    try:
        sun.data.angle = 0.02
    except Exception:
        pass

    cam_data = bpy.data.cameras.new("TestCam")
    cam = bpy.data.objects.new("TestCam", cam_data)
    sc.collection.objects.link(cam)
    cam.location = (9, -9, 5.5)
    cam.rotation_euler = (1.1, 0.0, 0.78)
    cam_data.lens = 35
    sc.camera = cam

    sc.render.resolution_x = 960
    sc.render.resolution_y = 540
    sc.render.resolution_percentage = 100
    sc.render.film_transparent = False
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
    return sc

def _render(sc, engine, out_path, samples=64):
    """渲染一帧并返回耗时；异常不抛出，返回 error 字段。"""
    try:
        sc.render.engine = engine
    except Exception as e:
        return {"engine": engine, "error": "engine unavailable: %s" % e}
    sc.render.filepath = out_path
    sc.render.image_settings.file_format = "PNG"
    if engine == "CYCLES":
        sc.cycles.device = "GPU"
        sc.cycles.samples = samples
        sc.cycles.use_adaptive_sampling = True
        sc.cycles.use_denoising = True
        for attr, val in (("tile_size", 128), ("max_bounces", 8)):
            try:
                setattr(sc.cycles, attr, val)
            except Exception:
                pass
    else:
        for attr, val in (("taa_render_samples", samples), ("use_raytracing", True),
                          ("use_shadows", True)):
            try:
                setattr(sc.eevee, attr, val)
            except Exception:
                pass
    t0 = time.time()
    try:
        bpy.ops.render.render(write_still=True)
        return {"engine": engine, "seconds": round(time.time() - t0, 2),
                "path": out_path}
    except Exception as e:
        return {"engine": engine, "error": str(e),
                "seconds": round(time.time() - t0, 2)}

def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("--out", default="reports/env_check.json")
    ap.add_argument("--workdir", default=".")
    args, _unknown = ap.parse_known_args(_argv())

    workdir = os.path.abspath(args.workdir)
    os.makedirs(workdir, exist_ok=True)
    out_path = os.path.abspath(args.out)
    d = os.path.dirname(out_path)
    if d:
        os.makedirs(d, exist_ok=True)

    avail = _engines()
    eevee = _pick_engine(["BLENDER_EEVEE_NEXT", "BLENDER_EEVEE"])
    report = {
        "blender_version_string": bpy.app.version_string,
        "blender_version": list(bpy.app.version),
        "binary": bpy.app.binary_path,
        "available_engines": avail,
        "eevee_engine_id": eevee,
        "cycles": _cycles_devices(),
        "ram": _ram(),
        "disk_workdir": _disk(workdir),
        "disk_c": _disk("C:\\") if os.name == "nt" else {},
        "ps1_bom": _ps1_bom(os.path.dirname(os.path.abspath(__file__))),
        "renders": [],
    }

    sc = _build_test_scene()
    blend_path = os.path.join(workdir, "test_scene.blend")
    bpy.ops.wm.save_as_mainfile(filepath=blend_path)
    report["saved_blend"] = blend_path

    if eevee:
        report["renders"].append(_render(sc, eevee,
                                           os.path.join(workdir, "test_eevee.png"), 64))
    report["renders"].append(_render(sc, "CYCLES",
                                       os.path.join(workdir, "test_cycles.png"), 64))
    report["renders"].append(_render(sc, "BLENDER_WORKBENCH",
                                       os.path.join(workdir, "test_workbench.png"), 8))

    with open(out_path, "w", encoding="utf-8") as f:
        json.dump(report, f, ensure_ascii=False, indent=2)
    print("ENV_CHECK_REPORT:", out_path)
    print(json.dumps(report, ensure_ascii=False, indent=2))

if __name__ == "__main__":
    main()
