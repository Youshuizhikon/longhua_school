# -*- coding: utf-8 -*-
"""打包交接资产给 ChatGPT：docs/scripts/reports 关键件 + 卫星图 + 量测工具 + 证据图。"""
import os, zipfile, json, sys

ROOT = r'F:/codexworkspace/longhua_school'
OUT = ROOT + '/reports/handover_chatgpt.zip'

items = []


def add(rel, arc=None):
    p = os.path.join(ROOT, rel.replace('/', os.sep))
    if os.path.isfile(p):
        items.append((p, arc or rel))
    else:
        print('MISS', rel)


add('AGENTS.md')
add('longhua_school.blend')
for f in sorted(os.listdir(ROOT + '/docs')):
    add('docs/' + f)
for f in sorted(os.listdir(ROOT + '/scripts')):
    add('scripts/' + f)
for f in ['site_plan.png', 'site_plan.json', 'site_ortho.png', 'audit.json', 'audit_prev.json',
          'env_check.json', 'run_all_log.txt', 'refs_sheet_1_public.jpg',
          'refs_sheet_2_video_aerial_ABC.jpg', 'refs_sheet_3_video_aerial_D_ground.jpg']:
    add('reports/' + f)
add('assets/refs/INDEX.csv')
add('assets/refs/README.md')
add('assets/refs/SAT-01.png')
for f in sorted(os.listdir(ROOT + '/tmp')):
    if f.startswith('sat_') and (f.endswith('.py') or f.endswith('.json')):
        add('tmp/' + f, 'tools_sat/' + f)
for f in ['sat_blue_enh.jpg', 'site_plan_preview.jpg', 'sat_zone_track_courts.jpg',
          'sat_zone_north.jpg', 'sat_px_junction.jpg', 'sat_px_b2_south.jpg', 'sat_blue_zoom2.jpg']:
    add('tmp/' + f, 'evidence/' + f)

if os.path.exists(OUT):
    os.remove(OUT)
with zipfile.ZipFile(OUT, 'w', zipfile.ZIP_DEFLATED, compresslevel=6) as z:
    for p, arc in items:
        z.write(p, arc)

size = os.path.getsize(OUT)
print('files: %d  size: %.2f MB -> %s' % (len(items), size / 1048576.0, OUT))
d = json.load(open(ROOT + '/docs/site_features.json', encoding='utf-8'))
print('features: %d   open_questions: %d' % (len(d['features']), len(d.get('open_questions', []))))
with zipfile.ZipFile(OUT) as z:
    bad = z.testzip()
    print('zip integrity:', 'OK' if bad is None else 'BAD ' + str(bad))
