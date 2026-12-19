import bpy, math, random, time, os
from PIL import Image
OUT='/home/claude/gz-assets/bg2'
RS=int(os.environ.get('RS',2))   # 1 -> 320x180, 2 -> 640x360
V=os.environ.get('V','base')    # base|day|rain|fire
LM=1.0; EM=1.0; TINT=(1,1,1)
SUFFIX={'base':'','day':'_day','rain':'_rain','fire':'_fire'}
CAM_Z=2.23; CAM_D=10.34; LENS=35
def reset(world=(0.03,0.04,0.08),ws=0.6,day_world=(0.5,0.62,0.82),day_ws=1.4):
    global LM,EM,TINT
    LM=1.0; EM=1.0; TINT=(1,1,1)
    if V=='day': world=day_world; ws=day_ws; LM=0.12; EM=0.2
    elif V=='rain': world=(world[0]*0.5,world[1]*0.65,world[2]*0.9); ws=ws*0.8; LM=0.85; EM=0.9; TINT=(0.7,0.85,1.15)
    elif V=='fire': world=(world[0]*0.8,world[1]*0.6,world[2]*0.5); LM=0.8; TINT=(1.0,0.9,0.8)
    bpy.ops.wm.read_factory_settings(use_empty=True)
    sc=bpy.context.scene
    sc.render.engine='CYCLES'; sc.cycles.device='CPU'; sc.cycles.samples=48; sc.cycles.use_denoising=True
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
    sc=bpy.context.scene; sc.cycles.samples=samples
    outdir=outdir or OUT; os.makedirs(outdir,exist_ok=True)
    tmp=f'/tmp/_bgrender_{os.getpid()}.png'; sc.render.filepath=tmp; t=time.time()
    bpy.ops.render.render(write_still=True)
    im=Image.open(tmp).convert('RGB'); os.remove(tmp)
    if gamma!=1.0 or lift!=1.0:
        lut=[min(255,int(255*((i/255)**(1/gamma))*lift)) for i in range(256)]
        im=im.point(lut*3)
    q=im.quantize(ncol,method=Image.MEDIANCUT).convert('RGB') if ncol else im
    q.save(f'{outdir}/{name}.png'); print(name,'render',round(time.time()-t,1),'s')
    return q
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
