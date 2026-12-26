"""Metric paint layouts and seeded local wear. PNG in sRGB."""
from site_common import *
import numpy as np, cv2
from PIL import Image,ImageDraw,ImageFont
rng=np.random.default_rng(1926)
TEX.mkdir(exist_ok=True,parents=True)
def noise(w,h,k):
    return cv2.resize(rng.standard_normal((max(2,h//k),max(2,w//k))).astype('f'),(w,h),interpolation=cv2.INTER_CUBIC)
def bake(name,im,wear=0):
    w,h=im.size
    a=np.array(im,dtype='f')
    a+=(noise(w,h,1)*6+noise(w,h,22)*3+noise(w,h,157)*(1.2 if name in ("Pavers","Turf","Clay") else 5))[:,:,None]
    a+=wear
    Image.fromarray(a.clip(0,255).astype('uint8')).save(TEX/(name+'.png'))
def court(name,L,W,football=False):
    w,h=(960 if football else 1024),2048
    im=Image.new('RGB',(w,h),'#598953' if football else '#418e82')
    d=ImageDraw.Draw(im,'RGBA')
    # Pixel centers measured from the outside of the field. Use a metric
    # distance map to center the paint and antialias subpixel edges.
    yy,xx=np.ogrid[0:h,0:w]
    x=((xx.astype('f')+.5)/w-.5)*W
    y=(yy.astype('f')+.5)*L/h
    k=np.minimum(y,L-y)
    ax=np.abs(x)
    endline=np.minimum(W/2-ax,k)
    mid=np.abs(y-L/2)
    radius=np.hypot(x,mid)
    width=.106 if football else .054
    dist=np.minimum(endline,np.minimum(mid,np.abs(radius-(5.05 if football else 1.8))))
    def area(dist,b,t):
        # distance to two sidelines and front edge of box
        sides=np.hypot(ax-b/2,np.maximum(k-t,0))
        front=np.hypot(np.maximum(ax-b/2,0),k-t)
        return np.minimum(dist,np.minimum(sides,front))
    def box(x,y,r,t):
        return [(x+W/2)*w/W,y*h/L,(r+W/2)*w/W,t*h/L]
    if football:
        for i in range(0,12,2):
            d.rectangle((0,h*i/12,w,h*(i+1)/12),'#72a258')
        for b,t in [(18.1,12),(9.3,1.8)]:dist=area(dist,b,t)
        penalty=np.hypot(x,k-9)
        dist=np.minimum(dist,np.minimum(penalty-.06,np.where(k>=12,np.abs(penalty-5.05),100)))
        # fine turf fibers and asymmetrical goalmouth abrasion
        turf=noise(w,h,11)
        worn=np.exp(-(((x-.32*np.sin(y*1.4))/2.45)**2+(k/2.2)**2))*(.64+.14*turf)
        patches=np.clip(noise(w,h,105)+.3*turf-1.08,0,1)
        wear=(worn+.10*patches)[:,:,None]*np.array([99,20,-13])
    else:
        dist=area(dist,4.9,5.8)
        dist=np.minimum(dist,np.abs(np.hypot(x,k-5.8)-1.8))
        join=1.575+math.sqrt(6.75**2-6.6**2)
        dist=np.minimum(dist,np.where(k<join,np.abs(ax-6.6),np.abs(np.hypot(x,k-1.575)-6.75)))
        for t in (5.8,L-5.8):
            start=0 if t<10 else L
            d.rectangle(box(-2.45,min(start,t),2.45,max(start,t)),'#bd6050')
            for _ in range(138):
                cx=rng.normal(0,1.25); z=rng.normal(t,1.1)
                angle=int(rng.integers(360));rad=rng.uniform(.05,.24)
                d.arc(box(cx-rad,z-rad,cx+rad,z+rad),angle,angle+int(rng.integers(19,94)),(32,29,23,int(rng.integers(21,91))),int(rng.integers(1,4)))
        d.ellipse(box(-1.8,L/2-1.8,1.8,L/2+1.8),'#bf6655')
        if name=='CT-1':d.rectangle(box(5.2,7.1,6.42,9.1),(75,132,116,240))
        worn=np.exp(-((x/2.1)**2+((k-5.8)/1.5)**2))
        wear=worn[:,:,None]*np.array([24,16,10])
    paint=np.clip(.5+(width/2-dist)/max(W/w,L/h),0,1)
    # Keep white pigments recognizable even where the substrate is worn.
    opacity=paint[:,:,None]*(1-.11*np.clip(worn[:,:,None],0,1))
    im=(np.array(im,dtype='f')+wear)*(1-opacity)+np.array([242,237,219])*opacity
    bake(name,Image.fromarray(np.uint8(im.clip(0,255))))
court('FIELD',57.4,26.8,True)
for key in ('CT-1','CT-2','CT-A'):
    a,b,c,d=bounds(key)
    court(key,d-c,b-a)
p=Image.new('RGB',(1024,1024))
d=ImageDraw.Draw(p)
for j in range(16):
    for i in range(-1,8):
        x=i*128+(j%2)*64
        c=int(rng.normal(157,3))
        d.rectangle((x,j*64,x+127,j*64+63),(c+5,c,c-10),(130,126,120),1)
bake('Pavers',p)
for key,color in [('Clay','#a64c42'),('Turf','#647e46'),('Soil','#604937'),('Edging','#c5beab'),('Asphalt','#777776')]:
    bake(key,Image.new('RGB',(512,512),color))
# stadium coordinates, local patch and inside lane abrasion
w,h=960,2048
yy,xx=np.ogrid[:h,:w]
x=xx/w*44.64-22.32;y=yy/h*97.44-48.72
r=np.hypot(x,np.maximum(abs(y)-26.4,0))
wear=np.exp(-((r-15.62)/.39)**2)*(.55+.45*(abs(y)>26.4))
im=Image.new('RGB',(w,h),'#a4473e')
ImageDraw.Draw(im).rectangle((68,784,104,899),'#923e39')
ink=ImageDraw.Draw(im)
font=ImageFont.truetype('C:/Windows/Fonts/arialbd.ttf',19)
for lane in range(6):
    u=(22.32+15+1.22*(lane+.5))*w/44.64
    ink.text((u,1539),str(lane+1),font=font,anchor='mm',fill='#ecdfcb')
ink.rectangle((802,1557,959,1559),'#ecdfcb')
start=Image.new('RGBA',(1536,512),(164,71,62,0))
sd=ImageDraw.Draw(start)
for i in range(6):
    cx=128+i*256
    sd.rectangle((cx-86,112,cx+86,354),(164,71,62,255))
sd.rectangle((0,391,1535,446),(164,71,62,255))
ink2=ImageDraw.Draw(start)
for i in range(6):
    ink2.text((128+256*i,240),str(i+1),font=ImageFont.truetype('C:/Windows/Fonts/arialbd.ttf',182),anchor='mm',fill='#eee3ce')
ink2.rectangle((0,404,1535,415),'#eee3ce')
start.save(TEX/'Start.png')
bake('Track',im,wear[:,:,None]*np.array([31,25,17]))
bake('Stripe',Image.new('RGB',(w,h),'#f0e7d7'),-np.exp(-((r-15)/2)**2)[:,:,None]*np.array([33,45,50]))
