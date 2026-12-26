"""Read original image at ground coordinates. --apply updates M01 confidence only."""
from site_common import *
import cv2,numpy as np,sys,datetime
sys.path.insert(0,str(ROOT/'tmp'))
from sat_blue3 import sample,peaks,Hm,Hi,h
assert h==db['meta']['satellite']['homography']
p=np.array([[i*160,i*299%1051,1] for i in range(10)]).T
q=Hi@Hm@p
err=float(abs(q/q[2]-p).max())
assert err<.01
date=str(datetime.date.today())
lines=['# M01 场地复测 · '+date,'','SAT-01.png 原图，tmp/sat_h7.json 逆变换，三次插值。10 点矩阵往返最大误差 %.3g px，拟合 RMS 0.225 m。步长 0.1 m，横向 ±0.5 m 平均，剖面边界仅作候选。'%err,'']
def profile(x,l,r):
    y=np.arange(l,r,.1)
    X,Y=np.meshgrid(x+np.arange(-.5,.51,.1),y,indexing='ij')
    return y,sample(X,Y).mean(axis=(0,2))
lines+=['## BLUE_CT','旧框 X[-36.6,-12] Y[-116.7,-93.3] 保留为底面范围，蓝灰外圈、饱和面与白线分离判读。以下为亮度超过 150 的峰值。']
obs=[]
for x in [-29,-25,-19]:
    y,c=profile(x,-119,-92)
    v=[round(float(y[i]),1) for i,a in peaks(c,150,14) if -117<y[i]<-94]
    lines.append(f'- X={x}，Y={v}')
    obs.append(v)
# Compare long and short lines in a deskewed frame with normalized coordinates.
slope=np.mean((np.array(obs[-1])-obs[0])/10)
theta=math.atan(slope)
lines+=['','主线偏角 %.2f°。对正后按两个轴提取长短线峰值，距预测线 0.5 m 内计匹配。模板在中心附近平移 ±3 m，步长 0.1 m，比较观测到模板的轴向 RMS。'%math.degrees(theta)]
u=np.arange(-12,12,.1)
X,Y=np.meshgrid(u,u,indexing='ij')
c,s=math.cos(theta),math.sin(theta)
a=sample(-23+X*c-Y*s,-105+X*s+Y*c).astype(float).mean(axis=2)
contrast=a-cv2.blur(a,(17,17))
axes=[]
for i in [1,0]:
    vals=contrast[:,40:-40].mean(1) if i==1 else contrast[40:-40,:].mean(0)
    pts=np.array([u[k] for k,v in peaks(vals,6,10)])
    axes.append(pts)
    lines.append('- '+('X' if i else 'Y')+' 局部亮线 '+str(pts.round(1).tolist()))
for name,templates in [('双排球',[[-9,-3,0,3,9],[-9,0,9]]),('双网球',[[-11.885,-6.4,0,6.4,11.885],[-10.97,-9.6,-5.485,-1.37,0,1.37,5.485,9.6,10.97]]),('单网球',[[-5.485,-4.115,0,4.115,5.485],[-11.885,-6.4,0,6.4,11.885]])]:
    distances=[]
    for pts,ref in zip(axes,templates):
        d=np.abs(pts[:,None,None]-np.array(ref)[None,:,None]-np.arange(-3,3.01,.1)).min(1)
        distances.extend(d[:,(d*d).sum(0).argmin()])
    d=np.array(distances)
    lines.append('- %s，RMS %.2f m，匹配 %d/%d，未解释 %d'%(name,np.sqrt(np.mean(d*d)),sum(d<=.5),len(d),sum(d>.5)))
lines+=['仅为轴向筛查，未约束线段端点及屋顶高度，密集模板偏易匹配，阴影与围网干扰，无法唯一判定，隔离无划线蓝面。','','## ROAD_S','旧 Y[80.7,100.7] 多边形废止。按亮度 70 阈值输出过渡位置。']
for x in [15,30,42]:
    y,c=profile(x,83,100)
    lines.append(f'- X={x}，Y='+str(y[1:][np.diff(c>=70)].round(1).tolist()))
lines+=['灰带随 X 变化，树影和建筑遮挡使路缘误差无法界定，带状候选不赋予道路或水体用途。','','## CT-2','旧 Y[4.8,33.2]，X[-43.3,-28.3]。各端 ±0.8 m 窗口亮峰及对原值偏差如下。']
for x in [-41,-36,-31]:
    y,c=profile(x,2,37)
    for t in [4.8,33.2]:
        k=np.where(abs(y-t)<=.8,c,-1).argmax()
        lines.append('- X=%d，原 %.1f，峰 %.1f，差 %+.1f m，亮度 %.1f'%(x,t,y[k],y[k]-t,c[k]))
lines+=['阴影区峰位不稳定，VID1080_103s 用于核对球场带关系，未提供独立绝对底线坐标。保留原测 ±0.5 m 和 28.4 m 跨度，CT-A 间距 2.4 m。']
print('\n'.join(lines))
(ROOT/'docs/M01_MEASUREMENTS.md').write_text('\n'.join(lines)+'\n','utf8')
if '--apply' in sys.argv:
    features['BLUE_CT'].update(name='北侧蓝色场地（线型待核）',style='gray_dash',status='底面范围约 ±0.5 m，线型与用途暂定',note='亮线偏转约 7–8°，隔离无划线底面。见 M01_MEASUREMENTS.md。')
    f=features['ROAD_S']
    if 'retired_geom' not in f: f['retired_geom']=f['geom']
    f.update(geom=dict(type='line',pts=[[15,96.9],[30,96.2],[42,94.55]]),style='gray_dash',status='灰带中心样点，非道路边界，禁止建模',note='旧多边形已废止。亮度阈值仅供复查，X=15/30/42。')
    db['open_questions'][6]='南侧灰带范围和用途待核，旧 ROAD_S 多边形已归档，中心样点不构成边界。'
    question='BLUE_CT 的白线类型、屋顶高度与用途仍待核。'
    if question not in db['open_questions']:
        db['open_questions'].append(question)
        db['meta']['revisions'].append(date+' M01 蓝场降级待核，南路旧界废止，CT-2 保留 28.4 m；待核 11→12。见 M01_MEASUREMENTS.md。')
    (ROOT/'docs/site_features.json').write_text(json.dumps(db,ensure_ascii=False,indent=2)+'\n','utf8')
