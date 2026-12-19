"""Hand-shaped main cast on Dec's rig. Each character scales Dec's hand-drawn parts by their own proportions."""
import sys, math, json, os, itertools
sys.path.insert(0,'/tmp/hand'); sys.path.insert(0,'/tmp/px')
import numpy as np
from PIL import Image
import rig as R
from rig import Seg, Canvas, rot, rotate_down
from heads import compose, small
CX,FEET=48,90
def X(x,w): return CX+(x-CX)*w
def Yv(y,s): return FEET-(FEET-y)*s
def absS(pts,w,s): return [(X(x,w),Yv(y,s)) for x,y in pts]
def absV(vs,w,s): return [(X(cx,w),Yv(cy,s),rx*w,ry*s) for cx,cy,rx,ry in vs]
def locS(pts,t,s): return [(x*t,y*s) for x,y in pts]
def locV(vs,t,s): return [(cx*t,cy*s,rx*t,ry*s) for cx,cy,rx,ry in vs]
def mir(p): return [(-x,y) for x,y in p]
def mirv(v): return [(-a,b,c,d) for a,b,c,d in v]
def ramp(*c): return list(c)
SKIN={'light':R.SK,'pale':[(255,236,222),(240,208,192),(208,164,152),(160,112,116),(112,72,84)],
      'tan':[(240,196,146),(214,156,108),(170,114,80),(120,74,60),(80,46,44)],
      'brown':[(206,150,106),(166,110,74),(124,78,54),(86,50,42),(58,32,34)]}
CLOTH={'tank':R.TK,'olive':R.PN,'black':[(96,92,112),(70,66,86),(50,46,64),(34,30,46),(22,18,30)],
 'jacket':[(116,114,136),(86,84,104),(62,60,80),(44,42,58),(28,26,40)],'tan':[(204,180,128),(166,140,94),(126,104,68),(90,72,50),(60,48,36)],
 'leather':[(160,108,82),(122,78,58),(90,54,42),(62,36,32),(40,24,24)],'denim':[(120,132,166),(88,98,130),(64,70,98),(44,48,70),(30,32,48)],
 'navy':[(96,120,180),(66,86,142),(44,58,104),(28,36,72),(18,22,46)],'vest':[(150,150,108),(118,118,80),(86,86,58),(60,58,44),(40,38,30)],
 'boot':R.BT,'belt':R.BL}
HAIRP={'black':[(74,68,86),(48,42,58),(32,28,42),(20,16,28)],'brown':[(150,104,70),(112,74,48),(80,52,36),(54,34,28)],
 'red':[(250,96,60),(214,60,40),(160,40,32),(108,28,26)],'purple':[(150,96,180),(110,66,140),(78,46,104),(52,30,72)]}
class Char:
    def __init__(c,name,H,ws,wt,arm,leg,skin,top,sleeves,pants,hair,style,face='normal',hx=(),extras=()):
        c.__dict__.update(locals()); del c.__dict__['c']
        c.s=H/72.0
        c.S=SKIN[skin]; c.T=CLOTH[top]; c.P=CLOTH[pants]; c.B=CLOTH['boot']
        c.Hr=HAIRP[hair]
    # pivots
    def sh(c,sd): x,y=R.SH_L; return (X(x if sd<0 else 96-x,c.ws),Yv(y,c.s))
    def hip(c,sd): x,y=R.HIP_L; return (X(x if sd<0 else 96-x,c.leg),Yv(y,c.s))
    def elv(c,sd): # elbow offset from shoulder (local, unrotated)
        return ((R.EL_L[0]-R.SH_L[0])*c.arm*(-1 if sd>0 else 1),(R.EL_L[1]-R.SH_L[1])*c.s)
    def knv(c,sd):
        return ((R.KN_L[0]-R.HIP_L[0])*c.leg*(-1 if sd>0 else 1),(R.KN_L[1]-R.HIP_L[1])*c.s)
    def arm_parts(c,sd):
        f=(lambda p:p) if sd<0 else mir; fv=(lambda v:v) if sd<0 else mirv
        m=c.T if c.sleeves else c.S
        t=c.arm*(1.12 if c.sleeves else 1.0)
        dU,dF=[],[]
        if c.sleeves:
            # elbow crease, cuff, seam
            dU=[(0,13*c.s,m[3]),(-1,12.5*c.s,m[3]),(1*(-1 if sd>0 else 1),6*c.s,m[2])]
            dF=[(x,8.8*c.s,m[3]) for x in (-2,-1,0,1,2)]+[(-1*( -1 if sd>0 else 1),2*c.s,m[3])]
        if c.sleeves:
            UV=[(-0.4,1.5,4.8,5.0),(-0.8,9.5,4.4,10.0)]; FV=[(0.4,4.5,4.4,8.5)]
            up=Seg(f(locS(R.UP_O,t,c.s)),fv(locV(UV,t,c.s)),m,dU,amb=0.24,bands=(0.86,0.58,0.3))
            fo=Seg(f(locS(R.FO_O,t,c.s)),fv(locV(FV,t,c.s)),m,dF,amb=0.24,bands=(0.86,0.58,0.3))
        else:
            up=Seg(f(locS(R.UP_O,t,c.s)),fv(locV(R.UP_V,t,c.s)),m,dU)
            fo=Seg(f(locS(R.FO_O,t,c.s)),fv(locV(R.FO_V,t,c.s)),m,dF)
        fc=(R.FIST_C[0]*c.arm,R.FIST_C[1]*c.s)
        fo_pts=[(fc[0]+dx*c.arm*1.4,fc[1]+dy*c.arm*1.4) for dx,dy in ((-3.8,-3.2),(3.8,-3.2),(4.3,-0.5),(3.6,3.3),(-3.6,3.3),(-4.3,-0.5))]
        fd=[(fc[0]+dx,fc[1]+1,c.S[3]) for dx in (-1,1)]
        fi=Seg(f(fo_pts),fv([(fc[0],fc[1],4.6*c.arm*1.4,4.0*c.arm*1.4)]),c.S,fd if sd<0 else [(-a,b,cc) for a,b,cc in fd])
        return up,fo,fi
    def leg_parts(c,sd):
        f=(lambda p:p) if sd<0 else mir; fv=(lambda v:v) if sd<0 else mirv
        w=c.leg; s=c.s; P=c.P
        dT=[(-0.5*w*(-1 if sd>0 else 1)*0,0,P[4])]+[(x*w,13.5*s,P[3]) for x in (-2,-1,0,1)]+[(-1,12.5*s,P[0])]
        th=Seg(f(locS(R.TH_O,w,s)),fv(locV([(0,7,5.2,9),(-0.3,13.5,4.6,3.6)],w,s)),P,dT,amb=0.22,bands=(0.86,0.58,0.3))
        dS=[(x*w,6.5*s,P[3]) for x in (-2,-1,0,1)]+[(x*w,8.5*s,P[3]) for x in (-1,0,1,2)]
        sn=Seg(f(locS(R.SN_O,w,s)),fv(locV(R.SN_V,w,s)),P,dS,amb=0.2)
        bo_o=[(x*w*1.18,y*s+(1-s)*0) for x,y in R.BO_O]; 
        bo=Seg(f(bo_o),fv(locV(R.BO_V,w,s)),c.B,[((x*w if sd<0 else -x*w),R.BO_O[-1][1]*s-0.5,(150,140,146)) for x in range(-4,6)])
        return th,sn,bo
    def torso_parts(c):
        w,s=c.wt,c.s; T=c.T
        parts=[]
        vols=[(42.5,44,8.5,6.5),(53.5,44,8.5,6.5),(48,52,9,6),(38.5,50,4.5,9),(57.5,50,4.5,9),(48,58,10.5,4)] if c.top=='tank' else [(48,47,16,13),(48,57,13,6)]
        tor=Seg(absS([(34,37.5),(62,37.5),(63,44),(61,52),(59.5,58),(59,61.5),(37,61.5),(36.5,58),(35,52),(33,44)],w,s),
                absV(vols,w,s),T,[],amb=0.22 if c.top=='tank' else 0.26,bands=(0.82,0.6,0.36) if c.top=='tank' else (0.9,0.6,0.3))
        parts.append(tor)
        if 'vest' in c.extras:
            for sd in (-1,1):
                pts=[(36,38),(46,38),(45.5,61),(37,61),(35.5,52)]
                if sd>0: pts=[(96-x,y) for x,y in pts]
                parts.append(Seg(absS(pts,w,s),absV([(41 if sd<0 else 55,48,6,12)],w,s),CLOTH['vest'],[]))
        belt=Seg(absS([(36.5,59),(59.5,59),(59.8,62),(36.2,62)],w,s),absV([(48,60.5,13,2)],w,s),CLOTH['belt'],[(48,Yv(60,s),(226,228,234)),(47,Yv(60,s),(170,170,182))])
        parts.append(belt)
        if c.top=='tank':
            parts.append(Seg(absS([(42,32),(54,32),(56,35),(63,37),(64,39.5),(32,39.5),(33,37),(40,35)],w,s),absV([(41,37.5,8,4.5),(55,37.5,8,4.5),(48,34,5,3)],w,s),c.S,[(41,Yv(38,s),c.S[2]),(42,Yv(38,s),c.S[2]),(54,Yv(38,s),c.S[3]),(48,Yv(39,s),c.S[3])]))
            pts=[(48+7.5*math.cos(a),40+5.2*math.sin(a)) for a in np.linspace(0,math.pi,24)]
            parts.append(Seg(absS([(55.5,36.5)]+pts+[(40.5,36.5)],w,s),absV([(44,42,5,4),(52,42,5,4)],w,s),c.S))
            for sx in (39,57): parts.append(Seg(absS([(sx-2,33.5),(sx+2,33.5),(sx+2.5,41),(sx-2.5,41)],w,s),absV([(sx,37,3,5)],w,s),T))
        else:
            # jacket shoulders/collar + zip
            parts.append(Seg(absS([(42,33),(54,33),(57,35.5),(63,37.5),(63.5,40),(32.5,40),(33,37.5),(39,35.5)],w,s),absV([(48,40,17,7)],w,s),T,[],amb=0.26,bands=(0.9,0.6,0.3)))
            zx=CX
            z=[(zx,y,T[3]) for y in range(int(Yv(40,s)),int(Yv(59,s)))]+[(zx+1,int(Yv(41,s)),(200,206,214))]
            col=[(zx-2,int(Yv(37,s)),T[4]),(zx-1,int(Yv(38,s)),T[4]),(zx+1,int(Yv(38,s)),T[4]),(zx+2,int(Yv(37,s)),T[4])]
            parts[0].d+=z+[(int(X(41,w)),int(Yv(50,s)),T[2]),(int(X(55,w)),int(Yv(51,s)),T[3]),(int(X(44,w)),int(Yv(56,s)),T[2])]
            parts.append(Seg([(CX-3*w,Yv(36,s)),(CX+3*w,Yv(36,s)),(CX+1.5,Yv(40,s)),(CX-1.5,Yv(40,s))],[(CX,Yv(37,s),3,2)],c.S,[]))
            parts[-2].d+=col
        neck=Seg([(CX-4.5*w,Yv(30,s)),(CX+4.5*w,Yv(30,s)),(CX+5.5*w,Yv(36,s)),(CX-5.5*w,Yv(36,s))],[(CX,Yv(33,s),6*w,5*s)],c.S,[])
        parts.append(neck)
        return parts
    def head_rows(c):
        if c.name=='dec':
            rows=[r for r in R.HEAD]; L=dict(R.HL); L['M']=(126,70,62)
            # 31 stencil on the cap
            g=[list(r) for r in rows]; W_='w'
            for y,row in ((1,"WWW"),(2,"..W"),(3,".WW"),(4,"..W"),(5,"WWW")):
                for i,ch in enumerate(row):
                    if ch=='W': g[y][6+i]='w'
            for y in (2,3,4,5): g[y][11]='w'
            g[2][10]='w'
            rows=[''.join(r) for r in g]; L['w']=(214,218,228)
            return rows,L,(40,17)
        rows=compose(c.face,c.style,c.hx)
        if c.H<=60: rows=small(rows)
        S,Hr=c.S,c.Hr
        L={'O':(36,22,40),'A':S[0],'B':S[1],'C':S[2],'D':S[3],'M':tuple(int(v*0.82) for v in S[3]),'a':Hr[0],'b':Hr[1],'c':Hr[2],'d':Hr[3],
           'E':(24,16,26),'I':(90,70,60),'U':tuple((a*2+b)//3 for a,b in zip(S[1],Hr[2])),'V':tuple((a*2+b)//3 for a,b in zip(S[2],Hr[3])),
           'k':(30,26,38),'K':(18,14,24),'g':(20,96,120),'G':(120,236,248),'P':(60,60,70),'Q':(40,40,52),'R':(28,28,38)}
        hw=len(rows[0]); ny=Yv(30,c.s)
        return rows,L,(CX-hw//2,int(round(ny))-len(rows)+2)
def solve(ch,sd,target,fs=1.0,arange=range(-40,121,4),erange=range(-180,181,6)):
    best=None
    for a in arange:
        for e in erange:
            sh=ch.sh(sd); ud=-sd*a; ev=ch.elv(sd); ev=(ev[0],ev[1]*fs); ew=rot(ev,ud); el=(sh[0]+ew[0],sh[1]+ew[1])
            fc=(R.FIST_C[0]*ch.arm*(-1 if sd>0 else 1),R.FIST_C[1]*ch.s); fw=rot(fc,ud+sd*e); fp=(el[0]+fw[0],el[1]+fw[1])
            d=(fp[0]-target[0])**2+(fp[1]-target[1])**2
            if best is None or d<best[0]: best=(d,a,e,fp)
    return best
PISTOL=["kkkkkk.","kggggkk","kkk....","kk....."]
RIFLE=["..........kk......","kkkkkkkkkkkkkkkkkkk","kgggggggggggggggkk.","kkkkk.kk..........","kk...............","k................."]
def pose(ch,p):
    c=Canvas(); lean=p.get('LEAN',0); bob=p.get('BOB',0); pid={}
    order=p.get('order',['crutchB','legs','torso','crutch','arms','head','gun'])
    fists={}
    def legs():
        for sd in (-1,1):
            a,k,lift=p.get('legs',{}).get(sd,(0,0,0))
            th,sn,bo=ch.leg_parts(sd); hp=ch.hip(sd); hp=(hp[0]+lean*0.3,hp[1]+bob*0.3)
            td=-sd*a; kw=rot(ch.knv(sd),td); kn=(hp[0]+kw[0],hp[1]+kw[1]-lift); sdg=td+sd*k
            b=10+(0 if sd<0 else 5)
            c.draw(th,b,hp,td,sy=1.0 if lift==0 else 1-lift/16)
            if sd<0 and 'stumpL' in ch.extras:
                st=Seg([(x,y*0.32) for x,y in sn.o],sn.v,ch.P,[])
                c.draw(st,b+1,kn,sdg)
            else:
                c.draw(sn,b+1,kn,sdg); c.draw(bo,b+2,kn,sdg)
            for q in (b,b+1,b+2): pid[q]=1
    def torso():
        for i,sg in enumerate(ch.torso_parts()): c.draw(sg,30+i,(0,0),0,off=(lean,bob)); pid[30+i]=2
    def crutch(back=False):
        if 'crutches' not in ch.extras: return
        for sd in (-1,1):
            sx=ch.sh(sd)[0]+sd*3.5+lean; top=ch.sh(sd)[1]+bob+6
            col=[(150,156,170),(110,114,130),(76,78,94)]
            for y in range(int(top),FEET+1):
                for dx,cl in ((-1,col[2]),(0,col[0]),(1,col[1])):
                    x=int(round(sx))+dx
                    if 0<=x<96: c.img[y,x,:3]=cl; c.img[y,x,3]=255; c.own[y,x]=40+sd
            for dx in range(-3,4):
                x=int(round(sx))+dx; c.img[int(top),x,:3]=(60,60,72); c.img[int(top),x,3]=255; c.own[int(top),x]=40+sd
            pid[40+sd]=2
    def arms():
        for sd in (-1,1):
            ae=p.get('arms',{}).get(sd,(4,4)); a,e=ae[0],ae[1]; fs=ae[2] if len(ae)>2 else 1.0
            up,fo,fi=ch.arm_parts(sd); sh=ch.sh(sd); sh=(sh[0]+lean,sh[1]+bob)
            ud=-sd*a; ev=ch.elv(sd); ev=(ev[0],ev[1]*fs); ew=rot(ev,ud); el=(sh[0]+ew[0],sh[1]+ew[1]); fd=ud+sd*e
            b=50+(0 if sd<0 else 5)
            c.draw(up,b,sh,ud,sy=fs); c.draw(fo,b+1,el,fd); c.draw(fi,b+2,el,fd)
            fc=(R.FIST_C[0]*ch.arm*(-1 if sd>0 else 1),R.FIST_C[1]*ch.s); fw=rot(fc,fd); fists[sd]=(el[0]+fw[0],el[1]+fw[1])
            for q in (b,b+1,b+2): pid[q]=3
    def head():
        rows,L,(x0,y0)=ch.head_rows()
        c.rows(rows,L,x0+int(round(lean*1.1+p.get('HDX',0))),y0+bob+p.get('HDY',0),70); pid[70]=4
    def gun():
        g=p.get('gun')
        if not g or 1 not in fists: return
        fx,fy=fists[1]; leg={'k':(40,40,52),'g':(96,96,110)}
        rows=RIFLE if g=='rifle' else PISTOL
        x0=int(round(fx))+(-8 if g=='rifle' else 1); y0=int(round(fy))-2
        c.rows(rows,leg,x0,y0,80); pid[80]=5
        if p.get('flash'):
            fxp=x0+len(rows[1])
            for dx,dy,cl in ((0,0,(255,250,200)),(1,0,(255,220,120)),(2,0,(255,170,70)),(1,-1,(255,200,80)),(1,1,(255,200,80)),(3,0,(250,130,60))):
                if 0<=fxp+dx<96: c.img[y0+1+dy,fxp+dx,:3]=cl; c.img[y0+1+dy,fxp+dx,3]=255; c.own[y0+1+dy,fxp+dx]=81
            pid[81]=5
    for o in order:
        {'legs':legs,'torso':torso,'arms':arms,'head':head,'gun':gun,'crutch':crutch,'crutchB':lambda:None}[o]()
    if 'deck' in ch.extras and 1 in fists and not p.get('gun'):
        fx,fy=fists[1]
        for dx in range(0,5):
            for dy in (0,1):
                x,y=int(fx)+dx-1,int(fy)+3+dy
                if 0<=x<96: c.img[y,x,:3]=(64,216,232) if dy==0 else (30,150,176); c.img[y,x,3]=255; c.own[y,x]=82
    if 'stetho' in ch.extras:
        s=ch.s
        for t in range(9):
            x=int(round(CX-3+ t*0.75)); y=int(round(Yv(38,s)+abs(t-4)*0.9))
            if c.own[y,x] in (30,31,32,33,34): c.img[y,x,:3]=(200,210,220)
    if 'bag' in ch.extras:
        bx,by=int(X(60,ch.wt))+1,int(Yv(56,ch.s))
        for y in range(by,by+7):
            for x in range(bx,bx+6):
                c.img[y,x,:3]=(200,52,54) if (x-bx)<4 else (150,30,40); c.img[y,x,3]=255; c.own[y,x]=83
        c.img[by+3,bx+2,:3]=(240,236,230); c.img[by+2,bx+2,:3]=(240,236,230); c.img[by+3,bx+1,:3]=(240,236,230); c.img[by+3,bx+3,:3]=(240,236,230)
        pid[83]=2
    c.order=pid
    return c.finish()
