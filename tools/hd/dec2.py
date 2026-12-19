import numpy as np, sys
from PIL import Image
from rig2 import *
import rig2
K = 1.07                      # Dec after the Beta: a notch bigger than the 72 px cast scale
def Q(p): return (48 + (p[0] - 48) * K, 90.5 + (p[1] - 90.5) * K)
def poly(pts): return rig2.poly([Q(p) for p in pts])
def cap(p0, p1, r0, r1): return rig2.cap(Q(p0), Q(p1), r0 * K, r1 * K)
def ell(cx, cy, rx, ry): return rig2.ell(*Q((cx, cy)), rx * K, ry * K)
def qi(x, y):
    a, b = Q((x + .5, y + .5)); return int(a), int(b)
HDY = int(round(Q((49, 29))[1])) - 29 - 2

HEAD = [
 "......KKKKKKKK....",
 "....KKCCCCCCLLK...",
 "...KcCCCCCCCCLLK..",
 "...KcCCCCCCCCCLK..",
 "...KcCCCCCCCCCLK..",
 "...KcCCCCCCCCCCK..",
 "...KcCCCCCCCCCCK..",
 ".KKKccccccccccccK.",
 ".KccKHhHxSSSTTTTK.",
 "..KKHhHxSBBBSTBBK.",
 "...KHhHsSSWeSTeTTK",
 "...KHhHdsSSSSSSTTK",
 "..KHhHHKxSSSSSSsK.",
 "..KHhKKKxbSSMMMSK.",
 "...KK..KxbbbSSSK..",
 ".........KbbbbK...",
]
_g = [list(r) for r in HEAD]
for r_, row in enumerate(["111", "001", "011", "001", "111"]):
    for c_, v in enumerate(row):
        if v == '1': _g[2 + r_][6 + c_] = 'R'
for r_, row in enumerate(["010", "110", "010", "010", "111"]):
    for c_, v in enumerate(row):
        if v == '1': _g[2 + r_][10 + c_] = 'R'
HEAD = ["".join(r) for r in _g]
HX, HY = 41, 17
SK = MATS['skin']; CP = MATS['cap']; HR = MATS['hair']
HCOL = {'K': OUT, 'c': CP[1], 'C': CP[2], 'L': CP[3], 'R': hexc('d2383c'),
        'H': HR[1], 'h': hexc('3a3448'), 'd': SK[0], 's': SK[1], 'x': hexc('8c574e'), 'S': SK[2], 'T': SK[3], 'b': hexc('7a5452'),
        'B': hexc('2a1a22'), 'W': hexc('cfc8c0'), 'e': hexc('2f7a4c'), 'M': hexc('4c2630')}

def build(breath=0.0):
    b = breath; dy = -b
    sp = Sprite()
    # ---- far arm
    FA = sp.add(cap((59.0, 34.5 + dy), (60.2, 45 + dy * .6), 4.4, 3.9), 'skin', 4.2)
    sp.add(cap((60.2, 45 + dy * .6), (61.6, 54.5), 3.8, 3.0), 'skin', 3.6, pid=FA)
    sp.add(ell(62.2, 58.6, 3.2, 3.7), 'skin', 3.0, pid=FA)
    # ---- far leg
    FL = sp.add(cap((54.2, 57), (55.2, 71.5), 6.2, 5.0), 'pants', 5.2)
    sp.add(cap((55.2, 71.5), (55.6, 82), 4.9, 4.4), 'pants', 4.4, pid=FL)
    sp.add(poly([(50.2, 79.5), (60.6, 79.5), (61.2, 83.6), (49.8, 83.6)]), 'pants', 2.6, pid=FL)
    sp.add(poly([(50.6, 82.6), (60, 82.6), (61, 85.4), (65.4, 87.2), (66, 90.5), (50, 90.5), (50, 85)]), 'boot', 3.0)
    # ---- near leg
    NL = sp.add(cap((44.0, 57), (43.0, 71.5), 6.4, 5.2), 'pants', 5.4)
    sp.add(cap((43.0, 71.5), (42.6, 82), 5.1, 4.5), 'pants', 4.5, pid=NL)
    sp.add(poly([(37.4, 79.5), (48.0, 79.5), (48.6, 83.6), (37.0, 83.6)]), 'pants', 2.6, pid=NL)
    sp.add(poly([(37.8, 82.6), (47.2, 82.6), (48.2, 85.4), (52.6, 87.2), (53.2, 90.5), (37.2, 90.5), (37.2, 85)]), 'boot', 3.0)
    # ---- hips
    sp.add(poly([(39.4, 49.5), (59.4, 49.5), (60.8, 56), (57.0, 60.5), (49.4, 58.0), (44, 60.5), (37.6, 57)]), 'pants', 6.0)
    # ---- torso
    torso = poly([(44.4, 30.2 + dy), (40.4, 31 + dy), (37.4, 34 + dy), (37.2, 40 + dy), (38.6, 46), (39.6, 51.5),
                  (59.2, 51.5), (60.6, 46), (62.0, 40.5 + dy), (61.4, 35.5 + dy), (58.6, 31.2 + dy), (54, 30.4 + dy)])
    T = sp.add(torso, 'skin', 7.0)
    tank = poly([(39.6, 30 + dy), (44.4, 30 + dy), (45.6, 33.4 + dy), (48.8, 35.2 + dy), (52.2, 35.0 + dy), (54.4, 33 + dy), (54.8, 30 + dy),
                 (59.0, 30.6 + dy), (60.6, 35.6 + dy), (62.6, 41 + dy), (61.6, 47), (60.4, 52), (38.4, 52), (37.4, 47), (36.6, 42 + dy), (39.0, 37.4 + dy)])
    sp.repaint(tank, 'tank')
    sp.shift(poly([(36, 39), (42.4, 40), (43.4, 52), (37, 52)]) & tank, -1)          # near arm's shadow on the ribs
    # ---- belt
    sp.add(poly([(39.5, 49.8), (59.4, 49.8), (59.9, 52.6), (39.2, 52.6)]), 'belt', 1.6)
    # ---- neck
    sp.add(poly([(45.6, 27), (53.6, 28), (54.2, 31.4 + dy), (44.6, 31.4 + dy)]), 'skin', 4.0, pid=T)
    # ---- near arm
    NA = sp.add(cap((38.2, 38 + dy), (37.8, 45.6 + dy * .5), 5.0, 4.4), 'skin', 4.6)
    sp.add(cap((37.8, 45.6 + dy * .5), (40.4, 55), 4.6, 3.3), 'skin', 4.0, pid=NA)
    sp.add(ell(41.2, 59.2, 3.6, 4.0), 'skin', 3.2, pid=NA)
    sp.add(ell(38.8, 35.4 + dy, 5.8, 5.6), 'skin', 5.0, pid=NA)
    sp.shift(poly([(33, 40.2 + dy), (44, 40.2 + dy), (43, 41.8 + dy), (34, 41.8 + dy)]) & (sp.pid == NA), -1)   # under the deltoid
    mat, tone, pid, nx = sp.down()
    img = render(mat, tone, pid, nx)
    details(img, mat, tone, int(round(dy)))
    return img

def details(img, mat, tone, d):
    def P(x, y, c):
        x, y = qi(x, y); img[y, x, :3] = c; img[y, x, 3] = 255
    def T(x, y, dt):
        x, y = qi(x, y)
        m = mat[y, x]
        if m < 0: return
        t = int(np.clip(tone[y, x] + dt, 0, 4)); img[y, x, :3] = MATS[MID[m]][t]
    def S(x, y, t):
        m = mat[y, x]
        if m >= 0: img[y, x, :3] = MATS[MID[m]][t]
    INK = [hexc(c) for c in ('191d32', '222a44', '2e3a56', '3a4a62', '48596e')]
    RED = [hexc(c) for c in ('5c1a2c', '7c2030', 'a82c36', 'c8403c', 'dc5a48')]
    GRN = [hexc(c) for c in ('1c3a34', '25503c', '327048', '458a54', '5ca462')]
    STEEL = hexc('7f97a6'); STEELH = hexc('d6eaee'); STEELD = hexc('4f6474')
    def ink(pts, ramp=INK):
        for x, y in pts:
            y += d if y < 47 else 0
            x, y = qi(x, y)
            if mat[y, x] == MID.index('skin'): img[y, x, :3] = ramp[tone[y, x]]
    def dk(pts, dt=-1):
        for x, y in pts: T(x, y + (d if y < 47 else 0), dt)
    # ---- tank: chest shelf, pull folds, hem
    dk([(44, 40), (45, 41), (46, 41), (47, 41), (48, 41), (49, 41), (50, 41), (51, 40)])
    dk([(53, 40), (54, 41), (55, 41), (56, 41), (57, 41), (58, 41), (59, 40), (60, 39)])
    dk([(52, 36), (52, 37), (52, 38)])                                        # sternum
    dk([(57, 43), (56, 44), (55, 45), (59, 45), (58, 46), (57, 47), (56, 48), (48, 44), (49, 45), (50, 46)])
    dk([(58, 43), (57, 44), (60, 45), (59, 46), (49, 44), (50, 45)], +1)
    dk([(45, 49), (46, 48), (50, 49), (54, 49), (55, 48), (59, 49)])
    dk([(55, 37), (56, 37), (57, 38), (58, 38)], +1)
    # ---- belt buckle + loops
    for x in (53, 54):
        for y in (50, 51, 52): P(x, y, STEEL if (x + y) % 2 else STEELD)
    P(54, 50, STEELH)
    dk([(46, 50), (46, 51), (58, 50), (58, 51)])
    # ---- pants: fly, crotch pulls, cargo pocket, knees, stacking at the boot
    dk([(52, 53), (52, 54), (52, 55), (52, 56), (52, 57)])
    dk([(50, 57), (49, 58), (48, 59), (54, 57), (55, 58), (56, 59), (46, 56), (45, 57)])
    dk([(47, 58), (57, 58)], +1)
    dk([(39, 65), (40, 65), (41, 65), (42, 65), (43, 65), (44, 65), (45, 63), (45, 64), (45, 65), (45, 66), (45, 67), (45, 68), (45, 69),
        (39, 70), (40, 70), (41, 70), (42, 70), (43, 70), (44, 70), (45, 70)])
    dk([(39, 62), (40, 62), (41, 62), (42, 62), (43, 62), (44, 62), (40, 66), (41, 66), (42, 66), (43, 66)], +1)
    dk([(42, 64)], +2)
    dk([(41, 73), (42, 74), (43, 74), (44, 73), (45, 72), (46, 75), (47, 76), (40, 77)])
    dk([(42, 73), (43, 73), (46, 74)], +1)
    dk([(53, 72), (54, 73), (55, 73), (56, 72), (58, 75), (59, 76), (52, 76)])
    dk([(55, 72), (58, 74)], +1)
    dk([(39, 79), (40, 80), (41, 80), (45, 79), (46, 80), (52, 79), (53, 80), (57, 79), (58, 80)])
    dk([(59, 62), (59, 63), (59, 64), (59, 65), (59, 66), (56, 67), (57, 67), (58, 67), (59, 67)])        # far leg pocket edge
    # ---- boots: laces, toe scuff
    dk([(45, 84), (46, 85), (47, 86), (58, 84), (59, 85), (60, 86)], +1)
    dk([(43, 85), (44, 86), (56, 85), (57, 86)])
    # ---- tattoo sleeves (American traditional: heavy blue-black line, red and green fill)
    ink([(35, 33), (36, 32), (37, 32), (38, 33), (39, 34), (39, 35), (38, 36), (37, 37), (36, 37), (35, 36), (34, 35), (34, 34)])   # rose outline
    ink([(36, 34), (37, 34), (36, 35), (37, 35), (37, 33)], RED)
    ink([(38, 37), (39, 37), (34, 37)], GRN)
    ink([(38, 41), (38, 42), (38, 43), (38, 44), (38, 45), (36, 42), (37, 42), (39, 42), (40, 42), (35, 44), (36, 45), (37, 46), (39, 46), (40, 45), (41, 44)])  # anchor
    ink([(34, 41), (35, 41), (41, 41), (42, 42)], RED)
    ink([(35, 48), (36, 48), (37, 49), (42, 48)])           # cuff band
    ink([(37, 50), (38, 51), (37, 52), (36, 51)])                                                     # diamond
    ink([(37, 51)], RED)
    ink([(38, 53), (39, 54)], GRN)
    ink([(37, 54), (38, 55)])
    ink([(62, 36), (63, 37), (62, 38), (63, 39), (62, 40), (63, 42), (62, 43)])                     # far arm
    ink([(63, 38), (62, 41)], RED)
    ink([(62, 47), (62, 50)])
    # ---- frame seams: a thin steel line down each forearm, a node at elbow and wrist
    for (x, y) in [(40, 48), (41, 49), (41, 50), (41, 51), (42, 52), (42, 53)]: P(x, y, STEEL)
    P(41, 50, STEELH); P(39, 46 + d, STEELD); P(40, 46 + d, STEELD); P(43, 54, STEELD); P(42, 54, STEELD)
    for (x, y) in [(64, 47), (64, 48), (64, 49), (65, 50), (65, 51)]: P(x, y, STEEL)
    P(64, 48, STEELH)
    # ---- hands
    dk([(43, 58), (44, 59), (40, 61), (42, 62), (63, 59), (65, 58), (64, 61)])
    dk([(41, 57), (42, 57)], +1)
    # ---- head (hand pixelled)
    for r, row in enumerate(HEAD):
        for c, ch in enumerate(row):
            if ch != '.':
                img[HY + r + d + HDY, HX + c, :3] = HCOL[ch]; img[HY + r + d + HDY, HX + c, 3] = 255
    return img

if __name__ == '__main__':
    f0 = build(0); f1 = build(1)
    Image.fromarray(f0, 'RGBA').save('dec_raw.png')
    save_preview(f0, 'dec_raw_8x.png', 8)
    Image.open('dec_raw.png').crop((38, 6, 62, 28)).resize((24*20, 20*20), Image.NEAREST).save('dec_head.png')
    strip = np.concatenate([f0, f0, f1, f1], axis=1)
    Image.fromarray(strip, 'RGBA').save('dec_stand.png')
    Image.fromarray(f1, 'RGBA').save('dec_raw1.png')
    save_preview(np.concatenate([f0[:, 24:72], f1[:, 24:72]], axis=1) if False else f1, 'dec_raw1_8x.png', 8)
