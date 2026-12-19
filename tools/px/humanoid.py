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
        sp=Spr(CW,CH); L=p['LEAN']; bob=p['BOB']
        hipY=s.Y(s.hipU); shY=s.Y(s.shU)+bob; wY=s.Y(s.wU)+bob*0.5
        def leg(side):
            hip=(CX+side*3.6*b+L*0.3,hipY)
            fx,fy=p.get('foot'+('R' if side>0 else 'L'),(side*4.2*b,0))
            foot=(CX+fx,FEET-fy-2.5*k)
            kn=p.get('knee'+('R' if side>0 else 'L'))
            knee=(CX+kn[0],FEET-kn[1]) if kn else ((hip[0]+foot[0])/2,(hip[1]+foot[1])/2)
            r=3.2*b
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
            sp.add(sp.P([(CX-6.2*b+L,shY+0.2),(CX+6.2*b+L,shY+0.2),(CX+5.4*b+L,shY+3.6),(CX-5.4*b+L,shY+3.6)]),s.top)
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
