# -*- coding: utf-8 -*-
"""迁移后修补：把工程内文本文件里的旧根路径统一改到 F:/codexworkspace/longhua_school。
旧形式：codexworkspace（斜杠）、codexworkspace（转义反斜杠）、codexworkspace（父目录）
新形式：codexworkspace
"""
import os, re

ROOT = r'F:/codexworkspace/longhua_school'
EXTS = ('.py', '.md', '.ps1', '.json', '.csv', '.txt', '.blend1')
SKIP_DIRS = {'__pycache__'}

pat_full = re.compile(r'codexworkspace[\\/]+longhua_school')
changed = []
scanned = 0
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
        scanned += 1
        new = pat_full.sub('codexworkspace', txt)
        new = new.replace('codexworkspace', 'codexworkspace')
        if new != txt:
            open(p, 'w', encoding='utf-8', newline='').write(new)
            changed.append(os.path.relpath(p, ROOT).replace(os.sep, '/'))
print('scanned text files: %d, changed: %d' % (scanned, len(changed)))
for c in changed:
    print('  ', c)
