import bpy, math, random, time, os
import tempfile
OUT=os.path.join(tempfile.gettempdir(),'gz_bg320')
RS=1   # 1 -> 320x180, 2 -> 640x360
V=GZ_V    # base|day|rain|fire
LM=1.0; EM=1.0; TINT=(1,1,1)
SUFFIX={'base':'','day':'_day','rain':'_rain','fire':'_fire'}
CAM_Z=2.23; CAM_D=10.34; LENS=35
def reset(world=(0.03,0.04,0.08),ws=0.6,day_world=(0.5,0.62,0.82),day_ws=1.4):
    global LM,EM,TINT
    LM=1.0; EM=1.0; TINT=(1,1,1)
    if V=='day': world=day_world; ws=day_ws; LM=0.12; EM=0.2
    elif V=='rain': world=(world[0]*0.5,world[1]*0.65,world[2]*0.9); ws=ws*0.8; LM=0.85; EM=0.9; TINT=(0.7,0.85,1.15)
    elif V=='fire': world=(world[0]*0.8,world[1]*0.6,world[2]*0.5); LM=0.8; TINT=(1.0,0.9,0.8)
    for o in list(bpy.data.objects): bpy.data.objects.remove(o,do_unlink=True)
    for coll in (bpy.data.meshes,bpy.data.materials,bpy.data.lights,bpy.data.cameras,bpy.data.worlds,bpy.data.curves):
        for d in list(coll):
            try: coll.remove(d)
            except Exception: pass
    _mc.clear() if '_mc' in globals() else None
    sc=bpy.context.scene
    sc.render.engine='BLENDER_EEVEE'; sc.render.filter_size=0.35
    try: sc.eevee.taa_render_samples=16
    except Exception: pass
    try: sc.eevee.use_volumetric_shadows=True
    except Exception: pass
    sc.render.resolution_x=320*RS; sc.render.resolution_y=180*RS; sc.cycles.volume_bounces=1
    sc.view_settings.view_transform='Standard'
    sc.cycles.max_bounces=4; sc.cycles.glossy_bounces=3
    w=bpy.data.worlds.new('w'); sc.world=w; w.use_nodes=True
    b=w.node_tree.nodes['Background']; b.inputs[0].default_value=(*world,1); b.inputs[1].default_value=ws
    if V=='day':
        bpy.ops.object.light_add(type='SUN',rotation=(-math.radians(34),0,math.radians(14))); l=bpy.context.object; l.data.energy=5.0; l.data.color=(1,0.93,0.8); l.data.angle=0.05
    return sc
_mc={}
def mat(col,rough=0.6,emit=None,es=4,metal=0,key=None):
    es=es*EM
    k=(key,V) if key else (tuple(col),rough,emit,es,metal)
    if k in _mc: return _mc[k]
    m=bpy.data.materials.new('m'); m.use_nodes=True; b=m.node_tree.nodes['Principled BSDF']
    b.inputs['Base Color'].default_value=(*col,1); b.inputs['Roughness'].default_value=rough; b.inputs['Metallic'].default_value=metal
    if emit:
        b.inputs['Emission Color'].default_value=(*emit,1); b.inputs['Emission Strength'].default_value=es
    _mc[k]=m; return m
def noisemat(c1,c2,rough=0.8,scale=20,emit=None,es=0,metal=0,rough2=None):
    """two-color noise textured material (brick/concrete grit)"""
    m=bpy.data.materials.new('n'); m.use_nodes=True; nt=m.node_tree; b=nt.nodes['Principled BSDF']
    tc=nt.nodes.new('ShaderNodeTexCoord'); n=nt.nodes.new('ShaderNodeTexNoise'); n.inputs['Scale'].default_value=scale; n.inputs['Detail'].default_value=8
    mp=nt.nodes.new('ShaderNodeMapping')
    nt.links.new(tc.outputs['Object'],mp.inputs[0]); nt.links.new(mp.outputs[0],n.inputs['Vector'])
    r=nt.nodes.new('ShaderNodeValToRGB'); r.color_ramp.elements[0].color=(*c1,1); r.color_ramp.elements[1].color=(*c2,1)
    nt.links.new(n.outputs['Fac'],r.inputs[0]); nt.links.new(r.outputs[0],b.inputs['Base Color'])
    b.inputs['Roughness'].default_value=rough; b.inputs['Metallic'].default_value=metal
    return m
def brickmat(c1=(0.32,0.09,0.06),c2=(0.14,0.04,0.03),mortar=(0.18,0.16,0.14),scale=(1,1,1),rot=(math.pi/2,0,0),bs=2.5,plane='xz',bw=0.5,rh=0.25,off=0.5,ms=0.02,rough=0.85):
    m=bpy.data.materials.new('brick'); m.use_nodes=True; nt=m.node_tree; b=nt.nodes['Principled BSDF']
    tc=nt.nodes.new('ShaderNodeTexCoord'); br=nt.nodes.new('ShaderNodeTexBrick')
    br.inputs['Color1'].default_value=(*c1,1); br.inputs['Color2'].default_value=(*c2,1); br.inputs['Mortar'].default_value=(*mortar,1)
    br.inputs['Scale'].default_value=4; br.inputs['Mortar Size'].default_value=ms; br.inputs['Brick Width'].default_value=bw; br.inputs['Row Height'].default_value=rh
    br.offset=off
    mp=nt.nodes.new('ShaderNodeMapping'); mp.inputs['Scale'].default_value=scale; mp.inputs['Rotation'].default_value=rot; br.inputs['Scale'].default_value=bs
    if plane=='yz':
        sp=nt.nodes.new('ShaderNodeSeparateXYZ'); cb=nt.nodes.new('ShaderNodeCombineXYZ')
        nt.links.new(tc.outputs['Object'],sp.inputs[0]); nt.links.new(sp.outputs['Y'],cb.inputs['X']); nt.links.new(sp.outputs['Z'],cb.inputs['Y']); nt.links.new(sp.outputs['X'],cb.inputs['Z'])
        mp.inputs['Rotation'].default_value=(0,0,0); nt.links.new(cb.outputs[0],mp.inputs[0])
    else: nt.links.new(tc.outputs['Object'],mp.inputs[0])
    nt.links.new(mp.outputs[0],br.inputs['Vector'])
    nt.links.new(br.outputs['Color'],b.inputs['Base Color']); b.inputs['Roughness'].default_value=rough
    return m
def tilemat(c1,c2,grout,size=0.3,plane='xz',rough=0.3):
    return brickmat(c1,c2,grout,bs=1.0/size,plane=plane,bw=1.0,rh=1.0,off=0.0,ms=0.04,rough=rough)
def wetfloor(c1=(0.05,0.05,0.06),c2=(0.12,0.12,0.13),puddle=0.06,scale=0.8,metal=0.0):
    """concrete/asphalt with noise driven roughness: puddles are mirror-like"""
    m=bpy.data.materials.new('wet'); m.use_nodes=True; nt=m.node_tree; b=nt.nodes['Principled BSDF']
    tc=nt.nodes.new('ShaderNodeTexCoord'); n=nt.nodes.new('ShaderNodeTexNoise'); n.inputs['Scale'].default_value=scale; n.inputs['Detail'].default_value=6
    n2=nt.nodes.new('ShaderNodeTexNoise'); n2.inputs['Scale'].default_value=30; n2.inputs['Detail'].default_value=8
    nt.links.new(tc.outputs['Object'],n.inputs['Vector']); nt.links.new(tc.outputs['Object'],n2.inputs['Vector'])
    p0,p1=(0.42,0.55)
    if V=='rain': p0,p1=(0.66,0.80); puddle=min(puddle,0.03); c1=tuple(c*0.7 for c in c1); c2=tuple(c*0.8 for c in c2)
    if V=='day': p0,p1=(0.28,0.38); puddle=0.2; c1=tuple(c*1.5 for c in c1); c2=tuple(c*1.6 for c in c2)
    r=nt.nodes.new('ShaderNodeValToRGB'); r.color_ramp.elements[0].position=p0; r.color_ramp.elements[0].color=(puddle,puddle,puddle,1)
    r.color_ramp.elements[1].position=p1; r.color_ramp.elements[1].color=(0.55,0.55,0.55,1)
    nt.links.new(n.outputs['Fac'],r.inputs[0]); nt.links.new(r.outputs[0],b.inputs['Roughness'])
    cr=nt.nodes.new('ShaderNodeValToRGB'); cr.color_ramp.elements[0].color=(*c1,1); cr.color_ramp.elements[1].color=(*c2,1)
    nt.links.new(n2.outputs['Fac'],cr.inputs[0]); nt.links.new(cr.outputs[0],b.inputs['Base Color'])
    b.inputs['Metallic'].default_value=metal
    return m
def box(loc,size,m,rot=(0,0,0)):
    """loc center, size full dims (x,y,z)"""
    bpy.ops.mesh.primitive_cube_add(location=loc,rotation=rot); o=bpy.context.object
    o.scale=(size[0]/2,size[1]/2,size[2]/2); o.data.materials.append(m)
    bpy.ops.object.transform_apply(location=False,rotation=False,scale=True); return o
def bbox(x0,x1,y0,y1,z0,z1,m):
    return box(((x0+x1)/2,(y0+y1)/2,(z0+z1)/2),(x1-x0,y1-y0,z1-z0),m)
def cyl(loc,r,h,m,rot=(0,0,0),verts=16):
    bpy.ops.mesh.primitive_cylinder_add(radius=r,depth=h,location=loc,rotation=rot,vertices=verts); o=bpy.context.object; o.data.materials.append(m); return o
def light(kind,loc,energy,col=(1,1,1),size=0.3,rot=None,spot=1.2,blend=0.5):
    bpy.ops.object.light_add(type=kind,location=loc,rotation=rot or (0,0,0)); l=bpy.context.object; d=l.data
    d.energy=energy*LM; d.color=tuple(min(1,c*t) for c,t in zip(col,TINT))
    if kind=='POINT': d.shadow_soft_size=size
    if kind=='SPOT': d.spot_size=spot; d.spot_blend=blend; d.shadow_soft_size=size
    if kind=='AREA': d.size=size
    return l
def lamp_down(loc,energy,col,spot=1.6):
    return light('SPOT',loc,energy,col,0.2,(0,0,0),spot,0.7)
def seg_digit(ch,cx,y,z,h,m,depth=0.05):
    """clean connected 7-segment digit, centered (cx,z), height h, facing -y"""
    w=h*0.52; t=h*0.115
    if ch=='1':
        box((cx+w/2-t/2,y,z),(t,depth,h),m); box((cx+w/2-t*1.3,y,z+h/2-t*1.1),(t*1.8,depth*0.9,t),m); return
    segs='abcdg'
    for s_ in segs:
        if s_ in 'adg': box((cx,y,z+{'a':h/2-t/2,'g':0,'d':-h/2+t/2}[s_]),(w,depth,t),m)
        if s_=='b': box((cx+w/2-t/2,y,z+h/4-t*0.5),(t,depth*0.9,h/2-t),m)
        if s_=='c': box((cx+w/2-t/2,y,z-h/4+t*0.5),(t,depth*0.9,h/2-t),m)
def digits31(x,y,z,h,m,depth=0.05):
    """clean 7-seg '31' centered at x, facing -y"""
    w=h*0.55
    seg_digit('3',x-w*0.75,y,z,h,m,depth); seg_digit('1',x+w*0.75,y,z,h,m,depth)
def person_box(m=None):
    return box((0,0,0.9),(0.5,0.3,1.8),m or mat((0.5,0.5,0.5),0.8))
def camera(x=0,y=None,z=CAM_Z,d=CAM_D,lens=LENS,feet_y=0.0):
    y=feet_y-d if y is None else y
    bpy.ops.object.camera_add(location=(x,y,z),rotation=(math.pi/2,0,0)); c=bpy.context.object
    c.data.lens=lens; c.data.sensor_width=36; bpy.context.scene.camera=c; return c
def render(name,samples=48,gamma=1.0,lift=1.0,ncol=128,outdir=None):
    sc=bpy.context.scene
    for m in bpy.data.materials:
        if m.use_nodes:
            for n in m.node_tree.nodes:
                if n.type=='BSDF_PRINCIPLED' and n.inputs['Metallic'].default_value<0.5:
                    if not n.inputs['Roughness'].is_linked: n.inputs['Roughness'].default_value=max(0.6,n.inputs['Roughness'].default_value)
    outdir=outdir or OUT; os.makedirs(outdir,exist_ok=True)
    p=os.path.join(outdir,name+'.png'); sc.render.filepath=p; t=time.time()
    bpy.ops.render.render(write_still=True)
    GZ_LOG.append((name,round(time.time()-t,1)))
    return p
def measure_box(name):
    """find top of gray test box: bright-gray column near x=160"""
    im=Image.open(f'{OUT}/{name}.png').convert('RGB')
    return im

def windows(x0,x1,z0,z1,y,nx,nz,prob,sw,sh,seed=1,cols=None,face=-1,dark=(0.02,0.03,0.05)):
    random.seed(seed); cols=cols or [(1,0.7,0.3),(1,0.8,0.5),(0.4,0.9,1),(1,0.5,0.8)]
    for i in range(nx):
        for j in range(nz):
            x=x0+(i+0.5)*(x1-x0)/nx; z=z0+(j+0.5)*(z1-z0)/nz
            if random.random()<prob:
                c=random.choice(cols); m=mat((0.1,0.1,0.1),0.5,emit=c,es=random.choice([2,3,5]))
            else: m=mat(dark,0.3)
            box((x,y,z),(sw,0.08,sh),m)
def check_scale(sc_name):
    """re-render scene quickly with a matte emissive magenta 1.8m box on the feet line; returns top row"""
    pass

def haze(x0,x1,y0,y1,z0,z1,density=0.03,col=(1,0.5,0.2),emit=0.0,aniso=0.3):
    o=bbox(x0,x1,y0,y1,z0,z1,mat((0,0,0)))
    m=bpy.data.materials.new('haze'); m.use_nodes=True; nt=m.node_tree
    for n in list(nt.nodes):
        if n.type=='BSDF_PRINCIPLED': nt.nodes.remove(n)
    v=nt.nodes.new('ShaderNodeVolumePrincipled'); v.inputs['Color'].default_value=(*col,1); v.inputs['Density'].default_value=density
    v.inputs['Anisotropy'].default_value=aniso
    if emit:
        v.inputs['Emission Strength'].default_value=emit; v.inputs['Emission Color'].default_value=(*col,1)
    out=nt.nodes['Material Output']; nt.links.new(v.outputs[0],out.inputs['Volume'])
    o.data.materials.clear(); o.data.materials.append(m); return o
def flames(x,y,z,s=1.0,seed=0):
    """cluster of tall emissive flame blobs"""
    rnd=random.Random(seed)
    cols=[(1,0.18,0.02),(1,0.4,0.05),(1,0.62,0.15),(1,0.85,0.4)]
    for i in range(7):
        c=cols[i%4]; dx=rnd.uniform(-0.25,0.25)*s; dy=rnd.uniform(-0.2,0.2)*s; hh=rnd.uniform(0.5,1.3)*s
        bpy.ops.mesh.primitive_uv_sphere_add(radius=0.2*s,location=(x+dx,y+dy,z+hh*0.5))
        o=bpy.context.object; o.scale=(rnd.uniform(0.7,1.2),0.8,hh/0.2*0.5); o.data.materials.append(mat((1,0.3,0.05),0.5,emit=c,es=14,key=('fl',i%4,V)))
def fire_lights(x,y,z,e=2500,spread=0.8):
    """flicker-colored fire lights"""
    for (c,dx,dz,k) in (((1,0.3,0.05),-spread,0,1.0),((1,0.55,0.12),spread*0.4,0.8,0.9),((1,0.15,0.03),0,-0.2,0.8),((1,0.75,0.3),-spread*0.5,1.5,0.5)):
        light('POINT',(x+dx,y,z+dz),e*k,c,0.5)

import mathutils
W=(1,0.8,0.5)
def beam(a,b,t,m):
    a=mathutils.Vector(a); b=mathutils.Vector(b); d=b-a; L=d.length
    bpy.ops.mesh.primitive_cube_add(location=(a+b)/2); o=bpy.context.object
    o.scale=(t/2,t/2,L/2); o.rotation_mode='QUATERNION'; o.rotation_quaternion=d.to_track_quat('Z','Y')
    o.data.materials.append(m); return o
def sph(loc,r,m,scale=(1,1,1)):
    bpy.ops.mesh.primitive_uv_sphere_add(radius=r,location=loc,segments=24,ring_count=14); o=bpy.context.object; o.scale=scale; o.data.materials.append(m); return o
def torus(loc,R,r,m,rot=(0,0,0)):
    bpy.ops.mesh.primitive_torus_add(location=loc,rotation=rot,major_radius=R,minor_radius=r,major_segments=24,minor_segments=8); o=bpy.context.object; o.data.materials.append(m); return o
def dayfill(kind,loc,e,col=(1,1,1),size=1.0,**kw):
    """light that stays bright in the day variant"""
    return light(kind,loc,e/LM if V=='day' else e,col,size,**kw)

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
    bhh=3.4 if V=="day" else 8
    bbox(-14,14,11,14,0,bhh,mat((0.05,0.05,0.07) if V!='day' else (0.3,0.28,0.26),0.9)); windows(-3,12,0.7,min(6.5,bhh-0.8),10.95,10,4 if V!='day' else 2,0.55,0.9,1.0,seed=4)
    box((5,10.9,3.6),(2.4,0.1,0.3),mat((1,0.1,0.6),0.4,emit=(1,0.1,0.6),es=14)); light('POINT',(4,9.5,3),800,(1,0.2,0.6),0.4)
    light('POINT',(4.2,9,3.5),2500,(1,0.65,0.3),0.4)   # sodium street light outside
    box((4.2,9,3.5),(0.5,0.3,0.2),mat((1,0.7,0.3),0.5,emit=(1,0.7,0.3),es=15))
    box((6.2,12,2.2),(0.3,0.3,0.5),mat((0.1,0.9,1),0.5,emit=(0.1,0.9,1),es=15)); light('POINT',(5.5,10,2.5),600,(0.2,0.9,1),0.3)
    # painted 31
    bbox(-3.8,-0.3,5.96,5.99,1.9,5.5,mat((0.2,0.04,0.03),0.9))  # dark panel behind
    digits31(-2.1,5.92,3.7,2.5,mat((0.7,0.66,0.55),0.9),depth=0.05)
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
    if V=='day': dayfill('AREA',(0,-2,6.5),2500,(1,0.95,0.9),6)
    if V=='fire':
        flames(4.2,8.8,0.5,1.8,1); flames(2.8,9.4,0.4,1.2,2); bbox(2.4,5.4,8.2,9.6,0,0.6,mat((0.03,0.02,0.02),0.7))
        fire_lights(4.2,7.8,1.8,4000,1.2); light('POINT',(3.5,3.5,2.0),1800,(1,0.4,0.1),0.6)
        haze(-7,7,-4,5.9,0,6.8,0.02,(0.8,0.5,0.35)); haze(-3,9,6.1,13,0,7,0.04,(0.7,0.45,0.3))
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
    ceh=9 if V=='day' else 20
    bbox(-30,30,33,38,0,ceh,cs if V!='day' else mat((0.35,0.3,0.28),0.9))
    if V!='day': skyline(37,-26,26,12,20,0,11,pw=0.4,depth=0.1)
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
    if V=='day': dayfill('AREA',(0,6,10),9000,(1,0.95,0.9),6)
    if V=='fire':
        bbox(2.0,4.5,7.2,10.4,0,1.5,mat((0.02,0.02,0.02),0.7)); flames(3.2,8.8,1.4,2.2,3); flames(2.8,9.8,1.2,1.5,4); flames(3.2,5.5,0.9,0.9,5)
        fire_lights(3.0,7.5,2.0,4500,1.2); light('POINT',(0,12,6),2500,(1,0.35,0.08),1)
        haze(-4.5,4.5,-3,30,0,12,0.008,(0.75,0.5,0.35))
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
    if V=='day': dayfill('AREA',(0,-1,9),8000,(1,0.95,0.9),8)
    if V=='fire':
        for (fx,fz,fs,sd) in ((-8.2,1.5,1.6,6),(-6.6,1.8,1.4,7),(-7.4,4.5,1.3,8),(-9.4,4.0,1.0,9)): flames(fx,6.6,fz,fs,sd)
        fire_lights(-7.5,5.2,2.5,5500,1.5); light('POINT',(-2,3,3),2500,(1,0.4,0.1),1)
        haze(-14,14,-3,12,0,10,0.007,(0.75,0.5,0.35))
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
    stm=bpy.data.materials.new('steam'); stm.use_nodes=True; sb=stm.node_tree.nodes['Principled BSDF']; sb.inputs['Base Color'].default_value=(0.75,0.7,0.66,1); sb.inputs['Alpha'].default_value=0.16; sb.inputs['Roughness'].default_value=1; sb.inputs['Emission Color'].default_value=(0.6,0.5,0.45,1); sb.inputs['Emission Strength'].default_value=0.12*EM
    bbox(-6,-0.5,4.6,6.2,0,1.0,mat((0.1,0.1,0.11),0.4,metal=0.8))
    for x in (-5,-3.4,-1.8):
        cyl((x,5.4,1.35),0.5,0.7,mat((0.4,0.4,0.42),0.3,metal=1))
        cyl((x,5.4,1.72),0.44,0.04,mat((0.25,0.12,0.05),0.4,emit=(0.7,0.35,0.12),es=0.25,key='broth'))
        for k,(zz,rr,dx) in enumerate(((2.0,0.28,0.0),(2.4,0.36,0.08),(2.85,0.42,-0.06))):
            sph((x+dx,5.4,zz),rr,stm,(1,1,0.9))
        light('POINT',(x,5.0,1.9),50,(1,0.7,0.4),0.3)
    # counter (top ~ z=1.0 at y 3..4.4)
    bbox(-14,14,3.0,4.4,0,1.0,mat((0.16,0.1,0.07),0.7)); bbox(-14,14,2.95,4.5,1.0,1.08,mat((0.35,0.22,0.12),0.3))
    bbox(-14,14,2.92,2.97,0.1,0.14,mat((1,0.6,0.2),0.5,emit=(1,0.55,0.15),es=3))
    # bowls, stools, chopsticks on counter
    for x in (-2,0.5,2.5,4.5,6.5): cyl((x,3.7,1.15),0.2,0.12,mat((0.9,0.9,0.85),0.3)) 
    for x in (-9.5,9.5): cyl((x,2.0,0.35),0.28,0.7,mat((0.12,0.1,0.1),0.6))
    # dead red paper lantern
    for x,z in ((-3.2,2.9),(3.0,2.8)):
        bpy.ops.mesh.primitive_uv_sphere_add(radius=0.4,location=(x,3.4,z)); o=bpy.context.object; o.scale=(1,1,1.2); o.data.materials.append(mat((0.45,0.04,0.03),0.8,emit=(0.5,0.03,0.02),es=0.03))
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
    sc=reset(world=(0.012,0.022,0.06),ws=0.8)
    # pier deck planks
    deck=bpy.data.materials.new('deck'); deck.use_nodes=True; nt=deck.node_tree; b=nt.nodes['Principled BSDF']
    tc=nt.nodes.new('ShaderNodeTexCoord'); wv=nt.nodes.new('ShaderNodeTexWave'); wv.wave_type='BANDS'; wv.bands_direction='Y'; wv.inputs['Scale'].default_value=1.7; wv.inputs['Distortion'].default_value=1.0; wv.inputs['Detail'].default_value=3
    nt.links.new(tc.outputs['Object'],wv.inputs['Vector'])
    r=nt.nodes.new('ShaderNodeValToRGB'); r.color_ramp.elements[0].color=(0.09,0.06,0.04,1); r.color_ramp.elements[1].color=(0.2,0.14,0.09,1); r.color_ramp.elements[0].position=0.3; r.color_ramp.elements[1].position=0.55
    nt.links.new(wv.outputs['Fac'],r.inputs[0]); nt.links.new(r.outputs[0],b.inputs['Base Color']); b.inputs['Roughness'].default_value=0.35
    bbox(-10,10,-6,7,-0.2,0,deck)
    for y in (-1,2.5,5.5): bbox(-10,10,y,y+0.06,0,0.01,mat((0.03,0.02,0.015),0.9))
    # water
    wat=bpy.data.materials.new('water'); wat.use_nodes=True; wn=wat.node_tree; wb=wn.nodes['Principled BSDF']
    wb.inputs['Base Color'].default_value=(0.015,0.05,0.11,1); wb.inputs['Roughness'].default_value=0.06; wb.inputs['Metallic'].default_value=0.0; wb.inputs['Emission Color'].default_value=(0.02,0.07,0.18,1); wb.inputs['Emission Strength'].default_value=0.7
    wc=wn.nodes.new('ShaderNodeTexCoord'); wm_=wn.nodes.new('ShaderNodeMapping'); wm_.inputs['Scale'].default_value=(0.35,4.0,1)
    wno=wn.nodes.new('ShaderNodeTexNoise'); wno.inputs['Scale'].default_value=3; wno.inputs['Detail'].default_value=3
    wbm=wn.nodes.new('ShaderNodeBump'); wbm.inputs['Strength'].default_value=0.6; wbm.inputs['Distance'].default_value=0.2
    wn.links.new(wc.outputs['Object'],wm_.inputs[0]); wn.links.new(wm_.outputs[0],wno.inputs['Vector']); wn.links.new(wno.outputs['Fac'],wbm.inputs['Height']); wn.links.new(wbm.outputs['Normal'],wb.inputs['Normal'])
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
    for (zz0,zz1,ce,ee) in ((0,5,(1,0.45,0.2),0.55),(5,12,(0.9,0.3,0.35),0.22),(12,26,(0.3,0.15,0.4),0.08)):
        bbox(-160,160,140,141,zz0,zz1,mat((0.1,0.06,0.08),1,emit=ce,es=ee,key=('glow',zz0)))
    for i in range(30):   # lit windows on far shore reflect in the water
        r_=random.Random(i); box((r_.uniform(-60,60),104,r_.uniform(1,10)),(0.8,0.2,0.8),mat((1,0.7,0.35),0.5,emit=(1,0.7,0.3),es=8))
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
    for lx,ly in ((3.8,3),(6.2,3),(3.8,5),(6.2,5)): bbox(lx-0.1,lx+0.1,ly-0.1,ly+0.1,0,2.4,mat((0.12,0.1,0.09),0.7))
    beam((3.8,3,0.4),(6.2,3,2.2),0.06,mat((0.12,0.1,0.09),0.7)); beam((6.2,3,0.4),(3.8,3,2.2),0.06,mat((0.12,0.1,0.09),0.7))
    bbox(5.9,8.5,3,3.1,1.5,4.5,mat((0.1,0.1,0.1),0.7)) if False else None
    cyl((5.0,4,3.5),1.5,2.2,wm,verts=24)
    bpy.ops.mesh.primitive_cone_add(radius1=1.6,radius2=0.0,depth=0.7,location=(5.0,4,4.95),vertices=24); bpy.context.object.data.materials.append(mat((0.15,0.1,0.08),0.7))
    for hz in (2.8,3.5,4.2): cyl((5.0,4,hz),1.54,0.08,mat((0.08,0.08,0.08),0.5,metal=1),verts=24)
    # stairwell bulkhead w/ door + lamp (back-left)
    bbox(-4.6,-2.6,3.0,5.0,0,3.2,mat((0.08,0.08,0.09),0.85)); bbox(-4.2,-3.2,2.9,3.0,0,2.1,mat((0.22,0.25,0.25),0.5,metal=0.6))
    box((-3.7,2.8,2.5),(0.35,0.2,0.2),mat((1,0.75,0.4),0.4,emit=(1,0.75,0.4),es=20)); light('SPOT',(-3.7,2.7,2.4),700,(1,0.7,0.35),0.2,spot=2.4,blend=0.8)
    # vents, pipes, antenna mast on the parapet
    for x in (-1,1.5,2.4): cyl((x,4.6,0.7),0.2,1.4,mat((0.2,0.2,0.22),0.5,metal=1))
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


# ---------------------------------------------------------------- NEW SCENES (640x360 set)
def shell(W=6.2,Yb=6,H=4.2,floor=None,wall=None,ceil=None,side=None,ceil_y0=-9,Yf=-12):
    """room open toward camera: floor, back wall, side walls, ceiling strip"""
    bbox(-W-1,W+1,Yf,Yb,-0.1,0,floor)
    bbox(-W-1,W+1,Yb,Yb+0.3,0,H,wall)
    bbox(-W-0.3,-W,Yf,Yb,0,H,side or wall); bbox(W,W+0.3,Yf,Yb,0,H,side or wall)
    if ceil: bbox(-W-0.3,W+0.3,ceil_y0,Yb,H,H+0.2,ceil)

def okoro():
    sc=reset(world=(0.02,0.025,0.03),ws=0.2)
    tile=tilemat((0.42,0.47,0.4),(0.3,0.35,0.3),(0.16,0.15,0.12),0.3)
    tile2=tilemat((0.42,0.47,0.4),(0.3,0.35,0.3),(0.16,0.15,0.12),0.3,plane='yz')
    flo=tilemat((0.16,0.15,0.12),(0.1,0.1,0.09),(0.05,0.05,0.04),0.4,rough=0.25); flo.name='floor'
    # floor tile uses xz mapping; swap to xy plane via a plain wetfloor instead
    flo=wetfloor((0.08,0.09,0.08),(0.17,0.17,0.14),puddle=0.12,scale=0.6)
    shell(6.2,6,3.6,flo,tile,mat((0.1,0.1,0.09),0.9),tile2)
    # dirty lower band (stains)
    bbox(-6.2,6.2,5.96,5.99,0,0.9,mat((0.08,0.09,0.07),0.8))
    bbox(-6.2,6.2,5.94,5.96,0.9,0.96,mat((0.2,0.2,0.17),0.5))
    # curtained doorway (right of centre)
    bbox(2.2,4.6,5.9,6.0,0,2.3,mat((0.01,0.01,0.012),0.9)); bbox(2.1,2.3,5.8,6.0,0,2.4,mat((0.1,0.08,0.06),0.8)); bbox(4.5,4.7,5.8,6.0,0,2.4,mat((0.1,0.08,0.06),0.8)); bbox(2.1,4.7,5.8,6.0,2.3,2.5,mat((0.1,0.08,0.06),0.8))
    rr=random.Random(4)
    for k in range(9):
        c=rr.choice([(0.28,0.1,0.08),(0.22,0.08,0.07),(0.33,0.12,0.09)])
        bbox(2.3+k*0.27,2.3+k*0.27+0.26,5.55+rr.uniform(0,0.1),5.65,0.08,2.4,mat(c,0.95))
    light('POINT',(3.4,6.7,1.4),250,(1,0.55,0.25),0.3)    # light spilling through curtain
    # sink + mirror at back wall, centre-left
    bbox(-0.8,0.8,5.55,5.95,0.8,1.0,mat((0.7,0.7,0.7),0.2,metal=0.8)); bbox(-0.7,0.7,5.6,5.9,0.9,1.0,mat((0.02,0.02,0.02),0.2))
    bbox(-0.6,0.6,5.9,5.95,0,0.8,mat((0.2,0.2,0.2),0.7)); cyl((0,5.85,1.25),0.03,0.5,mat((0.7,0.7,0.7),0.2,metal=1))
    bbox(-0.55,0.55,5.95,5.99,1.5,2.5,mat((0.2,0.28,0.3),0.05,metal=0.5))
    # glass med cabinet (left of back wall): open frame, shelves, bottles, see-through front
    cm=mat((0.28,0.3,0.28),0.5,metal=0.6)
    bbox(-5.0,-2.6,5.85,5.9,0.4,2.7,mat((0.18,0.2,0.18),0.7)); bbox(-5.0,-4.95,5.4,5.9,0.4,2.7,cm); bbox(-2.65,-2.6,5.4,5.9,0.4,2.7,cm)
    bbox(-5.0,-2.6,5.4,5.9,2.65,2.7,cm); bbox(-5.0,-2.6,5.4,5.9,0.4,0.46,cm)
    for z in (0.9,1.45,2.0): bbox(-4.95,-2.65,5.45,5.85,z,z+0.04,mat((0.5,0.55,0.55),0.3,metal=0.8))
    rb=random.Random(2)
    for z in (0.94,1.49,2.04):
        for k in range(11):
            c=rb.choice([(0.9,0.5,0.15),(0.2,0.6,0.3),(0.85,0.85,0.8),(0.3,0.5,0.9),(0.7,0.2,0.2)])
            cyl((-4.7+k*0.2,5.7,z+0.1),0.05,0.2,mat(c,0.15,emit=c,es=0.7),verts=10)
    gl=bpy.data.materials.new('glass'); gl.use_nodes=True; gb=gl.node_tree.nodes['Principled BSDF']; gb.inputs['Base Color'].default_value=(0.5,0.7,0.75,1); gb.inputs['Alpha'].default_value=0.12; gb.inputs['Roughness'].default_value=0.05
    bbox(-5.0,-2.6,5.36,5.4,0.4,2.7,gl)
    bbox(-3.85,-3.75,5.3,5.4,1.2,1.5,mat((0.5,0.5,0.5),0.3,metal=1))   # handle
    # surgical chair/table at right side
    vin=mat((0.14,0.2,0.16),0.55)
    bbox(4.7,5.9,2.6,4.4,0.3,0.75,mat((0.2,0.2,0.2),0.5,metal=0.8))   # base
    bbox(4.6,6.0,2.2,4.0,0.75,0.95,vin)                              # seat/back flat
    bbox(4.7,5.9,4.0,5.4,0.95,1.05,vin) if False else None
    beam((5.3,4.0,0.95),(5.3,5.1,1.7),0.9,vin)                        # reclined back
    bbox(4.75,5.85,1.4,2.2,0.65,0.85,vin)                              # leg rest
    bbox(4.45,4.6,2.4,5.0,0.95,1.15,mat((0.3,0.3,0.3),0.4,metal=1)); bbox(6.0,6.15,2.4,5.0,0.95,1.15,mat((0.3,0.3,0.3),0.4,metal=1))
    # IV pole
    ivm=mat((0.6,0.6,0.62),0.3,metal=1)
    cyl((4.1,3.8,1.0),0.025,2.0,ivm); cyl((4.1,3.8,0.05),0.28,0.05,ivm); bbox(3.9,4.3,3.77,3.83,1.98,2.02,ivm)
    cyl((4.3,3.8,1.7),0.07,0.3,mat((0.7,0.75,0.5),0.1,emit=(0.6,0.7,0.3),es=0.3),verts=10)
    cyl((3.9,3.8,1.7),0.07,0.3,mat((0.8,0.85,0.9),0.1,emit=(0.7,0.8,0.9),es=0.2),verts=10)
    # rolling tray with instruments (left)
    bbox(-5.6,-4.3,3.2,4.0,0.8,0.86,mat((0.6,0.6,0.62),0.25,metal=1)); bbox(-5.55,-5.5,3.25,3.3,0,0.8,mat((0.5,0.5,0.5),0.3,metal=1)); bbox(-4.4,-4.35,3.25,3.3,0,0.8,mat((0.5,0.5,0.5),0.3,metal=1))
    bbox(-5.55,-5.5,3.9,3.95,0,0.8,mat((0.5,0.5,0.5),0.3,metal=1)); bbox(-4.4,-4.35,3.9,3.95,0,0.8,mat((0.5,0.5,0.5),0.3,metal=1))
    for k in range(6): bbox(-5.5+k*0.2,-5.45+k*0.2,3.3+0.05*k,3.95-0.04*k,0.86,0.89,mat((0.8,0.8,0.82),0.15,metal=1))
    # biohazard bin, shelf boxes
    bbox(-6.0,-5.3,1.2,1.9,0,0.8,mat((0.55,0.06,0.04),0.5)); bbox(-5.95,-5.35,1.15,1.2,0.5,0.7,mat((0.9,0.7,0.05),0.4))
    for k in range(5): bbox(0.8+k*0.1,1.8+k*0.1,5.5,5.9,2.2+k*0.0,2.2,mat((0.3,0.3,0.28)))
    bbox(0.9,3.6,5.5,5.9,2.55,2.62,mat((0.3,0.24,0.15),0.8))
    rb=random.Random(8)
    for k in range(7): bbox(1.0+k*0.35,1.0+k*0.35+0.28,5.55,5.85,2.62,2.62+rb.uniform(0.2,0.45),mat(rb.choice([(0.5,0.45,0.35),(0.35,0.4,0.45),(0.55,0.2,0.15)]),0.8))
    # cables, pipes on wall
    cyl((-1.8,5.85,1.8),0.04,3.6,mat((0.2,0.2,0.2),0.5,metal=1))
    # bare work lamp on a cord
    cyl((-2.0,3.0,3.1),0.008,1.0,mat((0.02,0.02,0.02)),verts=6)
    sph((-2.0,3.0,2.55),0.1,mat((1,0.85,0.55),0.3,emit=(1,0.8,0.5),es=60))
    light('POINT',(-2.0,3.0,2.5),700,(1,0.78,0.5),0.15)
    light('POINT',(3.0,0.5,3.0),200,(0.55,0.75,0.8),0.8)   # green-white fluorescent tint
    light('POINT',(0,-3,3.2),250,(0.7,0.85,0.9),1.0)
    camera(); return sc

def kess():
    sc=reset(world=(0.02,0.03,0.03),ws=0.2)
    gt=tilemat((0.1,0.32,0.25),(0.13,0.4,0.3),(0.5,0.55,0.5),0.3,rough=0.12)
    gt2=tilemat((0.1,0.32,0.25),(0.13,0.4,0.3),(0.5,0.55,0.5),0.3,plane='yz',rough=0.12)
    flo=wetfloor((0.2,0.24,0.22),(0.3,0.33,0.3),puddle=0.15,scale=0.4)
    shell(6.2,6,4.2,flo,gt,mat((0.7,0.72,0.7),0.6),gt2)
    # faded maternity mural band
    bbox(-6.2,6.2,5.94,5.96,2.3,2.6,mat((0.65,0.45,0.5),0.8))
    for k in range(9):
        x=-5.2+k*1.3; sph((x,5.9,2.45),0.1,mat((0.85,0.75,0.55),0.8),(1,0.1,1));
    # steel cabinets along the back wall
    st=mat((0.62,0.64,0.66),0.22,metal=1)
    bbox(-6.0,-3.6,5.4,5.9,0.0,0.95,st); bbox(-6.0,-3.6,5.4,5.9,0.95,0.99,mat((0.75,0.75,0.78),0.15,metal=1))
    bbox(-6.0,-3.6,5.7,5.9,1.6,3.3,mat((0.5,0.55,0.55),0.2,metal=1)); bbox(-5.9,-3.7,5.64,5.7,1.7,3.2,mat((0.6,0.75,0.8),0.05,emit=(0.4,0.6,0.7),es=0.15))
    for k in range(6): bbox(-5.85+k*0.38,-5.6+k*0.38,5.66,5.7,1.75+0.5*(k%3),2.1+0.5*(k%3),mat((0.9,0.9,0.9),0.5))
    # steel table off to the right (head toward camera side)
    bbox(4.2,5.5,3.2,5.9,0.85,1.0,mat((0.7,0.72,0.75),0.12,metal=1)); bbox(4.5,5.2,3.2,5.9,0.82,0.86,mat((0.1,0.1,0.1),0.4))
    bbox(4.55,4.65,3.5,3.6,0,0.85,st)   if False else None
    cyl((4.85,4.7,0.45),0.15,0.9,st); cyl((4.85,4.7,0.05),0.6,0.1,mat((0.3,0.3,0.32),0.3,metal=1))
    # big surgical light over it
    cyl((4.85,4.6,4.1),0.05,0.4,st); beam((4.85,4.6,3.95),(3.6,4.6,3.55),0.07,st); cyl((3.6,4.6,3.45),0.04,0.2,st)
    lamp=mat((0.9,0.92,0.95),0.2,metal=0.5)
    cyl((3.6,4.6,3.3),0.8,0.14,lamp,rot=(-0.7,0,0),verts=32)
    d_=(0,-0.644,-0.765)
    cyl((3.6+d_[0]*0.09,4.6+d_[1]*0.09,3.3+d_[2]*0.09),0.66,0.03,mat((1,1,0.95),0.3,emit=(1,1,0.95),es=7,key='opl'),rot=(-0.7,0,0),verts=32)
    light('SPOT',(3.6,4.5,3.1),1100,(1,0.98,0.95),0.5,spot=1.3,blend=0.6,rot=(math.radians(5),0,0))
    # trays on stand + instruments
    bbox(1.4,2.6,4.6,5.4,1.05,1.1,mat((0.78,0.8,0.82),0.12,metal=1)); bbox(1.5,1.55,4.65,4.7,0,1.05,st); bbox(2.45,2.5,4.65,4.7,0,1.05,st); bbox(1.5,1.55,5.3,5.35,0,1.05,st); bbox(2.45,2.5,5.3,5.35,0,1.05,st)
    bbox(1.4,2.6,4.6,5.4,0.4,0.43,mat((0.7,0.72,0.75),0.15,metal=1))
    for k in range(8): bbox(1.5+k*0.13,1.54+k*0.13,4.7+0.02*k,5.2-0.03*k,1.1,1.13,mat((0.85,0.85,0.9),0.1,metal=1))
    # monitors on cart (left-centre)
    bbox(-2.6,-0.9,5.1,5.6,0,1.0,mat((0.7,0.72,0.75),0.2,metal=1)); bbox(-2.55,-0.95,5.1,5.6,1.0,1.1,mat((0.3,0.32,0.33),0.3,metal=1))
    for mx,col,pat in ((-2.2,(0.2,1,0.4),0),(-1.55,(0.2,0.8,1),1),(-0.95,(1,0.4,0.35),2)):
        bbox(mx-0.28,mx+0.28,5.3,5.5,1.2,1.75,mat((0.03,0.03,0.03),0.3))
        bbox(mx-0.24,mx+0.24,5.25,5.3,1.25,1.7,mat((0.03,0.06,0.05),0.2,emit=col,es=0.6))
        for k in range(12):
            xx=mx-0.2+k*0.035; hh=0.05+0.12*abs(math.sin(k*0.9+pat))
            bbox(xx,xx+0.02,5.22,5.25,1.28,1.28+hh+0.1*(k%3==0),mat((0,0,0),0.3,emit=col,es=4))
        cyl((mx,5.4,1.1),0.03,0.2,mat((0.2,0.2,0.2)),verts=8)
    # gurney parked far left + oxygen tank + wall clock
    bbox(-6.0,-4.2,2.4,3.4,0.6,0.72,mat((0.75,0.77,0.8),0.2,metal=1)); bbox(-6.0,-4.2,2.4,3.4,0.72,0.82,mat((0.85,0.88,0.86),0.6))
    for gx in (-5.8,-4.4):
        for gy in (2.55,3.25): cyl((gx,gy,0.3),0.04,0.6,st,verts=8); cyl((gx,gy,0.04),0.07,0.08,mat((0.05,0.05,0.05)),verts=10)
    cyl((-3.2,5.5,0.5),0.14,1.0,mat((0.1,0.45,0.2),0.3,metal=0.5)); sph((-3.2,5.5,1.05),0.14,mat((0.1,0.45,0.2),0.3,metal=0.5))
    cyl((0.8,5.93,3.3),0.35,0.05,mat((0.9,0.9,0.85),0.4),rot=(math.pi/2,0,0),verts=24)
    # ceiling light panels
    for x,y in ((-4,2),(-1,3),(1.5,1.5),(-4,5),(0.5,5.2)):
        box((x,y,4.12),(1.6,0.7,0.06),mat((1,1,0.96),0.3,emit=(1,1,0.95),es=8))
        light('POINT',(x,y,3.9),110,(0.95,1,0.98),0.6)
    light('POINT',(0,-3,1.8),120,(0.85,1,0.95),1.0)
    camera(); return sc

def pumphouse():
    sc=reset(world=(0.015,0.02,0.03),ws=0.2)
    conc=noisemat((0.1,0.1,0.1),(0.22,0.21,0.19),0.9,scale=4)
    cwall=noisemat((0.08,0.075,0.07),(0.2,0.18,0.16),0.9,scale=3)
    flo=wetfloor((0.05,0.05,0.05),(0.13,0.12,0.11),puddle=0.05,scale=0.5)
    shell(7.0,6,7.5,flo,cwall,conc,cwall)
    rust=noisemat((0.12,0.04,0.015),(0.32,0.14,0.05),0.6,scale=8,metal=0.5)
    iron=mat((0.08,0.1,0.11),0.55,metal=0.9)
    red=mat((0.55,0.05,0.03),0.45,metal=0.6)
    # window, small and barred, high on the back wall
    bbox(3.0,4.2,5.9,6.0,3.6,5.0,mat((0.05,0.08,0.12),0.1,emit=(0.3,0.45,0.7),es=1.2))
    for k in range(4): bbox(3.15+k*0.28,3.2+k*0.28,5.8,5.9,3.6,5.0,iron)
    bbox(2.9,4.3,5.8,5.95,3.5,3.6,iron); bbox(2.9,4.3,5.8,5.95,5.0,5.1,iron)
    light('SPOT',(3.6,7.2,4.5),3500,(0.55,0.7,1),0.6,spot=1.2,blend=0.6,rot=(math.radians(120),0,0))
    # huge pump housing at left
    cyl((-4.6,4.6,1.9),1.75,3.6,rust,rot=(0,math.pi/2,0),verts=40)
    for x in (-6.4,-2.8): cyl((x,4.6,1.9),1.95,0.3,iron,rot=(0,math.pi/2,0),verts=40)
    cyl((-4.6,4.6,3.7),0.8,0.8,rust,verts=24); cyl((-4.6,4.6,4.15),0.95,0.2,iron,verts=24)  # volute outlet
    bbox(-6.9,-2.3,3.0,6.0,0,0.35,conc)                                # plinth
    for bx in (-6.3,-2.9):
        for by in (3.4,5.8): cyl((bx,by,0.45),0.1,0.2,iron,verts=8)
    cyl((-7.2,4.6,1.9),0.55,1.2,iron,rot=(0,math.pi/2,0),verts=24)      # motor shaft cap
    torus((-4.6,2.85,2.0),0.55,0.07,red,rot=(math.pi/2,0,0)); cyl((-4.6,2.85,2.0),0.05,0.2,red,rot=(math.pi/2,0,0))
    for a in range(4): beam((-4.6+0.55*math.cos(a*math.pi/2),2.85,2.0+0.55*math.sin(a*math.pi/2)),(-4.6,2.85,2.0),0.05,red)
    # pipes across the back wall + vertical risers + valve wheels
    for z,r in ((1.2,0.28),(2.4,0.35)):
        cyl((0,5.45,z),r,14,rust,rot=(0,math.pi/2,0),verts=24)
        for x in (-1,1.5,4,6): cyl((x,5.45,z),r*1.25,0.14,iron,rot=(0,math.pi/2,0),verts=24)
    for x in (0.3,5.2):
        cyl((x,5.2,2.5),0.3,5.0,rust,verts=20); cyl((x,5.2,0.3),0.45,0.12,iron,verts=20)
        cyl((x+0.0,4.85,1.5),0.04,0.5,iron,rot=(math.pi/2,0,0),verts=8)
        torus((x,4.55,1.5),0.4,0.05,red,rot=(math.pi/2,0,0))
        for a in range(4): beam((x+0.4*math.cos(a*math.pi/2),4.55,1.5+0.4*math.sin(a*math.pi/2)),(x,4.55,1.5),0.04,red)
    torus((1.5,4.9,1.2),0.35,0.05,red,rot=(math.pi/2,0,0)); cyl((1.5,5.1,1.2),0.04,0.4,iron,rot=(math.pi/2,0,0),verts=8)
    cyl((-1.0,5.5,3.3),0.18,3.0,rust,verts=16)
    # overhead pipe + catwalk
    cyl((0,5.2,6.2),0.45,16,rust,rot=(0,math.pi/2,0),verts=24)
    bbox(-3.2,6.9,4.0,5.2,4.15,4.3,iron)
    for k in range(32): bbox(-3.2+k*0.32,-3.2+k*0.32+0.04,4.0,5.2,4.3,4.34,mat((0.02,0.02,0.02)))
    for x in (-3.1,-0.6,2,4.5,6.8): cyl((x,4.05,4.85),0.03,1.1,iron,verts=6)
    bbox(-3.2,6.9,4.0,4.06,5.4,5.46,iron); bbox(-3.2,6.9,4.0,4.06,4.8,4.84,iron)
    for x in (-3.0,2.3,6.7): bbox(x,x+0.12,4.1,4.3,0,4.15,iron)      # supports
    for x in (-3.0,6.7): beam((x+0.06,4.7,2.2),(x+0.06,4.1,4.15),0.05,iron)
    # ladder on right wall
    for y in (3.3,3.9): bbox(6.5,6.55,y,y+0.05,0,4.2,iron)
    for k in range(14): bbox(6.5,6.55,3.3,3.95,0.3+k*0.28,0.33+k*0.28,iron)
    # drip, barrels, crates (side only)
    cyl((6.0,1.8,0.45),0.4,0.9,mat((0.08,0.18,0.28),0.5,metal=0.5)); cyl((6.0,1.8,0.95),0.4,0.04,iron)
    bbox(5.6,6.8,2.6,3.2,0,0.7,mat((0.18,0.13,0.08),0.9))
    # caged bulbs
    for x,y,z in ((-1.5,4.2,6.0),(2.5,3.6,5.6),(-6.0,2.0,4.6)):
        sph((x,y,z),0.12,mat((1,0.8,0.5),0.3,emit=(1,0.75,0.4),es=50))
        light('POINT',(x,y,z-0.1),800,(1,0.75,0.4),0.2)
    light('POINT',(-1,-2,3.8),350,(0.5,0.6,0.9),1.0)
    camera(); return sc

def terminal():
    sc=reset(world=(0.012,0.018,0.045),ws=0.7)
    wall=noisemat((0.06,0.06,0.06),(0.16,0.15,0.13),0.9,scale=3)
    flo=wetfloor((0.05,0.05,0.05),(0.14,0.13,0.12),puddle=0.1,scale=0.4)
    Yb=10; H=7.0; steel=mat((0.07,0.08,0.09),0.55,metal=0.9)
    bbox(-14,14,-12,Yb,-0.1,0,flo)
    # back wall with 4 big windows
    xs=[-8.4,-4.2,0,4.2,8.4]   # window centres
    ww=2.4
    bbox(-14,xs[0]-ww/2,Yb,Yb+0.4,0,H,wall)
    for i in range(4): bbox(xs[i]+ww/2,xs[i+1]-ww/2,Yb,Yb+0.4,0,H,wall)
    bbox(xs[-1]+ww/2,14,Yb,Yb+0.4,0,H,wall)
    for x in xs:
        bbox(x-ww/2,x+ww/2,Yb,Yb+0.4,0,0.9,wall); bbox(x-ww/2,x+ww/2,Yb,Yb+0.4,5.6,H,wall)
        pass   # open window (no glass) so the water shows
        for k in range(1,3): bbox(x-ww/2+k*ww/3-0.03,x-ww/2+k*ww/3+0.03,Yb,Yb+0.2,0.9,5.6,steel)
        bbox(x-ww/2,x+ww/2,Yb,Yb+0.2,3.2,3.26,steel)
        bbox(x-ww/2-0.1,x-ww/2,Yb-0.1,Yb+0.1,0.9,5.6,steel); bbox(x+ww/2,x+ww/2+0.1,Yb-0.1,Yb+0.1,0.9,5.6,steel)
    # outside: water, far shore
    wat=mat((0.012,0.04,0.09),0.05)
    bbox(-200,200,Yb,300,-1.5,-1.4,wat)
    bbox(-60,60,Yb,Yb+12,-1.4,-0.2,mat((0.06,0.06,0.07),0.9))        # apron/quay edge
    skyline(150,-120,120,6,26,0,31,pw=0.5,depth=10,antenna=0.3)
    bbox(-300,300,170,171,0,10,mat((0.1,0.06,0.08),1,emit=(1,0.5,0.25),es=0.5))
    bbox(-300,300,170,171,10,22,mat((0.1,0.06,0.08),1,emit=(0.5,0.2,0.4),es=0.2))
    bpy.ops.mesh.primitive_uv_sphere_add(radius=5,location=(-14,200,32)); mo=bpy.context.object; mo.data.materials.append(mat((0.9,0.95,1),1,emit=(0.8,0.9,1),es=4))
    light('SPOT',(-14,150,30),2500000,(0.5,0.65,1),3,spot=0.6,blend=0.8,rot=(math.radians(100),0,0)) if False else None
    light('AREA',(-6,Yb+4,6),600,(0.4,0.55,1),6,rot=(math.radians(100),0,0))
    # steel trusses (3 frames)
    for y in (3.5,6.5,9.3):
        beam((-11,y,5.6),(11,y,5.6),0.18,steel)
        beam((-11,y,5.6),(0,y,7.8),0.15,steel); beam((11,y,5.6),(0,y,7.8),0.15,steel)
        for x in (-8,-4,4,8): beam((x,y,5.6),(x/11*0+x*0.0+x/ (11/ (1)) *0+x,y,5.6+ (7.8-5.6)*(1-abs(x)/11)),0.1,steel)
        for x0,x1 in ((-8,-4),(-4,0),(0,4),(4,8)): beam((x0,y,5.6),(x1,y,5.6+(7.8-5.6)*(1-abs(x1)/11)),0.08,steel)
    for x in (-8,-4,0,4,8): beam((x,3.5,6.0),(x,9.3,6.0),0.14,steel)
    for x in (-5.8,5.8):
        for y in (3.5,6.5,9.3): bbox(x-0.2,x+0.2,y-0.2,y+0.2,0,5.7,mat((0.1,0.1,0.11),0.7,metal=0.6))
    # hanging sheet curtains (some pulled aside) from rails
    rr=random.Random(5)
    for (y,x0,x1) in ((5.4,-7.4,-4.6),(5.4,4.8,7.4),(8.0,-2.6,-0.2)):
        n=int((x1-x0)/0.5)
        for k in range(n):
            xx=x0+k*0.5; c=rr.choice([(0.3,0.31,0.3),(0.25,0.28,0.3),(0.33,0.32,0.27)])
            bbox(xx,xx+0.46,y+rr.uniform(0,0.1),y+rr.uniform(0.05,0.12)+0.04,0.55+rr.uniform(0,0.2),2.5,mat(c,0.95))
        bbox(x0,x1,y,y+0.04,2.5,2.55,steel)
    # rows of cots (long side to camera) at y=4.2 (front row, 3 cots near sides), y=7.0 and y=9.0
    cotf=mat((0.1,0.1,0.11),0.5,metal=0.8)
    def cot(x,y,col,light_=False):
        bbox(x-1.0,x+1.0,y-0.45,y+0.45,0.3,0.36,cotf)
        for dx in (-0.95,0.95):
            for dy in (-0.4,0.4): cyl((x+dx,y+dy,0.15),0.025,0.3,cotf,verts=6)
        bbox(x-0.98,x+0.98,y-0.42,y+0.42,0.36,0.5,mat((0.5,0.5,0.46),0.95))     # mattress
        bbox(x-0.3,x+0.98,y-0.43,y+0.43,0.5,0.56,mat(col,0.95))            # blanket
        bbox(x-0.97,x-0.4,y-0.3,y+0.3,0.5,0.62,mat((0.7,0.7,0.68),0.95))   # pillow
    palette=[(0.25,0.3,0.35),(0.4,0.2,0.18),(0.28,0.33,0.25),(0.45,0.4,0.28),(0.3,0.25,0.35)]
    for k,x in enumerate((-5.6,-3.3,-1.0,1.3,3.6,5.9)):
        if k not in (2,3): cot(x,6.9,palette[k%5])
    for k,x in enumerate((-6.5,-4.1,-1.7,0.7,3.1,5.5,7.9)): cot(x,9.0,palette[(k+2)%5])
    for k,x in enumerate((-7.0,7.0)): cot(x,4.0,palette[k])
    cot(-7.3,6.9,palette[1])
    # standing LED work lights + candles + hanging bulbs
    for x,y in ((-1.2,6.1),(2.5,8.0),(-6.8,2.4)):
        cyl((x,y,0.9),0.02,1.8,mat((0.1,0.1,0.1)),verts=6)
        for a in (-0.3,0,0.3): beam((x,y,0.1),(x+a,y,0.9),0.02,mat((0.1,0.1,0.1)))
        bbox(x-0.3,x+0.3,y-0.05,y+0.0,1.8,2.2,mat((1,1,0.95),0.3,emit=(0.9,0.95,1),es=9))
        light('AREA',(x,y-0.3,2.2),260,(0.85,0.9,1),0.7,rot=(math.pi/2,0,0))
    for (x,y) in ((-5.0,3.4),(-2.0,8.3),(2.0,5.3),(6.0,8.4),(-0.4,3.0),(7.0,6.0)):
        bbox(x-0.3,x+0.3,y-0.25,y+0.25,0,0.45,mat((0.22,0.15,0.1),0.9))
        cyl((x,y,0.57),0.03,0.14,mat((0.9,0.85,0.7),0.8),verts=8)
        sph((x,y,0.69),0.025,mat((1,0.65,0.2),0.5,emit=(1,0.6,0.15),es=60),(1,1,1.8))
        light('POINT',(x,y,0.75),55,(1,0.6,0.2),0.05)
    for x in (-3.5,0.5,4.5):
        cyl((x,3.0,6.0),0.01,1.2,mat((0.02,0.02,0.02)),verts=4); sph((x,3.0,5.35),0.09,mat((1,0.8,0.5),0.3,emit=(1,0.75,0.4),es=40))
        light('POINT',(x,3.0,5.3),500,(1,0.75,0.45),0.15)
    light('POINT',(0,-3,3.5),300,(0.5,0.6,1),1.0)
    camera(); return sc

def P_(k): return k
def market():
    sc=reset(world=(0.015,0.015,0.03),ws=0.4)
    conc=noisemat((0.08,0.08,0.085),(0.2,0.2,0.2),0.9,scale=3)
    flo=wetfloor((0.045,0.045,0.05),(0.12,0.12,0.12),puddle=0.06,scale=0.6)
    stripe=mat((0.9,0.7,0.05),0.5,emit=(0.9,0.6,0),es=0.25)
    Yb=15; CZ=4.2
    bbox(-16,16,-12,Yb,-0.1,0,flo)
    # perimeter: low parapet at back, far skyline beyond
    bbox(-16,16,Yb,Yb+0.4,0,1.0,conc); bbox(-16,16,Yb-0.2,Yb+0.6,1.0,1.15,conc)
    skyline(70,-60,60,10,36,0,41,pw=0.55,depth=10,antenna=0.4)
    skyline(40,-40,40,6,18,0,43,pw=0.55,depth=8,antenna=0.2)
    bbox(-120,120,100,101,0,14,mat((0.1,0.05,0.08),1,emit=(0.9,0.35,0.4),es=0.6))
    # left+right outer walls
    bbox(-11,-10.6,-12,Yb,0,CZ+4.5,conc); bbox(10.6,11,-12,Yb,0,CZ+4.5,conc)
    # ceiling slab (with a void in the centre-back), beams
    sl=conc
    bbox(-11,11,-4.5,7.5,CZ,CZ+0.7,sl)
    bbox(-11,-3.5,7.5,Yb,CZ,CZ+0.7,sl); bbox(3.5,11,7.5,Yb,CZ,CZ+0.7,sl)
    for y in (0.0,4.0,7.5): bbox(-11,11,y-0.25,y+0.25,CZ-0.55,CZ,sl)
    # upper deck seen through void: slab, neon, rail
    bbox(-3.5,3.5,Yb-1,Yb,CZ+3.3,CZ+4.0,sl)
    bbox(-3.6,-3.4,7.5,Yb,CZ,CZ+1.0,conc); bbox(3.4,3.6,7.5,Yb,CZ,CZ+1.0,conc)
    for k in range(14): bbox(-3.4+k*0.5,-3.36+k*0.5,7.4,7.45,CZ+0.7,CZ+1.4,mat((0.1,0.1,0.11),0.5,metal=1))
    bbox(-3.4,3.4,7.4,7.45,CZ+1.4,CZ+1.46,mat((0.1,0.1,0.11),0.5,metal=1))
    # hanging banners/tarps + distant upper-level stalls and ramp
    for (x,y,z,w,c) in ((-5.5,2.0,3.3,1.2,(0.5,0.1,0.15)),(0.5,2.2,3.1,1.0,(0.1,0.3,0.5)),(6.5,1.5,3.4,1.4,(0.45,0.35,0.08)),(-1.5,7.0,3.2,1.0,(0.3,0.1,0.4)),(2.0,5.0,3.4,0.9,(0.1,0.35,0.2))):
        bbox(x-w/2,x+w/2,y,y+0.03,z-0.9,z+0.5,mat(c,0.95)); bbox(x-w/2-0.05,x+w/2+0.05,y-0.02,y+0.05,z+0.5,z+0.55,mat((0.05,0.05,0.05)))
    beam((-10.5,13.8,0.0),(-6.0,13.8,CZ+3.5),0.5,conc); bbox(-10.6,-5.9,13.3,14.3,CZ+3.3,CZ+3.6,conc) if False else None
    for k in range(9):
        c=P_(k); sph((-3.0+k*0.75,Yb-1.2,CZ+3.1),0.06,mat((1,0.8,0.4),0.3,emit=(1,0.75,0.35),es=30))
    light('POINT',(0,Yb-2,CZ+2.8),900,(1,0.7,0.4),0.5)
    # pillars
    for (x,y) in ((-8,2.4),(8,2.4),(-4.4,6.2),(4.6,6.2),(-8.5,10.2),(0,12),(8.2,10.2),(-3.8,12.6),(3.8,12.6)):
        bbox(x-0.4,x+0.4,y-0.4,y+0.4,0,CZ,conc)
        for k in range(5): bbox(x-0.41,x+0.41,y-0.41,y+0.41,0.0+k*0.5,0.25+k*0.5,stripe) if False else None
        for k in range(4): bbox(x-0.42,x+0.42,y-0.42,y+0.42,0.2+k*0.28,0.35+k*0.28,mat((0.02,0.02,0.02),0.7) if k%2 else stripe)
    # stalls: tarp roofs, counters, goods
    rr=random.Random(12)
    tarps=[(0.55,0.08,0.1),(0.08,0.3,0.45),(0.55,0.4,0.08),(0.12,0.35,0.2),(0.4,0.1,0.45),(0.3,0.3,0.32)]
    def stall(x,y,w,tc,kind,ang=0.0):
        pm=mat((0.07,0.07,0.08),0.6,metal=1)
        for dx in (-w/2,w/2):
            for dy in (-0.7,0.7): cyl((x+dx,y+dy,1.35),0.03,2.7,pm,verts=6)
        # tarp (sagging) - slanted box
        beam((x-w/2,y,2.75),(x+w/2,y,2.75),0.04,pm)
        t=bbox(x-w/2-0.15,x+w/2+0.15,y-0.9,y+0.9,2.65,2.7,mat(tc,0.95)); t.rotation_euler=(0.12*(1 if ang==0 else -1),0,0)
        bbox(x-w/2,x+w/2,y-0.9,y-0.4,0,0.95,mat((0.15,0.1,0.08),0.9)); bbox(x-w/2-0.05,x+w/2+0.05,y-0.95,y-0.35,0.95,1.02,mat((0.3,0.22,0.15),0.8))
        for k in range(int(w/0.35)):
            c=rr.choice([(0.8,0.3,0.1),(0.2,0.6,0.3),(0.9,0.8,0.2),(0.2,0.4,0.8),(0.8,0.2,0.4),(0.6,0.6,0.6)])
            if kind==0: cyl((x-w/2+0.25+k*0.35,y-0.65,1.2),0.12,0.35,mat(c,0.2,emit=c,es=0.4),verts=8)      # jars
            elif kind==1: bbox(x-w/2+0.1+k*0.35,x-w/2+0.4+k*0.35,y-0.8,y-0.5,1.02,1.02+rr.uniform(0.15,0.45),mat(c,0.7))  # boxes
            else: bbox(x-w/2+0.1+k*0.35,x-w/2+0.14+k*0.35,y-0.6,y-0.56,1.2,2.5,mat((0.2,0.2,0.2)))   # hanging cables/clothes
        if kind==2:
            for k in range(int(w/0.4)):
                c=rr.choice(tarps); bbox(x-w/2+0.1+k*0.4,x-w/2+0.4+k*0.4,y-0.62,y-0.58,1.5,2.5,mat(c,0.9))
        # string light along front edge
        for k in range(int(w/0.35)+1):
            bx=x-w/2+k*0.35; bz=2.55-0.08*math.sin(k/(w/0.35+0.01)*math.pi)
            sph((bx,y-0.88,bz),0.035,mat((1,0.85,0.5),0.3,emit=(1,0.8,0.4),es=30))
        light('POINT',(x,y-1.0,2.4),260,(1,0.75,0.4),0.3)
    stall(-6.4,5.0,3.2,tarps[0],0); stall(-1.5,4.0,2.6,tarps[3],2) if False else None
    stall(5.9,4.6,3.0,tarps[1],1); stall(-7.0,9.6,3.0,tarps[2],2,1); stall(2.2,9.6,3.2,tarps[4],0,1); stall(7.4,8.2,2.4,tarps[3],1,1)
    stall(-3.2,9.0,2.2,tarps[5],1,1)
    # crates, barrels, carts (clutter at sides/back)
    for (x,y,s_) in ((-9.2,4.0,1.0),(-9.3,5.0,0.8),(-9.0,4.2,0.8),(9.3,3.0,0.9),(9.0,4.0,0.8),(-1.0,11.5,0.9),(0.6,11.2,0.7),(1.0,11.5,0.8),(5.0,12.3,1.0),(-5.6,11.6,0.9)):
        bbox(x-s_/2,x+s_/2,y-s_/2,y+s_/2,0,s_,mat((0.28,0.19,0.1),0.9))
        bbox(x-s_/2-0.01,x+s_/2+0.01,y-s_/2-0.01,y+s_/2+0.01,s_*0.45,s_*0.55,mat((0.15,0.1,0.06),0.9))
    for (x,y) in ((-9.4,2.6),(9.4,1.4),(2.5,13),(-6.5,13)): cyl((x,y,0.45),0.35,0.9,mat((0.2,0.2,0.3) if x<0 else (0.25,0.12,0.08),0.5,metal=0.5))
    # bundled goods / sacks piles on the floor edge
    for (x,y) in ((-9.6,1.4),(9.6,6.0),(-2.2,13.6),(4.1,13.6)):
        sph((x,y,0.35),0.5,mat((0.35,0.3,0.22),0.95),(1,1,0.7)); sph((x+0.5,y+0.1,0.3),0.4,mat((0.2,0.25,0.3),0.95),(1,1,0.7))
    # neon signs (shapes only)
    def neon(x,y,z,kind,c,e=14):
        m=mat((0.1,0.1,0.1),0.4,emit=c,es=e)
        if kind=='bar': bbox(x-0.9,x+0.9,y,y+0.08,z,z+0.12,m)
        elif kind=='vbar': bbox(x,x+0.12,y,y+0.08,z-0.9,z+0.9,m)
        elif kind=='ring': torus((x,y,z),0.55,0.05,m,rot=(math.pi/2,0,0))
        elif kind=='arrow':
            beam((x-0.6,y,z),(x+0.6,y,z),0.09,m); beam((x+0.6,y,z),(x+0.25,y,z+0.35),0.09,m); beam((x+0.6,y,z),(x+0.25,y,z-0.35),0.09,m)
        elif kind=='zig':
            pts=[(x-0.7,z-0.3),(x-0.3,z+0.3),(x+0.1,z-0.3),(x+0.5,z+0.3),(x+0.9,z-0.1)]
            for a,b in zip(pts[:-1],pts[1:]): beam((a[0],y,a[1]),(b[0],y,b[1]),0.08,m)
    P=(1,0.1,0.6); C=(0.1,0.9,1); G=(0.3,1,0.3); O=(1,0.45,0.1)
    for (x,y,z,k,c) in ((-6.4,5.8,3.4,'zig',P),(-6.4,5.8,3.0,'bar',C),(6.0,5.4,3.4,'ring',C),(2.2,10.6,3.5,'arrow',P),(-7.0,10.4,3.3,'vbar',G),(7.4,9.0,3.3,'zig',O),(-1.0,14.6,2.6,'ring',P),(-3.2,9.6,3.3,'bar',O),(9.2,3.8,3.4,'vbar',C)):
        neon(x,y,z,k,c); light('POINT',(x,y-0.8,z),520,c,0.3)
    # ceiling strip lights + dim sodium cans
    for x,y in ((-8,0.5),(0,1.0),(8,0.5),(-6,6),(6,6),(0,6.5)):
        sph((x,y,CZ-0.12),0.1,mat((1,0.85,0.5),0.3,emit=(1,0.8,0.5),es=25)); light('POINT',(x,y,CZ-0.3),500,(1,0.7,0.4),0.3)
    light('POINT',(0,-2,3.2),500,(0.6,0.65,1),1.0)
    light('POINT',(0,13,CZ+5),800,(0.9,0.3,0.7),1.5)
    camera(); return sc

def achebe():
    sc=reset(world=(0.02,0.02,0.03),ws=0.2)
    wallc=mat((0.62,0.5,0.38),0.85)
    flo=mat((0.34,0.21,0.11),0.25)
    flo=wetfloor((0.2,0.12,0.06),(0.3,0.19,0.1),puddle=0.18,scale=0.5)
    shell(6.2,6,3.8,flo,wallc,mat((0.75,0.68,0.58),0.9),wallc)
    wood=mat((0.28,0.16,0.08),0.4); cream=mat((0.8,0.76,0.68),0.7)
    bbox(-6.2,6.2,5.94,5.96,0,1.1,mat((0.22,0.28,0.24),0.7))          # green wainscot
    bbox(-6.2,6.2,5.92,5.95,1.1,1.16,wood)
    for z in (3.6,):
        bbox(-6.2,6.2,5.9,5.95,z,z+0.1,wood)
    # row of cryo pods on back wall
    metal=mat((0.35,0.37,0.4),0.3,metal=0.9); dark=mat((0.07,0.08,0.1),0.4,metal=0.5)
    bl=mat((0.02,0.06,0.15),0.05,emit=(0.1,0.35,1),es=0.85,key='podglass')
    rb=random.Random(3)
    for k in range(6):
        x=-4.6+k*1.84
        bbox(x-0.6,x+0.6,5.2,5.9,0,0.25,dark)               # base
        bbox(x-0.55,x+0.55,5.25,5.85,2.45,2.6,dark)         # cap
        bbox(x-0.6,x-0.5,5.15,5.85,0.25,2.45,metal); bbox(x+0.5,x+0.6,5.15,5.85,0.25,2.45,metal)
        bbox(x-0.5,x+0.5,5.15,5.2,0.35,2.4,bl)               # glass front glowing
        bbox(x-0.45,x+0.45,5.5,5.8,0.3,2.45,mat((0.05,0.15,0.3),0.4,emit=(0.1,0.35,0.8),es=0.6))   # inner
        # silhouette: occupant in some pods
        if k not in (1,4): bbox(x-0.2,x+0.2,5.35,5.55,0.55,2.0,mat((0.05,0.12,0.2),0.6)); sph((x,5.45,2.1),0.17,mat((0.05,0.12,0.2),0.6))
        bbox(x-0.3,x+0.3,5.12,5.16,2.62-0.0,2.72,mat((0.2,1,0.7),0.4,emit=(0.2,1,0.7),es=4)) if k%2==0 else bbox(x-0.3,x+0.3,5.12,5.16,2.62,2.72,mat((0.2,0.7,1),0.4,emit=(0.2,0.7,1),es=4))
        light('POINT',(x,4.8,1.5),60,(0.3,0.55,1),0.25)
    light('AREA',(0,4.0,1.5),180,(0.3,0.55,1),6,rot=(math.pi/2,0,0))
    # nurses' station (right, curved L)
    dk=mat((0.8,0.77,0.7),0.4)
    bbox(3.0,6.0,3.8,4.4,0,1.05,wood); bbox(2.95,6.05,3.75,4.45,1.05,1.12,dk)
    bbox(5.4,6.0,3.8,5.6,0,1.05,wood); bbox(5.35,6.05,3.75,5.65,1.05,1.12,dk)
    for mx in (3.8,4.7):
        bbox(mx-0.3,mx+0.3,4.15,4.2,1.12,1.6,mat((0.04,0.04,0.05),0.3)); bbox(mx-0.27,mx+0.27,4.1,4.15,1.16,1.57,mat((0.1,0.3,0.4),0.2,emit=(0.3,0.7,0.9),es=1.0))
    bbox(5.6,5.9,4.6,5.2,1.12,1.5,mat((0.04,0.04,0.05),0.3)); bbox(5.55,5.62,4.7,5.1,1.16,1.46,mat((0.1,0.3,0.4),0.2,emit=(0.3,0.7,0.9),es=0.9))
    cyl((3.3,4.1,1.3),0.015,0.3,mat((0.1,0.1,0.1)),verts=6); sph((3.3,4.1,1.5),0.12,mat((1,0.85,0.55),0.3,emit=(1,0.8,0.5),es=12)); light('POINT',(3.3,4.0,1.55),70,(1,0.8,0.5),0.15)
    # chair at station, clipboard, plant
    cyl((4.2,5.0,0.5),0.22,0.08,mat((0.1,0.1,0.12),0.6),verts=12); cyl((4.2,5.0,0.25),0.03,0.5,mat((0.2,0.2,0.2)),verts=6)
    bbox(4.0,4.4,5.2,5.3,0.55,1.1,mat((0.1,0.1,0.12),0.6))
    # big plant left & waiting bench
    cyl((-5.6,3.6,0.35),0.4,0.7,mat((0.32,0.18,0.1),0.6));
    for k in range(7):
        a=k*0.9; sph((-5.6+0.3*math.cos(a),3.6+0.3*math.sin(a),1.2+0.2*k%0.5+0.2),0.33,mat((0.08,0.28,0.1),0.8),(0.8,0.8,1.4))
    bbox(-4.2,-1.6,4.4,5.0,0.35,0.5,mat((0.3,0.2,0.12),0.5)); bbox(-4.2,-1.6,4.9,5.0,0.5,1.0,mat((0.3,0.2,0.12),0.5))
    bbox(-4.1,-4.0,4.5,4.9,0,0.35,wood); bbox(-1.8,-1.7,4.5,4.9,0,0.35,wood)
    bbox(-3.9,-1.9,4.5,4.9,0.5,0.6,mat((0.25,0.3,0.28),0.9))
    # framed pictures + paw print motif + clock
    for (x,w,c) in ((-3.0,0.9,(0.3,0.5,0.6)),(-1.6,0.7,(0.55,0.35,0.2)),(1.2,0.8,(0.5,0.55,0.35))):
        bbox(x-w/2,x+w/2,5.9,5.94,2.1,2.9,wood); bbox(x-w/2+0.05,x+w/2-0.05,5.88,5.9,2.15,2.85,mat(c,0.8))
    for k,(x,z) in enumerate(((-0.4,2.0),(0.0,2.35),(0.35,2.0),(0.0,1.7))): sph((x,5.9,z),0.1 if k<3 else 0.15,mat((0.35,0.3,0.25),0.9),(1,0.2,1))
    # pendant lamps (warm) and ceiling lights
    for x,y in ((-3,2.6),(0.5,3.0),(4,2.0),(-4.6,0.0)):
        cyl((x,y,3.55),0.008,0.5,mat((0.05,0.05,0.05)),verts=4)
        sph((x,y,3.2),0.28,mat((1,0.82,0.55),0.6,emit=(1,0.75,0.4),es=3),(1,1,0.8)); light('POINT',(x,y,3.0),150,(1,0.78,0.5),0.35)
    light('POINT',(0,-3,3.2),90,(1,0.85,0.7),1.0)
    # rug
    bbox(-3.5,3.5,-1.5,2.0,0,0.015,mat((0.28,0.1,0.1),0.95))
    camera(); return sc


SC={'bay':bay,'alley':alley,'street':street,'counter':counter,'docks':docks,'roof':roof,'okoro':okoro,'kess':kess,'pumphouse':pumphouse,'terminal':terminal,'market':market,'achebe':achebe}
VARIANT_SCENES=('bay','alley','street')
def run(name,samples=48,scale_check=False):
    if name not in SC: raise SystemExit('unknown scene '+name)
    if V!='base' and name not in VARIANT_SCENES: raise SystemExit('no variants for '+name)
    SC[name]()
    out=name+SUFFIX[V]
    if scale_check:
        box((0,0,0.9),(0.5,0.02,1.8),mat((1,0,1),1,emit=(1,0,1),es=5/EM,key='mag'))
        render(name+'_scale',samples=8,outdir='/tmp/scalechk',ncol=0)
        return
    render(out,samples=samples,outdir=os.environ.get('OUTDIR') or None)
