"""Main cast with their own builds. Every body is generated from per-person measurements (half-widths in px)."""
import sys, math
sys.path.insert(0,'/tmp/hand'); sys.path.insert(0,'/tmp/px')
import numpy as np
from PIL import Image
import rig as R
from rig import Seg, Canvas, rot, rotate_down
from heads import compose, small
from hcast import SKIN, CLOTH, HAIRP, CX, FEET, Yv
def ell_pts(cx,cy,rx,ry,a0,a1,n=10): return [(cx+rx*math.cos(a),cy+ry*math.sin(a)) for a in np.linspace(a0,a1,n)]
class Body:
    def __init__(b,name,H,prof,skin,top,sleeves,pants,hair,style,face='normal',hx=(),extras=(),post=None):
        b.__dict__.update(locals()); del b.__dict__['b']
        b.s=H/72.0; b.S=SKIN[skin]; b.T=CLOTH[top]; b.P=CLOTH[pants]; b.B=CLOTH['boot']; b.Hr=HAIRP[hair]
        p=prof; s=b.s
        b.Lu=14.6*s*p.get('armlen',1); b.Lf=9.2*s*p.get('armlen',1); b.fr=p['wr']*1.25+0.7
        b.Lt=13.6*s*p.get('leglen',1); b.Ls=10.8*s*p.get('leglen',1)
        b.post=post or {}
    def Y(b,y): return Yv(y,b.s)
    def sh(b,sd): p=b.prof; return (CX+sd*(p['sh']-p['ua']*0.6),b.Y(39.2)+p.get('slump',0))
    def hip(b,sd): p=b.prof; return (CX+sd*(p['hp']-p['th']*0.95),b.Y(62))
    def elv(b,sd): return (0,b.Lu)
    def fistv(b,sd): return (0,b.Lf+b.fr*0.7)
    def knv(b,sd): return (0,b.Lt)
    def arm_parts(b,sd):
        p=b.prof; m=b.T if b.sleeves else b.S; ua,el,wr=p['ua'],p['el'],p['wr']
        cap=ell_pts(0,0,ua,ua*0.9,math.pi,2*math.pi,8)
        up_o=cap+[(ua*0.98,b.Lu*0.4),(el,b.Lu),(-el,b.Lu),(-ua*0.98,b.Lu*0.4)]
        up_v=[(0,b.Lu*0.35,ua*1.05,b.Lu*0.8)]
        fo_o=[(-el,-1),(el,-1),(el*1.02,b.Lf*0.35),(wr,b.Lf),(-wr,b.Lf),(-el*1.02,b.Lf*0.35)]
        fo_v=[(0,b.Lf*0.45,el*1.1,b.Lf*0.8)]
        dU=[(0,b.Lu-1,m[3]),(sd*0.0-1,b.Lu-1.5,m[3])] if b.sleeves else []
        dF=[(x,b.Lf-1.5,m[3]) for x in np.arange(-wr+0.5,wr,1)] if b.sleeves else []
        kw=dict(amb=0.26,bands=(0.9,0.6,0.3)) if b.sleeves else {}
        up=Seg(up_o,up_v,m,dU,**kw); fo=Seg(fo_o,fo_v,m,dF,**kw)
        fr=b.fr; fc=(0,b.Lf+fr*0.7)
        fi=Seg(ell_pts(fc[0],fc[1],fr,fr*0.9,0,2*math.pi,12),[(fc[0],fc[1],fr*1.15,fr)],b.S,[(-1,fc[1]-fr*0.3,b.S[3]),(1,fc[1]-fr*0.3,b.S[3])])
        return up,fo,fi
    def leg_parts(b,sd):
        p=b.prof; th,kn,an=p['th'],p['kn'],p['an']; P=b.P
        th_o=[(-th,-1),(th,-1),(th*0.98,b.Lt*0.35),(kn,b.Lt+0.6),(-kn,b.Lt+0.6),(-th*1.02,b.Lt*0.35)]
        sn_o=[(-kn,-0.6),(kn,-0.6),(kn*1.02,b.Ls*0.3),(an,b.Ls),(-an,b.Ls),(-kn*1.04,b.Ls*0.3)]
        kwc=dict(amb=0.24,bands=(0.88,0.58,0.3))
        tseg=Seg(th_o,[(0,b.Lt*0.45,th*1.1,b.Lt*0.8)],P,[(x,b.Lt,P[3]) for x in (-1,0,1)]+[(-1,b.Lt-1,P[0])],**kwc)
        sseg=Seg(sn_o,[(0,b.Ls*0.45,kn*1.1,b.Ls*0.8)],P,[(x,b.Ls*0.5,P[3]) for x in (-1,0)],**kwc)
        bh=FEET-(b.Y(62)+b.Lt+b.Ls)
        toe=sd*1.0
        bo=[(-an-0.8,b.Ls-0.5),(an+0.8,b.Ls-0.5),(an+1.4+max(0,toe)*1.6,b.Ls+bh*0.6),(an+1.6+max(0,toe)*2.2,b.Ls+bh+0.5),(-an-1.6-max(0,-toe)*2.2,b.Ls+bh+0.5),(-an-1.4-max(0,-toe)*1.6,b.Ls+bh*0.6)]
        bseg=Seg(bo,[(0,b.Ls+bh*0.5,an*1.6,bh)],b.B,[(x,b.Ls+bh,(150,140,146)) for x in np.arange(-an-1,an+2,1)])
        return tseg,sseg,bseg
    def torso_parts(b):
        p=b.prof; Y=b.Y; T=b.T; sl=p.get('slump',0)
        ys,yc,yw,yh=Y(37.5)+sl,Y(44)+sl*0.6,Y(54),Y(61.8)
        sh,ch,wa,hp=p['sh'],p['ch'],p['wa'],p['hp']
        pts=[(CX-sh+1.5,ys),(CX+sh-1.5,ys),(CX+sh,ys+2),(CX+ch,yc),(CX+wa,yw),(CX+hp,yh),(CX-hp,yh),(CX-wa,yw),(CX-ch,yc),(CX-sh,ys+2)]
        vols=[(CX,(ys+yh)/2,max(sh,hp)*1.15,(yh-ys)*0.62)]
        if p.get('belly'): vols.append((CX,yw+1,wa*0.95,(yh-yc)*0.5))
        tor=Seg(pts,vols,T,[],amb=0.26,bands=(0.9,0.6,0.3))
        parts=[tor]
        d=[(CX,y,T[3]) for y in range(int(ys+3),int(yh-2))]+[(CX+1,int(ys+4),(200,206,214))]
        if p.get('belly'): d=[(x,int(yw+3),T[3]) for x in range(int(CX-wa+3),int(CX+wa-2))]+[(CX,y,T[3]) for y in range(int(ys+3),int(yw))]
        tor.d+=d+[(CX-int(ch*0.55),int(yc+4),T[2]),(CX+int(ch*0.5),int(yc+5),T[3])]
        if 'vest' in b.extras:
            for sd in (-1,1):
                vp=[(CX+sd*2,ys+1),(CX+sd*(sh-1.5),ys+1),(CX+sd*ch,yc),(CX+sd*wa,yw),(CX+sd*hp,yh-1),(CX+sd*2,yh-1)]
                parts.append(Seg(vp,[(CX+sd*ch*0.5,(ys+yh)/2,ch*0.7,(yh-ys)*0.6)],CLOTH['vest'],[],amb=0.26,bands=(0.9,0.6,0.3)))
        if 'tacvest' in b.extras:
            vp=[(CX-ch+1,yc-1),(CX+ch-1,yc-1),(CX+wa-0.5,yw),(CX+wa-0.5,yh-2),(CX-wa+0.5,yh-2),(CX-wa+0.5,yw)]
            V=[(84,86,64),(66,68,50),(50,52,38),(36,36,28)]
            seg=Seg(vp,[(CX,(yc+yh)/2,ch,(yh-yc)*0.7)],V,[],amb=0.26,bands=(0.9,0.6,0.3))
            for i,x in enumerate(range(int(CX-wa+2),int(CX+wa-1),4)):
                for yy in range(int(yw-1),int(yw+3)): seg.d.append((x,yy,V[3])); seg.d.append((x+2,yy,V[3]))
                for xx in range(x,x+3): seg.d.append((xx,int(yw-1),V[0]))
            seg.d+=[(x,y,(90,92,100)) for (x,y) in [(int(CX-ch+3),int(yc+2)),(int(CX-ch+3),int(yc+3))]]
            parts.append(seg)
        bw=hp+0.3
        parts.append(Seg([(CX-bw,yh-2.2),(CX+bw,yh-2.2),(CX+bw,yh+0.6),(CX-bw,yh+0.6)],[(CX,yh-1,bw,2)],CLOTH['belt'],[(CX,int(yh-1),(226,228,234)),(CX-1,int(yh-1),(170,170,182))]))
        # collar / neck
        nw=p.get('neck',3.2)
        parts.append(Seg([(CX-nw-2.5,ys-0.5),(CX+nw+2.5,ys-0.5),(CX+1.5,ys+3.5),(CX-1.5,ys+3.5)],[(CX,ys+1,nw+2,3)],T,[(CX-2,int(ys),T[4]),(CX+2,int(ys),T[4])],amb=0.26,bands=(0.9,0.6,0.3)))
        parts.append(Seg([(CX-nw,Y(30)+sl),(CX+nw,Y(30)+sl),(CX+nw+0.6,ys+1),(CX-nw-0.6,ys+1)],[(CX,(Y(30)+ys)/2,nw+1.5,4)],b.S,[]))
        parts.append(Seg([(CX-1.6,ys+0.5),(CX+1.6,ys+0.5),(CX,ys+3.2)],[(CX,ys+1.5,2,2)],b.S,[]))
        return parts
    def head_rows(b):
        rows=compose(b.face,b.style,b.hx)
        if b.H<=60: rows=small(rows)
        S,Hr=b.S,b.Hr
        L={'O':(36,22,40),'A':S[0],'B':S[1],'C':S[2],'D':S[3],'M':tuple(int(v*0.82) for v in S[3]),'a':Hr[0],'b':Hr[1],'c':Hr[2],'d':Hr[3],
           'E':(24,16,26),'I':(90,70,60),'U':tuple((x*2+y)//3 for x,y in zip(S[1],Hr[2])),'V':tuple((x*2+y)//3 for x,y in zip(S[2],Hr[3])),
           'k':(30,26,38),'K':(18,14,24),'g':(20,96,120),'G':(120,236,248),'P':(60,60,70),'Q':(40,40,52),'R':(28,28,38)}
        hw=len(rows[0]); ny=b.Y(30)+b.prof.get('slump',0)+b.prof.get('headdrop',0)
        return rows,L,(CX-hw//2+b.prof.get('headx',0),int(round(ny))-len(rows)+2)
def solve(ch,sd,target,arange=range(-40,121,4),erange=range(-180,181,6)):
    best=None
    for a in arange:
        for e in erange:
            sh=ch.sh(sd); ud=-sd*a; ew=rot(ch.elv(sd),ud); el=(sh[0]+ew[0],sh[1]+ew[1]); fw=rot(ch.fistv(sd),ud+sd*e); fp=(el[0]+fw[0],el[1]+fw[1])
            d=(fp[0]-target[0])**2+(fp[1]-target[1])**2
            if best is None or d<best[0]: best=(d,a,e,fp)
    return best
PISTOL=["kkkkkk.","kggggkk","kkk....","kk....."]
RIFLE=["..........kk......","kkkkkkkkkkkkkkkkkkk","kgggggggggggggggkk.","kkkkk.kk..........","kk...............","k................."]
def pose(ch,p):
    c=Canvas(); lean=p.get('LEAN',0); bob=p.get('BOB',0); pid={}; fists={}
    order=p.get('order',['legs','torso','crutch','arms','head','gun'])
    def legs():
        for sd in (-1,1):
            a,k,lift=p.get('legs',{}).get(sd,(0,0,0)); th,sn,bo=ch.leg_parts(sd); hp=ch.hip(sd); hp=(hp[0]+lean*0.3,hp[1]+bob*0.3)
            td=-sd*(a+ch.prof.get('stance',0)); kw=rot(ch.knv(sd),td); kn=(hp[0]+kw[0],hp[1]+kw[1]-lift); sdg=td+sd*k-sd*ch.prof.get('stance',0)
            q=10+(0 if sd<0 else 5)
            c.draw(th,q,hp,td,sy=1.0 if lift==0 else 1-lift/16)
            if sd<0 and 'stumpL' in ch.extras: c.draw(Seg([(x,y*0.32) for x,y in sn.o],sn.v,ch.P,[]),q+1,kn,sdg)
            else: c.draw(sn,q+1,kn,sdg); c.draw(bo,q+2,kn,sdg)
            for r_ in (q,q+1,q+2): pid[r_]=1
    def torso():
        for i,sg in enumerate(ch.torso_parts()): c.draw(sg,30+i,(0,0),0,off=(lean,bob)); pid[30+i]=2
    def crutch():
        if 'crutches' not in ch.extras: return
        for sd in (-1,1):
            sx=ch.sh(sd)[0]+sd*(ch.prof['ua']+2.5)+lean; top=ch.sh(sd)[1]+bob+4
            col=[(150,156,170),(110,114,130),(76,78,94)]
            for y in range(int(top),FEET+1):
                for dx,cl in ((-1,col[2]),(0,col[0]),(1,col[1])):
                    x=int(round(sx))+dx; c.img[y,x,:3]=cl; c.img[y,x,3]=255; c.own[y,x]=40+sd
            for dx in range(-2,3): x=int(round(sx))+dx; c.img[int(top),x,:3]=(60,60,72); c.img[int(top),x,3]=255; c.own[int(top),x]=40+sd
            pid[40+sd]=2
    def arms():
        for sd in (-1,1):
            ae=p.get('arms',{}).get(sd,(4+ch.prof.get('armout',0),6)); a,e=ae[0],ae[1]
            up,fo,fi=ch.arm_parts(sd); sh=ch.sh(sd); sh=(sh[0]+lean,sh[1]+bob)
            ud=-sd*a; ew=rot(ch.elv(sd),ud); el=(sh[0]+ew[0],sh[1]+ew[1]); fd=ud+sd*e
            q=50+(0 if sd<0 else 5)
            c.draw(up,q,sh,ud); c.draw(fo,q+1,el,fd); c.draw(fi,q+2,el,fd)
            fw=rot(ch.fistv(sd),fd); fists[sd]=(el[0]+fw[0],el[1]+fw[1])
            for r_ in (q,q+1,q+2): pid[r_]=3
    def head():
        rows,L,(x0,y0)=ch.head_rows(); c.rows(rows,L,x0+int(round(lean*1.1+p.get('HDX',0))),y0+bob+p.get('HDY',0),70); pid[70]=4
    def gun():
        g=p.get('gun')
        if not g or 1 not in fists: return
        fx,fy=fists[1]; rows=RIFLE if g=='rifle' else PISTOL
        x0=int(round(fx))+(-8 if g=='rifle' else 0); y0=int(round(fy))-2
        c.rows(rows,{'k':(40,40,52),'g':(96,96,110)},x0,y0,80); pid[80]=5
        if p.get('flash'):
            fxp=x0+len(rows[1])
            for dx,dy,cl in ((0,0,(255,250,200)),(1,0,(255,220,120)),(2,0,(255,170,70)),(1,-1,(255,200,80)),(1,1,(255,200,80)),(3,0,(250,130,60))):
                if 0<=fxp+dx<96: c.img[y0+1+dy,fxp+dx,:3]=cl; c.img[y0+1+dy,fxp+dx,3]=255; c.own[y0+1+dy,fxp+dx]=81
            pid[81]=5
    for o in order: {'legs':legs,'torso':torso,'arms':arms,'head':head,'gun':gun,'crutch':crutch}[o]()
    if 'deck' in ch.extras and 1 in fists and not p.get('gun'):
        fx,fy=fists[1]
        for dx in range(0,5):
            for dy in (0,1):
                x,y=int(fx)+dx-2,int(fy)+2+dy; c.img[y,x,:3]=(64,216,232) if dy==0 else (30,150,176); c.img[y,x,3]=255; c.own[y,x]=82
    if 'stetho' in ch.extras:
        ys=ch.Y(37.5)+ch.prof.get('slump',0)
        for t in range(9):
            x=int(round(CX-3+t*0.75)); y=int(round(ys+2+abs(t-4)*0.9))
            if 30<=c.own[y,x]<50: c.img[y,x,:3]=(200,210,220)
        for y in range(int(ys+6),int(ys+9)): c.img[y,CX-3,:3]=(200,210,220)
        c.img[int(ys+9),CX-3,:3]=(150,160,170)
    if 'bag' in ch.extras:
        bx,by=int(CX+ch.prof['hp'])+1,int(ch.Y(56))
        for y in range(by,by+7):
            for x in range(bx,bx+6): c.img[y,x,:3]=(200,52,54) if (x-bx)<4 else (150,30,40); c.img[y,x,3]=255; c.own[y,x]=83
        for (dx,dy) in ((2,2),(2,3),(1,3),(3,3),(2,4)): c.img[by+dy,bx+dx,:3]=(240,236,230)
        for y in range(int(ch.Y(40)),by): 
            x=int(CX+ch.prof['hp']-((by-y)*0.45)); 
            if 0<=x<96 and c.own[y,x]: c.img[y,x,:3]=(120,30,34)
        pid[83]=2
    if 'chain' in ch.extras:
        hy=int(ch.Y(61.8)); 
        for i,x in enumerate(range(CX+3,CX+int(ch.prof['hp'])+1)):
            y=hy+1+int(abs(math.sin(i*0.5))*2)
            if c.own[y,x]: c.img[y,x,:3]=(200,204,214) if i%2 else (140,144,156)
    c.order=pid
    return c.finish()
