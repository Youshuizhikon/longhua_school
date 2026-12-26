"""Native-pixel view-to-view tests. No claim about absolute heights or global pose."""
import cv2 as cv,numpy as np,json
from pathlib import Path
cv.setNumThreads(2);cv.setRNGSeed(257)
root=Path(__file__).resolve().parents[1];r=root/'reports/VIDEO_REVIEW';out=r/'wings';out.mkdir(exist_ok=True)
matches={}
def pairs(key,f,g,p,q,ratio=.73):
    a=cv.imread(str(r/(f+'.jpg')));b=cv.imread(str(r/(g+'.jpg')))
    def desc(img,polygon):
        mask=np.zeros(img.shape[:2],np.uint8);cv.fillPoly(mask,[np.int32(polygon)],255)
        return cv.SIFT_create(contrastThreshold=.025).detectAndCompute(cv.cvtColor(img,cv.COLOR_BGR2GRAY),mask)
    x,u=desc(a,p);y,v=desc(b,q)
    def nn(u,v):
        return {(m.queryIdx,m.trainIdx) for m,n in cv.BFMatcher().knnMatch(u,v,k=2) if m.distance<ratio*n.distance}
    raw=sorted(nn(u,v)&{(j,i) for i,j in nn(v,u)})
    src=np.float32([x[i].pt for i,j in raw]);dst=np.float32([y[j].pt for i,j in raw])
    if len(src)<6:print(key,'pairs',len(src));return
    h,ok=cv.findHomography(src,dst,cv.RANSAC,3.,maxIters=5000,confidence=.999)
    idx=[]
    for j in np.flatnonzero(ok):
        if all(np.linalg.norm(src[j]-src[i])>17 and np.linalg.norm(dst[j]-dst[i])>17 for i in idx):idx.append(j)
    if len(idx)<6:print(key,len(raw),len(idx));return
    s=src[idx];d=dst[idx]
    h=cv.findHomography(s,d,0)[0]
    residual=np.linalg.norm(cv.perspectiveTransform(s[:,None,:],h)[:,0]-d,axis=1)
    held=[]
    for k in range(len(s)):
        keep=np.arange(len(s))!=k
        model=cv.findHomography(s[keep],d[keep],0)[0]
        held.append(float(np.linalg.norm(cv.perspectiveTransform(s[k:k+1,None,:],model)[0,0]-d[k])))
    rms=lambda a:round(float(np.mean(np.square(a))**.5),3)
    rec=dict(f=f,g=g,raw=len(raw),ransac=int(ok.sum()),distinct=len(s),rms=rms(residual),max=round(float(max(residual)),3),leave_one_out_rms=rms(held),leave_one_out_max=round(max(held),3),roi=[p,q])
    print(key,[(n,rec[n]) for n in list(rec)[2:9]])
    rec.update(src=s.tolist(),dst=d.tolist(),homography=h.tolist(),error_px=residual.tolist(),loo_px=held);matches[key]=rec
    crops=[]
    for im,pts,poly in [(a,s,p),(b,d,q)]:
        cv.polylines(im,[np.int32(poly)],True,(0,210,242),2,cv.LINE_AA)
        for i,t in enumerate(pts):
            pt=tuple(np.int32(t))
            cv.circle(im,pt,5,(100,255,80),2,cv.LINE_AA)
            if i%max(1,len(pts)//15)==0:
                for co,thick in [((0,0,0),3),((255,255,255),1)]:cv.putText(im,str(i+1),pt,cv.FONT_HERSHEY_SIMPLEX,.57,co,thick,cv.LINE_AA)
        x0,y0,w,h=cv.boundingRect(np.int32(poly))
        crops.append(im[max(0,y0-30):y0+h+30,max(0,x0-30):x0+w+30])
    sheet=np.zeros((max(im.shape[0] for im in crops),sum(im.shape[1] for im in crops)+10,3),np.uint8)
    for i,im in enumerate(crops):
        x0=0 if not i else crops[0].shape[1]+10
        sheet[:im.shape[0],x0:x0+im.shape[1]]=im
    cv.imwrite(str(out/(key+'.jpg')),sheet)
pairs('roof_track','B074','B112',[(620,1015),(850,476),(1123,562),(924,1065)],[(1453,27),(1626,60),(1888,168),(1710,640),(1290,496)])
pairs('roof_garden','B074','B112',[(898,15),(1163,10),(1157,509),(889,445)],[(1379,589),(1650,685),(1646,1075),(1350,1074)],.84)
pairs('roof_track_alt','B074','B112',[(636,1020),(845,484),(1122,560),(926,1040)],[(1453,27),(1626,60),(1888,168),(1710,640),(1290,496)],.82)
pairs('grid_left','B252','B256',[(423,136),(925,142),(934,623),(496,550)],[(240,126),(909,120),(909,742),(369,618)])
pairs('grid_right','B252','B256',[(1129,150),(1788,150),(1678,632),(1100,626)],[(1199,125),(1915,117),(1916,753),(1152,761)])
pairs('p2','B025','B028',[(450,460),(834,391),(837,577),(523,684)],[(318,448),(770,380),(813,559),(406,666)])
(out/'matches.json').write_text(json.dumps(matches,indent=1),'utf8')
