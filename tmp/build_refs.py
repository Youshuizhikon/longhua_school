import cv2, os, csv, shutil
from PIL import Image, ImageDraw, ImageFont

root = r"F:\codexworkspace\longhua_school"
refs = os.path.join(root, "assets", "refs")
src = os.path.join(root, "tmp", "bili_video.mp4")

# ---------- 1) 抽帧 ----------
aerial = [(t, "航拍A") for t in range(13, 20)] + [(t, "航拍B") for t in range(38, 46)] + [(t, "航拍C") for t in range(48, 55)]
final = [(t, "航拍D") for t in range(263, 281)]
ground = [(t, "地面") for t in (20, 23, 26, 29, 32, 36, 239, 242, 245, 248, 251, 255, 257, 259, 261)]
cap = cv2.VideoCapture(src)
saved = []
for t, tag in aerial + final + ground:
    cap.set(cv2.CAP_PROP_POS_MSEC, t * 1000.0)
    ok, fr = cap.read()
    if not ok:
        continue
    name = "VID_BILI_%03ds.jpg" % t
    cv2.imwrite(os.path.join(refs, name), fr, [cv2.IMWRITE_JPEG_QUALITY, 93])
    saved.append((name, t, tag))
vid_dst = os.path.join(refs, "VID_BILI_BV19M4y1i7TC_360p.mp4")
shutil.copyfile(src, vid_dst)

# ---------- 2) 台账 ----------
NF = "https://static.nfapp.southcn.com/content/201804/03/c1068359.html"
SZ = "https://szeb.sz.gov.cn/szzkw/ztzl/gzjdxxbxtsjs2026/gbpg/content/post_12810085.html"
SN = "https://applonghua.sznews.com/jhxt/files/szxw/News/202303/31/150378.html"
BV = "https://www.bilibili.com/video/BV19M4y1i7TC/"
rows = []
def add(f, module, stype, source, date, usage, notes):
    rows.append([f, module, stype, source, date, usage, notes])

nf = [
 ("WEB_NFPLUS_01_effect.jpg", "M01/M02", "体量与整体关系参考", "设计效果图"),
 ("WEB_NFPLUS_02_south_elev.jpg", "M02", "南立面体量、层数、开窗规律", "立面图"),
 ("WEB_NFPLUS_03_east_elev.jpg", "M02/M05", "东立面体量、层数", "立面图"),
 ("WEB_NFPLUS_04_aerial.jpg", "M01", "总平面关系、运动场与建筑群方位", "鸟瞰效果图"),
 ("WEB_NFPLUS_05_effect.jpg", "M01/M06", "运动场、风雨操场体量", "设计效果图"),
 ("WEB_NFPLUS_06_site_plan.jpg", "M01", "功能分区与入口位置", "校园平面图"),
 ("WEB_NFPLUS_07_learning.jpg", "M08", "灰空间与学习空间意向", "示意图"),
 ("WEB_NFPLUS_08_library.jpg", "M03", "图书馆内部大台阶与斜屋面（室内，仅作体量参考）", "室内效果图"),
 ("WEB_NFPLUS_09_green.jpg", "M02", "屋顶绿化与立面", "设计效果图"),
 ("WEB_NFPLUS_10_spiral.jpg", "M07", "双螺旋/内向书院概念", "示意图"),
]
for f, m, u, n in nf:
    add(f, m, "公开报道配图·设计图", NF, "2018-04-03", u, n + "；640px；非实景，须与实拍/视频交叉验证")

sz = [
 ("WEB_SZEB_01_4446467.jpg", "-", "不作为建模依据", "疑似AI合成宣传图（背景山脉与建筑形态均不符）"),
 ("WEB_SZEB_02_4446469.jpg", "M09", "校门弧形门楼体量与配色", "海报内含校门实拍"),
 ("WEB_SZEB_03_4446464.jpg", "M01", "跑道与绿化", "海报内含操场实拍"),
 ("WEB_SZEB_04_4446468.jpg", "-", "不作为建模依据", "教师人像"),
 ("WEB_SZEB_05_4446461.jpg", "M10", "绿化与建筑配色", "海报内含4张实拍（其中2张为公园）"),
 ("WEB_SZEB_06_4446462.jpg", "-", "不作为建模依据", "航拍图来源存疑（海报文字与地理不符）"),
 ("WEB_SZEB_07_4446465.jpg", "M08", "下沉庭院材质（石材、玻璃栏板）", "海报内含庭院实拍"),
 ("WEB_SZEB_08_4446460.jpg", "-", "待查看后定", "海报"),
 ("WEB_SZEB_09_4446463.jpg", "M08", "书院大台阶尺度", "海报内含大台阶实拍"),
 ("WEB_SZEB_10_4446466.jpg", "M05/M01", "宿舍弧形阳台、楼梯塔、跑道", "海报内含宿舍与跑道实拍"),
 ("WEB_SZEB_11_4446458.jpg", "-", "不作为建模依据", "官方微信二维码"),
]
for f, m, u, n in sz:
    add(f, m, "官方页面配图·宣传海报", SZ, "2026", u, n + "；海报经过调色，取色需谨慎")

sn = [
 ("WEB_SZNEWS_01_gate.jpg", "M09", "校门正面", "1080x448"),
 ("WEB_SZNEWS_02_bougainvillea.jpg", "M02/M10", "教学楼外立面与绿化", "1080x795"),
 ("WEB_SZNEWS_03_track_teaching.jpg", "M01/M02/M05", "跑道、草坪、宿舍与教学楼关系", "799x533"),
 ("WEB_SZNEWS_04_teaching_ext_a.jpg", "M02", "教学楼外立面", "1080x722"),
 ("WEB_SZNEWS_05_teaching_ext_b.jpg", "M09/M02", "横幅楼与入口", "1080x751"),
 ("WEB_SZNEWS_06_teaching_ext_c.jpg", "M02", "教学楼外立面（竖幅）", "1002x1440；原文图注误写为龙岗高级中学"),
 ("WEB_SZNEWS_07_sunken_court.jpg", "M08", "下沉庭院", "1080x720"),
]
for f, m, u, n in sn:
    add(f, m, "公开报道配图·实拍", SN, "2023-03-31", u, n)

add("VID_BILI_BV19M4y1i7TC_360p.mp4", "M01/M02/M05/M09", "公开视频·航拍与实拍", BV, "2023-05-17",
    "校园总平面布局、建筑体量与层数、跑道与球场、屋顶平台、校门", "UP主：看深校；360p；本项目布局主依据")
for name, t, tag in saved:
    add(name, "M01/M02/M05", "视频抽帧·" + tag, BV, "2023-05-17", "布局与体量参考", "第%d秒；640x360" % t)

with open(os.path.join(refs, "INDEX.csv"), "w", encoding="utf-8-sig", newline="") as fh:
    w = csv.writer(fh)
    w.writerow(["file", "module", "source_type", "source", "date", "usage", "notes"])
    w.writerows(rows)

# ---------- 3) 总览图 ----------
try:
    font = ImageFont.truetype("C:/Windows/Fonts/msyh.ttc", 15)
except Exception:
    font = ImageFont.load_default()

def sheet(items, out, cols=6, tw=300, th=200):
    n = len(items)
    rws = (n + cols - 1) // cols
    sh = Image.new("RGB", (cols * tw, rws * (th + 46)), (24, 24, 24))
    d = ImageDraw.Draw(sh)
    for i, (f, lab) in enumerate(items):
        x0 = (i % cols) * tw
        y0 = (i // cols) * (th + 46)
        try:
            im = Image.open(os.path.join(refs, f)).convert("RGB")
            im.thumbnail((tw - 6, th - 6))
            sh.paste(im, (x0 + (tw - im.width) // 2, y0 + (th - im.height) // 2))
        except Exception as e:
            d.text((x0 + 6, y0 + 6), "ERR", fill=(255, 80, 80), font=font)
        d.text((x0 + 5, y0 + th + 1), f[:44], fill=(255, 235, 120), font=font)
        d.text((x0 + 5, y0 + th + 22), lab[:20], fill=(230, 230, 230), font=font)
    sh.save(out, quality=86)
    return sh.size

s1 = [(f, n) for f, m, u, n in nf] + [(f, n) for f, m, u, n in sz] + [(f, n) for f, m, u, n in sn]
s2 = [("VID_BILI_%03ds.jpg" % t, "%s %ds" % (tag, t)) for t, tag in aerial]
s3 = [("VID_BILI_%03ds.jpg" % t, "%s %ds" % (tag, t)) for t, tag in final + ground]
o1 = sheet(s1, os.path.join(root, "reports", "refs_sheet_1_public.jpg"))
o2 = sheet(s2, os.path.join(root, "reports", "refs_sheet_2_video_aerial_ABC.jpg"))
o3 = sheet(s3, os.path.join(root, "reports", "refs_sheet_3_video_aerial_D_ground.jpg"))
print("DONE frames=%d rows=%d sheets=%s %s %s" % (len(saved), len(rows), o1, o2, o3))
