import numpy as np
from PIL import Image, ImageDraw
W=H=96; S=8
def mask(fn):
    im=Image.new('L',(W*S,H*S),0); d=ImageDraw.Draw(im); fn(d)
    return np.array(im.resize((W,H),Image.BOX))>120
def poly(pts): return mask(lambda d:d.polygon([(x*S,y*S) for x,y in pts],fill=255))
def ell(cx,cy,rx,ry): return mask(lambda d:d.ellipse([(cx-rx)*S,(cy-ry)*S,(cx+rx)*S,(cy+ry)*S],fill=255))
def cap(x0,y0,x1,y1,r0,r1):
    # tapered limb segment
    import math
    dx,dy=x1-x0,y1-y0; L=math.hypot(dx,dy); nx,ny=-dy/L,dx/L
    p=[(x0+nx*r0,y0+ny*r0),(x1+nx*r1,y1+ny*r1),(x1-nx*r1,y1-ny*r1),(x0-nx*r0,y0-ny*r0)]
    return poly(p)|ell(x0,y0,r0,r0)|ell(x1,y1,r1,r1)
SK=[(255,226,194),(240,188,146),(208,142,106),(162,98,80),(110,60,58)]
TK=[(236,238,244),(200,202,214),(162,164,180),(122,124,140),(84,86,102)]
PN=[(170,166,96),(138,136,74),(108,108,58),(78,80,46),(50,52,34)]
BT=[(120,112,122),(86,80,92),(60,54,68),(38,32,46)]
BL=[(150,104,70),(104,68,50),(62,40,36)]
OUT=np.array((36,22,40))
BAY=[[0,2],[3,1]]
img=np.zeros((H,W,4),np.uint8); owner=np.zeros((H,W),np.int16)
def paint(m,ramp,pid,light=(0.32,0.62),vert=0.0,top=None,bot=None,dither=True):
    """cylindrical shading per row run, with dithered band edges"""
    ys,xs=np.nonzero(m)
    if len(ys)==0: return
    y0,y1=ys.min(),ys.max()
    for y in range(y0,y1+1):
        row=np.nonzero(m[y])[0]
        if len(row)==0: continue
        a,b=row.min(),row.max(); w=max(1,b-a+1)
        for x in row:
            t=(x-a+0.5)/w
            v=(y-y0)/max(1,y1-y0)
            # tone index: 0 highlight .. n-1 core shadow
            s= 1.0 + (t-light[0])*3.2 if t>light[0] else 1.0-(light[0]-t)*2.2
            s+= vert*v
            if t>light[1]: s+=0.6
            n=len(ramp)
            s=max(0,min(n-1-0.001,s))
            i=int(s); f=s-i
            if dither and 0.4<f<0.6 and i+1<n and BAY[y%2][x%2]>=2: i+=1
            elif f>=0.6 and i+1<n: i+=1
            img[y,x,:3]=ramp[i]; img[y,x,3]=255; owner[y,x]=pid
def paint_vol(m,ramp,pid,vols,amb=0.18,ld=(-0.55,-0.6,0.58)):
    ld=np.array(ld)/np.linalg.norm(ld)
    ys,xs=np.nonzero(m)
    for y,x in zip(ys,xs):
        best=None
        for (cx,cy,rx,ry) in vols:
            u=(x+0.5-cx)/rx; v=(y+0.5-cy)/ry; r2=u*u+v*v
            if r2<1.0:
                z=np.sqrt(1-r2)*min(rx,ry)
                if best is None or z>best[0]: best=(z,u,v,np.sqrt(1-r2))
        if best is None: lam=0.15
        else:
            _,u,v,w=best; n=np.array((u,v,w)); lam=max(0,float(n@ld))
        b=amb+(1-amb)*lam
        i=0 if b>0.82 else 1 if b>0.6 else 2 if b>0.36 else 3
        img[y,x,:3]=ramp[i]; img[y,x,3]=255; owner[y,x]=pid
def put(x,y,c,pid=None):
    if 0<=x<W and 0<=y<H and (pid is None or owner[y,x]==pid): img[y,x,:3]=c; img[y,x,3]=255
def line(p0,p1,c,pid=None):
    x0,y0=p0;x1,y1=p1;n=int(max(abs(x1-x0),abs(y1-y0)))+1
    for i in range(n):
        t=i/max(1,n-1); put(int(round(x0+(x1-x0)*t)),int(round(y0+(y1-y0)*t)),c,pid)
CX=48; FEET=90
# ---- legs (pants), slightly apart, real taper
legL=poly([(37.5,61),(48,61),(47,66),(46,76),(45.5,86),(39,86),(38,76),(36.5,66)])
legR=poly([(48,61),(58.5,61),(59.5,66),(58,76),(57,86),(50.5,86),(50,76),(49,66)])
paint_vol(legL,PN,1,[(42.3,66.5,5.6,6),(42,75.5,4.6,3.6),(41.7,81,4.2,5.5)],amb=0.2)
paint_vol(legR,PN,2,[(53.7,66.5,5.6,6),(54,75.5,4.6,3.6),(54.3,81,4.2,5.5)],amb=0.2)
# boots
for bx,pid in ((42.2,3),(53.8,4)):
    bm=poly([(bx-4,84.5),(bx+3.5,84.5),(bx+4.2,87),(bx+5.5,88.5),(bx+5.5,90),(bx-4.6,90),(bx-4.6,87)])
    paint(bm,BT,pid,light=(0.3,0.7))
    for x in range(int(bx-4),int(bx+6)): put(x,90,BT[3],pid); put(x,89,(150,140,146),pid)
    put(int(bx)-1,85,BT[0],pid); put(int(bx)+1,85,BT[0],pid); put(int(bx),86,BT[0],pid)
    put(int(bx)+4,88,BT[0],pid)
# pants details: crotch shadow, knee folds, cargo pockets, hem stack
line((48,61),(48,68),PN[4]); put(47,69,PN[3],1); put(49,69,PN[3],2)
for (kx,pid,sd) in ((41.5,1,-1),(53.5,2,1)):
    line((kx-2,76),(kx+1,75),PN[3],pid); line((kx-1,77),(kx+2,77),PN[2],pid); put(int(kx)-1,74,PN[0],pid)
    line((kx-2,82),(kx+1,81),PN[3],pid); line((kx-1,84),(kx+2,83),PN[3],pid)
    # pocket on the outer thigh
    px=int(kx+sd*3.5); 
    for y in range(66,72): put(px-2,y,PN[4],pid); put(px+2,y,PN[4],pid)
    for x in range(px-2,px+3): put(x,66,PN[4],pid); put(x,72,PN[4],pid)
    for x in range(px-1,px+2): put(x,67,PN[0] if sd<0 else PN[2],pid)
    put(px,68,PN[2],pid)
# ---- torso: chest, lats, waist into belt
torso=poly([(34,37.5),(62,37.5),(63,44),(61,52),(59.5,58),(59,61.5),(37,61.5),(36.5,58),(35,52),(33,44)])
paint_vol(torso,TK,5,[(42.5,44,8.5,6.5),(53.5,44,8.5,6.5),(48,52,9,6),(38.5,50,4.5,9),(57.5,50,4.5,9),(48,58,10.5,4)],amb=0.2)
for (fx,fy) in ((44,50),(52,51),(45,55),(51,56)): put(fx,fy,TK[2],5)
line((47,57),(49,58),TK[3],5); line((40,53),(42,55),TK[2],5)
# belt
belt=poly([(36.5,59),(59.5,59),(59.8,62),(36.2,62)])
paint(belt,BL,6,light=(0.3,0.7))
for x in (47,48): put(x,60,(226,228,234)); put(x,61,(170,170,182))
put(46,60,(170,170,182)); put(49,60,(120,120,130))
# skin at top of torso: traps + chest scoop (tank neckline)
traps=poly([(42,32),(54,32),(56,35),(63,37),(64,39.5),(32,39.5),(33,37),(40,35)])
paint_vol(traps,SK,7,[(41,37.5,8,4.5),(55,37.5,8,4.5),(48,34,5,3)])
scoop=ell(48,40,7.5,5.2)&~poly([(0,0),(96,0),(96,36.5),(0,36.5)])
paint_vol(scoop,SK,8,[(44,42,5,4),(52,42,5,4)])
# tank straps over traps
for sx,pid in ((39,9),(57,10)):
    st=poly([(sx-2,33.5),(sx+2,33.5),(sx+2.5,41),(sx-2.5,41)])
    paint(st,TK,pid,light=(0.3,0.7))
# pecs/abs read through the tank
# collarbones, sternum notch
line((41,38),(46,39),SK[2],7); line((50,39),(55,38),SK[3],7); put(48,39,SK[3],7)
# ---- neck
neck=poly([(43.5,30),(52.5,30),(53.5,36),(42.5,36)])
paint(neck,SK,11,light=(0.3,0.62),vert=0.6,dither=False)
line((44,31),(46,35),SK[0],11); line((52,31),(51,35),SK[3],11)
# ---- arms: deltoid, bicep/tricep, forearm taper, fists
def arm(sd,pid):
    sx=CX+sd*19
    P=[(27,36.6),(24.6,38.4),(23.2,41.5),(23.4,45.5),(24.2,50),(25.3,53.6),(24.6,55.8),(24.0,58.6),(24.8,61.8),(26,64.2),
       (31.6,64.2),(32.4,61.5),(32.8,58),(32.2,55.2),(31.8,53.4),(32.6,49.5),(33.2,45.5),(33.2,41.2),(31.8,38.2),(29.6,36.6)]
    if sd>0: P=[(96-x,y) for x,y in P]
    m=poly(P)
    V=[(29.2,41.0,6.4,5.6),(28.0,48.5,4.6,5.4),(31.0,48.0,3.0,5.0),(28.6,58.0,4.8,6.2),(28.8,62.5,3.6,3.2)]
    if sd>0: V=[(96-cx,cy,rx,ry) for cx,cy,rx,ry in V]
    paint_vol(m,SK,pid,V)
    ex=int(round(sx+sd*1.2))
    # delt cap edge, bicep peak, tricep shadow, elbow, forearm groove

    # chrome: seam ring at the elbow and a line down the forearm's outer side
    line((ex-sd*3,55),(ex+sd*3,55),(150,238,255),pid)
    line((ex+sd*3.2,56),(ex+sd*2.2,63),(150,238,255),pid); put(ex+sd*3,58,(224,252,255),pid); put(ex+sd*2,61,(224,252,255),pid)
    N=(36,50,98);R=(200,52,54);T=(70,150,148);Y=(220,180,60)
    art=[".NN.","NRRN","NRrN",".NN.","..T."] if sd<0 else ["N...N","NN.NN",".NNN.","..N.."]
    ox,oy=int(ex-sd*1)-2,57
    for yy,row in enumerate(art):
        for xx,ch in enumerate(row):
            if ch!='.': put(ox+xx,oy+yy,{'N':N,'R':R,'r':(150,30,40),'T':T}[ch],pid)
    dx_=int(sx-sd*0.5)
    for yy,ch in enumerate("YNNNN"): put(dx_,47+yy,Y if ch=='Y' else N,pid)
    put(dx_-1,48,N,pid); put(dx_+1,48,N,pid)
    sx=sx+sd*0.8-sd*2.3
    # fist with knuckles and thumb
    fx,fy=sx+sd*2.3,67
    fist=poly([(fx-3.8,63.8),(fx+3.8,63.8),(fx+4.3,66.5),(fx+3.6,70.3),(fx-3.6,70.3),(fx-4.3,66.5)])
    paint_vol(fist,SK,pid+20,[(fx,fy,4.6,4.0)])
    for x in range(int(fx-3),int(fx+3),2): put(x,68,SK[3],pid+20)
    line((fx-3,66),(fx+3,66),SK[2],pid+20)
    put(int(fx-sd*3),67,SK[0],pid+20); put(int(fx-sd*3),68,SK[1],pid+20)
arm(-1,12); arm(1,13)
# ---- head (hand rows, 16 wide), backwards cap, shaggy hair, stubble
HEAD=[
"......OOOOO.....",
"....OOPPQQQOO...",
"...OPPPQQQQRRO..",
"..OPPPQQQQRRRRO.",
"..OPQQQQQRRRRRO.",
".OhRRRRhhhRRRRhO",
"Ohcb.c.bh.bc.chO",
"Oh.AAABBBBBBC.hO",
"Oc.AddAABddBC.cO",
"Od.AWIEBBEIWC.dO",
"Od.ABBBBCBBBC.dO",
".OAABBBBCCBBCCO.",
".OABUUBBBBUVCCO.",
".OAUUMMMMMVVCO..",
"..OUUUVVVVVVO...",
"...OUUUVVVCO....",
"....OOOOOOO.....",
]
L={'O':(36,22,40),'P':(104,134,204),'Q':(62,84,148),'R':(36,50,98),'h':(30,26,40),'c':(46,40,56),'b':(70,64,80),'d':(20,16,28),
   'A':SK[0],'B':SK[1],'C':SK[2],'D':SK[3],'U':(200,150,124),'V':(170,118,98),'M':(126,70,62),'W':(240,236,230),'I':(70,150,148),'E':(20,16,26)}
hx0,hy0=40,17
for y,row in enumerate(HEAD):
    for x,ch in enumerate(row):
        if ch in L: put(hx0+x,hy0+y,L[ch])
# ---- rim light (right back edge, upper body) and selective outline
A=img[...,3]>0
def sh(a,dx,dy):
    b=np.zeros_like(a); H_,W_=a.shape
    b[max(0,dy):H_+min(0,dy),max(0,dx):W_+min(0,dx)]=a[max(0,-dy):H_+min(0,-dy),max(0,-dx):W_+min(0,-dx)]; return b
rim=A&~sh(A,-1,0)
for y,x in zip(*np.nonzero(rim)):
    if y<78: img[y,x,:3]=(img[y,x,:3]*0.5+np.array((150,226,250))*0.5).astype(np.uint8)
edge=(sh(A,1,0)|sh(A,-1,0)|sh(A,0,1)|sh(A,0,-1))&~A
out=img.copy()
for y,x in zip(*np.nonzero(edge)):
    for dx,dy,f in ((1,0,0.4),(0,1,0.4),(-1,0,0.28),(0,-1,0.28)):
        X,Y=x+dx,y+dy
        if 0<=X<W and 0<=Y<H and A[Y,X]:
            out[y,x,:3]=(img[Y,X,:3]*f+OUT*(1-f)).astype(np.uint8); out[y,x,3]=255; break
# arm/torso separation: darken torso pixels next to arm pixels
for y in range(1,H-1):
    for x in range(1,W-1):
        if owner[y,x]==5 and (owner[y,x-1] in (12,13) or owner[y,x+1] in (12,13)):
            out[y,x,:3]=(out[y,x,:3]*0.6).astype(np.uint8)
# inner separations: where two different parts meet, darken the lower/inner one 1px
for y in range(1,H-1):
    for x in range(1,W-1):
        if A[y,x] and owner[y,x] and owner[y-1,x] and owner[y,x]!=owner[y-1,x] and owner[y,x] in (5,1,2,3,4,6):
            out[y,x,:3]=(out[y,x,:3]*0.72).astype(np.uint8)
Image.fromarray(out,'RGBA').save('/tmp/hand/dec_stand.png')
big=Image.new('RGBA',(96,96),(40,40,52,255)); big.alpha_composite(Image.fromarray(out,'RGBA'))
big.crop((16,10,80,94)).resize((64*6,84*6),Image.NEAREST).save('/tmp/hand/dec_zoom.png')
