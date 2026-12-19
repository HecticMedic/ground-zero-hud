"""Pose-driven pixel humanoid for the 320x180 grid. Body landmarks are in
height-above-feet units at Dec's scale (46 px) and get scaled per character."""
import sys, math; sys.path.insert(0,'/tmp/px')
import numpy as np
from PIL import Image
from sprite import Spr, PAL, shift, OUT
PAL.update({
 'skin_light':PAL['skin'],
 'skin_pale':[(255,236,220),(240,206,190),(206,160,150),(150,104,110)],
 'skin_tan':[(236,184,130),(206,146,96),(160,104,72),(108,66,56)],
 'skin_brown':[(196,140,96),(158,102,66),(116,72,50),(76,46,40)],
 'olivevest':[(150,150,110),(116,116,82),(84,84,60),(58,56,44)],
 'tanjacket':[(196,170,116),(154,130,84),(114,94,60),(78,62,44)],
 'leather':[(150,98,74),(112,70,52),(80,48,38),(54,32,30)],
 'navy':[(90,112,170),(60,78,132),(40,52,96),(26,32,66)],
 'denim':[(110,120,150),(78,86,116),(56,60,86),(38,40,60)],
 'brownhair':[(150,104,70),(112,74,48),(80,52,36),(54,34,28)],
 'redhair':[(250,96,60),(214,60,40),(160,40,32),(108,28,26)],
 'blackhair':[(70,64,80),(46,40,56),(30,26,40),(20,16,28)],
 'gun':[(150,150,160),(96,96,110),(64,64,76),(40,40,52)],
 'redbag':[(220,70,60),(170,40,36),(120,28,28),(80,20,22)],
 'crutch':[(190,196,206),(140,146,160),(100,104,120),(70,72,86)],
})
CW,CH,CX,FEET=48,50,24,48
def _rot(p,c,a):
    x,y=p[0]-c[0],p[1]-c[1]; ca,sa=math.cos(a),math.sin(a); return (c[0]+x*ca-y*sa,c[1]+x*sa+y*ca)
class Char:
    def __init__(s,name,H=46,bulk=1.0,skin='skin_light',top='tank',sleeves=False,pants='pants',boots='boot',
                 hair='hair',style='cap',cap='cap',extras=()):
        s.__dict__.update(locals()); del s.__dict__['s']
        s.k=H/46.0; s.hs=(46.0/H)**0.45
        s.hipU,s.shU,s.wU,s.hdU,s.waistW=15,31.5,19.5,38.5,7.6
    # landmark helpers (u = height above feet in Dec units)
    def Y(s,u): return FEET-u*s.k
    def build(s,pose):
        k,b=s.k,s.bulk; p=dict(LEAN=0,BOB=0); p.update(pose)
        sp=Spr(CW,CH); L=p['LEAN']; bob=p['BOB']; s._legs={}; s._arms={}
        hipY=s.Y(s.hipU); shY=s.Y(s.shU)+bob; wY=s.Y(s.wU)+bob*0.5
        def leg(side):
            hip=(CX+side*3.6*b+L*0.3,hipY)
            fx,fy=p.get('foot'+('R' if side>0 else 'L'),(side*4.2*b,0))
            foot=(CX+fx,FEET-fy-2.5*k)
            kn=p.get('knee'+('R' if side>0 else 'L'))
            knee=(CX+kn[0],FEET-kn[1]) if kn else ((hip[0]+foot[0])/2,(hip[1]+foot[1])/2)
            r=3.2*b
            s._legs[side]=(hip,knee,foot)
            stump=(side<0 and 'stumpL' in s.extras)
            m=sp.C(*hip,*knee,r)
            if not stump: m=m|sp.C(*knee,*foot,r*0.95)
            sp.add(m,s.pants)
            if not stump:
                bw=4.3*b+0.4; sp.add(sp.R(foot[0]-bw+side*0.6,foot[1]-1.2,foot[0]+bw+side*0.6,foot[1]+2.4*k+0.6,1.3),s.boots)
        def arm(side,back=False):
            sh=(CX+side*9.0*b+L,shY+1.2*k)
            el=p.get('elb'+('R' if side>0 else 'L'),(side*10.2*b,9.0))
            hd=p.get('hand'+('R' if side>0 else 'L'),(side*10.0*b,1.0))
            E=(sh[0]+el[0]-side*9.0*b,sh[1]+el[1]*k); Hn=(sh[0]+hd[0]-side*9.0*b,sh[1]+(el[1]+8.0+hd[1])*k) if 'hand'+('R' if side>0 else 'L') not in p else (sh[0]+hd[0]-side*9.0*b,sh[1]+hd[1]*k)
            if 'hand'+('R' if side>0 else 'L') not in p: Hn=(sh[0]+side*1.0*b,sh[1]+16.5*k)
            if 'elb'+('R' if side>0 else 'L') not in p: E=(sh[0]+side*0.6*b,sh[1]+8*k)
            col=s.top if s.sleeves else s.skin
            m=sp.C(*sh,*E,3.0*b)|sp.C(*E,*Hn,2.9*b)|sp.E(sh[0]-side*0.3,sh[1]-0.4,3.4*b,2.7*b)
            sp.add(m,col)
            s._arms[side]=(sh,E,Hn)
            fist=sp.E(Hn[0],Hn[1]+1.2,3.0*b+0.3,2.5*b+0.2)
            sp.add(fist,s.skin)
            if side>0 and 'gun' in p.get('items',()):
                g=sp.R(Hn[0]+1,Hn[1]-1.2*k,Hn[0]+7*k,Hn[1]+0.8*k,0.3)|sp.R(Hn[0]+1,Hn[1],Hn[0]+3*k,Hn[1]+3*k,0.3)
                sp.add(g,'gun')
            return Hn
        # order: crutches back, legs, torso, arms, head
        if 'crutches' in s.extras:
            for side in (-1,1):
                x=CX+side*12*b; sp.add(sp.R(x-1.2,shY+3,x+1.2,FEET,0.4),'crutch')
        leg(-1); leg(1)
        sp.add(sp.P([(CX-s.waistW*b+L*0.5,wY),(CX+s.waistW*b+L*0.5,wY),(CX+(s.waistW-0.2)*b+L*0.3,hipY+1),(CX-(s.waistW-0.2)*b+L*0.3,hipY+1)]),s.pants)
        sp.add(sp.P([(CX-9.5*b+L,shY),(CX+9.5*b+L,shY),(CX+s.waistW*b+L*0.5,wY+0.5),(CX-s.waistW*b+L*0.5,wY+0.5)]),s.top)
        if 'vest' in s.extras: sp.add(sp.P([(CX-9.5*b+L,shY),(CX-2*b+L,shY),(CX-1.5*b+L*0.5,wY),(CX-7.6*b+L*0.5,wY)])|sp.P([(CX+2*b+L,shY),(CX+9.5*b+L,shY),(CX+7.6*b+L*0.5,wY),(CX+1.5*b+L*0.5,wY)]),'olivevest')
        if s.top=='tank' or 'belt' in s.extras: sp.add(sp.R(CX-(s.waistW+0.2)*b+L*0.5,wY-1.2,CX+(s.waistW+0.2)*b+L*0.5,wY+1.6,0.7),'belt')
        if 'bag' in s.extras: sp.add(sp.R(CX+5*b+L,wY-1,CX+10*b+L,wY+5,1),'redbag')
        sp.add(sp.R(CX-3.4*b+L,shY-4.5*k,CX+3.4*b+L,shY+1.5,1.3),s.skin)
        if 'traps' in s.extras:
            sp.add(sp.P([(CX-3.6*b+L,shY-4.2*k),(CX+3.6*b+L,shY-4.2*k),(CX+8.6*b+L,shY+0.6),(CX-8.6*b+L,shY+0.6)]),s.skin)
            # scoop neckline showing the chest, then tank straps over the traps
            sp.add(sp.E(CX+L,shY+0.6*k,3.2*b,2.6*k),s.skin)
            for sd in (-1,1):
                x0=CX+sd*4.2*b+L
                sp.add(sp.P([(x0-1.1*b,shY-2.6*k),(x0+1.1*b,shY-2.6*k),(x0+1.3*b,shY+3*k),(x0-1.3*b,shY+3*k)]),s.top,inner=False)
        hands={}
        for side in (-1,1): hands[side]=arm(side)
        # head
        hx,hy=CX+L*1.1+p.get('HDX',0),s.Y(s.hdU)+bob+p.get('HDY',0); hr=5.8*s.hs*min(1,s.k**0.3)
        s.last_head=(hx,hy,hr)
        nhead=len(sp.layers)
        head=sp.E(hx,hy,hr,hr*1.04)|sp.P([(hx-hr,hy),(hx+hr,hy),(hx+hr*0.82,hy+hr*0.86),(hx,hy+hr*1.2),(hx-hr*0.82,hy+hr*0.86)])
        sp.add(head,s.skin)
        st=s.style; hc=s.hair
        if st=='cap':
            sp.add(sp.E(hx-hr*0.93,hy,hr*0.22,hr*0.38)|sp.E(hx+hr*0.93,hy,hr*0.22,hr*0.38)|sp.E(hx,hy-hr*0.68,hr*1.08,hr*0.42),hc)
            sp.add(sp.mask(lambda d:d.chord([(hx-hr*1.1)*8,(hy-hr*1.48)*8,(hx+hr*1.1)*8,(hy+hr*0.3)*8],180,360,fill=255)),s.cap)
            sp.add(sp.P([(hx-hr*0.95,hy-hr*0.68),(hx-hr*2.0,hy-hr*0.4),(hx-hr*2.0,hy-hr*0.2),(hx-hr*0.9,hy-hr*0.3)]),s.cap)
        elif st=='bob':
            sp.add(sp.mask(lambda d:(d.chord([(hx-hr*1.08)*8,(hy-hr*1.18)*8,(hx+hr*1.08)*8,(hy+hr*0.6)*8],180,360,fill=255),
                d.rounded_rectangle([(hx-hr*1.08)*8,(hy-hr*0.3)*8,(hx-hr*0.66)*8,(hy+hr*0.95)*8],8,fill=255),
                d.rounded_rectangle([(hx+hr*0.66)*8,(hy-hr*0.3)*8,(hx+hr*1.08)*8,(hy+hr*0.95)*8],8,fill=255))),hc)
        elif st=='mohawk':
            sp.add(sp.E(hx,hy-hr*0.55,hr*0.95,hr*0.5),'blackhair')
            sp.add(sp.P([(hx-hr*0.28,hy-hr*0.7),(hx+hr*0.28,hy-hr*0.7),(hx+hr*0.2,hy-hr*1.9),(hx-hr*0.1,hy-hr*2.0)]),hc)
        elif st=='ponytail':
            sp.add(sp.mask(lambda d:d.chord([(hx-hr*1.05)*8,(hy-hr*1.15)*8,(hx+hr*1.05)*8,(hy+hr*0.5)*8],180,360,fill=255)),hc)
            sp.add(sp.C(hx-hr*0.9,hy-hr*0.5,hx-hr*1.5,hy+hr*0.9,hr*0.3),hc)
        elif st=='short':
            sp.add(sp.mask(lambda d:d.chord([(hx-hr*1.04)*8,(hy-hr*1.12)*8,(hx+hr*1.04)*8,(hy+hr*0.35)*8],180,360,fill=255))|sp.E(hx-hr*0.92,hy-hr*0.05,hr*0.2,hr*0.35)|sp.E(hx+hr*0.92,hy-hr*0.05,hr*0.2,hr*0.35),hc)
        elif st=='bald': pass
        elif st=='hood':
            sp.add(sp.mask(lambda d:d.chord([(hx-hr*1.25)*8,(hy-hr*1.3)*8,(hx+hr*1.25)*8,(hy+hr*1.0)*8],180,360,fill=255))|sp.R(hx-hr*1.25,hy-hr*0.1,hx-hr*0.8,hy+hr*1.2,1)|sp.R(hx+hr*0.8,hy-hr*0.1,hx+hr*1.25,hy+hr*1.2,1),s.cap)
        if 'goggles' in s.extras: sp.add(sp.R(hx-hr*0.82,hy-hr*0.1,hx+hr*0.82,hy+hr*0.28,0.6),'goggle')
        if 'mask' in s.extras: sp.add(sp.R(hx-hr*0.85,hy+hr*0.15,hx+hr*0.85,hy+hr*1.0,1),'black')
        # face + details
        D=[]
        ex=round(hr*0.38)
        if 'goggles' not in s.extras:
            for sx in (-1,1):
                D.append((int(round(hx+sx*ex)),int(round(hy+hr*0.1)),(30,20,30)))
                D.append((int(round(hx+sx*ex)),int(round(hy-hr*0.22)),PAL[hc][2] if hc in PAL else (60,50,70)))
        if 'mask' not in s.extras:
            for dx in (-1,0,1): D.append((int(round(hx+dx)),int(round(hy+hr*0.62)),PAL[s.skin][3]))
        if 'beard' in s.extras:
            for dx in range(-3,4):
                for dy in (0.55,0.8,1.0):
                    D.append((int(round(hx+dx)),int(round(hy+hr*dy)),PAL[hc][2] if hc in PAL else (60,50,70)))
        if 'glasses' in s.extras:
            for sx in (-1,1):
                for dx in (-1,0,1): D.append((int(round(hx+sx*ex+dx)),int(round(hy)),(30,30,40)))
        if 'tattoos' in s.extras:
            for side in (-1,1):
                ax=int(round(CX+side*9.6*b+L)); ay=int(round(shY+5*k))
                for i in range(int(9*k)):
                    c=((36,50,98),(36,50,98),(200,52,54),(36,50,98),(70,150,148),(36,50,98))[i%6]
                    D+=[(ax,ay+i,c)]+([(ax-side,ay+i,c)] if i%3==1 else [])
        if 'deck' in s.extras:
            h=hands[1]; D+=[(int(h[0])+x,int(h[1])+2+y,(64,216,232)) for x in (1,2,3,4) for y in (0,1)]
        if 'stetho' in s.extras:
            D+=[(int(CX+x*k*0.75+L+dx),int(shY+y*k*0.75),(200,210,220)) for x,y in ((-3,1),(-2,2),(-1,3),(3,1),(2,2),(1,3),(0,4)) for dx in (0,)]
        if 'rifle' in s.extras:
            D+=[(int(CX-6*b+i+L+w),int(shY+1+i*1.1),(60,60,70)) for i in range(int(12*k*0.8)) for w in (0,1)]
        D+=s.details(p,hipY,shY,wY,L,b,k)
        if p.get('NOHEAD'):
            sp.layers=sp.layers[:nhead]
            D=[d for d in D if not (abs(d[0]-hx)<=hr+1 and d[1]<hy+hr*1.4)]
        img=sp.render([d for d in D if 0<=d[0]<CW and 0<=d[1]<CH])
        if 'flash' in p.get('items',()):
            img=img.copy(); h=hands[1]; im=img.load()
            for dx,dy,c in ((8,-1,(255,240,150)),(9,-1,(255,250,200)),(10,-1,(255,200,80)),(9,-2,(255,200,80)),(9,0,(255,200,80)),(11,-1,(255,150,60))):
                x,y=int(h[0]+dx),int(h[1]+dy)
                if 0<=x<CW and 0<=y<CH: im[x,y]=c+(255,)
        return img
def _line(a,b):
    x0,y0=a; x1,y1=b; n=int(max(abs(x1-x0),abs(y1-y0)))+1
    return [(int(round(x0+(x1-x0)*i/max(1,n-1))),int(round(y0+(y1-y0)*i/max(1,n-1)))) for i in range(n)]
def _details(s,p,hipY,shY,wY,L,b,k):
    D=[]; pc=PAL[s.pants]; bc=PAL[s.boots]; sk=PAL[s.skin]; tc=PAL[s.top]
    top_on_arm=s.top if s.sleeves else s.skin
    for side,(hip,knee,foot) in s._legs.items():
        if side<0 and 'stumpL' in s.extras: continue
        kx,ky=int(round(knee[0])),int(round(knee[1]))
        for dx in (-1,0,1): D.append((kx+dx,ky,pc[3],s.pants))
        D.append((kx-side,ky-1,pc[0],s.pants)); D.append((kx,ky+2,pc[2],s.pants))
        # shin fold
        mx,my=(knee[0]+foot[0])/2,(knee[1]+foot[1])/2
        D.append((int(mx)+side,int(my),pc[2],s.pants))
        # thigh fold from crotch
        D+=[(x,y,pc[2],s.pants) for x,y in _line((hip[0]-side*1.5*b,hip[1]+3),(hip[0]-side*0.5*b,hip[1]+6))]
        if 'cargo' in s.extras:
            px=int(hip[0]+side*2.2*b); py=int(hip[1]+(knee[1]-hip[1])*0.35)
            for x in range(px-2,px+2): D+=[(x,py,pc[3],s.pants),(x,py+5,pc[3],s.pants)]
            for y in range(py,py+6): D+=[(px-2,y,pc[3],s.pants),(px+1,y,pc[3],s.pants)]
            D+=[(x,py+1,pc[0],s.pants) for x in range(px-1,px+1)]
        if s.pants=='denim':
            D+=[(x,y,(200,140,70),s.pants) for (x,y) in _line((hip[0]+side*2.6*b,hip[1]+2),(knee[0]+side*2.4*b,knee[1]))[::2]]
        # boots: sole, laces, toe shine
        fx,fy=foot; bw=4.3*b+0.4
        sy=int(round(fy+2.4*k)); 
        for x in range(int(fx-bw+side*0.6)+1,int(fx+bw+side*0.6)): D.append((x,sy,(150,140,146),s.boots))
        D+=[(int(fx)+side*1,int(fy)-1,bc[0],s.boots),(int(fx)-side*1,int(fy),bc[0],s.boots)]
        D.append((int(fx+side*bw*0.6),int(fy+1),bc[0],s.boots))
    for side,(sh,E,Hn) in s._arms.items():
        mat=top_on_arm; ac=PAL[mat]
        ex,ey=int(round(E[0])),int(round(E[1]))
        if s.sleeves:
            D+=[(ex-side,ey,ac[3],mat),(ex,ey+1,ac[3],mat),(ex+side,ey-1,ac[2],mat)]
            # cuff line near wrist
            cx,cy=Hn[0]+(E[0]-Hn[0])*0.25,Hn[1]+(E[1]-Hn[1])*0.25
            for dx in (-2,-1,0,1,2): D.append((int(cx)+dx,int(cy),ac[3],mat))
        else:
            # deltoid split and bicep highlight
            dx,dy=sh[0]+(E[0]-sh[0])*0.35,sh[1]+(E[1]-sh[1])*0.35
            D+=[(int(dx)+side*2,int(dy),sk[2],mat),(int(dx)+side*1,int(dy)+1,sk[2],mat)]
            bx,by=sh[0]+(E[0]-sh[0])*0.6,sh[1]+(E[1]-sh[1])*0.6
            D+=[(int(bx)-side,int(by),sk[0],mat),(int(bx)-side,int(by)+1,sk[0],mat)]
            D+=[(ex,ey,sk[2],mat),(ex-side,ey,sk[2],mat)]
        # knuckles + thumb
        hx,hy=Hn[0],Hn[1]+1.2
        for dx in (-2,0,2): D.append((int(round(hx))+dx,int(round(hy-1.0*b)),sk[2],s.skin))
        D.append((int(round(hx))-side*2,int(round(hy)),sk[0],s.skin))
        if 'seams' in s.extras:
            pts=_line((E[0]+side*2.4*b,E[1]+1),(Hn[0]+side*2.0*b,Hn[1]-1.5))
            D+=[(x,y,(224,252,255) if i%3 else (150,238,255),(s.skin,)) for i,(x,y) in enumerate(pts)]
            D+=[(ex+side*2,ey,(150,238,255),(s.skin,)),(int(sh[0]),int(sh[1])+1,(150,238,255),(s.skin,))]
        if 'sleeve_tats' in s.extras:
            N=(36,50,98); R=(200,52,54); T=(70,150,148); Y=(220,180,60)
            rose=[".NN.","NRRN","NRRN",".NT."]; swal=["N..N","NNNN",".NN.",".N.."]; star=[".Y.","YNY",".Y."]
            motifs=[rose,swal] if side>0 else [swal,star]
            for j,mo in enumerate(motifs):
                t=0.28+0.42*j
                mx,my=E[0]+(Hn[0]-E[0])*t,E[1]+(Hn[1]-E[1])*t
                ox,oy=int(round(mx))-len(mo[0])//2,int(round(my))-len(mo)//2
                for yy,row in enumerate(mo):
                    for xx,ch in enumerate(row):
                        if ch!='.': D.append((ox+xx,oy+yy,{'N':N,'R':R,'T':T,'Y':Y}[ch],(s.skin,)))
            # upper arm piece: a dagger
            ux,uy=sh[0]+(E[0]-sh[0])*0.55,sh[1]+(E[1]-sh[1])*0.55
            for yy in range(-2,3): D.append((int(ux),int(uy)+yy,N if yy>-2 else Y,(s.skin,)))
            D.append((int(ux)-1,int(uy)-1,N,(s.skin,))); D.append((int(ux)+1,int(uy)-1,N,(s.skin,)))
    # torso: collar, zip, folds, belt buckle
    cx=int(round(CX+L*0.7)); tmat=s.top
    if s.sleeves or s.top not in ('tank','gray'):
        D+=[(cx-1,int(shY+1),tc[3],tmat),(cx,int(shY+2),tc[3],tmat),(cx+1,int(shY+1),tc[3],tmat)]
    if s.top in ('jacket','leather','tanjacket','navy','tidewell','hivis','turnout','redhood','suit'):
        for y in range(int(shY+3),int(wY)): D.append((cx,y,tc[3],tmat))
        D.append((cx+1,int(shY+4),(200,206,214),tmat))
    if s.top=='hivis' or s.top=='turnout':
        for x in range(int(CX-7*b+L),int(CX+7*b+L)): D.append((x,int(wY-3),(230,236,240),tmat))
    D+=[(x,y,tc[2],tmat) for x,y in _line((CX-3*b+L,wY-2),(CX-1*b+L,wY-4))]
    D+=[(x,y,tc[2],tmat) for x,y in _line((CX+4*b+L,wY-3),(CX+2*b+L,wY-1))]
    if s.top in ('gray','tank'):
        # tank: pec line and strap edges
        D+=[(x,int(shY+4*k),tc[2],tmat) for x in range(int(CX-5*b+L),int(CX-1*b+L))]
        D+=[(x,int(shY+4*k),tc[3],tmat) for x in range(int(CX+1*b+L),int(CX+5*b+L))]
    if 'belt' in s.extras or s.top=='tank':
        D+=[(cx,int(wY),(220,220,226),'belt'),(cx+1,int(wY),(170,170,180),'belt'),(cx,int(wY)+1,(170,170,180),'belt')]
    return D
Char.details=_details
POSES={
 'stand':[{},{'BOB':1}],
 'walk':[{'footL':(-7,0),'footR':(6,2.5),'handL':(-14,14),'handR':(6,15),'LEAN':1},
         {'footL':(-3,1.5),'footR':(2,0),'BOB':-1},
         {'footL':(-6,2.5),'footR':(7,0),'handL':(-6,15),'handR':(14,14),'LEAN':1},
         {'footL':(-2,0),'footR':(3,1.5),'BOB':-1}],
 'punch':[{'LEAN':-1,'elbR':(4,4),'handR':(2,-2),'footR':(5,0)},
          {'LEAN':2,'elbR':(15,-1),'handR':(21,-1.5),'footR':(7,0),'footL':(-6,0),'handL':(3,3),'elbL':(-6,7),'HDX':1},
          {'LEAN':1,'elbR':(10,5),'handR':(12,4),'footR':(5,0)}],
 'kick':[{'kneeR':(6,14),'footR':(4,6),'LEAN':-1},
         {'kneeR':(9,13),'footR':(18,13),'LEAN':-2,'handL':(-10,9),'handR':(4,6),'elbR':(8,5)},
         {'kneeR':(6,10),'footR':(6,3),'LEAN':-1}],
 'block':[{'elbL':(-4,6),'handL':(2,-6),'elbR':(5,6),'handR':(-1,-6),'LEAN':-1,'HDY':1}],
 'aim':[{'elbR':(10,1),'handR':(16,1),'elbL':(4,5),'handL':(10,3),'items':('gun',)}],
 'shoot':[{'elbR':(10,1),'handR':(16,1),'elbL':(4,5),'handL':(10,3),'items':('gun',)},
          {'elbR':(9,0),'handR':(15,-1),'elbL':(4,4),'handL':(9,2),'items':('gun','flash'),'LEAN':-1},
          {'elbR':(10,1),'handR':(16,1),'elbL':(4,5),'handL':(10,3),'items':('gun',)}],
 'hurt':[{'LEAN':-3,'HDX':-1,'handL':(-12,8),'handR':(10,8),'elbL':(-12,4),'elbR':(12,4)}],
}
def strip(frames):
    out=Image.new('RGBA',(96*len(frames),96),(0,0,0,0))
    for i,f in enumerate(frames): out.alpha_composite(f,(i*96+48-CX,90-FEET))
    return out
def rotate_down(img,deg):
    # rotate around the feet and lay on the ground line
    big=Image.new('RGBA',(96,96),(0,0,0,0)); big.alpha_composite(img,(48-CX,90-FEET))
    r=big.rotate(deg,resample=Image.NEAREST,center=(48,90))
    bb=r.getbbox(); 
    if bb:
        dx=max(0,bb[2]-93)-max(0,2-bb[0])
        r=r.transform(r.size,Image.AFFINE,(1,0,dx,0,1,bb[3]-91),resample=Image.NEAREST)
    return r
def anims(ch,wanted):
    out={}
    for a in wanted:
        if a=='down':
            h=ch.build(POSES['hurt'][0]); fr=[]
            for i,deg in enumerate((0,45,90)):
                fr.append(rotate_down(h if i<2 else ch.build({'handL':(-6,4),'handR':(6,4)}),-deg*1.0 if True else deg))
            s=Image.new('RGBA',(96*3,96),(0,0,0,0))
            for i,f in enumerate(fr): s.alpha_composite(f,(i*96,0))
            out[a]=s; continue
        if a=='crutch': out[a]=strip([ch.build(p) for p in POSES['stand']]); continue
        out[a]=strip([ch.build(p) for p in POSES[a]])
    return out
