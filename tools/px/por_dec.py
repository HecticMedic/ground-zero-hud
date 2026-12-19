import numpy as np
from PIL import Image
W=H=64
C={ # palette picks (master 48 + same family)
 'bg0':(26,17,40),'bg1':(40,27,62),'bgl':(28,70,84),
 'ol':(14,9,22),
 'sk0':(255,226,194),'sk1':(240,188,146),'sk2':(208,142,106),'sk3':(162,98,80),'sk4':(110,60,58),
 'h0':(62,62,78),'h1':(38,38,50),'h2':(26,17,40),
 'cp0':(104,134,204),'cp1':(62,84,148),'cp2':(36,50,98),
 'tk0':(222,224,232),'tk1':(178,180,194),'tk2':(132,134,150),'tk3':(94,94,112),
 'ey':(70,150,148),'ey2':(40,106,114),'wh':(248,248,252),
 'st':(162,98,80),'mt0':(224,252,255),'mt1':(150,238,255),'mt2':(132,134,150),
 'tat0':(36,50,98),'tat1':(200,52,54),'tat2':(70,150,148),
 'lip':(162,98,80),'brow':(26,17,40),
}
img=np.zeros((H,W),dtype=object); img[:]=None
def tone(names,t,x,y):
    t=max(0,min(len(names)-1-1e-6,t*(len(names)-1)))
    i=int(t); f=t-i
    if 0.44<f<0.56 and i+1<len(names): return names[i+1] if (x+y)%2 else names[i]
    return names[i+1] if f>=0.56 and i+1<len(names) else names[i]
def put(x,y,c):
    if 0<=x<W and 0<=y<H: img[y,x]=c
def ell(cx,cy,rx,ry,f):
    for y in range(H):
        for x in range(W):
            d=((x+.5-cx)/rx)**2+((y+.5-cy)/ry)**2
            if d<=1: f(x,y,d)
# background: dark with a teal glow band behind head
for y in range(H):
    for x in range(W):
        img[y,x]='bg1' if (x+y)%2==0 and 10<x<54 and y<40 and ((x-34)**2+(y-22)**2)<380 else 'bg0'
for y in range(H):
    for x in range(W):
        if ((x-34)**2+(y-24)**2)<300: img[y,x]='bg1'
# shoulders / traps (huge)
def shade_body(x,y,d):
    lx=(x-16)/34.0
    put(x,y,['tk0','tk1','tk2','tk3'][min(3,max(0,int(lx*4)))])
# skin of shoulders (tank top has big armholes): traps+delts skin, tank center
for y in range(44,64):
    for x in range(2,62):
        dx=abs(x-32)
        top=44+max(0,(dx-10))*0.18  # trap slope
        if y>=top and dx<= 30+ (y-44)*0.3:
            # skin delts on outer parts
            lx=(x-6)/56
            if dx>15 and not (dx<19 and y>52):
                put(x,y,tone(['sk0','sk1','sk2','sk3'],lx*0.9+ (0.12 if y>58 else 0),x,y))
            else:
                shade_body(x,y,0)
# tank strap edges
for y in range(46,64):
    for x in range(2,62):
        dx=abs(x-32)
        if img[y,x] and img[y,x].startswith('tk') and (abs(dx-15)<0.6 or (dx>=15 and dx<19 and y>52 and abs(dx-(15+ (y-52)*0.4))<0.6)):
            pass
# tank straps and neckline (scoop)
for y in range(44,64):
    for x in range(14,51):
        dx=abs(x-32)
        if y>=44 and dx<=10 and y< 50+ (10-dx)*0.5 and dx<8:
            # neck/chest skin inside scoop
            lx=(x-22)/22
            put(x,y,tone(['sk1','sk2','sk3'],lx,x,y))
# neck (thick)
for y in range(36,50):
    for x in range(22,43):
        lx=(x-22)/20
        t=lx*0.85+ (0.25 if y<40 else 0)
        # neck muscle (left SCM) light ridge, right one shadow
        if abs((x-24)-(y-38)*0.55)<1.2 and y>38: t-=0.2
        if abs((x-40)+(y-38)*0.55)<1.2 and y>38: t+=0.25
        put(x,y,tone(['sk0','sk1','sk2','sk3','sk4'],t,x,y))
# jaw shadow under head on neck
for x in range(23,42): put(x,36,'sk3'); put(x,37,'sk3' if x>26 else 'sk2')
# head: blocky jaw
for y in range(12,37):
    for x in range(19,46):
        # face shape: wider at cheek, squared jaw
        if y<20: half=11+ (y-12)*0.5
        elif y<30: half=14.5
        else: half=14.5-(y-30)*0.9
        if abs(x+0.5-32.5)<=half:
            lx=(x-18)/28
            s='sk0' if lx<0.18 else 'sk1' if lx<0.55 else 'sk2' if lx<0.82 else 'sk3'
            put(x,y,s)
# ears
for y in range(22,29):
    put(18,y,'sk2'); put(47,y,'sk3')
put(17,24,'sk3');put(17,25,'sk3');put(48,24,'sk4');put(48,25,'sk4')
# hair (shaggy, out from under cap at sides and back)
hair=[(16,18,6),(15,22,7),(16,27,6),(47,18,6),(48,22,7),(47,27,6)]
for y in range(14,33):
    for x in range(13,52):
        side = x<20 or x>45
        if side and y<31 - (0 if x<17 or x>48 else 3):
            if (x<19 and y>21 and x>16 and y<29) or (x>46 and y>21 and y<29 and x<49): continue
            jag = (x*7+y*3)%5==0 and y>27
            if jag: continue
            lx=(x-13)/39
            put(x,y,'h0' if (lx<0.12 and y<20) else 'h1' if lx<0.7 else 'h2')
# bangs poking under cap front strap
for x,yb in [(21,17),(22,19),(23,18),(24,20),(25,18),(27,19),(28,17),(40,18),(41,20),(42,19),(43,18),(44,20)]:
    for y in range(14,yb+1): put(x,y,'h1' if x<34 else 'h2')
# cap (backwards): dome
ell(32.5,12.5,16,9.5,lambda x,y,d: put(x,y,'cp0' if (x<27 and y<10) else 'cp1' if x<40 else 'cp2') if y<=16 else None)
# snapback opening at front (backwards cap) + strap
for x in range(28,37):
    for y in range(13,17): put(x,y,'h1')
for x in range(28,37): put(x,16,'cp2')
put(31,15,'mt2');put(32,15,'mt2')
# cap band
for x in range(17,49):
    if img[16,x] in ('cp0','cp1'): put(x,16,'cp2')
# brim sticking out the back (left side of portrait, behind head)
for i,(x,y) in enumerate([(13,13),(12,14),(11,14),(10,15),(11,15),(12,15),(13,15),(14,15),(15,15),(16,14),(14,14),(15,14)]):
    put(x,y,'cp1' if y==14 else 'cp2')
# brows (heavy)
for x in range(22,29): put(x,21,'brow')
for x in range(36,43): put(x,21,'brow')
put(23,20,'brow');put(41,20,'brow')
# eyes (green) w/ heavy lids
for x,c in [(24,'wh'),(25,'ey'),(26,'ol'),(27,'sk3')]: put(x,23,c)
for x,c in [(37,'sk3'),(38,'ol'),(39,'ey'),(40,'wh')]: put(x,23,c)
for x in range(23,28): put(x,22,'sk3')
for x in range(36,42): put(x,22,'sk3')
put(25,24,'ey2');put(39,24,'ey2')
put(26,24,'sk2');put(38,24,'sk2')
# nose
for y in range(23,29): put(32,y,'sk1' if y<27 else 'sk1')
for y in range(24,29): put(33,y,'sk3')
put(31,29,'sk3');put(32,29,'sk4');put(33,29,'sk4');put(34,29,'sk3')
put(30,28,'sk2');put(35,28,'sk3')
# cheekbone shadow
for y in range(25,29): put(41,y,'sk3'); put(42,y,'sk3')
for y in range(26,30): put(23,y,'sk1')
# mouth: flat, set
for x in range(28,37): put(x,32,'sk4')
put(27,31,'sk3');put(37,31,'sk3')
for x in range(29,36): put(x,33,'sk2')
# stubble on jaw/chin
for y in range(30,37):
    for x in range(20,46):
        if y>=31 and img[y,x] in ('sk1','sk2','sk3') and (x%2==(y%2)) and not (27<=x<=37 and 31<=y<=33) and ((x-32.5)**2/15**2+(y-28)**2/9**2)>0.25:
            img[y,x]='sk3' if img[y,x] in ('sk0','sk1','sk2') else 'sk4'
# chin cleft + jaw line
put(32,35,'sk3')
for x in range(24,41): 
    if img[36,x] and img[36,x].startswith('sk'): img[36,x]='sk3'
# scar over left brow (firefighter)
put(27,19,'sk3');put(28,20,'sk3')
# frame seams at collarbone/ shoulders (chrome lines)
for x in range(4,14): put(x,49+ (x-4)//4,'mt1' if x%3 else 'mt0')
for x in range(51,61): put(x,49+ (60-x)//4,'mt2')
# tattoos: traditional rose (left delt) and swallow (right delt)
rose=["..RR.","RrRRR","RRrRr",".RRR.","G.G.."]
for j,row in enumerate(rose):
    for i,ch in enumerate(row):
        if ch!='.': put(5+i,54+j,{'R':'tat1','r':'sk4','G':'tat2'}[ch])
for (x,y) in [(4,53),(5,53),(9,54),(9,55),(10,56),(4,57),(9,58)]: put(x,y,'tat0')
sw=["B....","BB..B",".BBBB","..BB.","..B.."]
for j,row in enumerate(sw):
    for i,ch in enumerate(row):
        if ch!='.': put(54+i,55+j,'tat0')
put(56,57,'tat1')
# outline: any filled (non-bg) pixel next to bg -> ol on the bg side
fg=lambda v: v is not None and not v.startswith('bg')
out=img.copy()
for y in range(H):
    for x in range(W):
        if not fg(img[y,x]):
            for dx,dy in((1,0),(-1,0),(0,1),(0,-1)):
                X,Y=x+dx,y+dy
                if 0<=X<W and 0<=Y<H and fg(img[Y,X]): out[y,x]='ol';break
img=out
a=np.zeros((H,W,4),np.uint8)
for y in range(H):
    for x in range(W):
        a[y,x,:3]=C[img[y,x]];a[y,x,3]=255
im=Image.fromarray(a,'RGBA'); im.save('dec64.png')
im.resize((384,384),Image.NEAREST).save('/tmp/dec64x6.png')
