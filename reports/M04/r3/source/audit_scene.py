"""audit_scene.py — 场景体检（性能与规范检查）

用法：
    blender --background path/to/scene.blend --python scripts/audit_scene.py -- --out reports/audit.json

检查项（对应 AGENTS.md 第 3 节）：
  物体数 / 网格数据块数 / 总三角面数 / 重复网格 / 实例化率 / 高面数物体 /
  贴图数量与分辨率总量 / 高开销修改器 / 空物体 / 孤立数据 / 外部依赖缺失 /
  场景加载耗时 / 工程文件体积
并与上一次报告做增量比较，输出新增/异常项。
"""

import bpy
import sys
import os
import json
import time
import hashlib
import argparse

COLLECTION_PREFIXES = ("00_SITE", "10_BUILDING", "20_LANDSCAPE",
                        "30_CAMERAS", "40_LIGHTS", "50_PROPS", "90_RENDER")

def _argv():
    if "--" in sys.argv:
        return sys.argv[sys.argv.index("--") + 1:]
    return []

def _mesh_signature(mesh):
    """用顶点坐标做粗签名，用于识别「看起来一样」的重复网格。"""
    h = hashlib.blake2b(digest_size=16)
    h.update(str(len(mesh.vertices)).encode())
    h.update(str(len(mesh.polygons)).encode())
    for v in mesh.vertices:
        h.update(("%0.3f,%0.3f,%0.3f" % tuple(v.co)).encode())
    # Identical bases are common in procedural foliage. Compare the entire crown and topology.
    for face in mesh.polygons:
        h.update(str(tuple(face.vertices)).encode("ascii"))
    return h.hexdigest()

def audit(file_path, out_path):
    if bpy.data.is_dirty: raise RuntimeError("Save before reopening")
    t0 = time.time()
    bpy.ops.wm.open_mainfile(filepath=file_path)
    load_seconds = round(time.time() - t0, 2)

    sc = bpy.context.scene
    meshes = [m for m in bpy.data.meshes]
    objects = list(bpy.data.objects)

    total_tris = 0
    per_obj = []
    for ob in objects:
        if ob.type != "MESH":
            continue
        me = ob.evaluated_get(bpy.context.evaluated_depsgraph_get()).data
        tris = sum(max(0, len(p.vertices) - 2) for p in me.polygons)
        total_tris += tris
        per_obj.append({"name": ob.name, "tris": tris,
                        "verts": len(me.vertices),
                        "data_users": ob.data.users,
                        "modifiers": [m.type for m in ob.modifiers],
                        "collection": ob.users_collection[0].name
                        if ob.users_collection else ""})

    # 重复网格：相同签名的 mesh 数据块
    sig = {}
    for m in meshes:
        if len(m.vertices) == 0:
            continue
        sig.setdefault(_mesh_signature(m), []).append(m.name)
    dup_groups = [v for v in sig.values() if len(v) > 1]

    # 实例化率：mesh 数据块被 >1 个物体共用的比例
    linked_meshes = sum(1 for m in meshes if m.users > 1)
    mesh_objects = sum(1 for ob in objects if ob.type == "MESH")
    instancing_ratio = round(linked_meshes / mesh_objects, 3) if mesh_objects else 0.0

    images = [{"name": i.name, "w": i.size[0], "h": i.size[1],
               "px_m": round(i.size[0] * i.size[1] / 1e6, 2),
               "packed": bool(i.packed_file), "filepath": i.filepath}
              for i in bpy.data.images]
    tex_mpx = round(sum(x["px_m"] for x in images), 2)

    heavy_mods = []
    for ob in objects:
        for m in ob.modifiers:
            if m.type in ("FLUID", "CLOTH", "SOFT_BODY", "COLLISION",
                          "DYNAMIC_PAINT", "PARTICLE_SYSTEM", "EXPLODE"):
                heavy_mods.append({"object": ob.name, "modifier": m.type})

    empties = [ob.name for ob in objects if ob.type == "EMPTY"]

    missing = []
    for lib in bpy.data.libraries:
        if not os.path.exists(bpy.path.abspath(lib.filepath)): missing.append({"library": lib.filepath, "resolved": os.path.exists(bpy.path.abspath(lib.filepath))})
    for img in bpy.data.images:
        if img.filepath and not img.packed_file:
            p = bpy.path.abspath(img.filepath)
            if not os.path.exists(p):
                missing.append({"image": img.name, "filepath": p, "resolved": False})

    orphans = [b.name for b in bpy.data.meshes if b.users == 0]

    file_size_mb = round(os.path.getsize(file_path) / 2**20, 2)

    report = {
        "file": file_path,
        "file_size_mb": file_size_mb,
        "load_seconds": load_seconds,
        "scene": sc.name,
        "counts": {"objects": len(objects), "mesh_datablocks": len(meshes),
                   "images": len(images), "materials": len(bpy.data.materials),
                   "cameras": len(bpy.data.cameras), "lights": len(bpy.data.lights)},
        "geometry": {"total_tris": total_tris,
                     "avg_tris_per_object": round(total_tris / mesh_objects, 1)
                     if mesh_objects else 0,
                     "instancing_ratio": instancing_ratio,
                     "linked_mesh_datablocks": linked_meshes},
        "duplicate_mesh_groups": len(dup_groups),
        "duplicate_mesh_examples": dup_groups[:20],
        "heavy_objects": sorted(per_obj, key=lambda x: -x["tris"])[:15],
        "textures": {"image_count": len(images), "total_mpx": tex_mpx,
                     "oversize": [i for i in images
                                  if max(i["w"], i["h"]) > 2048]},
        "heavy_modifiers": heavy_mods,
        "empties": empties[:50],
        "missing_dependencies": missing,
        "orphan_meshes": orphans[:50],
    }

    # 规则告警（阈值来自 AGENTS.md）
    warnings = []
    if report["geometry"]["total_tris"] > 3_000_000:
        warnings.append("总三角面超过 300 万，先做实例化整改")
    if report["duplicate_mesh_groups"] > 0:
        warnings.append("存在重复 mesh 数据块 %d 组，应改为实例化/链接"
                        % report["duplicate_mesh_groups"])
    # Keep the historical field for deltas. One mesh used 100 times gives
    # 1/100 on that metric. Use actual mesh object coverage for warnings.
    import collections
    mesh_users=collections.Counter(o.data for o in objects if o.type=='MESH' and not o.name.startswith('M02_SRC_'))
    covered=sum(n for n in mesh_users.values() if n>1)
    coverage=covered/max(1,sum(mesh_users.values()))
    report["geometry"].update(shared_objects=covered,nonlibrary_mesh_objects=sum(mesh_users.values()),shared_object_ratio=round(coverage,4))
    if coverage < 0.2 and mesh_objects > 50:
        warnings.append("实例化率仅 %.1f%%，重复构件可能未共享数据"
                        % (coverage * 100))
    if tex_mpx > 400:
        warnings.append("贴图总量 %.0f Mpx 偏大，建议降到 2K 以内" % tex_mpx)
    if heavy_mods:
        warnings.append("存在高开销修改器 %d 处，需缓存或移除" % len(heavy_mods))
    if report["load_seconds"] > 20:
        warnings.append("场景加载 %.1fs 偏慢，考虑分区与按需加载" % load_seconds)
    if missing:
        warnings.append("有 %d 个外部依赖缺失" % len(missing))
    if report["textures"]["oversize"]: warnings.append("texture > 2048")
    if sc.get("M01"):
        import runpy
        extra={"report_target":os.path.dirname(out_path)} if __name__=="m03_job" or sc.get("M03") else {}
        runpy.run_path(os.path.join(os.path.dirname(__file__),"test_site_geometry.py"),init_globals=extra,run_name="m02_job" if sc.get("M02") else "m01_job")
    if sc.get("M02"):
        runpy.run_path(os.path.join(os.path.dirname(__file__),"test_teaching.py"),init_globals=extra,run_name="m02_job")
        with open(os.path.join(extra["report_target"],"teaching.json") if extra else os.path.join(os.path.dirname(__file__),"../reports/M02",sc["M02"],"geometry.json"),encoding="utf8") as fh:
            report["teaching"]=json.load(fh)
    if sc.get("M03"):
        result=runpy.run_path(os.path.join(os.path.dirname(__file__),"test_library.py"),init_globals={"report_target":os.path.dirname(out_path)},run_name="m03_job")
        report["library_court"]=result["summary"]
    if sc.get("M03Q") or sc.get("M04"):
        import runpy
        checks=runpy.run_path(os.path.join(os.path.dirname(__file__),"study_test.py"),init_globals={"report_target":os.path.dirname(out_path)},run_name="study_audit")
        report["new_studies"]=checks["metrics"]
    report["warnings"] = warnings

    # 与上次报告比较
    prev_path = os.path.join(os.path.dirname(out_path), "audit_prev.json")
    if os.path.exists(out_path) or os.path.exists(prev_path):
        try:
            with open(out_path if os.path.exists(out_path) else prev_path, "r", encoding="utf-8") as f:
                prev = json.load(f)
            def d(key, sub=None):
                a = prev.get(key, {})
                b = report.get(key, {})
                if sub:
                    a, b = a.get(sub, 0), b.get(sub, 0)
                return round(b - a, 2)
            report["delta"] = {
                "objects": d("counts", "objects"),
                "tris": d("geometry", "total_tris"),
                "file_size_mb": d("file_size_mb"),
                "load_seconds": d("load_seconds"),
                "duplicate_groups": d("duplicate_mesh_groups"),
                "instancing_ratio": d("geometry","instancing_ratio"),
                "total_mpx": d("textures","total_mpx"),
            }
        except Exception:
            report["delta"] = None
    try:
        import shutil
        if os.path.isfile(out_path):
            shutil.copy2(out_path,out_path+"."+str(time.time_ns())+".json")
            shutil.copy2(out_path,prev_path)
        with open(out_path, "w", encoding="utf-8") as f:
            json.dump(report, f, ensure_ascii=False, indent=2)
        if not os.path.isfile(prev_path): shutil.copy2(out_path,prev_path)
    except Exception as e:
        raise

    print("AUDIT_REPORT:", out_path)
    print(json.dumps(report, ensure_ascii=False, indent=2))
    return report

def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("--out", default="reports/audit.json")
    args, _unknown = ap.parse_known_args(_argv())
    blend = bpy.data.filepath or (sys.argv[1] if len(sys.argv) > 1 else "")
    if not blend or not os.path.exists(blend):
        print("AUDIT_FATAL: 未找到 .blend 文件，请用 blender -b file.blend --python audit_scene.py")
        return
    audit(bpy.path.abspath(blend), os.path.abspath(args.out))

if __name__=="m01_job":
    from site_common import OUT,ROOT
    import shutil
    OUT=OUT/'single/blender'
    OUT.mkdir(parents=True,exist_ok=True)
    if not (OUT/'audit_prev.json').exists(): shutil.copy2(ROOT/'reports/M01/v2/audit.json',OUT/'audit_prev.json')
    audit(bpy.data.filepath,str(OUT/"audit.json"))
if __name__ == "__main__":
    main()

if __name__=='m02_job':
    from site_common import ROOT
    import shutil
    assert bpy.context.scene['M02']==rev
    path=ROOT/'reports/M02'/rev
    if not (path/'audit_prev.json').exists():
        prior=ROOT/'reports/audit.json' if rev=='r1' else path.parent/('r'+str(int(rev[1:])-1))/'audit.json'
        shutil.copy2(prior,path/'audit_prev.json')
    audit(bpy.data.filepath,str(path/'audit.json'))

if __name__=='m03_job':
    from site_common import ROOT
    import shutil
    assert (bpy.context.scene.get('M03') or 'r0')==rev
    path=ROOT/'reports/M03'/rev
    if not (path/'audit_prev.json').exists():
        prior=path.parent/'baseline/audit.json' if rev=='r0' else path.parent/('r'+str(int(rev[1:])-1))/'audit.json'
        shutil.copy2(prior,path/'audit_prev.json')
    audit(bpy.data.filepath,str(path/'audit.json'))
