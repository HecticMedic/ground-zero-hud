import math, numpy as np
from PIL import Image, ImageDraw
W=H=96; S=8
SK=[(255,226,194),(240,188,146),(208,142,106),(162,98,80),(110,60,58)]
TK=[(236,238,244),(200,202,214),(162,164,180),(122,124,140),(84,86,102)]
PN=[(170,166,96),(138,136,74),(108,108,58),(78,80,46),(50,52,34)]
BT=[(120,112,122),(86,80,92),(60,54,68),(38,32,46)]
BL=[(150,104,70),(104,68,50),(62,40,36)]
CHR=(150,238,255); CHR2=(224,252,255)
N=(36,50,98);R=(200,52,54);T=(70,150,148);Y=(220,180,60)
OUT=np.array((36,22,40)); LD=np.array((-0.55,-0.6,0.58)); LD=LD/np.linalg.norm(LD)
def rot(p,deg):
    a=math.radians(deg); c,s=math.cos(a),math.sin(a); return (p[0]*c-p[1]*s, p[0]*s+p[1]*c)
class Seg:
    def __init__(s,outline,vols,ramp,dets=(),amb=0.18,bands=(0.82,0.6,0.36)):
        s.o,s.v,s.r,s.d,s.amb,s.bands=outline,vols,ramp,list(dets),amb,bands
class Canvas:
    def __init__(c): c.img=np.zeros((H,W,4),np.uint8); c.own=np.zeros((H,W),np.int16)
    def draw(c,seg,pid,pivot,deg=0,off=(0,0),sy=1.0):
        X=lambda p:(lambda q:(q[0]+pivot[0]+off[0],q[1]+pivot[1]+off[1]))(rot((p[0],p[1]*sy),deg))
        pts=[X(p) for p in seg.o]
        im=Image.new('L',(W*S,H*S),0); ImageDraw.Draw(im).polygon([(x*S,y*S) for x,y in pts],fill=255)
        m=np.array(im.resize((W,H),Image.BOX))>120
        a=math.radians(-deg); ca,sa=math.cos(a),math.sin(a)
        for y,x in zip(*np.nonzero(m)):
            lx,ly=x+0.5-pivot[0]-off[0],y+0.5-pivot[1]-off[1]
            lx,ly=lx*ca-ly*sa, (lx*sa+ly*ca)/sy
            best=None
            for (cx,cy,rx,ry) in seg.v:
                u=(lx-cx)/rx; v=(ly-cy)/ry; r2=u*u+v*v
                if r2<1:
                    z=math.sqrt(1-r2)*min(rx,ry)
                    if best is None or z>best[0]: best=(z,u,v,math.sqrt(1-r2))
            if best is None: lam=0.15
            else:
                _,u,v,w=best; nx,ny=rot((u,v),deg); lam=max(0.0,float(np.dot((nx,ny,w),LD)))
            b=seg.amb+(1-seg.amb)*lam; bd=seg.bands
            i=0 if b>bd[0] else 1 if b>bd[1] else 2 if b>bd[2] else 3
            i=min(i,len(seg.r)-1)
            c.img[y,x,:3]=seg.r[i]; c.img[y,x,3]=255; c.own[y,x]=pid
        for (dx,dy,col) in seg.d:
            px,py=X((dx,dy)); px,py=int(round(px)),int(round(py))
            if 0<=px<W and 0<=py<H and c.own[py,px]==pid: c.img[py,px,:3]=col
    def rows(c,rows,legend,x0,y0,pid):
        for y,r in enumerate(rows):
            for x,ch in enumerate(r):
                if ch in legend and 0<=x0+x<W and 0<=y0+y<H:
                    c.img[y0+y,x0+x,:3]=legend[ch]; c.img[y0+y,x0+x,3]=255; c.own[y0+y,x0+x]=pid
    def finish(c):
        img,own=c.img,c.own; A=img[...,3]>0
        def sh(a,dx,dy):
            b=np.zeros_like(a); H_,W_=a.shape
            b[max(0,dy):H_+min(0,dy),max(0,dx):W_+min(0,dx)]=a[max(0,-dy):H_+min(0,-dy),max(0,-dx):W_+min(0,-dx)]; return b
        out=img.copy()
        # part separations: a pixel whose neighbor above or beside belongs to a part drawn in front gets darkened
        for y in range(1,H-1):
            for x in range(1,W-1):
                if not A[y,x]: continue
                o=own[y,x]
                for dx,dy in ((0,-1),(-1,0),(1,0)):
                    o2=own[y+dy,x+dx]
                    if o2 and o2!=o and c.order.get(o2,0)>c.order.get(o,0) and (o//10)!=(o2//10):
                        out[y,x,:3]=(img[y,x,:3]*0.62).astype(np.uint8); break
        img=out; A=img[...,3]>0
        ys=np.nonzero(A.any(1))[0]; cut=ys.min()+(ys.max()-ys.min())*0.8 if len(ys) else 0
        for y in range(H):
            xs=np.nonzero(A[y])[0]
            if len(xs)==0 or y>=cut: continue
            x=xs.max(); img[y,x,:3]=(img[y,x,:3]*0.5+np.array((150,226,250))*0.5).astype(np.uint8)
            if x-1>=0 and A[y,x-1]: img[y,x-1,:3]=(img[y,x-1,:3]*0.8+np.array((150,226,250))*0.2).astype(np.uint8)
        edge=(sh(A,1,0)|sh(A,-1,0)|sh(A,0,1)|sh(A,0,-1))&~A
        out=img.copy()
        for y,x in zip(*np.nonzero(edge)):
            for dx,dy,f in ((1,0,0.2),(0,1,0.2),(-1,0,0.12),(0,-1,0.12)):
                X_,Y_=x+dx,y+dy
                if 0<=X_<W and 0<=Y_<H and A[Y_,X_]:
                    out[y,x,:3]=(img[Y_,X_,:3]*f+OUT*(1-f)).astype(np.uint8); out[y,x,3]=255; break
        return Image.fromarray(out,'RGBA')
# ---------------- parts, built for the LEFT side (screen left), mirrored for the right
SH_L=(32.0,40.0); EL_L=(28.4,54.8); HIP_L=(42.3,62.0); KN_L=(42.0,75.5)
def rel(pts,o): return [(x-o[0],y-o[1]) for x,y in pts]
def relv(vs,o): return [(cx-o[0],cy-o[1],rx,ry) for cx,cy,rx,ry in vs]
UP_O=rel([(27,36.6),(24.6,38.4),(23.2,41.5),(23.4,45.5),(24.2,50),(25.0,53.6),(24.8,56.2),(32.2,56.2),(31.8,53.4),(32.6,49.5),(33.2,45.5),(33.2,41.2),(31.8,38.2),(29.6,36.6)],SH_L)
UP_V=relv([(29.2,41.0,6.4,5.6),(28.0,48.5,4.6,5.4),(31.0,48.0,3.0,5.0),(28.4,54.6,4.0,2.6)],SH_L)
FO_O=rel([(24.8,54.2),(24.0,58.6),(24.8,61.8),(26,64.4),(31.6,64.4),(32.4,61.5),(32.8,58),(32.3,54.2)],EL_L)
FO_V=relv([(28.6,58.0,4.8,6.2),(28.8,62.5,3.6,3.2)],EL_L)
FIST_C=(28.2-EL_L[0],67.0-EL_L[1])
FI_O=[(FIST_C[0]+dx,FIST_C[1]+dy) for dx,dy in ((-3.8,-3.2),(3.8,-3.2),(4.3,-0.5),(3.6,3.3),(-3.6,3.3),(-4.3,-0.5))]
FI_V=[(FIST_C[0],FIST_C[1],4.6,4.0)]
TH_O=rel([(37.5,61),(48,61),(47,66),(46.2,76.8),(37.8,76.8),(36.5,66)],HIP_L)
TH_V=relv([(42.3,66.5,5.6,6),(42,75.5,4.6,3.6)],HIP_L)
SN_O=rel([(37.9,74.6),(46.2,74.6),(45.5,86.2),(39,86.2)],KN_L)
SN_V=relv([(42,75.5,4.6,3.6),(41.7,81,4.2,5.5)],KN_L)
bx=42.2
BO_O=rel([(bx-4,84.5),(bx+3.5,84.5),(bx+4.2,87),(bx+5.5,88.5),(bx+5.5,90),(bx-4.6,90),(bx-4.6,87)],KN_L)
BO_V=relv([(bx,87,5.5,3.5)],KN_L)
def mir(pts): return [(-x,y) for x,y in pts]
def mirv(vs): return [(-cx,cy,rx,ry) for cx,cy,rx,ry in vs]
def mird(ds): return [(-x,y,c) for x,y,c in ds]
# details (left side, local coords)
def fore_det_L():
    d=[]
    ex=0
    for t in range(0,7): d.append((3.2-t*0.13+0.0,1.2+t*1.2,CHR if t%3 else CHR2))   # outer seam (left side outer = -x)
    d=[(-x,y,c) for x,y,c in d]
    for x in range(-3,4): d.append((x,0.2,CHR))
    art=[".NN.","NRRN","NRrN",".NN.","..T."]
    for yy,row in enumerate(art):
        for xx,ch in enumerate(row):
            if ch!='.': d.append((-2+xx,2.5+yy,{'N':N,'R':R,'r':(150,30,40),'T':T}[ch]))
    return d
def fore_det_R():
    d=[]
    for t in range(0,7): d.append((3.2-t*0.13,1.2+t*1.2,CHR if t%3 else CHR2))
    for x in range(-3,4): d.append((x,0.2,CHR))
    art=["N...N","NN.NN",".NNN.","..N.."]
    for yy,row in enumerate(art):
        for xx,ch in enumerate(row):
            if ch!='.': d.append((-2+xx,2.5+yy,N))
    return d
def up_det(sd):
    d=[(0,7+i,Y if i==0 else N) for i in range(5)]+[(-1,8,N),(1,8,N)]
    return [(x-sd*0.5,y,c) for x,y,c in d]
FIST_D=[(FIST_C[0]+dx,FIST_C[1]+1,SK[3]) for dx in (-2,0,2)]+[(FIST_C[0]+dx,FIST_C[1]-1,SK[2]) for dx in range(-3,4)]
THIGH_D=lambda sd:[(sd*-0.5,-1+i,PN[4]) for i in range(0,6)]+[(sd*3.5+dx,4.5,PN[4]) for dx in range(-2,3)]+[(sd*3.5+dx,10.5,PN[4]) for dx in range(-2,3)]+[(sd*1.5,4.5+i,PN[4]) for i in range(6)]+[(sd*5.5,4.5+i,PN[4]) for i in range(6)]+[(sd*3.5,6,PN[2])]+[(dx,13.5,PN[3]) for dx in (-2,-1,0,1)]+[(-1,12.5,PN[0])]
SHIN_D=[(dx,6.5-dx*0.3,PN[3]) for dx in (-2,-1,0,1)]+[(dx,8.5,PN[3]) for dx in (-1,0,1,2)]
BOOT_D=lambda sd:[(sd*(x-0.0),14.5 if True else 0,(150,140,146)) for x in range(-4,6)]+[(sd*-1,10,BT[0]),(sd*1,10,BT[0]),(0,11,BT[0]),(sd*4,13,BT[0])]
def legs_parts(sd):
    f=(lambda p:p) if sd<0 else mir; fv=(lambda p:p) if sd<0 else mirv
    th=Seg(f(TH_O),fv(TH_V),PN,THIGH_D(-sd if sd>0 else 1) if False else THIGH_D(1 if sd<0 else -1),amb=0.2)
    sn=Seg(f(SN_O),fv(SN_V),PN,SHIN_D,amb=0.2)
    bo=Seg(f(BO_O),fv(BO_V),BT,BOOT_D(1 if sd<0 else -1))
    return th,sn,bo
ARMK=0.84
def _k(pts): return [(x*ARMK,y) for x,y in pts]
def _kv(vs): return [(cx*ARMK,cy,rx*ARMK,ry) for cx,cy,rx,ry in vs]
def _kd(ds): return [(x*ARMK,y,c) for x,y,c in ds]
def arm_parts(sd):
    f0=(lambda p:p) if sd<0 else mir; fv0=(lambda p:p) if sd<0 else mirv
    f=lambda p:f0(_k(p)); fv=lambda v:fv0(_kv(v))
    up=Seg(f(UP_O),fv(UP_V),SK,_kd(up_det(sd)))
    fo=Seg(f(FO_O),fv(FO_V),SK,_kd(fore_det_L() if sd<0 else fore_det_R()))
    FK=1.16; fo_=[(FIST_C[0]+(x-FIST_C[0])*FK,FIST_C[1]+(y-FIST_C[1])*FK) for x,y in FI_O]
    fi=Seg(f0(_k(fo_)),fv0(_kv([(FIST_C[0],FIST_C[1],4.6*FK,4.0*FK)])),SK,_kd(FIST_D if sd<0 else mird(FIST_D)))
    return up,fo,fi
def P(pt,sd): return pt if sd<0 else (96-pt[0],pt[1])
# torso group (absolute coords, drawn with pivot (0,0) and offset)
def tpoly(pts): return pts
TORSO=Seg([(34,37.5),(62,37.5),(63,44),(61,52),(59.5,58),(59,61.5),(37,61.5),(36.5,58),(35,52),(33,44)],
          [(42.5,44,8.5,6.5),(53.5,44,8.5,6.5),(48,52,9,6),(38.5,50,4.5,9),(57.5,50,4.5,9),(48,58,10.5,4)],TK,
          [(44,50,TK[2]),(52,51,TK[2]),(45,55,TK[2]),(51,56,TK[2]),(47,57,TK[3]),(48,57,TK[3]),(49,58,TK[3]),(40,53,TK[2]),(41,54,TK[2])],amb=0.2)
BELT=Seg([(36.5,59),(59.5,59),(59.8,62),(36.2,62)],[(48,60.5,13,2)],BL,[(47,60,(226,228,234)),(48,60,(226,228,234)),(47,61,(170,170,182)),(48,61,(170,170,182)),(46,60,(170,170,182)),(49,60,(120,120,130))])
TRAPS=Seg([(42.5,32),(53.5,32),(55.5,35),(61.5,37),(62.5,39.5),(33.5,39.5),(34.5,37),(40.5,35)],[(41,37.5,7,4.5),(55,37.5,7,4.5),(48,34,5,3)],SK,
          [(41,38,SK[2]),(42,38,SK[2]),(43,38,SK[2]),(53,38,SK[3]),(54,38,SK[3]),(55,38,SK[3]),(48,39,SK[3])])
def scoop_poly():
    pts=[(48+7.5*math.cos(a),40+5.2*math.sin(a)) for a in np.linspace(0,math.pi,24)]
    return [(55.5,36.5)]+pts+[(40.5,36.5)]
SCOOP=Seg(scoop_poly(),[(44,42,5,4),(52,42,5,4)],SK)
STRAPS=[Seg([(sx-2,33.5),(sx+2,33.5),(sx+2.5,41),(sx-2.5,41)],[(sx,37,3,5)],TK) for sx in (39,57)]
NECK=Seg([(43.5,30),(52.5,30),(53.5,36),(42.5,36)],[(48,33,6,5)],SK,[(44,31,SK[0]),(45,33,SK[0]),(52,31,SK[3]),(51,34,SK[3])])
HEAD=[
"......OOOOO.....","....OOPPQQQOO...","...OPPPQQQQRRO..","..OPPPQQQQRRRRO.","..OPQQQQQRRRRRO.",
".OhRRRRhhhRRRRhO","Ohcb.c.bh.bc.chO","Oh.AAABBBBBBC.hO","Oc.AddAABddBC.cO","Od.AWIEBBEIWC.dO",
"Od.ABBBBCBBBC.dO",".OAABBBBCCBBCCO.",".OABUUBBBBUVCCO.",".OAUUMMMMMVVCO..","..OUUUVVVVVVO...",
"...MUUUVVVCM....","....MjjjjjM.....",]
HL={'O':(36,22,40),'P':(104,134,204),'Q':(62,84,148),'R':(36,50,98),'h':(30,26,40),'c':(46,40,56),'b':(70,64,80),'d':(20,16,28),
   'A':SK[0],'B':SK[1],'C':SK[2],'D':SK[3],'U':(200,150,124),'V':(170,118,98),'W':(240,236,230),'I':(70,150,148),'E':(20,16,26)}
HLM=dict(HL); HLM['M']=(126,70,62)
def HEADROWS():
    g=[list(r) for r in HEAD]
    for y,row in ((1,"WWW"),(2,"..W"),(3,".WW"),(4,"..W"),(5,"WWW")):
        for i,ch in enumerate(row):
            if ch=='W': g[y][6+i]='w'
    for y in (1,2,3,4,5): g[y][10]='w'
    rows=[''.join(r) for r in g]; L=dict(HL); L['M']=(126,70,62); L['w']=(232,64,58); L['j']=(110,60,58)
    # last two rows: jaw shadow onto neck (not outline)
    L2=dict(L)
    return rows,L
def pose(p):
    """p: dict with LEAN, BOB, HDX, HDY, arms {sd:(a,e)}, legs {sd:(a,k,lift)}, order"""
    c=Canvas(); lean=p.get('LEAN',0); bob=p.get('BOB',0)
    to=(lean,bob)
    order=p.get('order',['legs','torso','arms','head'])
    pid_order={}
    def legs():
        for sd in (-1,1):
            a,k,lift=p.get('legs',{}).get(sd,(0,0,0))
            th,sn,bo=legs_parts(sd)
            hip=P(HIP_L,sd); hip=(hip[0]+lean*0.3,hip[1]+bob*0.3)
            tdeg=-sd*a
            kn_local=P(KN_L,sd); kv=(kn_local[0]-hip[0]+lean*0.3,kn_local[1]-hip[1]+bob*0.3)
            kv=(P(KN_L,sd)[0]-P(HIP_L,sd)[0],P(KN_L,sd)[1]-P(HIP_L,sd)[1])
            kw=rot(kv,tdeg); knee=(hip[0]+kw[0],hip[1]+kw[1]-lift)
            sdeg=tdeg+sd*k
            base=10+(0 if sd<0 else 5)
            c.draw(th,base,hip,tdeg,sy=1.0 if lift==0 else 1-lift/16)
            c.draw(sn,base+1,knee,sdeg); c.draw(bo,base+2,knee,sdeg)
            for q in (base,base+1,base+2): pid_order[q]=1
    def torso():
        for i,sg in enumerate([TORSO,BELT,TRAPS,SCOOP]+STRAPS+[NECK]):
            c.draw(sg,30+i,(0,0),0,off=to); pid_order[30+i]=2
    def arms(sides=(-1,1)):
        for sd in sides:
            ae=p.get('arms',{}).get(sd,(0,0)); a,e=ae[0],ae[1]; fs=ae[2] if len(ae)>2 else 1.0
            up,fo,fi=arm_parts(sd)
            sh_=P(SH_L,sd); sh_=(sh_[0]+lean,sh_[1]+bob)
            udeg=-sd*a
            ev=(P(EL_L,sd)[0]-P(SH_L,sd)[0],(P(EL_L,sd)[1]-P(SH_L,sd)[1])*fs); ew=rot(ev,udeg); el=(sh_[0]+ew[0],sh_[1]+ew[1])
            fdeg=udeg+sd*e
            base=50+(0 if sd<0 else 5)
            c.draw(up,base,sh_,udeg,sy=fs); c.draw(fo,base+1,el,fdeg); c.draw(fi,base+2,el,fdeg)
            for q in (base,base+1,base+2): pid_order[q]=3+(p.get('front',{}).get(sd,0))
    def head():
        rows,L=HEADROWS(); c.rows(rows,L,40+int(round(lean*1.1+p.get('HDX',0))),17+bob+p.get('HDY',0),70); pid_order[70]=4
    for o in order:
        if o=='legs': legs()
        elif o=='torso': torso()
        elif o=='arms': arms()
        elif o=='armL': arms((-1,))
        elif o=='armR': arms((1,))
        elif o=='head': head()
    for sm in p.get('smear',()):
        kind,sd,frm=sm
        pts=[]
        for i in range(9):
            t=i/8.0
            if kind=='arm':
                a0,e0=frm; a1,e1=p['arms'][sd][:2]; a=a0+(a1-a0)*t; e=e0+(e1-e0)*t
                sh_=P(SH_L,sd); sh_=(sh_[0]+p.get('LEAN',0),sh_[1]+p.get('BOB',0)); ud=-sd*a
                ev=(P(EL_L,sd)[0]-P(SH_L,sd)[0],P(EL_L,sd)[1]-P(SH_L,sd)[1]); ew=rot(ev,ud); el=(sh_[0]+ew[0],sh_[1]+ew[1])
                fc=(FIST_C[0]*ARMK*(-1 if sd>0 else 1),FIST_C[1]); fw=rot(fc,ud+sd*e); pts.append((el[0]+fw[0],el[1]+fw[1],t))
            else:
                a0,k0=frm; a1,k1=p['legs'][sd][:2]; a=a0+(a1-a0)*t; k=k0+(k1-k0)*t
                hp=P(HIP_L,sd); td=-sd*a; kv=(P(KN_L,sd)[0]-P(HIP_L,sd)[0],P(KN_L,sd)[1]-P(HIP_L,sd)[1]); kw=rot(kv,td)
                kn=(hp[0]+kw[0],hp[1]+kw[1]); sdg=td+sd*k; fv=rot((0,13.5),sdg); pts.append((kn[0]+fv[0],kn[1]+fv[1],t))
        cols=[(255,244,226),(214,236,255),(170,206,240)]
        for (x,y,t) in pts[:-1]:
            rr=3 if t>0.5 else 2
            for dy in range(-rr,rr+1):
                for dx in range(-3,4):
                    X_,Y_=int(round(x+dx)),int(round(y+dy))
                    if 0<=X_<W and 0<=Y_<H and c.own[Y_,X_]==0 and ((X_+Y_)%2==0 or t>0.35) and abs(dx)<=rr+1:
                        ci=0 if t>0.7 else (1 if t>0.4 else 2)
                        c.img[Y_,X_,:3]=cols[ci]; c.img[Y_,X_,3]=255; c.own[Y_,X_]=90
        pid_order[90]=0
    c.order=pid_order
    return c.finish()
GUARD_L=(-15,125)
POSES={
 'stand':[{},{'BOB':-1}],
 'walk':[{'legs':{-1:(4,0,0),1:(-3,0,3)},'arms':{-1:(-8,10),1:(10,15)},'LEAN':1},
         {'BOB':-1,'legs':{1:(0,0,1)}},
         {'legs':{-1:(-3,0,3),1:(4,0,0)},'arms':{-1:(10,15),1:(-8,10)},'LEAN':-1},
         {'BOB':-1,'legs':{-1:(0,0,1)}}],
 'punch':[{'arms':{1:(25,120),-1:GUARD_L},'LEAN':-1,'order':['legs','torso','arms','head']},
          {'arms':{1:(62,40),-1:GUARD_L},'LEAN':0,'smear':[('arm',1,(25,120))]},
          {'arms':{1:(80,-8),-1:GUARD_L},'LEAN':-2,'HDX':1,'legs':{1:(6,0,0)},'smear':[('arm',1,(55,50))]},
          {'arms':{1:(55,55),-1:GUARD_L},'LEAN':1}],
 'kick':[{'legs':{1:(40,70,0)},'arms':{1:(-10,120),-1:GUARD_L},'LEAN':-2},
         {'legs':{1:(64,30,0)},'arms':{1:(-12,125),-1:(20,60)},'LEAN':-3,'smear':[('leg',1,(40,70))]},
         {'legs':{1:(82,0,0)},'arms':{1:(-15,130),-1:(30,40)},'LEAN':-4,'HDX':-1,'smear':[('leg',1,(58,30))]},
         {'legs':{1:(30,40,0)},'arms':{1:(-10,120),-1:GUARD_L},'LEAN':-2}],
 'block':[{'arms':{-1:(-38,110,0.4),1:(-38,110,0.4)},'HDY':2,'BOB':1,'order':['legs','torso','head','arms']}],
 'hurt':[{'arms':{-1:(55,20),1:(50,25)},'LEAN':-3,'HDX':-1,'legs':{-1:(6,0,0),1:(8,0,0)}}],
 'limp':[{'arms':{-1:(6,10),1:(6,10)},'legs':{-1:(3,0,0),1:(3,0,0)}}],
}
def rotate_down(img,deg):
    big=Image.new('RGBA',(192,192)); big.alpha_composite(img,(48,48))
    r=big.rotate(deg,resample=Image.NEAREST,center=(96,138)); bb=r.getbbox()
    out=Image.new('RGBA',(96,96))
    if bb:
        cx=(bb[0]+bb[2])//2; x0=cx-48
        x0=min(max(x0,bb[2]-94),bb[0]-2)
        out.alpha_composite(r.crop((x0,bb[3]-91,x0+96,bb[3]+5)),(0,0))
    return out
if __name__=='__main__':
    import json,os,sys
    outd='/tmp/hand/out'; os.makedirs(outd,exist_ok=True)
    frames=[];tags=[]
    for a in ['stand','walk','punch','kick','block']:
        st=len(frames)
        for p in POSES[a]:
            f=pose(p); bb=f.getbbox()
            if bb and bb[2]>=95:
                g=Image.new('RGBA',(96,96)); g.alpha_composite(f.crop((bb[2]-94,0,96,96)),(0,0)); f=g
            frames.append(f)
        tags.append((a,st+1,len(frames)))
    h=pose(POSES['hurt'][0]); l=pose(POSES['limp'][0]); st=len(frames)
    frames+= [rotate_down(h,0),rotate_down(h,-45),rotate_down(l,-90)]; tags.append(('down',st+1,len(frames)))
    sheet=Image.new('RGBA',(96*len(frames),96))
    for i,f in enumerate(frames): sheet.alpha_composite(f,(i*96,0))
    sheet.save(outd+'/dec_sheet.png'); json.dump(tags,open(outd+'/dec_tags.json','w'))
    bg=Image.new('RGBA',sheet.size,(40,40,52,255)); bg.alpha_composite(sheet)
    bg.crop((0,8,96*len(frames),96)).resize((96*len(frames)*2,176),Image.NEAREST).save('/tmp/hand/rig_prev.png')
    print(tags)
