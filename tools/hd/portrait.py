"""64x64 text-box portraits on the same light and palette as the sprites. Built on a 96 canvas, cropped."""
import numpy as np
from PIL import Image
import rig2
from rig2 import Sprite, render, MATS, MID, OUT, hexc
O = 16
def P_(pts): return rig2.poly([(x + O, y + O) for x, y in pts])
def E_(cx, cy, rx, ry): return rig2.ell(cx + O, cy + O, rx, ry)

def base(sp, skin, top, neck_w=0):
    sp.add(P_([(-2, 66), (2, 52), (18, 43), (46, 43), (60, 50), (66, 66)]), top, 7)
    sp.add(P_([(24 - neck_w, 30), (41 + neck_w, 32), (43 + neck_w, 47), (21 - neck_w, 47)]), skin, 6)
    sp.shift(P_([(22 - neck_w, 30), (43 + neck_w, 32), (43 + neck_w, 38), (22 - neck_w, 37)]), -1)

FP = {}
def face(sp, skin, jaw=0, rx=13, chin=40, ry=12.5):
    FP.update(rx=rx, chin=chin, jaw=jaw)
    sp.add(E_(32 - rx + 1.2, 25, 2.4, 3.6), skin, 2.5)
    F = sp.add(E_(32, 22.5, rx, ry), skin, 9)
    sp.add(P_([(32 - rx + .6, 24), (32 + rx + .6, 24), (32 + rx + .2, 31), (40.5 + jaw, chin - 1.5), (34, chin), (27 - jaw * .7, chin - 3.5), (32 - rx + 1.5, 31)]), skin, 8, pid=F)
    return F

def features(img, mat, tone, skin, eye, lips=None, liner=False, brow='2a1a22', eye_h=2, eye_w=5, nose=6, mouth_w=7, smile=0, brow_tilt=0, brow_h=1):
    R = MATS[skin]
    def P(x, y, c): img[y + O, x + O, :3] = c; img[y + O, x + O, 3] = 255
    def T(x, y, dt):
        m = mat[y + O, x + O]
        if m >= 0: img[y + O, x + O, :3] = MATS[MID[m]][int(np.clip(tone[y + O, x + O] + dt, 0, 4))]
    ey = 22; bc = hexc(brow); lid = hexc('1a1016'); ec = hexc(eye); pu = tuple(int(c * .35) for c in ec)
    x0 = 35 - eye_w                                            # near eye spans x0..34, far eye 40..42
    for k, x in enumerate(range(x0 - 1, 36)):
        for h_ in range(brow_h): P(x, ey - 3 - h_ + (brow_tilt if k < 2 else 0), bc)
    for x in range(40, 45):
        for h_ in range(brow_h): P(x, ey - 3 - h_ + (brow_tilt if x > 42 else 0), bc)
    for x in range(x0, 35): P(x, ey - 1, lid)
    for x in range(40, 44): P(x, ey - 1, lid)
    for r_ in range(eye_h):
        for x in range(x0, 35): P(x, ey + r_, hexc('e8e3da') if r_ == 0 else hexc('cfc8c0'))
        for x in range(40, 43): P(x, ey + r_, hexc('e8e3da') if r_ == 0 else hexc('cfc8c0'))
    for ex in (32, 41):
        for r_ in range(eye_h):
            P(ex, ey + r_, ec if r_ == 0 else pu); P(ex + 1, ey + r_, pu if r_ == 0 else ec)
        P(ex, ey, hexc('ffffff')) if eye_h > 2 else None
    if eye_h > 2:
        for ex in (32, 41): P(ex, ey + 1, pu); P(ex + 1, ey + 1, pu); P(ex, ey + 2, ec); P(ex + 1, ey + 2, ec)
    if liner:
        for x in range(x0 - 1, 36): P(x, ey + eye_h, lid)
        for x in range(40, 44): P(x, ey + eye_h, lid)
        P(x0 - 1, ey, lid); P(x0 - 2, ey - 1, lid); P(x0 - 3, ey - 2, lid)
    ny = ey + 1 + nose                                         # nose tip row
    for y in range(ey + 1, ey + 4): T(38, y, -1)
    for y in range(ny - 3, ny + 1): T(40, y, +1)
    T(41, ny, +1); P(38, ny + 1, R[0]); P(41, ny + 1, R[1]); T(39, ny + 1, -1); T(40, ny + 1, -1)
    my = ny + 4
    mc = hexc(lips) if lips else tuple(int(a_ * .75 + b_ * .25) for a_, b_ in zip(R[0], R[1]))
    mx0 = 39 - mouth_w // 2 - 1
    for k, x in enumerate(range(mx0, mx0 + mouth_w)):
        yy_ = my - (1 if smile and k >= mouth_w - smile else 0)
        P(x, yy_, mc)
        if lips: P(x, yy_ + 1, mc) if 0 < k < mouth_w - 1 else None
    if not lips:
        for x in range(mx0 + 1, mx0 + mouth_w - 1): T(x, my + 1, +1)
    for x in range(mx0 + 1, mx0 + mouth_w - 1): T(x, my + 3 if not lips else my + 4, -1)

def tint(img, mat, tone, skin, region, ramp):
    si = MID.index(skin)
    for y in range(96):
        for x in range(96):
            if mat[y, x] == si and region(x - O, y - O): img[y, x, :3] = MATS[ramp][tone[y, x]] if isinstance(ramp, str) else ramp[tone[y, x]]

def finish(sp, bg, after):
    mat, tone, pid, nx = sp.down()
    img = render(mat, tone, pid, nx)
    after(img, mat, tone)
    out = np.zeros((64, 64, 3), np.uint8)
    b = np.array(bg, np.float32)
    for y in range(64):
        out[y] = np.clip(b * (0.55 + 0.6 * (1 - y / 64)) * (0.9 if y % 2 else 1), 0, 255)
    c = img[O:O + 64, O:O + 64]
    a = c[..., 3:4] / 255.0
    out = (out * (1 - a) + c[..., :3] * a).astype(np.uint8)
    return out

def dec():
    sp = Sprite(); base(sp, 'skin', 'tank', neck_w=3)
    sp.repaint(P_([(16, 42), (24, 42), (28, 50), (38, 50), (42, 42), (50, 42), (56, 48), (66, 56), (66, 66), (-2, 66), (0, 52)]), 'tank')
    sp.repaint(P_([(-2, 66), (2, 52), (18, 43), (22, 43), (18, 52), (12, 66)]), 'skin'); sp.repaint(P_([(44, 43), (60, 50), (66, 66), (54, 66), (50, 52)]), 'skin')
    sp.repaint(P_([(25, 43), (39, 43), (37, 49), (28, 49)]), 'skin')
    sp.add(P_([(15, 20), (20, 19), (21, 30), (23, 36), (20, 40), (18, 35), (15, 37), (14, 30), (12, 31), (14, 24)]), 'hair', 2.6)    # shag behind the ear
    sp.add(P_([(9, 23), (18, 17), (20, 19), (19, 23), (11, 28)]), 'cap', 2.2)                                                  # bill, turned to the back
    F = face(sp, 'skin', jaw=2, rx=13.5, chin=40.5)
    sp.add(P_([(17.5, 19), (18, 9), (25, 3.5), (39, 3.5), (46, 9), (47.5, 18), (40, 16.5), (26, 16.5), (21, 20)]), 'cap', 7)
    sp.shift(P_([(18, 14.5), (47, 13.5), (47.5, 18), (21, 20)]), -1)
    sp.add(P_([(19.5, 19), (23, 17.5), (24.5, 19.5), (22, 24), (20, 27), (19, 23)]), 'hair', 2.2)
    def after(img, mat, tone):
        features(img, mat, tone, 'skin', '3f9a5a', smile=2, mouth_w=8, brow_h=2, nose=6)
        tint(img, mat, tone, 'skin', lambda x, y: y >= 32 and 21 <= x <= 46 and not (33 <= x <= 44 and 31 <= y <= 36) and (x + y) % 2 == 0, [hexc(c) for c in ('40243a', '64404a', '8c5c56', 'ac7c6c', 'c89c86')])
        red = hexc('d2383c')
        for gx, g in ((25, ["1111", "0001", "0001", "0111", "0001", "0001", "1111"]), (33, ["0110", "1110", "0110", "0110", "0110", "0110", "1111"])):
            for r_, row in enumerate(g):
                for c_, v in enumerate(row):
                    if v == '1':
                        img[6 + r_ + O, gx + c_ * 1 + O + (c_ > 1), :3] = red; img[6 + r_ + O, gx + c_ + O, :3] = red
        ink = hexc('2e3a56')
        for (x, y) in [(5, 56), (6, 55), (7, 56), (8, 58), (6, 59), (4, 60), (9, 60), (7, 61), (56, 58), (58, 56), (59, 59), (57, 61)]: img[y + O, x + O, :3] = ink
        img[57 + O, 6 + O, :3] = hexc('a82c36'); img[58 + O, 58 + O, :3] = hexc('a82c36')
    return finish(sp, (40, 52, 70), after)

def keys():
    sp = Sprite(); base(sp, 'skin_pale', 'suit', neck_w=-3)
    sp.add(P_([(14, 14), (24, 4), (40, 4), (48, 12), (49, 28), (45, 28), (43, 16), (24, 16), (23, 42), (14, 43)]), 'hair', 5)
    F = face(sp, 'skin_pale', jaw=-3, rx=11.5, chin=38.5, ry=12)
    sp.add(P_([(18, 12), (26, 5), (40, 5), (46.5, 11), (47, 18), (42, 15), (36, 17.5), (30, 15.5), (24.5, 21), (24, 40), (16, 42), (15, 22)]), 'hair', 5)
    sp.add(P_([(31, 6), (35, 6), (37.5, 17), (35, 18.5)]), 'hair_violet', 2)
    sp.add(P_([(16, 19.5), (47.5, 19.5), (48, 27), (16, 27)]), 'charcoal', 2.4)          # Virtuality goggles, down
    def after(img, mat, tone):
        features(img, mat, tone, 'skin_pale', 'a88af0', lips='3a1040', brow='0b0912', eye_h=2, eye_w=5, nose=4, mouth_w=5)
        ci = MID.index('charcoal')
        for y in range(21, 26):
            for x in range(26, 47):
                if mat[y + O, x + O] == ci and x != 37: img[y + O, x + O, :3] = hexc('4fe8f0') if (x - y) % 7 else hexc('d8fdff')
        for x in range(27, 46): 
            if mat[25 + O, x + O] == ci and x != 37: img[25 + O, x + O, :3] = hexc('2aa8c0')
        for x in range(23, 40): img[41 + O, x + O, :3] = hexc('0c0a12'); img[42 + O, x + O, :3] = hexc('0c0a12')
        img[43 + O, 31 + O, :3] = hexc('c0c8d0')
        si = MID.index('suit')
        for y in range(44, 64):
            for x in range(0, 64):
                if mat[y + O, x + O] == si and (abs(x - (8 + (y - 44) * .2)) < 1 or abs(x - (54 - (y - 44) * .1)) < 1): img[y + O, x + O, :3] = hexc('4fe8f0')
                if mat[y + O, x + O] == si and x == 32 and y > 46: img[y + O, x + O, :3] = hexc('5a5680')
    return finish(sp, (60, 40, 80), after)

def rina():
    sp = Sprite(); base(sp, 'skin', 'navy', neck_w=-2)
    sp.repaint(P_([(6, 46), (22, 43), (24, 66), (2, 66)]), 'ratvest'); sp.repaint(P_([(42, 43), (56, 47), (60, 66), (40, 66)]), 'ratvest')
    sp.add(E_(11, 22, 5, 8.5), 'hair_brown', 4)
    F = face(sp, 'skin', jaw=-2, rx=12, chin=40.5)
    sp.add(P_([(17, 23), (18, 11), (27, 4.5), (40, 5.5), (46, 12), (45.5, 15.5), (36, 13.5), (27, 15.5), (22.5, 23), (20, 26)]), 'hair_brown', 6)
    def after(img, mat, tone):
        features(img, mat, tone, 'skin', '4a3220', brow='321c14', nose=5, mouth_w=6, brow_tilt=-1)
        for (x, y) in [(28, 27), (30, 28), (35, 28), (43, 27), (33, 29)]: img[y + O, x + O, :3] = MATS['skin'][1]
    return finish(sp, (56, 60, 44), after)

def mateo():
    sp = Sprite(); base(sp, 'skin_tan', 'tanj', neck_w=1)
    sp.repaint(P_([(12, 46), (50, 46), (54, 66), (8, 66)]), 'vest')
    F = face(sp, 'skin_tan', jaw=1, rx=12.5, chin=42)
    sp.add(P_([(18, 21), (18.5, 10), (27, 4.5), (40, 5.5), (46.5, 12), (46, 15.5), (40, 12.5), (28, 13.5), (23.5, 18), (21.5, 25)]), 'hair', 6)
    def after(img, mat, tone):
        features(img, mat, tone, 'skin_tan', '3a2416', brow='0e0c14', nose=6, mouth_w=7, brow_h=2)
        tint(img, mat, tone, 'skin_tan', lambda x, y: y <= 43 and ((y >= 31 and 21 <= x <= 46) or (y >= 26 and x <= 24)) and not (34 <= x <= 43 and 31 <= y <= 35) or (y == 31 and 35 <= x <= 42), 'beard')
    return finish(sp, (66, 56, 40), after)

def rooster():
    sp = Sprite(); base(sp, 'skin', 'leather', neck_w=3)
    sp.repaint(P_([(24, 43), (42, 43), (44, 66), (22, 66)]), 'tank')
    F = face(sp, 'skin', jaw=3, rx=14, chin=39.5, ry=12)
    sp.add(P_([(26, 11.5), (27, -4), (32, -9), (38, -7), (41.5, -1), (42.5, 11.5), (38, 9), (30, 9)]), 'hair_red', 5)
    def after(img, mat, tone):
        features(img, mat, tone, 'skin', '4a6a8a', brow='6a1c1e', nose=5, mouth_w=10, smile=3, brow_h=2)
        tint(img, mat, tone, 'skin', lambda x, y: ((y <= 18 and (x < 27 or x > 42)) or (y >= 33 and 21 <= x <= 47 and not (33 <= x <= 45 and 30 <= y <= 35))) and (x + y) % 2 == 0, [hexc(c) for c in ('40243a', '64404a', '8c5c56', 'ac7c6c', 'c89c86')])
    return finish(sp, (70, 40, 36), after)

def nico():
    sp = Sprite(); base(sp, 'skin_brown', 'navy', neck_w=-2)
    F = face(sp, 'skin_brown', jaw=-1, rx=12, chin=39, ry=12)
    sp.add(P_([(18, 20), (18.5, 10.5), (27, 5), (40, 6), (46, 12), (45.5, 15), (40, 13), (28, 14), (23, 18.5), (21.5, 24)]), 'hair', 6)
    def after(img, mat, tone):
        features(img, mat, tone, 'skin_brown', '2a1a10', brow='0c0a12', eye_h=3, nose=5, mouth_w=6, smile=1)
        st = hexc('14141c')
        for (x, y) in [(21, 44), (20, 47), (20, 50), (21, 53), (23, 56), (26, 58), (42, 45), (43, 48), (43, 51), (42, 54), (40, 57), (37, 58)]:
            img[y + O, x + O, :3] = st; img[y + O, x + 1 + O, :3] = st
        for x in range(27, 37): img[59 + O, x + O, :3] = st
    return finish(sp, (36, 46, 74), after)

if __name__ == '__main__':
    fs = {'dec': dec(), 'keys': keys(), 'rina': rina(), 'mateo': mateo(), 'rooster': rooster(), 'nico': nico()}
    for n, f in fs.items(): Image.fromarray(f).resize((128, 128), Image.NEAREST).save(f'por_{n}.png')
    sheet = np.concatenate([np.concatenate(list(fs.values())[:3], axis=1), np.concatenate(list(fs.values())[3:], axis=1)], axis=0)
    Image.fromarray(sheet).resize((sheet.shape[1] * 5, sheet.shape[0] * 5), Image.NEAREST).save('portraits.png')
    print('ok')
