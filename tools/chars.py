import bpy, math, sys, json, os
from mathutils import Vector

OUT = os.environ.get('GZ_OUT','/home/claude/gz-assets')+'/spr'
SPR_W, SPR_H = 96, 96          # final sprite px
PX_PER_M = 32.2                # 1.8 m person ~58 px
FEET_Y = 90                    # feet row inside sprite

def reset():
    bpy.ops.wm.read_factory_settings(use_empty=True)
    sc = bpy.context.scene
    sc.render.engine = 'CYCLES'; sc.cycles.device = 'CPU'
    sc.cycles.samples = 24; sc.cycles.use_denoising = True
    sc.render.resolution_x = SPR_W * 2; sc.render.resolution_y = SPR_H * 2
    sc.render.film_transparent = True
    sc.view_settings.view_transform = 'Standard'
    w = bpy.data.worlds.new('w'); sc.world = w; w.use_nodes = True
    bg = w.node_tree.nodes['Background']; bg.inputs[0].default_value = (0.25, 0.25, 0.3, 1); bg.inputs[1].default_value = 0.35
    cam_data = bpy.data.cameras.new('cam'); cam_data.type = 'ORTHO'
    cam_data.ortho_scale = SPR_W / PX_PER_M
    cam = bpy.data.objects.new('cam', cam_data); sc.collection.objects.link(cam); sc.camera = cam
    h_m = SPR_H / PX_PER_M
    cam.location = (0, -10, h_m / 2 - (SPR_H - FEET_Y) / PX_PER_M)
    cam.rotation_euler = (math.radians(90), 0, 0)
    def light(kind, loc, energy, col, rot=None):
        d = bpy.data.lights.new('l', kind); d.energy = energy; d.color = col
        o = bpy.data.objects.new('l', d); sc.collection.objects.link(o); o.location = loc
        if rot: o.rotation_euler = rot
        return o
    light('SUN', (0, 0, 0), 4.1, (1.0, 0.88, 0.75), (math.radians(55), math.radians(-25), math.radians(-35)))
    light('SUN', (0, 0, 0), 0.5, (0.6, 0.75, 1.0), (math.radians(70), math.radians(30), math.radians(40)))
    light('SUN', (0, 0, 0), 3.0, (0.4, 0.9, 1.0), (math.radians(-60), 0, math.radians(160)))

MATS = {}
def mat(col, rough=0.6, metal=0.0, emit=None, es=3.0):
    key = (col, rough, metal, emit)
    if key in MATS: return MATS[key]
    m = bpy.data.materials.new('m'); m.use_nodes = True
    b = m.node_tree.nodes['Principled BSDF']
    b.inputs['Base Color'].default_value = (*hexrgb(col), 1)
    b.inputs['Roughness'].default_value = rough; b.inputs['Metallic'].default_value = metal
    if emit:
        b.inputs['Emission Color'].default_value = (*hexrgb(emit), 1); b.inputs['Emission Strength'].default_value = es
    MATS[key] = m; return m

def hexrgb(h):
    h = h.lstrip('#'); c = [int(h[i:i+2], 16) / 255 for i in (0, 2, 4)]
    return tuple(x ** 2.2 for x in c)

ROOT = None
def add(o, m):
    o.data.materials.append(m); o.parent = ROOT
    for p in o.data.polygons: p.use_smooth = True
    return o

def box(c, size, m, rot=(0, 0, 0), bevel=0.02):
    bpy.ops.mesh.primitive_cube_add(location=c, rotation=rot); o = bpy.context.object
    o.scale = (size[0] / 2, size[1] / 2, size[2] / 2)
    if bevel:
        bm = o.modifiers.new('b', 'BEVEL'); bm.width = bevel; bm.segments = 2
    return add(o, m)

def sphere(c, r, m, scale=(1, 1, 1)):
    bpy.ops.mesh.primitive_uv_sphere_add(radius=r, location=c, segments=16, ring_count=8)
    o = bpy.context.object; o.scale = scale; return add(o, m)

def seg(a, b, r1, m, r2=None):
    a = Vector(a); b = Vector(b); d = b - a; L = d.length
    bpy.ops.mesh.primitive_cone_add(vertices=12, radius1=r1, radius2=r2 if r2 else r1 * 0.85, depth=L, location=(a + b) / 2)
    o = bpy.context.object
    o.rotation_mode = 'QUATERNION'; o.rotation_quaternion = Vector((0, 0, 1)).rotation_difference(d.normalized())
    add(o, m); return o

def limb_pts(start, angles, lengths):
    """angles in degrees from straight down, positive swings toward +x (screen right / facing dir); returns joints"""
    pts = [Vector(start)]; tot = 0
    for a, L in zip(angles, lengths):
        tot += a; r = math.radians(tot)
        pts.append(pts[-1] + Vector((math.sin(r) * L, 0, -math.cos(r) * L)))
    return pts

POSES = {
 # arm: (shoulder, elbow) for back(left) and front(right) arm ; leg: (hip, knee)
 'stand':  dict(la=(-8, 10), ra=(8, -6), ll=(-4, 2), rl=(5, -1), lean=0),
 'punch':  dict(la=(40, 95), ra=(88, 2), ll=(-14, 10), rl=(18, -6), lean=8),
 'block':  dict(la=(55, 110), ra=(65, 105), ll=(-8, 6), rl=(10, -4), lean=4),
 'aim':    dict(la=(70, 15), ra=(80, 4), ll=(-8, 4), rl=(10, -3), lean=3),
 'crutch': dict(la=(-14, 4), ra=(14, -4), ll=(-4, 2), rl=(5, -1), lean=0),
 'down':   dict(la=(-30, 20), ra=(150, 20), ll=(-6, 10), rl=(8, 20), lean=0),
}

def person(p, pose_name):
    global ROOT
    reset(); MATS.clear()
    bpy.ops.object.empty_add(location=(0, 0, 0)); ROOT = bpy.context.object
    P = POSES[pose_name]
    H = p.get('height', 1.78); s = H / 1.8; bulk = p.get('bulk', 1.0)
    skin = mat(p['skin'], 0.55); top = mat(p['top'], 0.75); pants = mat(p['pants'], 0.8)
    boots = mat(p.get('boots', '#1a1818'), 0.5); hair = mat(p.get('hair', '#141014'), 0.7)
    sleeves = p.get('sleeves', 'long')
    hip_z = 0.93 * s; sh_z = 1.46 * s; neck_z = 1.53 * s; head_z = 1.69 * s
    tw = 0.38 * s * max(bulk,0.9); td = 0.23 * s * max(bulk,0.9)
    lean = P['lean']
    # torso: tapered chest + waist + shoulders
    lx0 = math.radians(lean)
    cx = math.sin(lx0) * 0.25 * s
    chest_z = sh_z - 0.16 * s
    sphere((cx, 0, chest_z), 1.0, top, scale=(tw * 0.62, td * 0.62, 0.22 * s))
    seg((0, 0, hip_z + 0.02 * s), (cx * 0.7, 0, chest_z), tw * 0.42, top, tw * 0.5)
    box((0, 0, hip_z), (tw * 0.82, td * 0.9, 0.16 * s), pants, bevel=0.04 * s)
    belt = box((0, -0.002, hip_z + 0.08 * s), (tw * 0.86, td * 0.95, 0.04 * s), mat('#1a1414', 0.5), bevel=0.012)
    arm_r0 = 0.068 * s * max(bulk, 0.95) ** 1.15
    shm = top if sleeves in ('long', 'short') else skin
    for xo in (-1, 1):
        sphere((cx + xo * (tw / 2 + arm_r0 * 0.2), 0, sh_z - 0.03 * s), arm_r0 * 1.45, shm, scale=(1, 0.9, 0.85))
    seg((cx, 0, sh_z - 0.02 * s), (cx, 0, sh_z + 0.05 * s), tw * 0.28, skin if sleeves == 'none' else top, tw * 0.12)
    if p.get('stripe'):
        st = mat(p['stripe'], 0.3, emit=p['stripe'], es=0.6)
        box((0, -td / 2 - 0.004, hip_z + 0.15 * s), (tw * 1.02, 0.01, 0.04 * s), st, bevel=0)
        box((0, -td / 2 - 0.004, sh_z - 0.12 * s), (tw * 1.02, 0.01, 0.04 * s), st, bevel=0)
    if p.get('vest'):
        box((0, -0.01, (hip_z + sh_z) / 2 + 0.05 * s), (tw * 1.06, td * 1.08, (sh_z - hip_z) * 0.8), mat(p['vest'], 0.7), bevel=0.03 * s)
    # neck + head
    lx = math.radians(lean)
    hx = math.sin(lx) * (head_z - hip_z)
    seg((hx * 0.8, 0, sh_z), (hx * 0.9, 0, neck_z + 0.04 * s), 0.055 * s * bulk ** 0.5, skin)
    HS = 1.18
    head = sphere((hx, 0, head_z), 0.11 * s * HS, skin, scale=(0.92, 1.0, 1.1))
    # face: eyes facing camera (-y) slightly toward +x
    ey = -0.098 * s * HS; eye_c = p.get('eyes', '#2a2420')
    for ex in (-0.035, 0.04):
        sphere((hx + ex * s * HS, ey, head_z + 0.015 * s), 0.016 * s, mat('#f0ece4', 0.3))
        sphere((hx + ex * s * HS + 0.002, ey - 0.009 * s, head_z + 0.015 * s), 0.014 * s, mat(eye_c, 0.3, emit=eye_c if p.get('eyeglow') else None, es=1))
    box((hx + 0.005, ey + 0.004, head_z - 0.055 * s), (0.05 * s, 0.01, 0.012 * s), mat('#6a3a30', 0.6), bevel=0)
    hairstyle(p, hair, (hx, 0, head_z), s * HS)
    # extras on head
    if p.get('goggles'):
        box((hx, ey + 0.012, head_z + 0.02 * s), (0.2 * s, 0.03, 0.04 * s), mat('#202024', 0.3, emit=p['goggles'], es=2.5), bevel=0.005)
    if p.get('mask'):
        box((hx, ey + 0.01, head_z - 0.005 * s), (0.17 * s, 0.03, 0.16 * s), mat(p['mask'], 0.4), bevel=0.02)
    # legs
    leg_len = (0.47 * s, 0.46 * s)
    for side, key, xo in (('l', 'll', -0.09), ('r', 'rl', 0.09)):
        a = P[key]; start = (xo * s * bulk, 0.02 if side == 'l' else -0.02, hip_z - 0.04 * s)
        j = limb_pts(start, a, leg_len)
        seg(j[0], j[1], 0.09 * s * max(bulk,0.95), pants, 0.075 * s * max(bulk,0.95))
        if side == 'l' and p.get('stump'):
            box((j[1].x, j[1].y, j[1].z - 0.02 * s), (0.13 * s, 0.13 * s, 0.07 * s), pants, bevel=0.03 * s)
            continue
        seg(j[1], j[2], 0.072 * s * max(bulk,0.95), pants, 0.06 * s * max(bulk,0.95))
        box((j[2].x + 0.05 * s, j[2].y, j[2].z - 0.03 * s), (0.25 * s, 0.11 * s, 0.09 * s), boots, bevel=0.025 * s)
    # arms
    arm_len = (0.31 * s, 0.29 * s)
    arm_r = 0.068 * s * max(bulk, 0.95) ** 1.15
    hands = {}
    for side, key, xo in (('l', 'la', -1), ('r', 'ra', 1)):
        a = P[key]; sx = xo * (tw / 2 + arm_r * 0.6) + hx * 0.7
        j = limb_pts((sx, 0.04 if side == 'l' else -0.04, sh_z - 0.02 * s), a, arm_len)
        um = top if sleeves in ('long', 'short') else skin
        fm = top if sleeves == 'long' else skin
        if p.get('cyberarm') == side:
            um = fm = mat('#8a909a', 0.25, 0.9)
        seg(j[0], j[1], arm_r, um, arm_r * 0.85)
        seg(j[1], j[2], arm_r * 0.85, fm, arm_r * 0.7)
        if p.get('seams') and fm == skin:
            mid = (j[1] + j[2]) / 2
            seg(j[1] + (j[2] - j[1]) * 0.1 + Vector((0, -arm_r * 0.95, 0)), j[1] + (j[2] - j[1]) * 0.9 + Vector((0, -arm_r * 0.8, 0)), 0.02, mat('#e8f0f8', 0.15, 0.9, emit='#8ae4ff', es=4))
        if p.get('tattoo') and fm == skin:
            seg(j[1] + (j[2] - j[1]) * 0.2, j[1] + (j[2] - j[1]) * 0.7, arm_r * 0.88, mat(p['tattoo'], 0.6), arm_r * 0.75)
        hand_m = skin if p.get('cyberarm') != side else mat('#8a909a', 0.25, 0.9)
        sphere(j[2] + (j[2] - j[1]).normalized() * 0.04 * s, 0.05 * s * bulk ** 0.5, hand_m)
        hands[side] = (j[1], j[2])
    # held items
    item = p.get('item')
    if item and pose_name != 'down':
        e, w = hands['r']; d = (w - e).normalized()
        if item == 'rifle':
            seg(w - d * 0.15, w + d * 0.75, 0.03, mat('#6a6e78', 0.25, 0.9, emit='#3a3e48', es=0.5))
            box((w.x - d.x * 0.25, -0.05, w.z - 0.04), (0.18, 0.04, 0.07), mat('#2a2018', 0.6), bevel=0.01)
        elif item == 'pistol':
            box((w.x + d.x * 0.08, -0.06, w.z + d.z * 0.08), (0.14, 0.03, 0.07), mat('#1e1e22', 0.4, 0.6), bevel=0.01)
        elif item == 'pipe':
            seg(w - d * 0.1, w + d * 0.6 + Vector((0, 0, 0.3)), 0.02, mat('#6a6a72', 0.4, 0.8))
        elif item == 'deck':
            box((w.x + 0.05, -0.12, w.z + 0.05), (0.18, 0.04, 0.12), mat('#18181c', 0.3, emit='#40d8e0', es=1.2), bevel=0.01)
        elif item == 'smg':
            box((w.x + d.x * 0.1, -0.06, w.z + d.z * 0.1), (0.3, 0.04, 0.09), mat('#1e1e22', 0.4, 0.6), bevel=0.01)
    if item == 'rifle' and pose_name in ('stand', 'down'):
        seg((-tw * 0.55, -td / 2 - 0.03, sh_z + 0.02 * s), (tw * 0.6, -td / 2 - 0.03, hip_z - 0.12 * s), 0.034, mat('#6a6e78', 0.25, 0.9, emit='#3a3e48', es=0.5))
    if p.get('bag'):
        box((tw / 2 + 0.08 * s, -0.06, hip_z - 0.02 * s), (0.14 * s, 0.16 * s, 0.22 * s), mat(p['bag'], 0.6), bevel=0.02)
        box((tw / 2 + 0.08 * s, -0.145 * s, hip_z - 0.02 * s), (0.07 * s, 0.005, 0.02 * s), mat('#f0ece4', 0.5), bevel=0)
        box((tw / 2 + 0.08 * s, -0.145 * s, hip_z - 0.02 * s), (0.02 * s, 0.005, 0.07 * s), mat('#f0ece4', 0.5), bevel=0)
    if p.get('stetho'):
        seg((-0.06 * s, -td / 2 - 0.01, sh_z - 0.02 * s), (0, -td / 2 - 0.01, sh_z - 0.18 * s), 0.026, mat('#eef0f4', 0.3, 0.6, emit='#c8ccd4', es=0.8))
        seg((0.06 * s, -td / 2 - 0.01, sh_z - 0.02 * s), (0, -td / 2 - 0.01, sh_z - 0.18 * s), 0.026, mat('#eef0f4', 0.3, 0.6, emit='#c8ccd4', es=0.8))
    if p.get('crutches'):
        cm = mat('#9aa0a8', 0.3, 0.8)
        for xo in (-tw / 2 - 0.12 * s, tw / 2 + 0.12 * s):
            seg((xo, -0.02, sh_z - 0.08 * s), (xo * 1.25, -0.02, 0.0), 0.024, cm)
            box((xo, -0.02, sh_z - 0.08 * s), (0.12 * s, 0.04, 0.03), mat('#2a2a2e', 0.6), bevel=0.005)
    if p.get('coat'):
        box((0, 0.01, (hip_z + sh_z) / 2 - 0.08 * s), (tw * 1.12, td * 1.15, (sh_z - hip_z) + 0.3 * s), mat(p['coat'], 0.75), bevel=0.04 * s)
    # pose: down = lying on back
    if pose_name == 'down':
        ROOT.rotation_mode = 'XYZ'; ROOT.rotation_euler = (0, math.radians(90), 0); ROOT.location = (-1.0 * s, 0, 0.3 * s)
    else:
        ROOT.rotation_euler[2] = math.radians(-18)

def hairstyle(p, hair, c, s):
    hx, _, hz = c; st = p.get('style', 'short')
    if st == 'cap':
        cm = mat(p.get('cap', '#202026'), 0.7)
        sphere((hx, 0.005, hz + 0.045 * s), 0.118 * s, cm, scale=(0.95, 1.0, 0.7))
        box((hx - 0.12 * s, 0.05 * s, hz + 0.035 * s), (0.16 * s, 0.12 * s, 0.03 * s), cm, rot=(0, 0, math.radians(-25)), bevel=0.01)  # brim backwards
        box((hx, -0.0, hz + 0.075 * s), (0.2 * s, 0.2 * s, 0.025 * s), mat('#5a5a68', 0.5), bevel=0.01)
        sphere((hx - 0.02, 0.03, hz - 0.03 * s), 0.11 * s, hair, scale=(1.02, 0.95, 0.75))  # shaggy sides
    elif st == 'shaggy':
        sphere((hx - 0.01, 0.02, hz + 0.03 * s), 0.125 * s, hair, scale=(1.0, 1.0, 0.85))
    elif st == 'bob':
        sphere((hx, 0.045, hz + 0.01 * s), 0.13 * s, hair, scale=(1.08, 0.95, 1.05))
        box((hx, -0.09 * s, hz + 0.06 * s), (0.18 * s, 0.04 * s, 0.05 * s), hair, bevel=0.015)
    elif st == 'pony':
        sphere((hx, 0.01, hz + 0.03 * s), 0.118 * s, hair, scale=(1.0, 1.0, 0.85))
        seg((hx - 0.1 * s, 0.02, hz + 0.04 * s), (hx - 0.2 * s, 0.0, hz - 0.2 * s), 0.045 * s, hair)
    elif st == 'mohawk':
        sphere((hx, 0.01, hz + 0.02 * s), 0.114 * s, mat('#3a2a26', 0.8), scale=(1.0, 1.0, 0.9))
        box((hx, 0.0, hz + 0.15 * s), (0.05 * s, 0.2 * s, 0.18 * s), mat(p['hair'],0.5,emit=p['hair'],es=0.4), bevel=0.012)
    elif st == 'buzz':
        sphere((hx, 0.006, hz + 0.02 * s), 0.114 * s, hair, scale=(1.0, 1.0, 0.92))
    elif st == 'white':
        sphere((hx, 0.01, hz + 0.03 * s), 0.118 * s, hair, scale=(1.0, 1.0, 0.85))
    elif st == 'hood':
        sphere((hx, 0.045, hz + 0.03 * s), 0.14 * s, hair, scale=(1.05, 0.9, 1.05))
    elif st == 'bald':
        pass
    else:
        sphere((hx, 0.01, hz + 0.035 * s), 0.117 * s, hair, scale=(1.0, 1.0, 0.8))

def render(path):
    os.makedirs(os.path.dirname(path), exist_ok=True)
    bpy.context.scene.render.filepath = path; bpy.ops.render.render(write_still=True)

if __name__ == '__main__':
    spec = json.load(open(sys.argv[sys.argv.index('--') + 1]))
    for name, p in spec.items():
        for pose in p.get('poses', ['stand', 'down']):
            person(p, pose); render(f'{OUT}/raw/{name}_{pose}.png')
