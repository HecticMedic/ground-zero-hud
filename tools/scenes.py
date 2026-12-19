import sys
from bgkit import *
W=(1,0.8,0.5)

def skyline(y,x0,x1,hmin,hmax,n,seed,pw=0.55,depth=6,wcols=None,antenna=0):
    random.seed(seed); xs=x0
    while xs<x1:
        w=random.uniform(4,9); h=random.uniform(hmin,hmax)
        c=random.uniform(0.02,0.05)
        bm=mat((c,c*1.1,c*1.5),0.9)
        box((xs+w/2,y,h/2),(w,depth,h),bm)
        nx=max(1,int(w/1.6)); nz=max(1,int(h/2.2))
        windows(xs+0.4,xs+w-0.4,1.0,h-0.5,y-depth/2-0.05,nx,nz,pw,0.7,0.9,seed=int(xs*10)+seed,cols=wcols)
        if antenna and random.random()<antenna:
            cyl((xs+w/2,y,h+2),0.08,4,mat((0.1,0.1,0.1)))
            box((xs+w/2,y-0.1,h+4.1),(0.3,0.3,0.3),mat((1,0,0),0.5,emit=(1,0.05,0.03),es=30))
        xs+=w+random.uniform(0,1.2)

def bay():
    sc=reset(world=(0.05,0.06,0.1),ws=0.5)
    brick=brickmat(); conc=wetfloor((0.07,0.07,0.075),(0.14,0.14,0.14),puddle=0.1,scale=0.5)
    # floor, ceiling, walls
    bbox(-14,14,-6,8,-0.1,0,conc)
    bbox(-14,14,-6,8,6.9,7.1,mat((0.05,0.05,0.06),0.9))
    # back wall with door opening x 1.5..6.8, z 0..4.3
    bbox(-14,1.5,6,6.5,0,7,brick); bbox(6.8,14,6,6.5,0,7,brick); bbox(1.5,6.8,6,6.5,4.3,7,brick)
    bbox(-7.4,-7.2,-6,6,0,7,brick); 
    # door frame + rolled-up door slats (partly open) and housing
    metal=mat((0.35,0.37,0.4),0.45,metal=0.8)
    bbox(1.5,6.8,5.7,5.9,2.5,4.3,mat((0.45,0.47,0.5),0.5,metal=0.7))
    for z in [2.7,3.0,3.3,3.6,3.9,4.2]: bbox(1.5,6.8,5.65,5.7,z,z+0.03,mat((0.12,0.12,0.13),0.6))
    bbox(1.3,1.5,5.7,6.5,0,4.4,metal); bbox(6.8,7.0,5.7,6.5,0,4.4,metal)
    # outside street
    bbox(-30,30,6.5,60,-0.12,-0.02,wetfloor((0.04,0.04,0.05),(0.08,0.08,0.09),puddle=0.05,scale=0.3))
    skyline(22,-20,22,8,16,0,3,pw=0.5)
    bbox(-14,14,11,14,0,8,mat((0.05,0.05,0.07),0.9)); windows(-3,12,0.7,6.5,10.95,10,4,0.55,0.9,1.0,seed=4)
    box((5,10.9,3.6),(2.4,0.1,0.3),mat((1,0.1,0.6),0.4,emit=(1,0.1,0.6),es=14)); light('POINT',(4,9.5,3),800,(1,0.2,0.6),0.4)
    light('POINT',(4.2,9,3.5),2500,(1,0.65,0.3),0.4)   # sodium street light outside
    box((4.2,9,3.5),(0.5,0.3,0.2),mat((1,0.7,0.3),0.5,emit=(1,0.7,0.3),es=15))
    box((6.2,12,2.2),(0.3,0.3,0.5),mat((0.1,0.9,1),0.5,emit=(0.1,0.9,1),es=15)); light('POINT',(5.5,10,2.5),600,(0.2,0.9,1),0.3)
    # painted 31
    bbox(-3.8,-0.3,5.96,5.99,1.9,5.5,mat((0.2,0.04,0.03),0.9))  # dark panel behind
    digits31(-2.1,5.92,3.6,2.4,mat((0.85,0.82,0.72),0.9),depth=0.05)
    # hose racks left (back wall) with red hose rolls
    for rx in (-6.6,-5.3):
        bbox(rx-0.5,rx+0.5,5.7,5.95,1.3,3.6,mat((0.15,0.15,0.16),0.5,metal=0.8))
        for z in (1.7,2.3,2.9,3.4):
            cyl((rx,5.7,z),0.32,0.9,mat((0.55,0.03,0.02),0.4),rot=(math.pi/2,0,0),verts=20)
    # left wall hose reels + gear lockers on left wall strip
    for i,yy in enumerate((3.8,4.8)):
        bbox(-7.2,-6.9,yy,yy+0.7,0.9,2.6,mat((0.4,0.4,0.42),0.4,metal=0.7))
        cyl((-6.8,yy+0.35,2.0),0.45,0.35,mat((0.55,0.03,0.02),0.4),rot=(0,math.pi/2,0))
    # yellow safety line + door apron stripe
    bbox(-7,7,4.3,4.45,0.0,0.01,mat((0.9,0.7,0.05),0.4,emit=(0.9,0.6,0.0),es=0.15))
    bbox(-7,7,-0.9,-0.75,0.0,0.01,mat((0.9,0.7,0.05),0.4,emit=(0.9,0.6,0.0),es=0.15))
    for px in (-4.3,0.9): bbox(px-0.25,px+0.25,5.7,6.0,0,6.9,brick)
    # ceiling trusses, caged lights, conduit
    for x in (-6,-2,2,6): bbox(x-0.1,x+0.1,-6,6,6.5,6.9,mat((0.1,0.1,0.11),0.6,metal=0.6))
    cage=mat((0.1,0.1,0.1),0.6)
    for x in (-5.5,-1.5,2.5,6):
        for y in (0.5,4.2):
            box((x,y,6.35),(0.9,0.35,0.25),mat((1,0.85,0.55),0.4,emit=(1,0.8,0.5),es=18))
            light('SPOT',(x,y,6.2),1300,(1,0.82,0.55),0.3,spot=1.9,blend=0.8)
    cyl((0,5.6,6.3),0.1,16,mat((0.3,0.3,0.3),0.5,metal=1),rot=(0,math.pi/2,0))
    # fire engine far left (cropped by frame)
    red=mat((0.6,0.03,0.025),0.25,metal=0.2); wh=mat((0.85,0.85,0.8),0.4); blk=mat((0.02,0.02,0.02),0.7)
    bbox(-12,-5.4,2.2,4.7,0.7,2.8,red); bbox(-8,-5.4,2.2,4.7,2.8,3.3,red)   # body + cab
    bbox(-6.8,-5.35,2.15,3.5,2.0,3.2,mat((0.1,0.2,0.28),0.05,emit=(0.15,0.35,0.5),es=0.6)) # windows
    bbox(-12,-5.4,2.15,4.7,1.2,1.35,wh)
    for xx in range(-11,-8): bbox(xx-0.5,xx+0.45,2.15,2.2,1.5,2.7,mat((0.3,0.03,0.03),0.3,metal=0.5))
    bbox(-12,-5.4,2.15,4.7,0.5,0.75,mat((0.5,0.5,0.55),0.2,metal=1))  # bumper rail
    for wx in (-10.5,-7.0): cyl((wx,2.4,0.55),0.55,0.5,blk,rot=(math.pi/2,0,0)); cyl((wx,2.15,0.55),0.3,0.1,metal,rot=(math.pi/2,0,0))
    bbox(-11,-6,2.7,3.5,3.0,3.3,mat((0.6,0.6,0.65),0.3,metal=1))  # ladder
    box((-6.4,2.5,3.45),(0.5,0.2,0.12),mat((1,0.05,0.05),0.4,emit=(1,0.05,0.05),es=25)); box((-7.2,2.5,3.45),(0.5,0.2,0.12),mat((0.1,0.2,1),0.4,emit=(0.1,0.3,1),es=25))
    light('POINT',(-6.8,1.5,3.6),300,(1,0.1,0.1),0.3)
    # misc: boots/bunker-gear rack, cabinets
    for i in range(5):
        box((-1.0+i*0.55,5.55,1.45),(0.35,0.3,1.1),mat((0.35+0.05*i%2,0.28,0.1),0.9))   # bunker coats on hooks
    bbox(-1.2,1.0,5.45,5.9,2.2,2.25,metal)
    bbox(0.1,1.4,5.7,5.95,0.2,1.1,mat((0.15,0.17,0.2),0.5,metal=0.5))  # tool cabinet
    # fill
    light('POINT',(0,-2,5),900,(0.8,0.85,1),0.5)
    camera(); 
    return sc

def alley():
    sc=reset(world=(0.04,0.05,0.1),ws=0.6)
    brick=brickmat((0.26,0.08,0.06),(0.12,0.04,0.03),(0.15,0.14,0.13))
    floor=wetfloor((0.04,0.045,0.055),(0.1,0.1,0.11),puddle=0.03,scale=0.35)
    bbox(-12,12,-8,40,-0.1,0,floor)
    # side walls (left x=-4.6, right x=4.6), brickmat via rot for yz plane
    bm_side=brickmat((0.26,0.08,0.06),(0.12,0.04,0.03),(0.15,0.14,0.13),plane='yz')
    bbox(-6,-4.6,-6,27,0,13,bm_side); bbox(4.6,6,-6,27,0,13,bm_side)
    # cross-street building at end, with neon
    cs=mat((0.05,0.045,0.07),0.9)
    bbox(-30,30,33,38,0,20,cs)
    skyline(37,-26,26,12,20,0,11,pw=0.4,depth=0.1)
    # neon at far end
    for (x,z,c,sz) in ((-2,3.5,(1,0.1,0.6),(2.4,0.1,0.25)),(1.5,5.2,(0.1,0.9,1),(0.25,0.1,2.2)),(3.5,3,(1,0.1,0.6),(1.5,0.1,0.25))):
        box((x,32.7,z),sz,mat((0.1,0.1,0.1),0.5,emit=c,es=14))
    light('POINT',(-1,28,3.5),2200,(1,0.15,0.6),0.6); light('POINT',(1.5,28,5),1800,(0.1,0.9,1),0.6)
    # end of alley street floor ok. wall details: windows, pipes, fire escape
    for sgn in (-1,1):
        x=sgn*4.55
        for i,y in enumerate(range(3,26,4)):
            for z in (3.0,6.5,9.5):
                lit=random.Random(i*7+z+sgn).random()<0.18
                box((x-sgn*0.05,y+0.5,z),(0.1,1.0,1.4),mat((0.5,0.4,0.2),0.5,emit=(1,0.7,0.3),es=3) if lit else mat((0.02,0.03,0.04),0.2))
        cyl((x-sgn*0.2,0,5),0.1,13,mat((0.2,0.2,0.2),0.5,metal=1)); 
        cyl((x-sgn*0.2,8,5),0.12,13,mat((0.25,0.2,0.18),0.6,metal=1))
    # fire escape right wall
    fe=mat((0.05,0.05,0.06),0.6,metal=1)
    for y0 in (7,15):
        for z in (4.5,8):
            bbox(3.4,4.6,y0,y0+3,z,z+0.08,fe); bbox(3.4,3.45,y0,y0+3,z,z+1,fe)
        bbox(3.5,3.9,y0,y0+0.1,4.5,8,fe)
    # steel door + dead floodlight left wall
    bbox(-4.65,-4.5,2.2,3.6,0,2.2,mat((0.28,0.3,0.3),0.4,metal=0.8)); bbox(-4.55,-4.5,2.3,3.5,0.1,2.1,mat((0.2,0.22,0.22),0.5,metal=0.8))
    bbox(-4.7,-4.0,2.1,3.7,2.2,2.3,mat((0.1,0.1,0.1),0.5)); 
    bbox(-4.5,-4.2,2.5,3.2,3.1,3.35,mat((0.05,0.05,0.05),0.3)) ; bbox(-4.45,-4.2,2.55,3.15,3.12,3.3,mat((0.08,0.1,0.12),0.1))
    box((-4.35,3.65,1.3),(0.1,0.08,0.4),mat((0.1,0.1,0.1)))
    # trash bags & crates
    for p in ((-3.8,6,0.3),(-3.5,6.7,0.25),(-3.9,11,0.3),(-3.6,12,0.25)):
        bpy.ops.mesh.primitive_uv_sphere_add(radius=p[2],location=(p[0],p[1],p[2]*0.9)); o=bpy.context.object; o.data.materials.append(mat((0.02,0.02,0.025),0.3))
    bbox(-4.3,-3.2,4.3,5.5,0,0.7,mat((0.25,0.18,0.1),0.8)); 
    # barrel fire mid-right
    cyl((2.6,5.5,0.45),0.45,0.9,mat((0.3,0.1,0.04),0.6,metal=0.6))
    bpy.ops.mesh.primitive_uv_sphere_add(radius=0.34,location=(2.6,5.5,0.95)); o=bpy.context.object; o.scale=(1,1,0.6); o.data.materials.append(mat((1,0.4,0.05),0.5,emit=(1,0.4,0.05),es=25))
    box((2.6,5.5,1.35),(0.15,0.15,0.5),mat((1,0.55,0.1),0.5,emit=(1,0.5,0.1),es=20))
    light('POINT',(2.6,5.0,1.3),600,(1,0.45,0.12),0.3)
    # dumpster and chain link far right
    bbox(2.2,4.5,10,12.5,0,1.5,mat((0.1,0.2,0.12),0.6,metal=0.5)); bbox(2.2,4.5,9.95,12.55,1.5,1.6,mat((0.06,0.1,0.07),0.6))
    for i in range(14):
        bbox(0.5+i*0.0,0.55,13+i*0.0,13.05,0,2.6,mat((0.3,0.3,0.32),0.5,metal=1)) if False else None
    fx=mat((0.45,0.47,0.5),0.5,metal=1)
    for yy in [x*0.4 for x in range(0,12)]:
        bbox(0.5,0.54,14+yy,14.04+yy,0,2.4,fx)
    bbox(0.5,0.54,14,18.8,2.35,2.4,fx); bbox(0.5,0.54,14,18.8,1.2,1.23,fx)
    # sodium lamp mid-left far (works) + fill
    box((-4.2,14,6),(0.5,0.3,0.15),mat((1,0.7,0.3),0.5,emit=(1,0.7,0.3),es=15)); light('POINT',(-3.5,13,5.8),1200,(1,0.65,0.3),0.4)
    light('POINT',(0,-3,6),700,(0.45,0.55,1),1.0)
    light('POINT',(0,8,7),1200,(0.4,0.5,0.9),1.0)
    light('POINT',(-2.5,3.2,3.4),500,(0.9,0.8,0.6),0.3)
    camera(); return sc

def street():
    sc=reset(world=(0.05,0.05,0.1),ws=0.7)
    road=wetfloor((0.035,0.035,0.04),(0.09,0.09,0.09),puddle=0.04,scale=0.3)
    bbox(-30,30,-8,4.2,-0.15,0,road)
    bbox(-30,30,4.2,12,-0.15,0.18,mat((0.1,0.1,0.11),0.5))  # sidewalk
    bbox(-30,30,4.05,4.2,-0.15,0.18,mat((0.18,0.18,0.18),0.8)) # curb
    # crack lines
    for i,x in enumerate([-6,-2.5,1,4.5]): bbox(x,x+0.04,-2,4,0,0.005,mat((0.01,0.01,0.01)))
    # storefronts
    random.seed(5); x=-12; facs=[mat((0.12,0.05,0.035),0.9),mat((0.07,0.065,0.08),0.9),mat((0.05,0.07,0.09),0.9),mat((0.12,0.09,0.06),0.9),mat((0.05,0.05,0.07),0.9)]
    bi=0; bld=[]
    while x<12:
        w=random.choice([3.6,4.2,4.8]); h=random.choice([6.5,9,9]); fm=facs[bi%5]; bi+=1
        yb=7+random.choice([0,0.3])
        bbox(x,x+w,yb,yb+5,0,h,fm)
        yf=yb-0.02
        # shop window / shutter ground floor
        kind=bi%3
        if kind==0: # roll shutter
            bbox(x+0.2,x+w-0.2,yf-0.1,yf,0.2,2.8,mat((0.2,0.21,0.23),0.5,metal=0.8))
            for z in [0.35+0.12*k for k in range(20)]: bbox(x+0.2,x+w-0.2,yf-0.14,yf-0.1,z,z+0.03,mat((0.07,0.07,0.08),0.6))
            bbox(x+0.6,x+1.8,yf-0.2,yf-0.1,0.2,1.2,mat((0.03,0.03,0.03),0.6)) if False else None
        elif kind==1: # shot-up window, warm lit inside
            bbox(x+0.3,x+w-0.3,yf-0.05,yf,0.5,2.7,mat((0.4,0.25,0.1),0.4,emit=(1,0.6,0.25),es=1.0))
            for k in range(6): bbox(x+0.6+k*0.4,x+0.64+k*0.4,yf-0.09,yf-0.05,0.5+random.random()*1.5,0.5+random.random()*1.5+0.4,mat((0.02,0.02,0.02)))
        else: # boarded
            bbox(x+0.3,x+w-0.3,yf-0.05,yf,0.4,2.7,mat((0.1,0.07,0.05),0.9))
            for k in range(4): bbox(x+0.3,x+w-0.3,yf-0.1,yf-0.05,0.6+k*0.55,0.8+k*0.55,mat((0.18,0.13,0.08),0.9))
        # upper windows
        for fl in range(1,int(h//3.0)):
            for k in range(int(w//1.6)):
                lit=random.random()<0.25
                c=random.choice([(1,0.7,0.3),(0.5,0.9,1),(1,0.4,0.7)])
                bbox(x+0.5+k*1.5,x+1.3+k*1.5,yf-0.05,yf,fl*3+0.4,fl*3+1.8,mat((0.5,0.5,0.5),0.3,emit=c,es=3) if lit else mat((0.02,0.025,0.035),0.1))
        # awning/cornice
        bbox(x-0.05,x+w+0.05,yf-0.4,yf,2.9,3.1,mat((0.06,0.06,0.07),0.8))
        x+=w+0.1
    # cyan neon sign on a building (flicker shape = broken segments)
    cy=mat((0.1,0.9,1),0.4,emit=(0.1,0.9,1),es=16)
    bbox(-1.7,-1.55,6.5,6.6,3.2,5.6,cy); bbox(-1.7,-0.6,6.5,6.6,5.45,5.6,cy); bbox(-1.7,-0.6,6.5,6.6,3.2,3.35,cy); bbox(-0.75,-0.6,6.5,6.6,3.2,4.0,cy)
    bbox(-1.25,-1.0,6.5,6.6,4.0,4.6,cy) if False else None
    bbox(-1.7,-0.6,6.62,6.66,3.1,5.7,mat((0.03,0.05,0.06),0.5))
    light('POINT',(-1.1,5.5,4.4),700,(0.1,0.85,1),0.4)
    # streetlights: working (left), dead (right)
    sl=mat((0.12,0.12,0.14),0.5,metal=1)
    cyl((-4.5,4.6,3.2),0.08,6.4,sl); bbox(-4.5,-3.4,4.5,4.7,6.3,6.4,sl)
    box((-3.5,4.6,6.15),(0.7,0.35,0.15),mat((1,0.7,0.3),0.4,emit=(1,0.7,0.3),es=20)); light('SPOT',(-3.5,4.6,6.0),2200,(1,0.65,0.3),0.3,spot=2.2,blend=0.8)
    cyl((5.0,4.6,3.2),0.08,6.4,sl); bbox(4.0,5.0,4.5,4.7,6.3,6.4,sl); box((4.2,4.6,6.15),(0.7,0.35,0.15),mat((0.08,0.08,0.08),0.2))
    # trash, barrels on sidewalk, graffiti-ish colored boxes
    cyl((-7,5.2,0.55),0.4,0.8,mat((0.15,0.25,0.15),0.6,metal=0.5)); cyl((2.5,5.5,0.5),0.35,0.7,mat((0.3,0.15,0.08),0.6,metal=0.5))
    bbox(-9,-7.5,4.5,5.3,0.18,0.9,mat((0.15,0.12,0.1),0.9))
    bbox(0.5,2.2,5.0,5.3,0.18,0.55,mat((0.2,0.2,0.22),0.5))
    # burned-out car far right
    ch=mat((0.03,0.025,0.025),0.6,metal=0.3); rust=mat((0.14,0.05,0.02),0.8)
    bbox(5.5,10,2.0,3.9,0.45,1.15,rust); bbox(6.6,9.0,2.1,3.8,1.15,1.8,ch)
    bbox(6.7,8.9,2.05,2.08,1.25,1.7,mat((0.01,0.01,0.01),0.1))
    for wx in (6.3,9.0): cyl((wx,1.95,0.4),0.4,0.3,mat((0.01,0.01,0.01),0.8),rot=(math.pi/2,0,0))
    box((7.5,2.0,0.9),(1.2,0.2,0.2),mat((1,0.4,0.05),0.5,emit=(1,0.3,0.05),es=8)); light('POINT',(7.5,2.5,1.0),150,(1,0.4,0.1),0.3)
    # background distant skyline above roofs
    skyline(30,-30,30,14,24,0,9,pw=0.5,antenna=0.3)
    # fill / ambient
    light('POINT',(0,-3,6),350,(0.5,0.6,1),1)
    light('POINT',(-8,3,5),500,(1,0.6,0.35),0.6)
    camera(); return sc

def counter():
    sc=reset(world=(0.04,0.04,0.08),ws=0.6)
    tile=wetfloor((0.07,0.06,0.06),(0.14,0.12,0.11),puddle=0.12,scale=0.5)
    bbox(-14,14,-6,30,-0.1,0,tile)
    # awning ceiling and posts
    can=mat((0.18,0.07,0.05),0.9)
    bbox(-14,14,-1,7.2,3.5,3.7,can)
    for x in (-7.5,7.5): bbox(x-0.1,x+0.1,0.3,0.5,0,3.5,mat((0.08,0.06,0.05),0.7))
    # back structure: left half wall with shelves, right half opening to plaza
    wallm=mat((0.14,0.1,0.08),0.9)
    bbox(-14,0.5,7,7.4,0,5,wallm); bbox(0.5,14,7,7.4,3.4,5,wallm)
    bbox(-14,-13.8,2,7.4,0,5,wallm) 
    # shelves + jars
    random.seed(3)
    for z in (1.6,2.2,2.8):
        bbox(-7,0,6.5,6.95,z,z+0.05,mat((0.25,0.15,0.08),0.7))
        for k in range(14):
            h=random.uniform(0.2,0.4)
            c=random.choice([(0.6,0.3,0.1),(0.2,0.5,0.2),(0.5,0.1,0.1),(0.7,0.6,0.3)])
            cyl((-6.7+k*0.5,6.7,z+0.05+h/2),0.12,h,mat((0.3,0.3,0.3),0.1,emit=c,es=0.8))
    # stove/prep behind counter + steaming pots
    bbox(-6,-0.5,4.6,6.2,0,1.0,mat((0.1,0.1,0.11),0.4,metal=0.8))
    for x in (-5,-3.4,-1.8):
        cyl((x,5.4,1.35),0.5,0.7,mat((0.4,0.4,0.42),0.3,metal=1))
        bpy.ops.mesh.primitive_uv_sphere_add(radius=0.45,location=(x,5.4,1.9)); o=bpy.context.object; o.scale=(1,1,1.3); o.data.materials.append(mat((1,0.75,0.45),1,emit=(0.9,0.5,0.25),es=1.1,key='steam'))
        light('POINT',(x,5.0,1.9),90,(1,0.7,0.4),0.3)
    # counter (top ~ z=1.0 at y 3..4.4)
    bbox(-14,14,3.0,4.4,0,1.0,mat((0.16,0.1,0.07),0.7)); bbox(-14,14,2.95,4.5,1.0,1.08,mat((0.35,0.22,0.12),0.3))
    bbox(-14,14,2.92,2.97,0.1,0.14,mat((1,0.6,0.2),0.5,emit=(1,0.55,0.15),es=3))
    # bowls, stools, chopsticks on counter
    for x in (-2,0.5,2.5,4.5,6.5): cyl((x,3.7,1.15),0.2,0.12,mat((0.9,0.9,0.85),0.3)) 
    for x in (-9.5,9.5): cyl((x,2.0,0.35),0.28,0.7,mat((0.12,0.1,0.1),0.6))
    # dead red paper lantern
    for x,z in ((-3.2,2.9),(3.0,2.8)):
        bpy.ops.mesh.primitive_uv_sphere_add(radius=0.4,location=(x,3.4,z)); o=bpy.context.object; o.scale=(1,1,1.2); o.data.materials.append(mat((0.45,0.04,0.03),0.8,emit=(0.5,0.03,0.02),es=0.5 if x<0 else 0.0))
        cyl((x,3.4,3.35),0.01,0.3,mat((0.05,0.05,0.05)))
    # hanging bulbs warm
    for x in (-6,-3,0,3,6):
        box((x,3.6,3.2),(0.15,0.15,0.2),mat((1,0.8,0.5),0.3,emit=(1,0.75,0.4),es=25)); light('POINT',(x,3.6,3.1),400,(1,0.75,0.45),0.2)
    # plaza visible through right opening
    bbox(-30,30,7.4,70,-0.12,-0.02,wetfloor((0.05,0.05,0.06),(0.1,0.1,0.1),puddle=0.05,scale=0.3))
    skyline(24,-14,26,9,18,0,21,pw=0.55,antenna=0.2)
    box((4,12,0.9),(0.2,0.2,1.8),mat((0.1,0.1,0.1))); 
    for (x,y,c,sz) in ((9,12,(1,0.1,0.6),(3,0.1,0.3)),(2,16,(0.1,0.9,1),(0.3,0.1,3))):
        box((x,y,3.5),sz,mat((0.1,0.1,0.1),0.4,emit=c,es=14))
    light('POINT',(5,9,3),4000,(0.9,0.5,0.9),0.5); light('POINT',(3,14,2),2000,(1,0.65,0.3),0.5)
    box((6,10,5),(0.5,0.3,0.15),mat((1,0.7,0.3),0.4,emit=(1,0.7,0.3),es=15)); light('POINT',(6,10,4.9),3500,(1,0.65,0.3),0.4)
    light('POINT',(0,-2,3),400,(0.55,0.6,1),1)
    camera(); return sc

def docks():
    sc=reset(world=(0.04,0.06,0.1),ws=0.7)
    # pier deck planks
    deck=bpy.data.materials.new('deck'); deck.use_nodes=True; nt=deck.node_tree; b=nt.nodes['Principled BSDF']
    tc=nt.nodes.new('ShaderNodeTexCoord'); wv=nt.nodes.new('ShaderNodeTexWave'); wv.wave_type='BANDS'; wv.bands_direction='Y'; wv.inputs['Scale'].default_value=1.7; wv.inputs['Distortion'].default_value=1.0; wv.inputs['Detail'].default_value=3
    nt.links.new(tc.outputs['Object'],wv.inputs['Vector'])
    r=nt.nodes.new('ShaderNodeValToRGB'); r.color_ramp.elements[0].color=(0.09,0.06,0.04,1); r.color_ramp.elements[1].color=(0.2,0.14,0.09,1); r.color_ramp.elements[0].position=0.3; r.color_ramp.elements[1].position=0.55
    nt.links.new(wv.outputs['Fac'],r.inputs[0]); nt.links.new(r.outputs[0],b.inputs['Base Color']); b.inputs['Roughness'].default_value=0.35
    bbox(-10,10,-6,7,-0.2,0,deck)
    for y in (-1,2.5,5.5): bbox(-10,10,y,y+0.06,0,0.01,mat((0.03,0.02,0.015),0.9))
    # water
    wat=mat((0.01,0.02,0.035),0.03,metal=0.2)
    bbox(-80,80,7,120,-0.8,-0.7,wat)
    bbox(-80,-10,-6,7,-0.8,-0.7,wat); bbox(10,80,-6,7,-0.8,-0.7,wat)
    # pier edge/bollards/rail
    bbox(-10,10,6.8,7.0,0,0.4,mat((0.1,0.08,0.06),0.8))
    for x in (-3,4,8): cyl((x,6.4,0.3),0.22,0.5,mat((0.05,0.05,0.06),0.5,metal=1))
    # containers left stack
    cc=[(0.45,0.1,0.07),(0.1,0.25,0.35),(0.5,0.35,0.08),(0.12,0.3,0.15)]
    ci=0
    for lvl in range(3):
        for k in range(2):
            x0=-11.7+k*3.0
            c=cc[(ci:=ci+1)%4]; cm=mat(c,0.5,metal=0.4)
            bbox(x0,x0+2.9,3.0,5.4,lvl*2.6,lvl*2.6+2.5,cm)
            for rb in range(12): bbox(x0+0.1+rb*0.24,x0+0.15+rb*0.24,2.97,3.0,lvl*2.6+0.1,lvl*2.6+2.4,mat((c[0]*0.5,c[1]*0.5,c[2]*0.5),0.6))
    bbox(-11.7,-5.8,3.0,5.4,7.8,8.0,mat((0.03,0.03,0.04)))
    # dock lights
    for x,y in ((1.5,5.0),(7,5.5),(-4.3,2.2)):
        cyl((x,y,2.5),0.07,5,mat((0.12,0.12,0.13),0.5,metal=1)); box((x,y-0.2,5.0),(0.6,0.4,0.15),mat((1,0.8,0.5),0.4,emit=(1,0.8,0.5),es=20))
        light('SPOT',(x,y-0.3,4.9),2500,(1,0.8,0.55),0.3,spot=2.0,blend=0.8)
    # cranes far across the bay
    cm=mat((0.03,0.03,0.04),0.6,metal=0.3)
    for cx in (-4,8):
        for lx in (-2.5,2.5): bbox(cx+lx-0.2,cx+lx+0.2,40,40.4,0,13,cm)
        bbox(cx-3.2,cx+3.2,40,40.4,13,13.5,cm); bbox(cx-3.2,cx+12,40,40.4,13.5,14.1,cm) 
        for t in range(6): bbox(cx-2.5+t*1.2,cx-2.4+t*1.2,40,40.4,14.1,15.2,cm)
        box((cx+11.5,39.8,14.4),(0.4,0.3,0.3),mat((1,0.1,0.05),0.5,emit=(1,0.1,0.05),es=40))
        bbox(cx-3.2,cx+3.2,39.9,40.5,13.5,14.1,cm)
    # opposite shore: container stacks + skyline + glow
    for i in range(14):
        bbox(-30+i*4.5,-27+i*4.5,45,48,0,random.Random(i).choice([2.5,5,7.5]),mat(random.Random(i).choice(cc),0.8))
    skyline(110,-90,90,6,22,0,17,pw=0.5,depth=12,antenna=0.35)
    bbox(-160,160,140,141,0,60,mat((0.2,0.12,0.14),1,emit=(0.5,0.25,0.18),es=0.55))
    # boat/ buoy lights
    for x,c in ((-12,(1,0.1,0.1)),(14,(0.1,1,0.2))):
        box((x,30,0.6),(0.3,0.3,0.3),mat(c,0.5,emit=c,es=30))
    light('POINT',(0,-3,6),600,(0.5,0.6,1),1.0); light('POINT',(-8,10,4),2000,(1,0.55,0.3),1)
    camera(); return sc

def roof():
    sc=reset(world=(0.045,0.055,0.11),ws=0.8)
    tar=wetfloor((0.03,0.03,0.035),(0.08,0.08,0.085),puddle=0.1,scale=0.4)
    bbox(-14,14,-6,5.5,-0.2,0,tar)
    # parapet across back + side returns
    conc=mat((0.14,0.14,0.15),0.85)
    bbox(-14,14,5.2,5.7,0,1.1,conc); bbox(-14,14,5.0,5.9,1.1,1.2,mat((0.2,0.2,0.21),0.8))
    bbox(-12,-11.6,-6,5.5,0,1.1,conc) 
    # AC units left
    for (x,y,w) in ((-8.5,2.8,2.4),(-6.2,3.5,1.6)):
        bbox(x-w/2,x+w/2,y-0.9,y+0.9,0,1.5,mat((0.3,0.31,0.33),0.5,metal=0.5))
        for g in range(5): bbox(x-w/2+0.2+g*(w-0.4)/5,x-w/2+0.3+g*(w-0.4)/5,y-0.92,y-0.9,0.25,1.2,mat((0.05,0.05,0.06)))
        cyl((x,y,1.58),0.5,0.1,mat((0.1,0.1,0.1),0.5,metal=1))
    cyl((-7.3,4.5,1.0),0.1,2.0,mat((0.2,0.2,0.2),0.5,metal=1),rot=(math.pi/2,0,0))
    # water tower right, partially cropped
    wm=mat((0.2,0.12,0.08),0.7)
    for lx,ly in ((6,3),(8.4,3),(6,5),(8.4,5)): bbox(lx-0.1,lx+0.1,ly-0.1,ly+0.1,0,3.0,mat((0.12,0.1,0.09),0.7))
    bbox(5.9,8.5,3,3.1,1.5,4.5,mat((0.1,0.1,0.1),0.7)) if False else None
    cyl((7.0,4,4.3),1.6,2.6,wm,verts=24); cyl((7.0,4,5.7),1.6,0.2,mat((0.15,0.1,0.08)),verts=24)
    for hz in (3.5,4.3,5.1): cyl((7.2,4,hz),1.64,0.08,mat((0.08,0.08,0.08),0.5,metal=1),verts=24)
    # stairwell bulkhead w/ door + lamp (back-left)
    bbox(-4.6,-2.6,3.0,5.0,0,3.2,mat((0.08,0.08,0.09),0.85)); bbox(-4.2,-3.2,2.9,3.0,0,2.1,mat((0.22,0.25,0.25),0.5,metal=0.6))
    box((-3.7,2.8,2.5),(0.35,0.2,0.2),mat((1,0.75,0.4),0.4,emit=(1,0.75,0.4),es=20)); light('SPOT',(-3.7,2.7,2.4),700,(1,0.7,0.35),0.2,spot=2.4,blend=0.8)
    # vents, pipes, antenna mast on the parapet
    for x in (-1,1.5,3): cyl((x,4.6,0.7),0.2,1.4,mat((0.2,0.2,0.22),0.5,metal=1))
    box((0.5,4.9,0.4),(0.8,0.5,0.8),mat((0.2,0.12,0.08),0.8))
    # skyline beyond
    skyline(22,-30,30,4,9,0,4,pw=0.55,depth=7,antenna=0.3)
    skyline(38,-50,50,9,20,0,8,pw=0.5,depth=9,antenna=0.5)
    skyline(65,-80,80,16,34,0,12,pw=0.5,depth=10,antenna=0.6)
    bbox(-100,100,80,81,0,60,mat((0.15,0.1,0.14),1,emit=(0.4,0.15,0.2),es=0.5))
    light('POINT',(-6,3,0.8),500,(1,0.5,0.3),0.4)
    light('POINT',(0,-4,6),2500,(0.5,0.6,1),1)
    light('POINT',(3,8,3),900,(1,0.2,0.55),1.0); light('POINT',(-3,10,4),700,(0.1,0.8,1),1.0)
    camera(); return sc

SC={'bay':bay,'alley':alley,'street':street,'counter':counter,'docks':docks,'roof':roof}
def run(name,samples=48,scale_check=False,**kw):
    SC[name]()
    if scale_check:
        box((0,0,0.9),(0.5,0.02,1.8),mat((1,0,1),1,emit=(1,0,1),es=5,key='mag'))
        render(name+'_scale',samples=8)
        im=Image.open(f'{OUT}/{name}_scale.png').convert('RGB')
        top=next(y for y in range(180) if (lambda p:p[0]>150 and p[2]>150 and p[1]<110)(im.getpixel((160,y))))
        print(name,'scale top row',top,'height',160-top)
        return
    render(name,samples=samples,**kw)
if __name__=='__main__':
    run(sys.argv[1],scale_check=('scale' in sys.argv),samples=int(os.environ.get('S',48)))
