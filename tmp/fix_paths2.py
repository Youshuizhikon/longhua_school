# -*- coding: utf-8 -*-
"""项目下沉到子目录后，把工程内绝对路径从 F:\\codexworkspace 改为 F:\\codexworkspace\\longhua_school。
保留原有的分隔符风格，且不会重复追加。
"""
import os
import re

ROOT = 'F:/codexworkspace/longhua_school'
EXTS = ('.py', '.md', '.ps1', '.json', '.csv', '.txt')
SKIP_DIRS = {'__pycache__'}

pat = re.compile(r'F:([\\/])codexworkspace(?![\/\\]longhua_school)')
changed = []
for dirpath, dirnames, filenames in os.walk(ROOT):
    dirnames[:] = [d for d in dirnames if d not in SKIP_DIRS]
    for fn in filenames:
        if not fn.lower().endswith(EXTS):
            continue
        p = os.path.join(dirpath, fn)
        try:
            txt = open(p, encoding='utf-8').read()
        except Exception:
            continue
        new = pat.sub(lambda m: 'F:' + m.group(1) + 'codexworkspace' + m.group(1) + 'longhua_school', txt)
        if new != txt:
            open(p, 'w', encoding='utf-8', newline='').write(new)
            changed.append(os.path.relpath(p, ROOT).replace(os.sep, '/'))
print('changed:', len(changed))
for c in changed[:12]:
    print('  ', c)

# 迁移记录改写成准确表述
idx = ROOT + '/docs/ASSET_INDEX.md'
t = open(idx, encoding='utf-8').read()
old_line = [ln for ln in t.split('\n') if ln.startswith('2026-12-19 15:47')]
if old_line:
    new_line = ('2026-12-19 15:47：工程从 F:\\minimaxworkspace\\longhua_school 整体迁移到 '
                'F:\\codexworkspace\\longhua_school（旧目录已删除，同一 F 卷直接移动，未额外占用空间）；'
                '工程内全部绝对路径已同步更新。工程根目录 = F:\\codexworkspace\\longhua_school，'
                '父目录 F:\\codexworkspace 下只放这一个项目子目录。'
                'Python 解释器实际路径是 F:\\anacoda3\\python.exe（目录名少一个 n，别去「纠正」）。')
    t = t.replace(old_line[0], new_line)
    open(idx, 'w', encoding='utf-8', newline='').write(t)
    print('migration note rewritten')
