import numpy as np, colorsys
from PIL import Image, ImageFilter, ImageDraw
def crop(p):
    a=Image.open(p).convert('RGBA');return a.crop(a.getbbox())
def pixelize(a,H=142,ncol=28,shadow_shift=True):
    a=a.resize((round(a.width*H/a.height),H),Image.BOX)
    arr=np.array(a).astype(float)
    al=(arr[...,3]>100)
    rgb=arr[...,:3]/255.0
    # contrast + hue-shift shadows toward purple, highlights toward warm
    out=np.zeros_like(rgb)
    for y in range(rgb.shape[0]):
        for x in range(rgb.shape[1]):
            if not al[y,x]: continue
            h,l,s=colorsys.rgb_to_hls(*rgb[y,x])
            l2=min(1,max(0,(l-0.5)*1.25+0.5))
            c=np.array(colorsys.hls_to_rgb(h,l2,min(1,s*1.05)))
            if shadow_shift:
                if l2<0.4:
                    t=(0.4-l2)/0.4*0.45; c=c*(1-t)+np.array([0.16,0.10,0.26])*t
                elif l2>0.72:
                    t=(l2-0.72)/0.28*0.25; c=c*(1-t)+np.array([1.0,0.92,0.78])*t
            out[y,x]=c
    img=Image.fromarray((out*255).astype('uint8'),'RGB')
    q=img.quantize(ncol,method=Image.Quantize.MEDIANCUT,dither=Image.Dither.NONE).convert('RGB')
    qa=np.array(q)
    alpha=al.astype('uint8')*255
    # colored outline: darken neighbor color
    o=np.zeros((H,qa.shape[1],4),'uint8'); o[...,:3]=qa; o[...,3]=alpha
    edge=np.array(Image.fromarray(alpha).filter(ImageFilter.MaxFilter(3)))>0
    edge&=~al
    res=o.copy()
    ys,xs=np.nonzero(edge)
    for y,x in zip(ys,xs):
        nb=[(y+dy,x+dx) for dy,dx in ((0,1),(0,-1),(1,0),(-1,0)) if 0<=y+dy<H and 0<=x+dx<qa.shape[1] and al[y+dy,x+dx]]
        if nb:
            c=np.mean([qa[p] for p in nb],axis=0)
            h,l,s=colorsys.rgb_to_hls(*(c/255))
            c2=colorsys.hls_to_rgb((h*0.5+0.75*0.5),max(0.05,l*0.28),min(1,s*0.8+0.2))
            res[y,x,:3]=[int(v*255) for v in c2]; res[y,x,3]=255
    return Image.fromarray(res,'RGBA')
