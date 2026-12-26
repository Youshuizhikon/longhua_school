"""Print plate for courtyard handrail fabric, not an external photograph."""
from PIL import Image,ImageDraw,ImageFont
import numpy as np
from site_common import ROOT
from pathlib import Path
folder=ROOT/'assets/textures/teaching'
folder.mkdir(exist_ok=True,parents=True)
W,H=2048,176
im=Image.new('RGB',(W,H),'#a5182b')
draw=ImageDraw.Draw(im)
for y in (6,H-6):
    draw.line((0,y,W,y),'#d43938',width=2)
    for x in range(0,W,8):draw.line((x,y+2,x+3,y+2),'#f7795c')
font=ImageFont.truetype('C:/Windows/Fonts/simkai.ttf',138)
s='怀天下 行仁爱 向未来'
for j,words in enumerate(s.split()):
    for k,c in enumerate(words):
        x=1024+(j-1)*648+(k-1)*175
        a,b,u,v=draw.textbbox((0,0),c,font=font)
        draw.text((x-(a+u)/2,H/2-(b+v)/2),c,font=font,fill='#ffefbc',stroke_width=2,stroke_fill='#ffefbc')
p=np.asarray(im,dtype=float);r=np.random.default_rng(196)
p+=r.normal(0,3,(H,W,1));p[::2,::2]-=4
Image.fromarray(np.uint8(p.clip(0,255))).save(folder/'Motto.png')