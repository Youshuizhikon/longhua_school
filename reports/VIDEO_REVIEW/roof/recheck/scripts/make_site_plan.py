"""make_site_plan.py — 生成校园总图

用法：
    python scripts/make_site_plan.py

输入：
    assets/refs/SAT-01.png    卫星图（倾斜视角，1467x1051）
    docs/site_features.json   人工判读/实测的要素（地面坐标，米）与单应参数

输出：
    reports/site_plan.png     总图（正射底图 + 要素 + 图例）
    reports/site_plan.json    要素、派生占地、自动提取的连通域
    docs/SITE_PLAN.md         总图说明
    tmp/site_plan_preview.jpg 预览（60%）
    tmp/site_plan_south.jpg   南端放大
"""
import os
import sys
import json
import math
import numpy as np
import cv2
from PIL import Image, ImageDraw, ImageFont

ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
FEAT = os.path.join(ROOT, 'docs', 'site_features.json')
OUT_PNG = os.path.join(ROOT, 'reports', 'site_plan.png')
OUT_JSON = os.path.join(ROOT, 'reports', 'site_plan.json')
OUT_MD = os.path.join(ROOT, 'docs', 'SITE_PLAN.md')
PREVIEW = os.path.join(ROOT, 'tmp', 'site_plan_preview.jpg')
SOUTH = os.path.join(ROOT, 'tmp', 'site_plan_south.jpg')

SPP = 8.0
X0, X1, Y0, Y1 = -63.0, 110.0, -123.0, 120.0
LEG_W = 460
W = int(round((Y1 - Y0) * SPP))
H = int(round((X1 - X0) * SPP))

FONT_CANDIDATES = [
    r'C:\Windows\Fonts\msyh.ttc',
    r'C:\Windows\Fonts\msyhbd.ttc',
    r'C:\Windows\Fonts\simhei.ttf',
    r'C:\Windows\Fonts\simsun.ttc',
    r'C:\Windows\Fonts\Deng.ttf',
]

STYLE = {
    'white': ((255, 255, 255), 2, False),
    'white_dash': ((255, 255, 255), 1, True),
    'cyan': ((255, 255, 0), 2, False),
    'yellow_dash': ((0, 220, 255), 2, True),
    'magenta': ((255, 0, 255), 3, False),
    'gray_dash': ((190, 190, 190), 2, True),
    'orange_dot': ((0, 140, 255), 2, True),
}

COMP_COL = {
    'light': (220, 220, 0),
    'paving': (150, 150, 150),
    'salmon': (0, 170, 255),
    'blue': (255, 170, 0),
    'shadow': (200, 110, 60),
}


def load_font(size):
    for p in FONT_CANDIDATES:
        if os.path.exists(p):
            try:
                return ImageFont.truetype(p, size)
            except Exception:
                pass
    return ImageFont.load_default()


def m2p(X, Y):
    return (int(round((Y - Y0) * SPP)), int(round((X - X0) * SPP)))


def ip(p):
    return (int(round(float(p[0]))), int(round(float(p[1]))))


def centroid(pts):
    a = np.array(pts, dtype=np.float64)
    return [float(a[:, 0].mean()), float(a[:, 1].mean())]


def draw_dashed(img, pts, color, thick=2, dash=14, gap=9, closed=True):
    seq = [np.array(q, dtype=np.float64) for q in pts]
    if closed:
        seq.append(seq[0])
    for a, b in zip(seq[:-1], seq[1:]):
        L = float(np.linalg.norm(b - a))
        if L < 1e-6:
            continue
        d = (b - a) / L
        t = 0.0
        while t < L:
            t2 = min(L, t + dash)
            cv2.line(img, ip(a + d * t), ip(a + d * t2), color, thick, cv2.LINE_AA)
            t += dash + gap


def draw_poly(img, pts, color, thick=2, dashed=False, closed=True):
    if len(pts) < 2:
        return
    if dashed:
        draw_dashed(img, pts, color, thick, closed=closed)
    else:
        arr = np.array(pts, dtype=np.int32).reshape(-1, 1, 2)
        cv2.polylines(img, [arr], closed, color, thick, cv2.LINE_AA)
def build_ortho(h):
    im = cv2.imread(os.path.join(ROOT, 'assets', 'refs', 'SAT-01.png'), cv2.IMREAD_COLOR)
    Hm = np.array([[h[0], h[1], h[2]], [h[3], h[4], h[5]], [h[6], 0.0, 1.0]])
    Hi = np.linalg.inv(Hm)
    u, v = np.meshgrid(np.arange(W, dtype=np.float32), np.arange(H, dtype=np.float32))
    Yg = Y0 + u / SPP
    Xg = X0 + v / SPP
    den = Hi[2, 0] * Xg + Hi[2, 1] * Yg + Hi[2, 2]
    px = (Hi[0, 0] * Xg + Hi[0, 1] * Yg + Hi[0, 2]) / den
    py = (Hi[1, 0] * Xg + Hi[1, 1] * Yg + Hi[1, 2]) / den
    ortho = cv2.remap(im, px.astype(np.float32), py.astype(np.float32), cv2.INTER_CUBIC,
                      borderMode=cv2.BORDER_CONSTANT, borderValue=(0, 0, 0))
    valid = (px >= 0) & (px <= im.shape[1] - 1) & (py >= 0) & (py <= im.shape[0] - 1)
    return ortho, valid


def segment(ortho, valid):
    hsv = cv2.cvtColor(ortho, cv2.COLOR_BGR2HSV)
    hh = hsv[..., 0].astype(np.int32)
    ss = hsv[..., 1].astype(np.int32)
    vv = hsv[..., 2].astype(np.int32)
    rules = {
        'light': (ss < 35) & (vv >= 165),
        'paving': (ss < 45) & (vv >= 110) & (vv < 165),
        'salmon': ((hh <= 22) | (hh >= 170)) & (ss >= 60) & (vv >= 170),
        'blue': (hh >= 100) & (hh <= 125) & (ss >= 90) & (vv >= 120),
        'shadow': (vv < 85) & (ss >= 60) & (hh >= 100) & (hh <= 130),
    }
    res = {}
    for name, m in rules.items():
        mm = (m & valid).astype(np.uint8)
        mm = cv2.morphologyEx(mm, cv2.MORPH_OPEN, np.ones((3, 3), np.uint8))
        mm = cv2.morphologyEx(mm, cv2.MORPH_CLOSE, np.ones((7, 7), np.uint8))
        n, lab, stats, cent = cv2.connectedComponentsWithStats(mm, connectivity=8)
        comps = []
        for i in range(1, n):
            area = float(stats[i, cv2.CC_STAT_AREA]) / (SPP * SPP)
            if area < (60.0 if name == 'salmon' else 200.0):
                continue
            x = int(stats[i, cv2.CC_STAT_LEFT])
            y = int(stats[i, cv2.CC_STAT_TOP])
            w = int(stats[i, cv2.CC_STAT_WIDTH])
            hgt = int(stats[i, cv2.CC_STAT_HEIGHT])
            mask = (lab[y:y + hgt, x:x + w] == i).astype(np.uint8)
            cnts, _ = cv2.findContours(mask, cv2.RETR_EXTERNAL, cv2.CHAIN_APPROX_SIMPLE)
            cnt = max(cnts, key=cv2.contourArea)
            ap = cv2.approxPolyDP(cnt, 2.5, True).reshape(-1, 2)
            poly = [[round(X0 + (y + p[1]) / SPP, 1), round(Y0 + (x + p[0]) / SPP, 1)] for p in ap]
            mb = ortho[y:y + hgt, x:x + w][mask > 0].mean(0)
            comps.append({
                'class': name,
                'area_m2': round(area, 0),
                'bbox': [round(X0 + y / SPP, 1), round(X0 + (y + hgt) / SPP, 1),
                         round(Y0 + x / SPP, 1), round(Y0 + (x + w) / SPP, 1)],
                'centroid': [round(X0 + cent[i][1] / SPP, 1), round(Y0 + cent[i][0] / SPP, 1)],
                'mean_rgb': [int(mb[2]), int(mb[1]), int(mb[0])],
                'poly': poly,
            })
        comps.sort(key=lambda c: -c['area_m2'])
        res[name] = comps
    return res


def footprint_from_image(pts, h, N, Hc):
    k = (Hc - h) / Hc
    return [[N[0] + k * (p[0] - N[0]), N[1] + k * (p[1] - N[1])] for p in pts]


def offset_line(pts, depth, N):
    a = np.array(pts[0], dtype=np.float64)
    b = np.array(pts[-1], dtype=np.float64)
    d = (b - a) / np.linalg.norm(b - a)
    n = np.array([-d[1], d[0]])
    mid = (a + b) / 2.0
    if np.dot(n, mid - np.array(N, dtype=np.float64)) < 0:
        n = -n
    return [[p[0] + n[0] * depth, p[1] + n[1] * depth] for p in pts]


def stadium(cx, cy, r, S, n=40):
    pts = []
    for a in np.linspace(-math.pi / 2, math.pi / 2, n):
        pts.append([cx + r * math.sin(a), cy - S / 2 - r * math.cos(a)])
    for a in np.linspace(math.pi / 2, -math.pi / 2, n):
        pts.append([cx + r * math.sin(a), cy + S / 2 + r * math.cos(a)])
    return pts


def draw_track(img, g, st, detail=False):
    c = g['center']
    R, S, lanes, lw = g['R'], g['S'], g['lanes'], g['lane_w']
    for r in (R, R + lanes * lw):
        draw_poly(img, [m2p(*p) for p in stadium(c[0], c[1], r, S)], st[0], st[1], st[2])
    if detail:
        for i in range(1, lanes):
            draw_poly(img, [m2p(*p) for p in stadium(c[0], c[1], R + i * lw, S)], (205, 205, 205), 1, False)
def draw_grid(img, texts):
    ov = img.copy()
    for X in range(-100, 111, 10):
        p1, p2 = m2p(X, Y0), m2p(X, Y1)
        major = (X % 50 == 0)
        cv2.line(ov, p1, p2, (0, 210, 210) if major else (0, 150, 150), 1)
        if major:
            texts.append((6, p1[1] + 3, 'X%+d' % X, 13, (0, 230, 230)))
    for Y in range(-110, 121, 10):
        p1, p2 = m2p(X0, Y), m2p(X1, Y)
        major = (Y % 50 == 0)
        cv2.line(ov, p1, p2, (0, 210, 210) if major else (0, 150, 150), 1)
        if major:
            texts.append((p1[0] + 4, 4, 'Y%+d' % Y, 13, (0, 230, 230)))
    cv2.addWeighted(ov, 0.45, img, 0.55, 0, dst=img)


def draw_features(img, feats, N, Hc, texts):
    for f in feats:
        g = f.get('geom', {})
        t = g.get('type')
        st = STYLE[f.get('style', 'gray_dash')]
        anchor = None
        if t == 'track':
            draw_track(img, g, st, detail=(f['id'] == 'TRACK_A'))
            anchor = g['center']
        elif t in ('rect', 'poly', 'line'):
            pts = g['pts']
            draw_poly(img, [m2p(*p) for p in pts], st[0], st[1], st[2], closed=(t != 'line'))
            anchor = centroid(pts)
            if 'h' in f:
                fp = footprint_from_image(pts, f['h'], N, Hc)
                draw_poly(img, [m2p(*p) for p in fp], *STYLE['yellow_dash'])
        elif t == 'base_line':
            pts = g['pts']
            fp = offset_line(pts, g['depth'], N)
            draw_poly(img, [m2p(*p) for p in fp], *STYLE['yellow_dash'])
            draw_poly(img, [m2p(*p) for p in pts], *STYLE['magenta'], closed=False)
            for key in ('roof_edge', 'roof_north'):
                if key in g:
                    draw_poly(img, [m2p(*p) for p in g[key]], *STYLE['cyan'], closed=False)
            anchor = centroid(pts)
        if 'video_variant' in f:
            draw_poly(img, [m2p(*p) for p in f['video_variant']], *STYLE['orange_dot'])
        if anchor is not None and f.get('label', True):
            px = m2p(*anchor)
            texts.append((px[0] + 6, px[1] - 20, f['id'], 15, (255, 255, 255)))


def draw_scale(img, texts):
    p1 = m2p(X1 - 7, Y0 + 8)
    p2 = m2p(X1 - 7, Y0 + 28)
    cv2.rectangle(img, (p1[0] - 12, p1[1] - 28), (p2[0] + 12, p1[1] + 12), (20, 20, 20), -1)
    cv2.line(img, p1, p2, (255, 255, 255), 3)
    for p in (p1, p2):
        cv2.line(img, (p[0], p[1] - 6), (p[0], p[1] + 6), (255, 255, 255), 2)
    texts.append((p1[0] + 4, p1[1] - 26, '20 m', 15, (255, 255, 255)))


def draw_legend(img, feats, texts, x0):
    img[:, x0:] = (26, 26, 26)
    y = 16

    def t(s, size=14, col=(232, 232, 232), dy=None):
        nonlocal y
        texts.append((x0 + 16, y, s, size, col))
        y += dy if dy is not None else (size + 8)

    t('龙华高级中学（华玺路 9 号）', 20, (255, 255, 255))
    t('校园总图 · 卫星图倾斜校正 + 人工判读', 14, (180, 220, 255))
    y += 4
    t('单位：米；原点 = 田径场 A 内场中心', 13)
    t('+X 向下（裙楼/教学楼一侧）', 13)
    t('+Y 向右（南端塔楼与围墙路）', 13)
    y += 6
    for key, label in (('white', '实测 / 锚点'), ('cyan', '影像范围'), ('yellow_dash', '按位移模型反推的占地'),
                       ('magenta', '实测基线'), ('gray_dash', '待核 / 目测')):
        col, th, da = STYLE[key]
        draw_poly(img, [(x0 + 16, y + 9), (x0 + 70, y + 9)], col, th, da, closed=False)
        texts.append((x0 + 82, y, label, 13, (230, 230, 230)))
        y += 24
    for key, label in (('light', '自动提取：浅色屋顶'), ('salmon', '自动提取：salmon 屋顶'),
                       ('blue', '自动提取：蓝色面'), ('shadow', '自动提取：阴影/深色植被')):
        cv2.line(img, (x0 + 16, y + 9), (x0 + 70, y + 9), COMP_COL[key], 1, cv2.LINE_AA)
        texts.append((x0 + 82, y, label, 13, (230, 230, 230)))
        y += 22
    y += 6
    t('要素', 16, (255, 255, 255))
    for f in feats['features']:
        t('%s  %s' % (f['id'], f['name']), 12, (220, 220, 220), dy=19)
    y += 8
    t('方法与误差', 16, (255, 255, 255))
    for s in ('倾斜视角：N=(39,150)，H=258 m（±20%）',
              '屋顶位移 D=h/(H−h)·(P−N)',
              '反推占地 = 影像向 N 收缩 (H−h)/H',
              '太阳高度角≈38°，阴影投向 −Y',
              '建筑推定占地误差 ±3–5 m',
              '连通域由颜色规则提取（≥200 m²）'):
        t(s, 12, (190, 190, 190), dy=19)
    ay = y + 22
    cv2.arrowedLine(img, (x0 + 130, ay), (x0 + 40, ay), (255, 255, 255), 2, cv2.LINE_AA, tipLength=0.2)
    texts.append((x0 + 142, ay - 10, '北 ≈ −Y（±25°）', 13, (255, 255, 255)))


def render_texts(img_bgr, texts):
    pil = Image.fromarray(cv2.cvtColor(img_bgr, cv2.COLOR_BGR2RGB))
    d = ImageDraw.Draw(pil)
    fonts = {}
    for (x, y, s, size, bgr) in texts:
        if size not in fonts:
            fonts[size] = load_font(size)
        d.text((x, y), s, font=fonts[size], fill=(int(bgr[2]), int(bgr[1]), int(bgr[0])),
               stroke_width=2, stroke_fill=(0, 0, 0))
    return cv2.cvtColor(np.array(pil), cv2.COLOR_RGB2BGR)


def write_outputs(feats, comps, coverage, N, Hc):
    doc = {
        'meta': feats['meta'],
        'ortho': {'spp': SPP, 'X_range': [X0, X1], 'Y_range': [Y0, Y1], 'size_px': [W, H],
                  'coverage': round(coverage, 4)},
        'features': [],
        'components': comps,
        'open_questions': feats.get('open_questions', []),
    }
    for f in feats['features']:
        g = dict(f.get('geom', {}))
        item = dict((k, v) for k, v in f.items() if k != 'geom')
        item['geom'] = g
        if 'h' in f and g.get('type') in ('rect', 'poly'):
            item['footprint'] = [[round(p[0], 1), round(p[1], 1)]
                                 for p in footprint_from_image(g['pts'], f['h'], N, Hc)]
        if g.get('type') == 'base_line':
            item['footprint'] = [[round(p[0], 1), round(p[1], 1)]
                                 for p in offset_line(g['pts'], g['depth'], N)]
        doc['features'].append(item)
    with open(OUT_JSON, 'w', encoding='utf-8') as fh:
        json.dump(doc, fh, ensure_ascii=False, indent=1)


def coords_text(f):
    g = f.get('geom', {})
    t = g.get('type')
    if t == 'track':
        return '中心 (%.1f, %.1f)，R=%.1f，S=%.1f，%d 道' % (
            g['center'][0], g['center'][1], g['R'], g['S'], g['lanes'])
    if t == 'base_line':
        return '基线 ' + ' → '.join('(%.1f, %.1f)' % (p[0], p[1]) for p in g['pts']) + '；进深 %.0f m' % g['depth']
    pts = g.get('pts', [])
    xs = [p[0] for p in pts]
    ys = [p[1] for p in pts]
    return 'X[%.1f, %.1f] Y[%.1f, %.1f]' % (min(xs), max(xs), min(ys), max(ys))


def write_md(feats, comps, coverage):
    B = chr(96)
    sat = feats['meta']['satellite']
    L = []
    A = L.append
    A('# 校园总图说明（SITE_PLAN）')
    A('')
    A('> 由 ' + B + 'scripts/make_site_plan.py' + B + ' 生成。图：' + B + 'reports/site_plan.png' + B +
      '；数据：' + B + 'reports/site_plan.json' + B + '、' + B + 'docs/site_features.json' + B + '。')
    A('')
    A('## 1 坐标系与底图')
    A('')
    A('- 坐标系：' + feats['meta']['crs'] + '；单位米。')
    A('- 底图：卫星图 ' + B + sat['file'] + B + '（%d×%d，拍摄年份：%s），经七参数单应（rms %.2f m）校正为米制正射；'
      'SPP=%.0f px/m，范围 X[%.0f, %.0f]、Y[%.0f, %.0f]，有效覆盖 %.1f%%。' % (
          sat['size_px'][0], sat['size_px'][1], sat['year'], sat['rms'], SPP, X0, X1, Y0, Y1, coverage * 100))
    A('- ' + feats['meta']['oblique_model']['note'])
    A('- ' + feats['meta']['sun']['note'])
    A('')
    A('## 2 线型')
    A('')
    A('| 线型 | 含义 |')
    A('|---|---|')
    A('| 白实线 | 实测 / 单应锚点 |')
    A('| 青实线 | 影像范围（屋顶、铺装、建筑在卫星图中的位置） |')
    A('| 黄虚线 | 按位移模型反推的占地 |')
    A('| 洋红粗线 | 实测基线（建筑落地线） |')
    A('| 灰虚线 | 待核 / 目测 |')
    A('| 细线（青/橙/蓝/紫） | 自动提取的连通域：浅色屋顶铺装 / salmon / 蓝色面 / 阴影 |')
    A('')
    A('## 3 要素')
    A('')
    A('| ID | 名称 | 状态 | 坐标/尺寸 | 说明 |')
    A('|---|---|---|---|---|')
    for f in feats['features']:
        A('| %s | %s | %s | %s | %s |' % (f['id'], f['name'], f.get('status', ''),
                                          coords_text(f), f.get('note', '')))
    A('')
    A('## 4 自动提取的连通域（≥200 m²）')
    A('')
    A('| 类别 | 面积 m² | 中心 (X, Y) | 范围 X | 范围 Y | 平均 RGB |')
    A('|---|---|---|---|---|---|')
    allc = []
    for name in ('light', 'paving', 'salmon', 'blue', 'shadow'):
        allc.extend(comps[name])
    allc.sort(key=lambda c: -c['area_m2'])
    for c in allc[:60]:
        A('| %s | %.0f | (%.1f, %.1f) | %.1f – %.1f | %.1f – %.1f | %d, %d, %d |' % (
            c['class'], c['area_m2'], c['centroid'][0], c['centroid'][1],
            c['bbox'][0], c['bbox'][1], c['bbox'][2], c['bbox'][3],
            c['mean_rgb'][0], c['mean_rgb'][1], c['mean_rgb'][2]))
    A('')
    A('## 5 已确认的决定')
    A('')
    for s in feats['meta'].get('decisions', []):
        A('- ' + s)
    A('')
    A('## 6 待确认项')
    A('')
    for i, s in enumerate(feats.get('open_questions', []), 1):
        A('%d. %s' % (i, s))
    A('')
    with open(OUT_MD, 'w', encoding='utf-8') as fh:
        fh.write('\n'.join(L))


CROPS = {
    'north': (0, 336, 592, 1280, 0.9),
    'podium': (352, 960, 1712, 1696, 0.75),
    'courts': (432, 336, 1432, 640, 1.0),
    'infield': (552, 640, 1272, 960, 1.0),
    't1': (1192, 360, 1712, 1040, 1.0),
    'mid': (1352, 640, 1672, 1120, 2.0),
}


def write_crops(canvas):
    for name, (u0, v0, u1, v1, sc) in CROPS.items():
        c = canvas[max(0,v0-296):min(H,v1-296), u0+72:u1+72]
        if sc != 1.0:
            c = cv2.resize(c, None, fx=sc, fy=sc, interpolation=cv2.INTER_CUBIC)
        cv2.imwrite(os.path.join(ROOT, 'tmp', 'plan_%s.jpg' % name), c, [cv2.IMWRITE_JPEG_QUALITY, 90])
        print('CROP', name, c.shape)


def verify():
    doc = json.load(open(OUT_JSON, encoding='utf-8'))
    source=json.load(open(FEAT,encoding='utf8'))
    ids={f['id']:f for f in doc['features']}
    assert len(ids)==len(source['features'])==31 and not ({"FB","EC"} & set(ids))
    assert doc['open_questions']==source['open_questions'] and doc['meta']==source['meta']
    for f in source['features']:
        assert all(ids[f['id']][k]==v for k,v in f.items())
    assert min(y for x,y in ids['BLUE_CT']['geom']['pts'])>=Y0
    assert ids['ROAD_S']['geom']['type']=='line'
    assert abs(ids['CT-2']['geom']['pts'][2][1]-ids['CT-2']['geom']['pts'][0][1]-28.4)<1e-6
    assert cv2.imread(OUT_PNG).shape[:2]==(H,W+LEG_W)
    ok = True
    for f in doc['features']:
        if f['geom'].get('type') != 'base_line':
            continue
        by = sum(p[1] for p in f['geom']['pts']) / len(f['geom']['pts'])
        fy = sum(p[1] for p in f['footprint']) / len(f['footprint'])
        good = fy < by
        ok = ok and good
        print('VERIFY %-6s base_y=%.2f footprint_y=%.2f %s' % (
            f['id'], by, fy, 'OK(占地在基线北侧)' if good else 'FAIL(占地应在基线北侧)'))
    for p in (OUT_PNG, OUT_JSON, OUT_MD):
        print('VERIFY file', os.path.basename(p), os.path.getsize(p), 'bytes')
    print('VERIFY features', len(doc['features']), 'open_questions', len(doc['open_questions']),
          'components', dict((k, len(v)) for k, v in doc['components'].items()))
    print('VERIFY RESULT', 'OK' if ok else 'FAIL')
    return ok


def main():
    feats = json.load(open(FEAT, encoding='utf-8'))
    N = feats['meta']['oblique_model']['nadir']
    Hc = feats['meta']['oblique_model']['camera_height']
    ortho, valid = build_ortho(feats['meta']['satellite']['homography'])
    comps = segment(ortho, valid)
    canvas = np.zeros((H, W + LEG_W, 3), np.uint8)
    canvas[:, :W] = ortho
    outside = ~valid
    canvas[:, :W][outside] = (38, 38, 38)
    hatch = np.zeros((H, W), np.uint8)
    for k in range(-H, W, 36):
        cv2.line(hatch, (k, 0), (k + H, H), 255, 2)
    canvas[:, :W][(hatch > 0) & outside] = (72, 72, 72)
    texts = []
    for name in ('light', 'salmon', 'blue', 'shadow'):
        for c in comps[name]:
            if name == 'light' and c['area_m2'] > 6000:
                continue
            draw_poly(canvas, [m2p(*p) for p in c['poly']], COMP_COL[name], 1, False)
    draw_grid(canvas, texts)
    draw_features(canvas, feats['features'], N, Hc, texts)
    draw_scale(canvas, texts)
    draw_legend(canvas, feats, texts, W)
    canvas = render_texts(canvas, texts)
    cv2.imwrite(OUT_PNG, canvas)
    cv2.imwrite(PREVIEW, cv2.resize(canvas, None, fx=0.6, fy=0.6, interpolation=cv2.INTER_AREA),
                [cv2.IMWRITE_JPEG_QUALITY, 88])
    u0 = max(0, m2p(0, 40)[0])
    u1 = min(W, m2p(0, 110)[0])
    v0 = max(0, m2p(40, 0)[1])
    v1 = min(H, m2p(105, 0)[1])
    cv2.imwrite(SOUTH, canvas[v0:v1, u0:u1], [cv2.IMWRITE_JPEG_QUALITY, 90])
    if '--crops' in sys.argv:
        write_crops(canvas)
    coverage = float(valid.mean())
    write_outputs(feats, comps, coverage, N, Hc)
    write_md(feats, comps, coverage)
    if '--verify' in sys.argv:
        if not verify(): raise RuntimeError("verify failed")
    print('site_plan', canvas.shape, 'coverage %.3f' % coverage,
          'components', dict((k, len(v)) for k, v in comps.items()))
    for name in ('light', 'paving', 'salmon', 'blue', 'shadow'):
        for c in comps[name][:14]:
            print('  %-6s area=%6.0f centroid=(%6.1f,%6.1f) bbox X[%6.1f,%6.1f] Y[%6.1f,%6.1f] rgb=%s' % (
                name, c['area_m2'], c['centroid'][0], c['centroid'][1],
                c['bbox'][0], c['bbox'][1], c['bbox'][2], c['bbox'][3], c['mean_rgb']))


if __name__ == '__main__':
    main()
