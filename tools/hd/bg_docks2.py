"""The Hollow Saints' container homes on the old Kabuki ferry docks. Boxes cut into houses, a barrel fire in the gap, the terminal beyond."""
from kit import *
import numpy as np
s = Scene(23)
FL = 156; HZ = 110
r = np.random.default_rng(12)
# sky, far shore and water, only seen through the gap
GX0, GX1 = 126, 182
t = np.clip(yy / HZ, 0, 1)[..., None]
s.emi[:] = C(8, 12, 28) * (1 - t) + C(66, 50, 78) * t
x = GX0 - 6
while x < GX1 + 6:
    w_ = int(r.integers(5, 12)); h_ = int(r.integers(8, 36)); s.emi[HZ - h_:HZ, x:x + w_] = C(26, 24, 46)
    for _ in range(int(w_ * h_ * .06)):
        lx = x + int(r.integers(0, w_)); ly = HZ - h_ + int(r.integers(1, max(h_, 2)))
        if lx % 2 == 0: s.emi[ly, lx] = [C(255, 200, 120), C(140, 220, 255), C(255, 120, 180)][r.integers(0, 3)] * r.uniform(.5, 1)
    x += w_
cr = C(18, 18, 30)
s.emi[26:HZ, 150:153] = cr; s.emi[26:HZ, 166:169] = cr; s.emi[26:29, 120:190] = cr
for k in range(0, 80, 10): s.line(150, 30 + k, 168, 40 + k, cr, emi=True); s.line(168, 30 + k, 150, 40 + k, cr, emi=True)
s.emi[25, 159] = C(255, 40, 40); s.emi[30:32, 157:161] = C(255, 230, 170)
src = s.emi.copy()
for y in range(HZ, FL):
    sy = int(np.clip(HZ - (y - HZ) * 1.7, 0, HZ - 1))
    s.emi[y] = C(12, 18, 34) + np.roll(src[sy], int(np.sin(y * 1.7) * 2), axis=0) * (.5 if y % 2 else .3)
# ---- containers
def cont(x0, y0, x1, y1, c, seed, ribs=3):
    s.rect(x0, y0, x1, y1, c, noise(9, .2, seed))
    for x in range(max(x0, 0) + 1, min(x1, W), ribs): s.mul(x, y0 + 3, x + 1, y1 - 3, .8)
    s.mul(x0, y0, x1, y0 + 3, 1.25); s.mul(x0, y1 - 3, x1, y1, .55)
    s.streaks(max(x0, 0), min(x1, W), [y0 + 3], 8, .62, max(y1 - y0 - 6, 9))
    for _ in range(20):
        px = int(s.rng.integers(max(x0, 0), min(x1, W) - 3)); py = int(s.rng.integers(y0 + 4, y1 - 4)); s.rect(px, py, px + int(s.rng.integers(1, 4)), py + int(s.rng.integers(1, 3)), C(96, 60, 44))
T2 = 54                                              # seam between ground boxes and the row stacked on top
cont(-30, T2, GX0, FL, C(132, 60, 46), 1)            # left, long side, rust red
cont(-10, -40, GX0 - 14, T2, C(52, 92, 120), 2)      # upper left, blue
cont(GX1, T2, 300, FL, C(60, 110, 96), 3)            # right, teal
cont(GX1 + 20, -40, 330, T2, C(160, 120, 50), 4)     # upper right, ochre
cont(300, T2, 340, FL, C(92, 96, 110), 5)
# left home: a doorway cut in the side with a blanket for a door, a barred window
s.box(40, 84, 74, FL, C(60, 40, 34)); s.rect(43, 87, 71, FL, C(255, 184, 108) * .7, emi=True)
s.rect(43, 87, 58, FL - 2, C(120, 60, 70), noise(3, .12, 31)); s.emi[87:FL - 2, 43:58] = 0
for x in range(44, 58, 3): s.mul(x, 87, x + 1, FL - 2, .8)
s.rect(43, 100, 58, 102, C(200, 190, 150)); s.rect(43, 120, 58, 122, C(200, 190, 150))
s.emi[130:FL, 60:70] *= .3; s.emi[124:130, 62:68] *= .3                                   # somebody sitting just inside
s.box(86, 88, 112, 112, C(60, 40, 34)); s.rect(88, 90, 110, 110, C(255, 190, 110) * .65, emi=True)
for x in range(91, 110, 4): s.emi[90:110, x] *= .2
s.rect(86, 112, 112, 114, C(90, 70, 50)); s.rect(92, 108, 98, 112, C(150, 80, 50)); s.rect(93, 104, 97, 108, C(60, 130, 70)); s.rect(102, 109, 107, 112, C(110, 110, 120))
s.text("27", 6, 62, C(210, 200, 180), F3, 2, 2, 2) if False else None
# stencilled bone mask + house number
MX, MY = 20, 106
s.disc(MX, MY, 7, C(220, 214, 196), ry=8); s.rect(MX - 5, MY - 3, MX - 1, MY + 1, C(60, 30, 26)); s.rect(MX + 2, MY - 3, MX + 6, MY + 1, C(60, 30, 26)); s.rect(MX - 3, MY + 5, MX + 4, MY + 6, C(60, 30, 26)); s.rect(MX, MY + 2, MX + 1, MY + 4, C(60, 30, 26))
# upper left home: lit porthole, a ladder up, laundry, a kid's legs over the edge
s.box(30, 16, 60, 40, C(40, 50, 60)); s.rect(32, 18, 58, 38, C(140, 220, 255) * .5, emi=True); s.emi[18:38, 44:46] *= .2; s.emi[27:29, 32:58] *= .2
s.rect(96, 20, 98, FL, C(120, 126, 132)); s.rect(110, 20, 112, FL, C(120, 126, 132))
for y in range(26, FL, 9): s.rect(96, y, 112, y + 1, C(150, 156, 160))
s.rect(-2, T2 - 2, GX0 - 12, T2 + 1, C(150, 120, 80)); s.mul(-2, T2, GX0 - 12, T2 + 1, .6)                   # plank walkway
for k, x in enumerate((66, 74)): s.rect(x, T2, x + 4, T2 + 16, C(50, 60, 90)); s.rect(x, T2 + 16, x + 5, T2 + 19, C(40, 34, 30))
s.cable(0, 60, 96, 62, 5, C(190, 180, 150))
for k, (x, c, h_) in enumerate(((8, C(200, 196, 180), 14), (22, C(60, 100, 150), 18), (36, C(190, 80, 70), 12))):
    yb = 63 + int(5 * 4 * (x / 96) * (1 - x / 96)); s.rect(x, yb, x + 9, yb + h_, c, noise(3, .1, 40 + k)); s.mul(x, yb + h_ - 1, x + 9, yb + h_, .7)
# right home: end doors swung open as a shopfront, tarp awning, string lights, a counter
s.rect(GX1 + 10, 72, 270, FL, C(30, 24, 22)); s.selfl[76:FL, GX1 + 12:268] = 1
s.rect(GX1 + 12, 76, 268, FL, C(104, 80, 60), noise(5, .1, 51))
for y in (92, 108):
    s.rect(GX1 + 14, y, 266, y + 2, C(60, 44, 34))
    for x in range(GX1 + 17, 262, 8):
        col = [C(200, 60, 60), C(230, 200, 90), C(90, 170, 220), C(220, 220, 220), C(120, 200, 120)][s.rng.integers(0, 5)]; h_ = int(s.rng.integers(4, 10)); s.rect(x, y - h_, x + 5, y, col)
s.box(GX1 + 12, 126, 268, 132, C(150, 110, 70)); s.rect(GX1 + 14, 132, 266, FL, C(70, 60, 52)); s.selfl[126:FL, GX1 + 12:268] = 0
s.rect(GX1 + 20, 118, GX1 + 34, 126, C(170, 174, 180)); s.rect(GX1 + 44, 120, GX1 + 52, 126, C(60, 110, 80))
s.rect(GX1 + 2, 72, GX1 + 10, FL, C(50, 92, 80), noise(6, .2, 52)); s.rect(270, 72, 278, FL, C(50, 92, 80), noise(6, .2, 53))                 # the swung doors, edge on
for x in range(GX1 + 4, 290, 4):
    s.rect(x, 62, x + 2, 72, C(40, 96, 130)); s.rect(x + 2, 62, x + 4, 72, C(30, 70, 100))
s.alb[62:72, GX1 + 4:290] *= noise(6, .2, 54)[62:72, GX1 + 4:290, None]; s.mul(GX1 + 4, 71, 290, 73, .5)
bulbs = []
for i, x in enumerate(range(GX1 + 16, 266, 14)):
    y = 75 + (i % 2); s.rect(x - 1, y, x + 1, y + 2, [C(255, 226, 160), C(255, 150, 120), C(160, 230, 255)][i % 3], emi=True); bulbs.append((x, y))
s.cable(GX1 + 10, 74, 270, 74, 2)
# upper right: plants in buckets, a satellite dish, a lit slit
for x in (212, 224, 240): s.rect(x, T2 - 7, x + 7, T2, C(120, 124, 130)); s.rect(x + 1, T2 - 13, x + 6, T2 - 7, C(60, 130, 70)); s.rect(x + 3, T2 - 16, x + 4, T2 - 13, C(80, 160, 90))
s.box(262, 20, 300, 34, C(40, 34, 30)); s.rect(264, 22, 298, 32, C(255, 190, 110) * .6, emi=True); s.emi[22:32, 276:286] *= .3
s.text("PIER 4", 286, 100, C(220, 214, 200), F3)
# ground: pier planks; barrel fire in the gap, crates to sit on
s.rect(0, FL, W, H, C(110, 92, 74), noise(6, .2, 27) * noise(1, .08, 28))
for x in range(0, W, 13): s.mul(x, FL, x + 1, H, .5)
for y in (FL, FL + 8, FL + 17): s.mul(0, y, W, y + 1, .55)
s.rect(GX0, FL - 2, GX1, FL, C(60, 50, 44)); s.emi[FL - 2:, :] = 0
BXc = 152
s.box(BXc - 6, 134, BXc + 7, FL + 2, C(70, 60, 60)); s.rect(BXc - 6, 140, BXc + 7, 141, C(40, 34, 36)); s.rect(BXc - 6, 148, BXc + 7, 149, C(40, 34, 36))
fl = [(BXc - 4, 130, 3), (BXc - 1, 124, 4), (BXc + 3, 128, 3), (BXc, 131, 5)]
for (fx, fy, fw) in fl: s.rect(fx, fy, fx + fw, 134, C(255, 150, 50), emi=True)
s.rect(BXc - 1, 128, BXc + 2, 134, C(255, 230, 140), emi=True)
s.box(GX0 + 2, 146, GX0 + 14, FL + 1, C(130, 100, 66)); s.box(GX1 - 16, 144, GX1 - 2, FL + 1, C(120, 94, 62))
# ---- light
warm = (1.0, .72, .42)
s.point(BXc, 128, 34, (1.0, .55, .2), 2.2, sy=.8)
for (x, y) in bulbs: s.point(x, y + 2, 16, warm, .45)
door = np.clip(1 - np.abs(xx - 57) / (16 + (yy - FL) * 2.0).clip(1), 0, 1) * (yy >= FL)
s.wash(door, warm, .9)
shop = np.clip(1 - np.abs(xx - 232) / (40 + (yy - FL) * 1.6).clip(1), 0, 1) * (yy >= FL)
s.wash(shop, warm, .9)
s.point(99, 100, 20, warm, .5); s.point(45, 28, 22, (.5, .8, 1.0), .4)
s.wash(np.clip(1 - yy / 80, 0, 1), (.5, .6, 1.0), .14)
s.occ[T2:T2 + 4, :] = .5; s.occ[72:76, GX1 + 4:290] = .5
bs = np.zeros((H, W), np.float32); bs[76:126, GX1 + 12:268] = .3
sm = np.exp(-((xx - BXc - np.sin(yy / 6.0) * 4) / 8) ** 2) * np.clip((124 - yy) / 70, 0, 1) * (yy < 124)
s.finish('docks2', (.26, .31, .5), inter=(1.1, .96, .76), bloom=(.55, .32), bloom_src=bs, wet=(FL, .07, 61, 3.0), fog=(np.clip(sm, 0, 1) * .25, (.5, .42, .44)))
print('ok')
