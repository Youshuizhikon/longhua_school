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
for key,color in [('Clay','#a64c42'),('Turf','#647e46'),('Soil','#604937'),('Edging','#c5beab')]:
    bake(key,Image.new('RGB',(512,512),color))
# stadium coordinates, local patch and inside lane abrasion
w,h=960,2048
yy,xx=np.ogrid[:h,:w]
x=xx/w*44.64-22.32;y=yy/h*97.44-48.72
r=np.hypot(x,np.maximum(abs(y)-26.4,0))
wear=np.exp(-((r-15.62)/.39)**2)*(.55+.45*(abs(y)>26.4))
im=Image.new('RGB',(w,h),'#a4473e')
ImageDraw.Draw(im).rectangle((68,784,104,899),'#923e39')
bake('Track',im,wear[:,:,None]*np.array([31,25,17]))
bake('Stripe',Image.new('RGB',(w,h),'#f0e7d7'),-np.exp(-((r-15)/2)**2)[:,:,None]*np.array([33,45,50]))
# One source for both layers. EEVEE blends the high-density print over an
# unmarked surface. Workbench and GLB use the same marking baked to the base.
start=Image.new('RGBA',(1536,512),(0,0,0,0))
ink=ImageDraw.Draw(start)
font=ImageFont.truetype('C:/Windows/Fonts/arialbd.ttf',182)
for i in range(6):ink.text((128+256*i,240),str(i+1),font=font,anchor='mm',fill='#eee3ce')
ink.rectangle((0,404,1535,415),'#eee3ce')
stamp=np.array(start)
stamp[:,:,3]=np.clip(stamp[:,:,3]*(.94+.04*noise(1536,512,4)),0,255).astype('uint8')
start=Image.fromarray(stamp)
start.save(TEX/'Start.png')
track=Image.open(TEX/'Track.png').convert('RGB')
track.save(TEX/'Rubber.png')
x0=round((15+22.32)*w/44.64)
y0=round((48.72+25.75-2.44)*h/97.44)
mini=start.resize((w-x0,round(2.44*h/97.44)),Image.Resampling.LANCZOS)
track.paste(mini,(x0,y0),mini.getchannel('A'))
track.save(TEX/'Track.png')
# The two roads have distinct proportions and traffic directions. A single
# texture spans each strip to avoid repeating tire marks and repair joints.
for key,w,h in [('ROAD_M',2048,336),('ROAD_E',392,1200)]:
    v,u=np.ogrid[:h,:w]
    t,d=(u/w,v/h) if key=='ROAD_M' else (v/h,u/w)
    edge=np.minimum(d,1-d)
    offset=.012*np.sin(t*11.3)+.02*(t-.5)
    tire=np.exp(-((np.abs(d-.49+offset)-.139)/.026)**2)
    shade=14*np.exp(-edge/.038)+tire*(5+1.5*noise(w,h,27))
    a=Image.new('RGB',(w,h),'#777572')
    if key=='ROAD_M':
        draw=ImageDraw.Draw(a)
        draw.polygon([(497,4),(659,5),(658,113),(494,115)],fill='#716f6d',outline='#666360',width=2)
    bake(key,a,-shade[:,:,None])
