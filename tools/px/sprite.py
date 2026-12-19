import numpy as np
from PIL import Image, ImageDraw
S=8
PAL={
 'skin':[(255,226,186),(240,182,140),(204,132,104),(150,84,82)],
 'tank':[(246,246,250),(204,208,222),(150,154,182),(104,104,136)],
 'pants':[(170,164,94),(128,124,68),(92,88,52),(62,56,44)],
 'boot':[(110,92,92),(78,62,66),(54,42,50),(36,28,36)],
 'cap':[(108,128,186),(72,86,140),(48,56,100),(32,34,66)],
 'hair':[(86,74,98),(58,50,72),(38,32,50),(26,20,34)],
 'belt':[(150,100,66),(120,78,52),(88,56,40),(62,40,32)],
 'khair':[(150,96,180),(110,66,140),(78,46,104),(52,30,72)],
 'jacket':[(110,110,128),(78,78,96),(56,56,72),(38,38,52)],
 'black':[(78,72,92),(54,50,66),(38,34,48),(26,22,34)],
 'goggle':[(170,250,255),(64,216,232),(30,150,176),(20,96,120)],
}
OUT=(36,22,40)
def shift(a,dx,dy):
    b=np.zeros_like(a); H_,W_=a.shape
    b[max(0,dy):H_+min(0,dy),max(0,dx):W_+min(0,dx)]=a[max(0,-dy):H_+min(0,-dy),max(0,-dx):W_+min(0,-dx)]
    return b
class Spr:
    def __init__(s,W,H): s.W,s.H=W,H; s.layers=[]
    def mask(s,fn):
        im=Image.new('L',(s.W*S,s.H*S),0); d=ImageDraw.Draw(im); fn(d)
        return np.array(im.resize((s.W,s.H),Image.BOX))>110
    def E(s,cx,cy,rx,ry): return s.mask(lambda d:d.ellipse([(cx-rx)*S,(cy-ry)*S,(cx+rx)*S,(cy+ry)*S],fill=255))
    def P(s,pts): return s.mask(lambda d:d.polygon([(x*S,y*S) for x,y in pts],fill=255))
    def C(s,x0,y0,x1,y1,r):
        def f(d):
            d.line([x0*S,y0*S,x1*S,y1*S],fill=255,width=int(2*r*S))
            for x,y in ((x0,y0),(x1,y1)): d.ellipse([(x-r)*S,(y-r)*S,(x+r)*S,(y+r)*S],fill=255)
        return s.mask(f)
    def R(s,x0,y0,x1,y1,r): return s.mask(lambda d:d.rounded_rectangle([x0*S,y0*S,x1*S,y1*S],r*S,fill=255))
    def add(s,m,pal,inner=True): s.layers.append((m,pal,inner))
    def render(s,dots=()):
        W,H=s.W,s.H; img=np.zeros((H,W,4),np.uint8); full=np.zeros((H,W),bool)
        for m,pal,inner in s.layers:
            c=PAL[pal]
            hl=m & ~shift(m,1,1); hl2=m & ~shift(m,2,2)
            sh=m & ~shift(m,-1,-1); dsh=m & ~shift(m,-2,-2)
            img[m]=c[1]+(255,); img[dsh]=c[2]+(255,); img[sh]=c[3]+(255,)
            img[hl2 & ~dsh]=c[0]+(255,)
            # form shading across each horizontal run: lit left band, shadow right band, dithered seam
            ys,xs=np.nonzero(m)
            for y in np.unique(ys):
                row=m[y]; x=0
                while x<W:
                    if not row[x]: x+=1; continue
                    x0=x
                    while x<W and row[x]: x+=1
                    L=x-x0
                    if L>=5:
                        for i in range(L):
                            t=(i+0.5)/L; X=x0+i
                            if sh[y,X] or dsh[y,X]: continue
                            if t>0.66 or (t>0.58 and (X+y)%2==0): img[y,X]=c[2]+(255,)
                            elif L>=7 and (t<0.16 or (t<0.24 and (X+y)%2==0)) and not hl2[y,X]: img[y,X]=c[0]+(255,)
            if inner:
                er=m & shift(m,1,0) & shift(m,-1,0) & shift(m,0,1) & shift(m,0,-1)
                rim=m & ~er & full
                img[rim]=tuple(int(v*0.5) for v in c[3])+(255,)
            full|=m
        for d in dots:
            x,y,col=d[0],d[1],d[2]
            if not (0<=x<W and 0<=y<H): continue
            if len(d)>3 and d[3]:
                cur=tuple(int(v) for v in img[y,x,:3]); mats=d[3] if isinstance(d[3],(list,tuple)) else [d[3]]
                ok=any(cur in [tuple(t) for t in PAL[m]] for m in mats) and img[y,x,3]>0
                if not ok: continue
            img[y,x]=tuple(col)+(255,)
        A=img[...,3]>0
        # rim light: right edge of the figure, upper part, cool neon
        ys=np.nonzero(A.any(1))[0]
        if len(ys):
            top,bot=ys.min(),ys.max(); cut=top+(bot-top)*0.78
            rim=A & ~shift(A,-1,0)
            for y,x in zip(*np.nonzero(rim)):
                if y<cut:
                    c=img[y,x,:3].astype(int); img[y,x,:3]=(c*0.55+np.array((150,226,250))*0.45).astype(np.uint8)
        # selective outline: tinted by the pixel it wraps, darker on the bottom/right
        edge=(shift(A,1,0)|shift(A,-1,0)|shift(A,0,1)|shift(A,0,-1))&~A
        out=img.copy()
        for y,x in zip(*np.nonzero(edge)):
            best=None
            for dx,dy,f in ((1,0,0.42),(0,1,0.42),(-1,0,0.30),(0,-1,0.30)):
                X,Y=x+dx,y+dy
                if 0<=X<W and 0<=Y<H and A[Y,X]:
                    best=(img[Y,X,:3].astype(int),f); break
            if best is None: out[y,x]=OUT+(255,); continue
            c,f=best; o=np.array(OUT)
            out[y,x,:3]=(c*f+o*(1-f)).astype(np.uint8); out[y,x,3]=255
        img=out
        return Image.fromarray(img,'RGBA')
