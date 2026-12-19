import numpy as np, colorsys
from PIL import Image, ImageDraw
def clean(a):
    """remove orphan pixels: a pixel whose 4 neighbours are all a different single color takes that color"""
    A=np.array(a); H,W=A.shape[:2]; out=A.copy()
    for y in range(1,H-1):
        for x in range(1,W-1):
            if A[y,x,3]==0: continue
            nb=[tuple(A[y+dy,x+dx]) for dy,dx in ((0,1),(0,-1),(1,0),(-1,0))]
            me=tuple(A[y,x])
            if me not in nb:
                vals,counts=np.unique(np.array(nb),axis=0,return_counts=True)
                if counts.max()>=3: out[y,x]=vals[counts.argmax()]
    return Image.fromarray(out)
def outline(a):
    A=np.array(a); H,W=A.shape[:2]; al=A[...,3]>0; out=A.copy()
    for y in range(H):
        for x in range(W):
            if al[y,x]: continue
            nb=[A[y+dy,x+dx,:3] for dy,dx in ((0,1),(0,-1),(1,0),(-1,0)) if 0<=y+dy<H and 0<=x+dx<W and al[y+dy,x+dx]]
            if nb:
                c=np.mean(nb,axis=0)/255; h,l,s=colorsys.rgb_to_hls(*c)
                r,g,b=colorsys.hls_to_rgb(h,max(0.04,l*0.3),min(1,s*0.7))
                r,g,b=r*0.8+0.10*0.2,g*0.8+0.06*0.2,b*0.8+0.16*0.2
                out[y,x]=[int(r*255),int(g*255),int(b*255),255]
    return Image.fromarray(out)
def finish(p):
    a=Image.open(p).convert('RGBA'); A=np.array(a); A[...,3]=np.where(A[...,3]>128,255,0); return outline(clean(Image.fromarray(A)))
