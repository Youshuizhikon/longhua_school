"""Measure actual pigment centers in UV space in units of native texels."""
from site_common import *
import numpy as np
from PIL import Image
def check(images):
    errors={}
    def mark(key,pixels,expected):
        x=np.arange(len(pixels))+.5
        paint=np.flatnonzero((pixels>180)&(abs(x-expected)<6))
        if not len(paint):raise ValueError('No paint at '+key)
        errors[key]=round(float(abs(x[paint].mean()-expected)),4)
    for key in ['FIELD','CT-1','CT-2','CT-A']:
        im=images[key].min(2)
        h,w=im.shape
        xl,xr,yb,yt=bounds(key)
        sx=w/(xr-xl);sy=h/(yt-yb)
        if key=='FIELD':
            for side in (-1,1):
                for i,(b,t) in enumerate([(18.1,12),(9.3,1.8)]):
                    mark(f'area{i}_x{side}',im[25,:],w/2+side*b*sx/2)
                    mark(f'area{i}_y{side}',im[:,w//2],h/2+side*(h/2-t*sy))
                mark(f'circle_y{side}',im[:,w//2],h/2+side*5.05*sy)
                mark(f'circle_x{side}',im[h//2+7],w/2+side*sx*math.sqrt(5.05**2-(7.5/sy)**2))
        else:
            for side in (-1,1):
                mark(f'{key}_free{side}',im[:,w//2],h/2+side*(h/2-5.8*sy))
                mark(f'{key}_circle{side}',im[:,w//2],h/2+side*1.8*sy)
        mark(key+'_half',im[:,w//5],h/2)
    return dict(tests=len(errors),max_texel_error=max(errors.values()),errors=errors)
if __name__=='__main__':
    results={}
    for label,folder in [('previous',TEX.parent),('single',TEX)]:
        results[label]=check({k:np.asarray(Image.open(folder/(k+'.png'))) for k in ['FIELD','CT-1','CT-2','CT-A']})
    print(results)
    assert results['single']['max_texel_error']<=2
    (OUT/'single/paint.json').write_text(json.dumps(results,indent=2),'utf8')
