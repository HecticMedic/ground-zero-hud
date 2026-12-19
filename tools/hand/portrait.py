"""64x64 hand-shaped portraits with volume shading (Chunkdown)."""
import math, numpy as np, sys
sys.path.insert(0,'/tmp/hand')
from PIL import Image, ImageDraw
from grade import grade
W=H=64; S=8
LD=np.array((-0.55,-0.55,0.62)); LD/=np.linalg.norm(LD)
OUT=np.array((22,14,28))
def mk(fn):
    im=Image.new('L',(W*S,H*S),0); d=ImageDraw.Draw(im); fn(d); return np.array(im.resize((W,H),Image.BOX))>120
def poly(p): return mk(lambda d:d.polygon([(x*S,y*S) for x,y in p],fill=255))
def ell(cx,cy,rx,ry): return mk(lambda d:d.ellipse([(cx-rx)*S,(cy-ry)*S,(cx+rx)*S,(cy+ry)*S],fill=255))
class P:
    def __init__(p,bg):
        p.img=np.zeros((H,W,3),np.uint8); p.img[:]=bg; p.own=np.zeros((H,W),np.int16); p.bg=bg
        yy,xx=np.mgrid[0:H,0:W]; d=((xx-32)**2+(yy-26)**2)**0.5
        lit=np.clip(1-d/34,0,1)
        for c in range(3): p.img[...,c]=np.clip(np.array(bg[c])*(0.78+0.4*lit),0,255)
    def vol(p,m,ramp,pid,vols,amb=0.2,bands=(0.8,0.58,0.34)):
        for y,x in zip(*np.nonzero(m)):
            best=None
            for (cx,cy,rx,ry) in vols:
                u=(x+0.5-cx)/rx; v=(y+0.5-cy)/ry; r2=u*u+v*v
                if r2<1:
                    z=math.sqrt(1-r2)*min(rx,ry)
                    if best is None or z>best[0]: best=(z,u,v,math.sqrt(1-r2))
            lam=0.12 if best is None else max(0,float(np.dot(best[1:],LD)))
            b=amb+(1-amb)*lam
            i=0 if b>bands[0] else 1 if b>bands[1] else 2 if b>bands[2] else 3
            p.img[y,x]=ramp[min(i,len(ramp)-1)]; p.own[y,x]=pid
    def put(p,x,y,c,pid=None):
        x,y=int(round(x)),int(round(y))
        if 0<=x<W and 0<=y<H and (pid is None or p.own[y,x]==pid): p.img[y,x]=c
    def rows(p,rows,leg,x0,y0,pid=None):
        for j,r in enumerate(rows):
            for i,ch in enumerate(r):
                if ch in leg: p.put(x0+i,y0+j,leg[ch],pid)
    def finish(p):
        A=p.own>0; img=p.img.copy()
        def sh(a,dx,dy):
            b=np.zeros_like(a); b[max(0,dy):H+min(0,dy),max(0,dx):W+min(0,dx)]=a[max(0,-dy):H+min(0,-dy),max(0,-dx):W+min(0,-dx)]; return b
        # part separation lines between different groups (hair over face etc.)
        for y in range(1,H-1):
            for x in range(1,W-1):
                o=p.own[y,x]
                if o and p.own[y-1,x] and p.own[y-1,x]//10!=o//10 and o//10 in (1,3):
                    img[y,x]=(img[y,x]*0.7).astype(np.uint8)
        # rim light on right silhouette edge
        for y in range(H):
            xs=np.nonzero(A[y])[0]
            if len(xs): x=xs.max(); img[y,x]=(img[y,x]*0.45+np.array((150,226,250))*0.55).astype(np.uint8)
        edge=(sh(A,1,0)|sh(A,-1,0)|sh(A,0,1)|sh(A,0,-1))&~A
        for y,x in zip(*np.nonzero(edge)): img[y,x]=OUT
        im=Image.fromarray(img,'RGB').convert('RGBA')
        return grade(im)
SKIN={'light':[(255,226,194),(240,188,146),(208,142,106),(162,98,80),(110,60,58)],
 'pale':[(255,236,222),(240,208,192),(208,164,152),(160,112,116),(112,72,84)],
 'tan':[(240,196,146),(214,156,108),(170,114,80),(120,74,60),(80,46,44)],
 'brown':[(206,150,106),(166,110,74),(124,78,54),(86,50,42),(58,32,34)]}
def portrait(c):
    p=P(c['bg']); SK=SKIN[c['skin']]; HR=c['hair']; CL=c['cloth']
    K=1.2; hw=c.get('hw',11)*K; jaw=c.get('jaw',8)*K; cy=26; neckw=c.get('neck',5)*1.1
    # --- back hair (behind head)
    st=c['style']
    if st in ('bob','whitebob'):
        m=ell(32,22,hw+4,13)|poly([(32-hw-4,22),(32+hw+4,22),(32+hw+4,36),(32-hw-3,36)])
        p.vol(m,HR,10,[(30,20,hw+4,14),(32,32,hw+4,8)])
    if st=='ponytail':
        m=ell(32+hw+1,30,3,8)|ell(32,20,hw+2,11)
        p.vol(m,HR,10,[(32+hw+1,28,3,9),(31,19,hw+2,11)])
    # --- clothes / shoulders
    shw=c.get('shw',24)
    body=poly([(32-shw,64),(32-shw+2,53),(32-neckw-4,48),(32+neckw+4,48),(32+shw-2,53),(32+shw,64)])
    p.vol(body,CL,20,[(22,58,12,10),(42,58,12,10),(32,54,10,8)],amb=0.26,bands=(0.86,0.58,0.3))
    # neck
    neck=poly([(32-neckw,36),(32+neckw,36),(32+neckw+1,50),(32-neckw-1,50)])
    p.vol(neck,SK[1:],30,[(32,46,neckw+1,6)],amb=0.12)
    
    # collar / clothing details
    for d in c.get('cloth_det',()):
        d(p,c)
    # --- head
    head=ell(32,cy-2,hw,13)|poly([(32-hw,cy-1),(32+hw,cy-1),(32+hw-1,cy+6),(32+jaw,cy+12),(32+2.5,cy+14),(32-2.5,cy+14),(32-jaw,cy+12),(32-hw+1,cy+6)])
    p.vol(head,SK,31,[(32,cy-3,hw,13),(32-hw*0.45,cy+3,4.5,4),(32+hw*0.45,cy+3,4.5,4),(32,cy+9,jaw-1,5.5),(32,cy+3,2.2,4.5)])
    # ears
    for sx in (-1,1):
        e=ell(32+sx*(hw+0.5),cy+1,1.8,3); p.vol(e&~head,SK,32,[(32+sx*(hw+0.5),cy+1,2,3)])
    # features
    eye=c.get('eye',(90,70,60)); W_=(236,232,226); E=(22,16,26); BR=HR[3]
    ex=c.get('eyex',6); ey=cy+1
    for sx in (-1,1):
        x0=32+sx*ex
        for dx in (-2,-1,0,1,2): p.put(x0+dx,ey-3,BR if abs(dx)<2 or c.get('heavybrow') else SK[2],31)
        if c.get('heavybrow'): p.put(x0-sx*2,ey-4,BR,31)
        p.put(x0-1,ey-1,SK[3],31); p.put(x0,ey-1,SK[3],31); p.put(x0+1,ey-1,SK[3],31)
        p.put(x0-sx*1,ey,W_,31); p.put(x0,ey,eye,31); p.put(x0+sx*1,ey,E,31)
        p.put(x0,ey+1,SK[2],31)
    # nose
    for y in range(ey,ey+5): p.put(32+1,y,SK[2],31)
    p.put(32,ey+5,SK[3],31); p.put(33,ey+5,SK[3],31); p.put(31,ey+5,SK[2],31); p.put(30,ey+4,SK[2],31); p.put(31,ey+2,SK[0],31)
    # mouth
    mw=c.get('mouth',3); lip=c.get('lip',tuple(int(v*0.8) for v in SK[3]))
    for x in range(32-mw,32+mw+1): p.put(x,ey+8,lip,31)
    for x in range(32-mw+1,32+mw): p.put(x,ey+9,SK[2],31)
    if c.get('smirk'): p.put(32+mw+1,ey+7,lip,31)
    for x in range(32-2,32+3): p.put(x,ey+12,SK[3],31)
    for f in c.get('face_det',()): f(p,c,SK,cy)
    # --- front hair
    def front(m,vols,pid=40): p.vol(m,HR,pid,vols)
    if st in ('bob','whitebob'):
        m=ell(32,cy-8,hw+2,8)|poly([(32-hw-2,cy-8),(32+hw+2,cy-8),(32+hw+1,cy-4),(32+4,cy-5),(32-2,cy-3),(32-hw+1,cy-4)])
        m|=poly([(32-hw-3,cy-8),(32-hw+1,cy-8),(32-hw+1,cy+9),(32-hw-3,cy+10)])|poly([(32+hw-1,cy-8),(32+hw+3,cy-8),(32+hw+3,cy+10),(32+hw-1,cy+9)])
        front(m,[(30,cy-9,hw+2,8),(32-hw-1,cy+1,2,10),(32+hw+1,cy+1,2,10)])
        for x in range(int(32-hw),int(32+hw),3): p.put(x,cy-4,HR[3],40); p.put(x+1,cy-5,HR[2],40)
    elif st=='ponytail':
        m=ell(32,cy-8,hw+1,7)|poly([(32-hw-1,cy-8),(32+hw+1,cy-8),(32+hw,cy-3),(32+hw-3,cy-5),(32-3,cy-6),(32-hw+2,cy-4),(32-hw,cy-2)])
        front(m,[(31,cy-9,hw+1,7)])
        for x in range(int(32-hw+2),int(32+hw-1),2): p.put(x,cy-6+((x//2)%2),HR[2],40)
    elif st=='short':
        m=ell(32,cy-9,hw+0.5,6)|poly([(32-hw-0.5,cy-9),(32+hw+0.5,cy-9),(32+hw,cy-5),(32-hw,cy-5)])
        m|=poly([(32-hw-0.5,cy-8),(32-hw+1.5,cy-8),(32-hw+1.5,cy-1),(32-hw-0.5,cy-2)])|poly([(32+hw-1.5,cy-8),(32+hw+0.5,cy-8),(32+hw+0.5,cy-2),(32+hw-1.5,cy-1)])
        front(m,[(31,cy-10,hw+1,7)])
        for x in range(int(32-hw+1),int(32+hw),2): p.put(x,cy-5,HR[2],40)
    elif st=='buzz':
        m=ell(32,cy-9,hw+0.3,5.5)
        front(m,[(31,cy-10,hw,6)])
        for y in range(cy-13,cy-5):
            for x in range(int(32-hw),int(32+hw)):
                if p.own[y,x]==40 and (x*3+y*5)%7<2: p.put(x,y,HR[2],40)
    elif st=='mohawk':
        sidec=tuple((a*2+b)//3 for a,b in zip(SK[2],HR[3]))
        for y in range(cy-12,cy-4):
            for x in range(int(32-hw+1),int(32+hw)):
                if p.own[y,x]==31: p.img[y,x]=(p.img[y,x]*0.8+np.array(sidec)*0.2).astype(np.uint8)
        m=poly([(28,cy-11),(36,cy-11),(37.5,cy-16),(36.5,cy-22),(34,cy-26),(31,cy-27),(28.5,cy-23),(27,cy-17)])
        front(m,[(32.5,cy-18,5,11)])
        for y in range(cy-25,cy-13,2): p.put(30,y,HR[0],40); p.put(34,y+1,HR[2],40)
    elif st=='bald':
        for (x,y) in [(28,cy-10),(29,cy-11),(30,cy-11)]: p.put(x,y,SK[0],31)
        if c.get('sides'):
            for sx in (-1,1):
                m=poly([(32+sx*hw,cy-6),(32+sx*(hw+1),cy-6),(32+sx*(hw+1),cy+2),(32+sx*(hw-1),cy+2)])
                front(m,[(32+sx*hw,cy-2,2,5)])
    for f in c.get('over',()): f(p,c,SK,cy)
    return p.finish()
# ---- detail functions
def beard(full=True,color=None):
    def f(p,c,SK,cy):
        HR=c.get('beardc',c['hair'])
        hw=c.get('hw',11)*1.2; jaw=c.get('jaw',8)*1.2
        m=poly([(32-hw+0.5,cy+2),(32-hw+2,cy+7),(32-jaw,cy+11),(32-2.5,cy+15),(32+2.5,cy+15),(32+jaw,cy+11),(32+hw-2,cy+7),(32+hw-0.5,cy+2),(32+hw-2,cy+5),(32+4,cy+6),(32-4,cy+6),(32-hw+2,cy+5)])
        p.vol(m,HR,41,[(32,cy+8,hw,7)])
        for x in range(30,35): p.put(x,cy+9,(110,60,58) if not c.get('beardmouth') else c['beardmouth'],41)
        for x in range(29,36): p.put(x,cy+7,HR[1],41)
        for y in range(cy+6,cy+15):
            for x in range(int(32-hw),int(32+hw)):
                if p.own[y,x]==41 and (x*3+y*5)%9==0: p.put(x,y,HR[3],41)
    return f
def stubble(p,c,SK,cy):
    hw=c.get('hw',11)*1.2
    for y in range(cy+6,cy+13):
        for x in range(int(32-hw),int(32+hw)):
            if p.own[y,x]==31 and not (29<=x<=35 and cy+8<=y<=cy+10):
                hc=np.array(c['hair'][2]); p.img[y,x]=(p.img[y,x]*0.8+hc*0.2).astype(np.uint8)
def goggles(p,c,SK,cy):
    hw=c.get('hw',11)*1.2; cy=cy+1
    for x in range(int(32-hw-1),int(32+hw+2)): p.put(x,cy-1,(30,30,40)); p.put(x,cy+2,(30,30,40))
    for sx in (-1,1):
        for x in range(32+sx*2,32+sx*11,sx):
            for y in (cy,cy+1): p.put(x,y,(120,236,248) if (x+y)%3 else (64,216,232))
        p.put(32+sx*5,cy,(230,252,255))
    for y in (cy,cy+1): p.put(31,y,(30,30,40)); p.put(32,y,(30,30,40)); p.put(33,y,(30,30,40))
def glasses(p,c,SK,cy):
    for sx in (-1,1):
        x0=32+sx*5
        for dx in range(-3,4): p.put(x0+dx,cy-2,(40,36,46)); p.put(x0+dx,cy+2,(40,36,46))
        for dy in range(-2,3): p.put(x0-3,cy+dy,(40,36,46)); p.put(x0+3,cy+dy,(40,36,46))
    p.put(31,cy-1,(40,36,46)); p.put(32,cy-1,(40,36,46)); p.put(33,cy-1,(40,36,46))
def wrinkles(p,c,SK,cy):
    cy=cy+1
    for sx in (-1,1):
        p.put(32+sx*10,cy+1,SK[3],31); p.put(32+sx*10,cy+2,SK[2],31); p.put(32+sx*4,cy+6,SK[2],31); p.put(32+sx*5,cy+7,SK[2],31)
    for x in range(28,37,2): p.put(x,cy-7,SK[2],31)
def scar(p,c,SK,cy):
    cy=cy+1
   
    for i in range(4): p.put(37+i*0.5,cy-5+i,SK[3],31)
def collar_jacket(col):
    def f(p,c):
        CL=c['cloth']; n=c.get('neck',5)
        for i in range(8): p.put(32-n-1-i*0.6,46+i,CL[3],20); p.put(32+n+1+i*0.6,46+i,CL[4],20)
        for y in range(48,64): p.put(32,y,CL[3],20)
        p.put(33,50,(200,206,214),20)
    return f
def vest(color):
    def f(p,c):
        for sx in (-1,1):
            m=poly([(32+sx*4,64),(32+sx*4,50),(32+sx*(c.get('neck',5)+4),47),(32+sx*14,51),(32+sx*16,64)])
            p.vol(m,color,21,[(32+sx*10,58,8,8)],amb=0.26,bands=(0.86,0.58,0.3))
    return f
def tacvest(p,c):
    V=[(84,86,64),(66,68,50),(50,52,38),(36,36,28)]
    for sx in (-1,1):
        m=poly([(32+sx*3,64),(32+sx*3,52),(32+sx*7,47),(32+sx*10,47),(32+sx*11,52),(32+sx*15,64)])
        p.vol(m,V,21,[(32+sx*9,58,7,8)],amb=0.26,bands=(0.86,0.58,0.3))
    for x0 in (20,25,37,42):
        for y in range(56,62): p.put(x0,y,V[3]); p.put(x0+3,y,V[3])
        for x in range(x0,x0+4): p.put(x,56,V[0])
def stetho(p,c):
    for i in range(15):
        t=i/14; x=32-9+18*t; y=47+8*math.sin(t*math.pi)
        p.put(x,y,(200,210,220)); p.put(x,y+1,(150,160,170))
    for y in range(55,60): p.put(25,y,(200,210,220))
    p.put(24,60,(150,160,170)); p.put(25,60,(230,236,240)); p.put(26,60,(150,160,170))
def strap(color):
    def f(p,c):
        for y in range(46,64):
            x=40-(y-46)*0.9
            p.put(x,y,color); p.put(x+1,y,tuple(int(v*0.7) for v in color))
    return f
def cardigan(p,c):
    SC=[(150,200,226),(110,164,206),(80,126,170),(54,90,130)]
    m=poly([(32-6,64),(32-6,47),(32+6,47),(32+6,64)])
    p.vol(m,SC,21,[(32,56,6,9)],amb=0.26,bands=(0.86,0.58,0.3))
    for y in range(49,64,3): p.put(24,y,(220,214,200)); p.put(40,y,(220,214,200))
def rosary(p,c):
    for i in range(13):
        t=i/12; x=32-6+12*t; y=48+5*math.sin(t*math.pi)
        p.put(x,y,(120,84,60) if i%2 else (170,120,86))
    for y in range(53,58): p.put(32,y,(120,84,60))
    p.put(31,55,(120,84,60)); p.put(33,55,(120,84,60))
def tidewell(p,c):
    for y in range(48,64): p.put(32,y,(70,78,90))
    for x in range(36,44): p.put(x,54,(70,78,90)); p.put(x,58,(70,78,90))
    for x in range(37,42): p.put(x,55,(200,170,80))
    p.put(39,56,(200,170,80))
    for y in range(47,52): p.put(32-11,y,(180,190,200)); p.put(32+11,y,(120,130,140))
def sigma_seams(p,c):
    for y in range(52,64,2): p.put(32-15+((y//2)%2),y,(150,238,255)); p.put(32+15-((y//2)%2),y,(150,238,255))
def leather(p,c):
    CL=c['cloth']
    for i in range(10): p.put(32-c.get('neck',5)-2-i*0.9,46+i*0.7,CL[0],20); p.put(32+c.get('neck',5)+2+i*0.9,46+i*0.7,CL[3],20)
    for (x,y) in ((22,56),(23,57),(41,55),(42,56),(20,60)): p.put(x,y,CL[0],20)
    for y in range(50,64): p.put(34,y,(190,196,206) if y%2 else (130,134,146))
