"""Chunkdown color grade: hue-shift by lightness. Shadows lean purple/blue and get richer, highlights lean warm."""
import numpy as np, colorsys
from PIL import Image
def grade_rgb(r,g,b):
    h,l,s=colorsys.rgb_to_hls(r/255,g/255,b/255)
    hd=h*360
    def toward(hd,target,amt):
        d=((target-hd+180)%360)-180; return (hd+d*amt)%360
    if l<0.5:
        t=(0.5-l)/0.5
        if s<0.08: s=0.08+0.14*t; hd=262
        else: hd=toward(hd,262,0.55*t); s=min(1,s*(1+0.6*t))
        l=l*(1-0.12*t)
    elif l>0.62:
        t=(l-0.62)/0.38
        if s<0.06: s=0.06*t; hd=48
        else: hd=toward(hd,48,0.32*t); s=min(1,s*(1+0.25*t))
        l=min(0.97,l*(1+0.04*t))
    r2,g2,b2=colorsys.hls_to_rgb(hd/360,l,s)
    return int(r2*255+0.5),int(g2*255+0.5),int(b2*255+0.5)
_cache={}
def grade(img):
    a=np.array(img.convert('RGBA')); out=a.copy()
    flat=a.reshape(-1,4); o=out.reshape(-1,4)
    cols={tuple(c[:3]) for c in flat if c[3]>0}
    lut={c:_cache.setdefault(c,grade_rgb(*c)) for c in cols}
    for i,c in enumerate(flat):
        if c[3]>0: o[i,:3]=lut[tuple(c[:3])]
    return Image.fromarray(out,'RGBA')
