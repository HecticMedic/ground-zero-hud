import numpy as np
from PIL import Image
W, H = 320, 180
def light_sprite(a, amb, left=None, right=None, top=None):
    a = a.astype(np.float32); rgb = a[..., :3] / 255; al = a[..., 3] > 0
    out = rgb * (np.array(amb, np.float32))
    h, w = al.shape
    dl = np.full((h, w), 99, np.int32); dr = np.full((h, w), 99, np.int32); dt = np.full((h, w), 99, np.int32)
    for y in range(h):
        run = 99
        for x in range(w):
            run = run + 1 if al[y, x] else 0
            dl[y, x] = run if al[y, x] else 99
        run = 99
        for x in range(w - 1, -1, -1):
            run = run + 1 if al[y, x] else 0
            dr[y, x] = run if al[y, x] else 99
    for x in range(w):
        run = 99
        for y in range(h):
            run = run + 1 if al[y, x] else 0
            dt[y, x] = run if al[y, x] else 99
    def rim(dist, col, k):
        m = ((dist == 2) * 1.0 + (dist == 3) * .3)[..., None]
        return rgb * m * np.array(col, np.float32) * k + m * np.array(col, np.float32) * .03
    if left: out += rim(dl, *left)
    if right: out += rim(dr, *right)
    if top: out += rim(dt, *top)
    o = np.zeros_like(a); o[..., :3] = np.clip(out, 0, 1) * 255; o[..., 3] = a[..., 3]
    return o.astype(np.uint8)

def scene(bgfile, frame, x=214, tick=0, amb=(.62, .64, .86), left=((1.0, .74, .44), .75), right=((1.0, .3, .75), .8), top=((1.0, .8, .55), .5), rain=True, flip=False):
    bg = Image.open(bgfile).convert('RGBA')
    spr = frame[:, ::-1] if flip else frame
    lit = Image.fromarray(light_sprite(spr, amb, left, right, top), 'RGBA')
    # soft contact shadow + faint mirror in the wet apron
    b = np.array(bg).astype(np.float32)
    yy, xx = np.mgrid[0:H, 0:W]
    sh = np.clip(1 - np.hypot((xx - x) / 17.0, (yy - 161) / 2.6), 0, 1)
    b[..., :3] *= (1 - sh * .55)[..., None]
    bg = Image.fromarray(b.astype(np.uint8), 'RGBA')
    mir = np.array(lit)[::-1].copy(); mir[..., 3] = (mir[..., 3] * .16).astype(np.uint8)
    mirc = Image.fromarray(mir, 'RGBA').resize((96, 40), Image.NEAREST)
    bg.alpha_composite(mirc, (x - 48, 162))
    bg.alpha_composite(lit, (x - 48, 160 - 90))
    if rain:
        r = np.random.default_rng(100 + tick)
        b = np.array(bg).astype(np.float32)
        for _ in range(110):
            rx = r.integers(0, W + 40); ry = r.integers(-10, 158); ln = r.integers(5, 11); br = r.uniform(.05, .16)
            for i in range(ln):
                px_, py_ = rx - i // 3, ry + i
                if 0 <= px_ < W and 0 <= py_ < 160: b[py_, px_, :3] += 255 * br * np.array([.75, .85, 1.0])
        for _ in range(26):
            sx = r.integers(0, W); sy = r.integers(157, H)
            b[sy, sx, :3] += 46; 
            if sx + 1 < W: b[sy, sx + 1, :3] += 22
            if sx > 0: b[sy, sx - 1, :3] += 22
        bg = Image.fromarray(np.clip(b, 0, 255).astype(np.uint8), 'RGBA')
    return bg.convert('RGB')

if __name__ == '__main__':
    strip = np.array(Image.open('dec_stand.png'))
    fr = [strip[:, i * 96:(i + 1) * 96] for i in range(4)]
    s = scene('bg_station_night.png', fr[0])
    s.resize((960, 540), Image.NEAREST).save('01_station_night_dec.png')
    # animated: breathing + rain
    frames = [scene('bg_station_night.png', fr[(t // 2) % 4], tick=t).resize((640, 360), Image.NEAREST) for t in range(8)]
    frames[0].save('02_station_night_idle.gif', save_all=True, append_images=frames[1:], duration=170, loop=0)
    # moods
    d = scene('bg_station_dawn.png', fr[0], amb=(.98, .9, .92), left=((1.0, .8, .7), .25), right=None, top=((1.0, .85, .8), .3), rain=False)
    f = scene('bg_station_fire.png', fr[0], amb=(.66, .56, .62), left=((1.0, .5, .2), 1.1), right=((1.0, .3, .75), .6), top=((1.0, .7, .4), .5), rain=False, flip=True)
    sheet = Image.new('RGB', (W * 2 + 4, H), (10, 10, 14)); sheet.paste(d, (0, 0)); sheet.paste(f, (W + 4, 0))
    sheet.resize((sheet.width * 2, H * 2), Image.NEAREST).save('03_same_art_dawn_and_fire.png')
    # before / after
    old = Image.open('/home/claude/ground-zero-hud/spr/dec_stand.png').convert('RGBA').crop((0, 0, 96, 96))
    new = Image.fromarray(fr[0], 'RGBA')
    ba = Image.new('RGBA', (150, 84), (44, 46, 60, 255))
    ba.alpha_composite(old.crop((14, 12, 82, 96)), (4, 0)); ba.alpha_composite(new.crop((24, 12, 72, 96)), (88, 0))
    ba.resize((150 * 7, 84 * 7), Image.NEAREST).convert('RGB').save('04_dec_before_after.png')
    print('ok')
