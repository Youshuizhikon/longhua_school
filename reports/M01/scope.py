from pathlib import Path
import json
base=Path('reports/M01/v2')
db=json.loads((base/'site_features.json').read_text('utf8'))
db['features']=[f for f in db['features'] if f['id'] not in ('FB','EC')]
db['open_questions']=[q for q in db['open_questions'] if not q.startswith('东侧第二田径场')]
db['open_questions']=[('实际校界待核。模型限于 SAT-01 覆盖范围和推定校园板的交集，图外不建。' if q.startswith('卫星图范围以外') else q) for q in db['open_questions']]
note='2026-12-19 甲方更正：相邻田径场 FB 属隔壁学校，本项目仅做 SAT-01 覆盖部分。排除 FB 和图外 EC，保留田径场 A、CT-1、CT-2、CT-A。'
db['meta']['decisions'].append(note)
db['meta']['revisions'].append(note+' 要素 33→31，待核 12→11。历史文件见 reports/M01/v2。')
Path('docs/site_features.json').write_text(json.dumps(db,ensure_ascii=False,indent=2)+'\n','utf8')
for fn in ['VISION.md','shotlist.md','ASSUMPTIONS.md']:
    s=(base/fn).read_text('utf8')
    s=s.replace('两个并排的田径场','田径场 A').replace('两个田径场','田径场 A').replace('，并沿田径场 B 的 −X 侧排开','')
    s=s.replace('4 片篮球场加','图内 3 片篮球场加').replace('4 片标准篮球场（28×15m，垫面约 29.4×15.0m）','图内三片篮球场（28、28.4、28 m，宽 15 m）')
    s=s.replace('**已核实**：4 片标准篮球场，垫面约 29.4×15.0m','以卫星图内三场底线为准')
    lines=s.splitlines()
    lines.insert(1,'\n> '+note+' 该决定优先于旧航拍判读和早期执行总纲中的双场描述。')
    for i,x in enumerate(lines):
        for old,new in [('- 田径场 A（','- 本校保留田径场 A，球场带在 −X 侧。'),('- 球场带共','- SAT-01 内建模 CT-1、CT-2、CT-A，中间可见白色小楼。'),('| S3 | 田径场 B','| S3 | 邻校运动场 | 排除 | — | — | — | 甲方确认 |'),('- 官方面积','- 相邻操场归属以甲方确认为准，同框不作为同校证据。'),('- 校园板','- 校园板以 X[-56,100]、Y[-121,92.5] 与卫星图投影范围的交集承托。未来建筑处暂为铺装。'),('- 00_SITE_ESTIMATED','- 00_SITE_ESTIMATED 仅含 NW_STRIP 定位线和 BLUE_CT 中性面，旧 ROAD_S 无实体。')]:
            if x.startswith(old):lines[i]=new
    Path('docs',fn).write_text('\n'.join(lines)+'\n','utf8')
with Path('AGENTS.md').open('a',encoding='utf8') as f:
    f.write('\n## 15. M01 现场更正与检查\n- '+note+' 此项覆盖旧总纲的双场、推定集合与 S2 描述。推定集合只容纳有图内依据的候选。现行 31 个要素、11 条待核。\n- 旧报告不得覆盖，审计前冻结基线。检查同高铺装的交叠面积和投影裁切，不能只检查建筑反推方向。监测磁盘使用 shutil.disk_usage，现有 psutil 的 Windows 磁盘接口曾报 SystemError。\n')