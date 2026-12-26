# 花池形状复核方法

工作目录为 longhua_school。输入来自本次报告中的五张 1920 × 1080 检查帧，另从 scripts/m03_island.py 读取圆角花池内沿。下列代码为本次分析记录，仅读取原帧与既有几何函数，输出 shape.json。使用 Python、OpenCV 和 NumPy，无需运行 Blender。

坐标以原帧左上角为原点，向右、向下为正。roi 为左、上、右、下，右边与下边不包含。box_xywh 为外接矩形。只比较主边数，像素与模型米制坐标没有配准。模型内侧取台阶截面内移 0.157 m 的碎石交界处。

```python
from pathlib import Path
import json, cv2 as cv, numpy as np,sys
sys.path.insert(0,'scripts')
import m03_island as m03
r=Path('reports/VIDEO_REVIEW')
tols=[.035,.045,.055]
def fit(c):
 return [cv.approxPolyDP(c,cv.arcLength(c,True)*t,True)[:,0,:].round(2).tolist() for t in tols]
keys=['B066','B257','B258','B259','B259.5']
result=dict(epsilon_perimeter=tols,measurements=[])
for k in keys:
 g=cv.imread(str(r/(k+'.jpg')),cv.IMREAD_GRAYSCALE)
 x0,y0,x1,y1=(750,405,892,564) if k=='B066' else (1000,205,1400,625)
 for th in (44,52,60):
  d=(g[y0:y1,x0:x1]<th).astype('uint8')
  cc=cv.findContours(d,cv.RETR_EXTERNAL,cv.CHAIN_APPROX_SIMPLE,offset=(x0,y0))[0]
  pool=[]
  for c in cc:
   x,y,w,h=cv.boundingRect(c)
   if x0<x and x+w<x1 and y0<y and y+h<y1:pool.append(c)
  c=max(pool,key=cv.contourArea)
  vv=fit(c)
  print(k,th,cv.boundingRect(c),[len(v) for v in vv],vv[1])
  result['measurements'].append(dict(frame=k,roi=[x0,y0,x1,y1],gray_lt=th,box_xywh=cv.boundingRect(c),px2=cv.contourArea(c),n=[len(v) for v in vv],vertices_px=vv))
c=np.array([(x+.157*np.cos(a),y+.157*np.sin(a)) for x,y,a in m03._outline()],np.float32).reshape((-1,1,2))
result['M03_project_local']=dict(script='scripts/m03_island.py',inner_lip_m=.157,n=[len(v) for v in fit(c)],vertices_local_m=fit(c))
print(result['M03_project_local'])
(r/'shape.json').write_text(json.dumps(result,ensure_ascii=False,indent=2),encoding='utf-8')
```
