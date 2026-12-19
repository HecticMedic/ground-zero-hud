import bpy, math, random, time, os
from PIL import Image
OUT='/home/claude/gz-assets/bg'
CAM_Z=2.23; CAM_D=10.34; LENS=35
def reset(world=(0.03,0.04,0.08),ws=0.6):
    bpy.ops.wm.read_factory_settings(use_empty=True)
    sc=bpy.context.scene
    sc.render.engine='CYCLES'; sc.cycles.device='CPU'; sc.cycles.samples=48; sc.cycles.use_denoising=True
    sc.render.resolution_x=640; sc.render.resolution_y=360
    sc.view_settings.view_transform='Standard'
    sc.cycles.max_bounces=4; sc.cycles.glossy_bounces=3
    w=bpy.data.worlds.new('w'); sc.world=w; w.use_nodes=True
    b=w.node_tree.nodes['Background']; b.inputs[0].default_value=(*world,1); b.inputs[1].default_value=ws
    return sc
_mc={}
def mat(col,rough=0.6,emit=None,es=4,metal=0,key=None):
    k=key or (tuple(col),rough,emit,es,metal)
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
def brickmat(c1=(0.32,0.09,0.06),c2=(0.14,0.04,0.03),mortar=(0.18,0.16,0.14),scale=(1,1,1),rot=(math.pi/2,0,0),bs=2.5,plane='xz'):
    m=bpy.data.materials.new('brick'); m.use_nodes=True; nt=m.node_tree; b=nt.nodes['Principled BSDF']
    tc=nt.nodes.new('ShaderNodeTexCoord'); br=nt.nodes.new('ShaderNodeTexBrick')
    br.inputs['Color1'].default_value=(*c1,1); br.inputs['Color2'].default_value=(*c2,1); br.inputs['Mortar'].default_value=(*mortar,1)
    br.inputs['Scale'].default_value=4; br.inputs['Mortar Size'].default_value=0.02; br.inputs['Brick Width'].default_value=0.5; br.inputs['Row Height'].default_value=0.25
    br.offset=0.5
    mp=nt.nodes.new('ShaderNodeMapping'); mp.inputs['Scale'].default_value=scale; mp.inputs['Rotation'].default_value=rot; br.inputs['Scale'].default_value=bs
    if plane=='yz':
        sp=nt.nodes.new('ShaderNodeSeparateXYZ'); cb=nt.nodes.new('ShaderNodeCombineXYZ')
        nt.links.new(tc.outputs['Object'],sp.inputs[0]); nt.links.new(sp.outputs['Y'],cb.inputs['X']); nt.links.new(sp.outputs['Z'],cb.inputs['Y']); nt.links.new(sp.outputs['X'],cb.inputs['Z'])
        mp.inputs['Rotation'].default_value=(0,0,0); nt.links.new(cb.outputs[0],mp.inputs[0])
    else: nt.links.new(tc.outputs['Object'],mp.inputs[0])
    nt.links.new(mp.outputs[0],br.inputs['Vector'])
    nt.links.new(br.outputs['Color'],b.inputs['Base Color']); b.inputs['Roughness'].default_value=0.85
    return m
def wetfloor(c1=(0.05,0.05,0.06),c2=(0.12,0.12,0.13),puddle=0.06,scale=0.8,metal=0.0):
    """concrete/asphalt with noise driven roughness: puddles are mirror-like"""
    m=bpy.data.materials.new('wet'); m.use_nodes=True; nt=m.node_tree; b=nt.nodes['Principled BSDF']
    tc=nt.nodes.new('ShaderNodeTexCoord'); n=nt.nodes.new('ShaderNodeTexNoise'); n.inputs['Scale'].default_value=scale; n.inputs['Detail'].default_value=6
    n2=nt.nodes.new('ShaderNodeTexNoise'); n2.inputs['Scale'].default_value=30; n2.inputs['Detail'].default_value=8
    nt.links.new(tc.outputs['Object'],n.inputs['Vector']); nt.links.new(tc.outputs['Object'],n2.inputs['Vector'])
    r=nt.nodes.new('ShaderNodeValToRGB'); r.color_ramp.elements[0].position=0.42; r.color_ramp.elements[0].color=(puddle,puddle,puddle,1)
    r.color_ramp.elements[1].position=0.55; r.color_ramp.elements[1].color=(0.55,0.55,0.55,1)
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
    d.energy=energy; d.color=col
    if kind=='POINT': d.shadow_soft_size=size
    if kind=='SPOT': d.spot_size=spot; d.spot_blend=blend; d.shadow_soft_size=size
    if kind=='AREA': d.size=size
    return l
def lamp_down(loc,energy,col,spot=1.6):
    return light('SPOT',loc,energy,col,0.2,(0,0,0),spot,0.7)
def digits31(x,y,z,h,m,depth=0.05):
    """boxy '31' centered at x, facing -y. h = digit height"""
    t=h*0.14; w=h*0.55
    # '3' at x-w*0.7
    def three(cx):
        box((cx,y,z+h/2-t/2),(w,depth,t),m); box((cx,y,z),(w,depth,t),m); box((cx,y,z-h/2+t/2),(w,depth,t),m)
        box((cx+w/2-t/2,y,z),(t,depth,h),m)
    def one(cx):
        box((cx,y,z),(t,depth,h),m); box((cx-t*1.2,y,z+h/2-t*1.5),(t*1.6,depth,t),m)
    three(x-w*0.75); one(x+w*0.55)
def person_box(m=None):
    return box((0,0,0.9),(0.5,0.3,1.8),m or mat((0.5,0.5,0.5),0.8))
def camera(x=0,y=None,z=CAM_Z,d=CAM_D,lens=LENS,feet_y=0.0):
    y=feet_y-d if y is None else y
    bpy.ops.object.camera_add(location=(x,y,z),rotation=(math.pi/2,0,0)); c=bpy.context.object
    c.data.lens=lens; c.data.sensor_width=36; bpy.context.scene.camera=c; return c
def render(name,samples=48,lift=1.0,gamma=1.0,keep=True,ncol=96):
    sc=bpy.context.scene; sc.cycles.samples=samples
    p=f'{OUT}/{name}_hi.png'; sc.render.filepath=p; t=time.time()
    bpy.ops.render.render(write_still=True)
    im=Image.open(p).convert('RGB')
    if gamma!=1.0 or lift!=1.0:
        lut=[min(255,int(255*((i/255)**(1/gamma))*lift)) for i in range(256)]
        im=im.point(lut*3); im.save(p)
    sm=im.resize((320,180),Image.BOX)
    q=sm.quantize(ncol,method=Image.MEDIANCUT).convert('RGB'); q.save(f'{OUT}/{name}.png')
    print(name,'render',round(time.time()-t,1),'s')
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
