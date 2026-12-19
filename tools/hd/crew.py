"""The crew on the same rig as Dec, each with their own build. 3/4 view, same light, same scale (0.987 px per inch: Dec 6'6" = 77)."""
import numpy as np
from PIL import Image
import rig2
from rig2 import Sprite, render, MATS, MID, OUT, hexc, save_preview

def H_(s): return hexc(s)
BASE = {'K': OUT, 'B': H_('2a1a22'), 'W': H_('cfc8c0'), 'M': H_('5a2c34')}
def skinmap(mat):
    r = MATS[mat]; mix = tuple((a + b) // 2 for a, b in zip(r[1], r[2]))
    return {'d': r[0], 's': r[1], 'x': mix, 'S': r[2], 'T': r[3]}

HEADS = {
 # Keys: choppy black bob with a violet streak, Virtuality goggles down over the eyes, black lips, choker
 'keys': (["....KKKKKKKK....",
           "..KKHHHHHHHHKK..",
           ".KHHHHHHvVHHHHK.",
           ".KHHHHHhvVHhHHK.",
           ".KHHHHhHvSSTTTK.",
           ".KgggggggggggggK",
           ".KgHHgGGGGgGGGgK",
           ".KgggggggggggggK",
           ".KHHHHxSSSSSSTTK",
           ".KHHHHhxSSSSSSK.",
           ".KHHhHHxSSMMSK..",
           ".KHhKHHKxSSSK...",
           "..KK.KK.KccK....",
           "........KssK...."], 'skin_pale', {'H': '0b0912', 'h': '26203a', 'g': '2e3040', 'G': '4fe8f0', 'v': '7a3fc0', 'V': 'a86ae8', 'M': '3a1040', 'c': '0c0a12'}),
 # Rina: sharp face, brown hair scraped back into a ponytail
 'rina': ([".....KKKKKK.....",
           "...KKHHHHHhKK...",
           "..KHHHhhHHhhhK..",
           "KKKHHHHHHSTTTK..",
           "KHhKHHxSBBSTBBK.",
           "KHhHKsSWeSSTeTK.",
           "KHhHKdxSSSSSTTTK",
           ".KHhKKxSSSSSsTK.",
           ".KHhK.KxSSMMSK..",
           "..KK...KxsSSK...",
           "........KssK...."], 'skin', {'H': '3a2418', 'h': '6a442a', 'e': '3a2a1c'}),
 # Mateo: short black hair, trimmed beard, tan
 'mateo': (["....KKKKKKK.....",
           "..KKHHHHHHHKK...",
           ".KHHHhhHHHHhhK..",
           ".KHHHHHHHHHhhhK.",
           ".KHHHxSSSSTTTTK.",
           ".KHHxSBBBSTBBTK.",
           ".KHsSSWeSSTeTTK.",
           ".KHdsxSSSSSTTTTK",
           "..KbbxSSSSSSsTK.",
           "..KbbbbSMMMbbK..",
           "...KbbbbbbbbK...",
           "....KKbbbbKK...."], 'skin_tan', {'H': '0e0c14', 'h': '2a2636', 'b': '2a1e22', 'e': '2a1c14'}),
 # Rooster: tall faded-red mohawk, shaved sides, stubble
 'rooster': (["......KKKK......",
           ".....KRRrrK.....",
           ".....KRRRrK.....",
           "....KRRRRrrK....",
           "....KRRRRRrK....",
           "...KKRRRRRrKK...",
           "..KxxRRRRrrSTK..",
           ".KxxxxRRrSTTTTK.",
           ".KxxxSBBBSTBBTK.",
           ".KxsSSWeSSTeTTK.",
           ".KxdsxSSSSSTTTTK",
           ".KKxxbSSSSSSsTK.",
           "..KKbbbSMMMMSK..",
           "....KbbbbSSSK...",
           ".....KKbbbK....."], 'skin', {'R': 'a8342e', 'r': 'd86a4a', 'b': '8a6058', 'e': '2a3a4a'}),
 # Nico: sixteen, short black hair, brown skin, no beard
 'nico': (["....KKKKKKK.....",
           "..KKHHHHHHHKK...",
           ".KHHHHhhHHHHhK..",
           ".KHHHxSSSTTTTK..",
           ".KHHxSBBSSTBBK..",
           ".KHsSSWeSSTeTTK.",
           ".KHdsxSSSSSTTTK.",
           "..KsxxSSSSSSsK..",
           "..KKxxSSMMMSK...",
           "....KxsSSSSK....",
           ".....KKssKK....."], 'skin_brown', {'H': '0c0a12', 'h': '262234', 'e': '1e140e'}),
}

def build(name, h, kx, top, sleeves, pants, skin, boots='boot', sleeve_mat=None, open_shirt=None, vest=None, belly=0.0, kr=None, extras=(), head_dx=0, breath=0):
    ky = h / 72.0; kr = kr or kx
    def Q(p): return (48 + (p[0] - 48) * kx, 90.5 + (p[1] - 90.5) * ky)
    poly = lambda pts: rig2.poly([Q(p) for p in pts])
    cap = lambda p0, p1, r0, r1: rig2.cap(Q(p0), Q(p1), r0 * kr, r1 * kr)
    ell = lambda cx, cy, rx, ry: rig2.ell(*Q((cx, cy)), rx * kr, ry * (kr + ky) / 2)
    dy = -breath / ky
    arm = (sleeve_mat or top) if sleeves else skin
    sp = Sprite()
    if 'rifle' in extras:                                   # slung across the back, muzzle up
        sp.add(rig2.cap(Q((33, 60)), Q((60, 22)), 1.3, 1.1), 'black', 1.2); sp.add(rig2.cap(Q((33, 60)), Q((38, 53)), 2.2, 1.8), 'black', 1.6)
    if 'crutch' in extras:
        sp.add(rig2.cap(Q((66, 44)), Q((69, 90)), 1.0, 1.0), 'steel', 1.0)
    FA = sp.add(cap((59.0, 34.5 + dy), (60.2, 45), 4.4, 3.9), arm, 4.2 * kr)
    sp.add(cap((60.2, 45), (61.6, 54.5), 3.8, 3.0), arm, 3.6 * kr, pid=FA)
    sp.add(ell(62.2, 58.6, 3.2, 3.7), skin, 3.0 * kr, pid=FA)
    FL = sp.add(cap((54.2, 57), (55.2, 71.5), 6.2, 5.0), pants, 5.2 * kr)
    sp.add(cap((55.2, 71.5), (55.6, 82), 4.9, 4.4), pants, 4.4 * kr, pid=FL)
    sp.add(poly([(50.2, 79.5), (60.6, 79.5), (61.2, 83.6), (49.8, 83.6)]), pants, 2.6, pid=FL)
    sp.add(poly([(50.6, 82.6), (60, 82.6), (61, 85.4), (66.4, 87.2), (67, 90.5), (50, 90.5), (50, 85)]), boots, 2.6)
    NL = sp.add(cap((44.0, 57), (43.0, 71.5), 6.4, 5.2), pants, 5.4 * kr)
    if 'stump' in extras:                                   # left leg gone below the knee, trouser leg pinned up
        sp.add(poly([(38.4, 70), (48, 70), (47.4, 76), (39.4, 76)]), pants, 3.0 * kr, pid=NL)
    else:
        sp.add(cap((43.0, 71.5), (42.6, 82), 5.1, 4.5), pants, 4.5 * kr, pid=NL)
        sp.add(poly([(37.4, 79.5), (48.0, 79.5), (48.6, 83.6), (37.0, 83.6)]), pants, 2.6, pid=NL)
        sp.add(poly([(37.8, 82.6), (47.2, 82.6), (48.2, 85.4), (53.6, 87.2), (54.2, 90.5), (37.2, 90.5), (37.2, 85)]), boots, 2.6)
    sp.add(poly([(39.4, 49.5), (59.4, 49.5), (60.8, 56), (57.0, 60.5), (49.4, 58.0), (44, 60.5), (37.6, 57)]), pants, 6.0 * kr)
    torso = poly([(44.4, 30.2 + dy), (40.4, 31 + dy), (37.4, 34 + dy), (37.2, 40 + dy), (38.6, 46), (39.6, 51.5),
                  (59.2, 51.5), (60.6 + belly, 46), (62.0 + belly * .5, 40.5 + dy), (61.4, 35.5 + dy), (58.6, 31.2 + dy), (54, 30.4 + dy)])
    T = sp.add(torso, top, 7.0 * kr)
    if belly:
        sp.add(ell(55 + belly * .4, 45.5, 7.5, 6.5) & torso | ell(56 + belly * .5, 46, 6.5, 5.5), open_shirt or top, 5.0 * kr, pid=T)
    if open_shirt:
        sp.repaint(poly([(49, 30 + dy), (55.5, 30 + dy), (58 + belly, 40), (58.5 + belly, 51.5), (50.5, 51.5), (50, 40)]), open_shirt)
        sp.shift(poly([(49, 30 + dy), (50.6, 30 + dy), (51.6, 40), (52, 51.5), (50.4, 51.5), (50, 40)]), -1)
    if vest:
        vm = poly([(40.5, 32.5 + dy), (58.8, 32.5 + dy), (61.4, 40), (60.8, 48.5), (38.8, 48.5), (37.6, 40)])
        sp.repaint(vm, vest)
        sp.shift(poly([(40, 43), (61, 43), (61, 44), (40, 44)]) & vm, -1)
        for px in (42.5, 49, 55.5): sp.shift(poly([(px, 44.5), (px + 4.6, 44.5), (px + 4.6, 48), (px, 48)]) & vm, +1)
    sp.shift(poly([(36, 39), (42.4, 40), (43.4, 52), (37, 52)]) & (sp.pid == T), -1)
    sp.add(poly([(39.5, 49.8), (59.4 + belly * .6, 49.8), (59.9 + belly * .6, 52.6), (39.2, 52.6)]), 'belt', 1.6)
    sp.add(poly([(45.6, 26), (53.6, 27), (54.2, 31.4 + dy), (44.6, 31.4 + dy)]), skin, 4.0 * kr, pid=T)
    if 'bag' in extras:                                     # jump bag on the far hip, strap across the chest
        sp.add(poly([(41, 31 + dy), (43, 31 + dy), (60, 50), (58, 51)]), 'black', 1.0)
        sp.add(poly([(55, 50), (66, 50), (67, 61), (56, 61)]), 'bag', 2.6)
    if 'skirt' in extras:                                   # short flared skirt over the tights, chunky platform boots
        sp.add(poly([(38.6, 50), (60.2, 50), (65.5, 64.5), (33.5, 64.5)]), 'charcoal', 3.0 * kr)
        for (a_, b_) in ((37.2, 53.8), (50, 67)):
            sp.add(poly([(a_ + .4, 75), (a_ + 10.4, 75), (b_ + .4, 86.5), (b_ + .4, 90.5), (a_ - 1, 90.5)]), 'black', 2.6)
    if 'deck' in extras:
        sp.add(poly([(53, 51), (63, 51), (63.6, 59.5), (53.4, 59.5)]), 'steel', 1.6)
    NA = sp.add(cap((38.2, 38 + dy), (37.8, 45.6), 5.0, 4.4), arm, 4.6 * kr)
    sp.add(cap((37.8, 45.6), (40.4, 55), 4.6, 3.3), arm if sleeves else skin, 4.0 * kr, pid=NA)
    sp.add(ell(41.2, 59.2, 3.6, 4.0), skin, 3.2 * kr, pid=NA)
    sp.add(ell(38.8, 35.4 + dy, 5.8, 5.6), (sleeve_mat or top) if (sleeves or sleeves is None) else skin, 5.0 * kr, pid=NA)
    if sleeves is None:                                     # short sleeves: cloth to mid upper arm
        sp.repaint(poly([(32, 30), (45, 30), (45, 42.5), (32, 42.5)]) & (sp.pid == NA), top)
        sp.repaint(poly([(56, 30), (66, 30), (66, 41.5), (56, 41.5)]) & (sp.pid == FA), top)
    if 'crutch' in extras:
        sp.add(rig2.cap(Q((36, 46)), Q((31, 90)), 1.0, 1.0), 'steel', 1.0); sp.add(rig2.cap(Q((35, 44)), Q((40, 47)), 1.4, 1.4), 'steel', 1.2)
    mat, tone, pid, nx = sp.down()
    img = render(mat, tone, pid, nx)
    def qi(x, y):
        a, b = Q((x + .5, y + .5)); return int(a), int(b)
    def T_(x, y, dt):
        x, y = qi(x, y); m = mat[y, x]
        if m >= 0 and img[y, x, 3]: img[y, x, :3] = MATS[MID[m]][int(np.clip(tone[y, x] + dt, 0, 4))]
    def P(x, y, c):
        x, y = qi(x, y); img[y, x, :3] = c; img[y, x, 3] = 255
    for p in [(52, 53), (52, 55), (52, 57), (50, 57), (49, 58), (54, 57), (55, 58), (53, 72), (54, 73), (56, 72), (52, 79), (57, 79)]: T_(*p, -1)
    if 'stump' not in extras:
        for p in [(41, 73), (42, 74), (44, 73), (39, 79), (45, 79)]: T_(*p, -1)
        T_(45, 84, +1); T_(46, 85, +1)
    T_(58, 84, +1); T_(59, 85, +1); T_(43, 58, -1); T_(64, 59, -1)
    P(53, 51, hexc('9db6c2'))
    if 'bag' in extras:
        for (x, y) in [(60, 54), (61, 54), (62, 54), (61, 53), (61, 55)]: P(x, y, hexc('e8e4d8'))
    if 'deck' in extras:
        P(55, 54, hexc('4fe0e8')); P(57, 54, hexc('4fe0e8')); P(59, 56, hexc('e85a9a'))
    if 'stetho' in extras:
        for (x, y) in [(46, 31), (46, 33), (47, 35), (48, 37), (55, 31), (55, 33), (54, 35), (53, 37), (51, 38), (50, 38), (52, 38)]: P(x, y, hexc('1a1a22'))
        P(51, 40, hexc('b8c0c8')); P(51, 41, hexc('7c8894'))
    if vest == 'ratvest':                                    # a patch on the vest
        for (x, y) in [(55, 36), (56, 36), (55, 37), (56, 37)]: P(x, y, hexc('e8d8a0'))
    if 'skirt' in extras:                                   # fishnet on the tights, stripes down the sleeves, buckles, hem
        ti, st_ = MID.index('tights'), MID.index('stripe')
        for y in range(96):
            for x in range(96):
                if mat[y, x] == ti and (x + y) % 3 == 0 and img[y, x, 3]: img[y, x, :3] = MATS['skin_pale'][max(tone[y, x] - 1, 0)]
                if mat[y, x] == st_ and y % 3 == 0 and img[y, x, 3]: img[y, x, :3] = hexc(['3a3550', '5a5478', '8a84a8', 'b8b2d0', 'dcd8ee'][tone[y, x]])
        for p in [(40, 77), (41, 77), (40, 81), (41, 81), (53, 77), (54, 77), (53, 81), (54, 81)]: P(*p, hexc('b8c0c8'))
        for p in [(57, 40), (58, 41), (57, 42)]: P(*p, hexc('a86ae8'))          # a patch on the jacket
        for x_ in range(46, 54): P(x_, 30, hexc('0c0a12'))
        P(50, 31, hexc('b8c0c8'))
        for p in [(58, 49), (60, 46), (61, 43), (61, 40), (60, 37)]: P(*p, hexc('4fe8f0'))   # deck cable up to the port
    # head
    grid, smat, cols = HEADS[name]
    cmap = dict(BASE); cmap.update(skinmap(smat)); cmap.update({k: hexc(v) for k, v in cols.items()})
    cx, cy = Q((49.5, 30.2))
    gx = int(round(cx)) - 8 + head_dx; gy = int(round(cy - breath)) - (len(grid) - 1)
    for r, row in enumerate(grid):
        for c, ch in enumerate(row):
            if ch != '.' and 0 <= gy + r < 96: img[gy + r, gx + c, :3] = cmap[ch]; img[gy + r, gx + c, 3] = 255
    return img

SPEC = {
 'keys':    dict(h=60, kx=.50, top='gothtop', sleeves=True, sleeve_mat='stripe', pants='tights', skin='skin_pale', boots='boot', extras=('deck', 'skirt'), head_dx=1, kr=.56),
 'rina':    dict(h=62, kx=.48, top='navy', sleeves=None, pants='pants', skin='skin', vest='ratvest', extras=('crutch', 'stump'), kr=.52),
 'mateo':   dict(h=69, kx=.60, top='tanj', sleeves=True, pants='black', skin='skin_tan', vest='vest', extras=('rifle',), kr=.60),
 'rooster': dict(h=67, kx=.68, top='leather', sleeves=True, pants='denim', skin='skin', open_shirt='tank', belly=2.6, kr=.66),
 'nico':    dict(h=66, kx=.52, top='navy', sleeves=None, pants='black', skin='skin_brown', extras=('stetho', 'bag'), kr=.52),
}
if __name__ == '__main__':
    import dec2
    frames = {'dec': dec2.build(0)}
    for n, sp_ in SPEC.items():
        frames[n] = build(n, **sp_)
        f1 = build(n, **sp_, breath=1)
        Image.fromarray(np.concatenate([frames[n], frames[n], f1, f1], axis=1), 'RGBA').save(f'{n}_stand.png')
    order = ['keys', 'dec', 'rina', 'mateo', 'rooster', 'nico']
    sheet = Image.new('RGBA', (40 * 6 + 20, 92), (46, 48, 62, 255))
    for i, n in enumerate(order):
        sheet.alpha_composite(Image.fromarray(frames[n], 'RGBA'), (i * 40 - 28 + 10, -2))
    sheet.resize((sheet.width * 5, sheet.height * 5), Image.NEAREST).convert('RGB').save('crew_lineup.png')
    print('ok')
