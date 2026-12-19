"""Station 31 from the Delgado apron, night. The house fills the frame: closed bay on the left, open bay with Engine 31, the side door."""
from kit import *
s = Scene(31)
FL = 156
tones = [C(112, 58, 50), C(98, 50, 46), C(126, 68, 54), C(86, 46, 44), C(134, 78, 60), C(104, 60, 56)]
s.bricks(0, 0, W, FL, tones, C(64, 54, 58), 8, 1)
s.alb[:FL] *= (noise(16, .22, 11) * noise(3, .06, 12))[:FL, :, None]
s.alb[:FL] *= (1 - np.clip((yy - 104) / 60, 0, 1) * .4)[:FL, :, None]
s.streaks(0, W, [0, 18, 18, 60], 44, .62, 50)
stone = C(150, 140, 128)
def stone_rect(x0, y0, x1, y1, seed=1):
    s.rect(x0, y0, x1, y1, stone, noise(5, .12, seed)); s.mul(x0, y0, x1, y0 + 1, 1.2); s.mul(x0, y1 - 1, x1, y1, .68)
# long stone band with the carved name over the open bay
stone_rect(0, 2, 244, 17, 3)
BX0, BX1, BY0 = 94, 234, 22
tw = twidth("ENGINE 31", F5, 2, 3); tx = (BX0 + BX1) // 2 - tw // 2
s.text("ENGINE 31", tx + 1, 6, stone * 1.2, F5, 2, 1, 3); s.text("ENGINE 31", tx, 5, C(60, 52, 54), F5, 2, 1, 3)
for x in range(20, W, 46): s.mul(x, 2, x + 1, 17, .78)
for x in s.rng.integers(0, W, 16): s.mul(int(x), 17, int(x) + 1, 17 + int(s.rng.integers(6, 26)), .6)
# stone surrounds for both bays, plinth
LX0, LX1 = -60, 62                                      # second bay, door down, runs off the left edge
for (a, b) in ((LX0, LX1), (BX0, BX1)):
    stone_rect(a - 7, 17, a, FL, 4); stone_rect(b, 17, b + 7, FL, 5); stone_rect(a - 7, 17, b + 7, BY0, 6)
    for y in range(36, FL, 20): s.mul(a - 7, y, a, y + 1, .7); s.mul(b, y, b + 7, y + 1, .7)
stone_rect(LX1 + 7, 146, BX0 - 7, FL, 7); stone_rect(BX1 + 7, 146, W, FL, 8)
# ---- sectional doors
def door(x0, x1, y0, y1, win_y, seed):
    for y in range(y0, y1, 9):
        s.rect(x0, y, x1, min(y + 9, y1), C(124, 44, 40) * s.rng.uniform(.9, 1.05)); s.mul(x0, y, x1, y + 1, 1.3); s.mul(x0, min(y + 8, y1 - 1), x1, min(y + 9, y1), .55)
    s.alb[y0:y1, max(x0, 0):x1] *= noise(7, .2, seed)[y0:y1, max(x0, 0):x1, None]
    for _ in range(int((x1 - max(x0, 0)) * (y1 - y0) / 110)):
        x = int(s.rng.integers(max(x0, 0), x1 - 3)); y = int(s.rng.integers(y0, y1 - 2)); s.rect(x, y, x + int(s.rng.integers(1, 4)), y + int(s.rng.integers(1, 3)), C(84, 80, 84))
    for x in range(x0 + 10, x1 - 14, 22):
        if x + 14 <= 0: continue
        s.rect(x, win_y, x + 14, win_y + 8, C(40, 30, 30)); s.rect(x + 1, win_y + 1, x + 13, win_y + 7, C(255, 196, 120) * .8, emi=True); s.emi[win_y + 1:win_y + 7, x + 6] *= .4
DOORB = 74
door(LX0, LX1, BY0, FL, 58, 33)
s.mul(LX0, FL - 3, LX1, FL, .4)
# faded numerals on the closed door
# ---- inside the open bay (painted as lit)
s.selfl[BY0:FL, BX0:BX1] = 1
g = 1.25 - np.clip((yy - DOORB) / 80, 0, 1) * .45
s.alb[DOORB:FL, BX0:BX1] = C(92, 74, 58) * g[DOORB:FL, BX0:BX1, None]; s.emi[BY0:FL, BX0:BX1] = 0
for x in range(BX0, BX1, 6): s.mul(x, DOORB, x + 1, 146, .88)
for y in range(DOORB + 4, 146, 5): s.mul(BX0, y, BX1, y + 1, .9)
s.rect(BX0, 146, BX1, FL, C(150, 132, 108), noise(6, .1, 21)); s.mul(BX0, 146, BX1, 147, .5)
# left wall: helmets on a shelf, turnout coats
s.rect(BX0, 84, BX0 + 18, 86, C(60, 46, 40))
for i, x in enumerate((BX0 + 1, BX0 + 10)):
    s.rect(x + 1, 79, x + 7, 84, [C(190, 50, 40), C(40, 40, 46)][i]); s.rect(x, 83, x + 8, 84, [C(120, 30, 28), C(24, 24, 30)][i])
    s.rect(x, 90, x + 8, 126, C(168, 132, 72)); s.rect(x, 90, x + 1, 126, C(110, 84, 48)); s.rect(x, 104, x + 8, 106, C(226, 232, 120)); s.rect(x, 120, x + 8, 122, C(226, 232, 120))
    s.rect(x + 1, 126, x + 7, 142, C(120, 96, 56)); s.rect(x + 1, 134, x + 7, 136, C(200, 206, 100)); s.rect(x, 142, x + 8, 146, C(34, 30, 30))
# right wall: hose rolls, extinguisher
s.rect(BX1 - 18, 84, BX1, 86, C(60, 46, 40))
for j, y in enumerate(range(88, 128, 10)):
    for x in (BX1 - 16, BX1 - 7):
        d = np.hypot(xx - (x + 3.5), yy - (y + 4.5)); m = (d < 4.6) & (xx < BX1)
        s.alb[m] = [C(176, 156, 112), C(150, 132, 96)][(j + x) % 2]; s.alb[(d > 2.8) & m] *= .8; s.alb[(d < 1.3) & m] = C(60, 46, 40)
s.rect(BX1 - 10, 130, BX1 - 4, 146, C(196, 44, 38)); s.rect(BX1 - 9, 127, BX1 - 5, 130, C(40, 40, 44)); s.rect(BX1 - 10, 135, BX1 - 4, 138, C(230, 220, 200))
# ---- Engine 31, nose-on, real size next to a 6'6" man
EX0, EX1 = 112, 216
red = C(178, 40, 36); red_d = C(118, 24, 30); red_l = C(222, 78, 58)
s.rect(EX0, DOORB, EX1, 136, red); s.rect(EX0, DOORB, EX0 + 3, 136, red_d); s.rect(EX1 - 3, DOORB, EX1, 136, red_l * .9); s.rect(EX0 + 3, DOORB, EX0 + 4, 136, red_l)
mid = (EX0 + EX1) // 2
for (a, b) in ((EX0 + 7, mid - 2), (mid + 2, EX1 - 7)):
    s.rect(a, DOORB, b, 97, C(34, 44, 58))
    for k in range(-30, 70, 10):
        m = (np.abs((xx - a) - (yy - DOORB) * .8 - k) < 1.3) & (xx >= a) & (xx < b) & (yy >= DOORB) & (yy < 97)
        s.alb[m] = C(70, 92, 110)
    s.rect(a, 96, b, 97, C(20, 22, 28)); s.rect(a, DOORB, a + 1, 97, C(20, 22, 28)); s.rect(b - 1, DOORB, b, 97, C(20, 22, 28))
s.rect(EX0 + 26, 90, EX0 + 28, 97, C(16, 16, 20)); s.rect(EX1 - 28, 90, EX1 - 26, 97, C(16, 16, 20))
s.rect(EX0, 100, EX1, 104, C(232, 226, 210)); s.rect(EX0, 104, EX1, 105, red_d)
GX0, GX1 = mid - 22, mid + 22
s.rect(GX0, 107, GX1, 133, C(26, 24, 28))
for y in range(109, 132, 3): s.rect(GX0 + 2, y, GX1 - 2, y + 1, C(170, 178, 186)); s.rect(GX0 + 2, y + 1, GX1 - 2, y + 2, C(88, 94, 104))
s.rect(GX0, 107, GX1, 108, C(206, 212, 216)); s.rect(GX0, 132, GX1, 133, C(90, 96, 104)); s.rect(GX0, 107, GX0 + 1, 133, C(180, 186, 192)); s.rect(GX1 - 1, 107, GX1, 133, C(120, 126, 134))
s.rect(mid - 6, 116, mid + 6, 124, red_d); s.rect(mid - 5, 117, mid + 5, 123, C(220, 200, 120))
for a in (EX0 + 4, EX1 - 22):
    s.rect(a, 117, a + 18, 132, C(150, 156, 164)); s.rect(a + 1, 118, a + 17, 131, C(40, 40, 48))
    for cx in (a + 5, a + 13):
        d = np.hypot(xx - cx, yy - 123.5); s.alb[d < 3.4] = C(226, 214, 170); s.alb[d < 1.7] = C(255, 250, 220)
    s.rect(a + 2, 128, a + 16, 130, C(230, 140, 40))
bgd = np.linspace(1.0, .45, 11)[:, None, None]
s.alb[136:147, EX0 - 6:EX1 + 6] = C(214, 220, 226) * bgd; s.rect(EX0 - 6, 136, EX1 + 6, 137, C(250, 250, 250)); s.rect(EX0 - 6, 140, EX1 + 6, 141, C(120, 126, 136))
s.rect(mid - 11, 138, mid + 11, 145, C(30, 30, 36)); s.rect(mid - 9, 139, mid + 9, 144, C(210, 206, 190)); s.rect(EX0 + 14, 138, EX0 + 18, 146, C(40, 40, 46)); s.rect(EX1 - 18, 138, EX1 - 14, 146, C(40, 40, 46))
s.mul(EX0 - 2, 147, EX1 + 2, FL, .35)
for a in (EX0 + 1, EX1 - 17): s.rect(a, 143, a + 16, 155, C(20, 20, 24)); s.rect(a, 143, a + 16, 145, C(44, 44, 50))
s.rect(EX0 - 7, 76, EX0 - 2, 92, C(26, 26, 32)); s.rect(EX1 + 2, 76, EX1 + 7, 92, C(26, 26, 32)); s.rect(EX0 - 7, 82, EX0, 83, C(120, 124, 130)); s.rect(EX1, 82, EX1 + 7, 83, C(120, 124, 130))
# the half-raised door over it
door(BX0, BX1, BY0, DOORB, 50, 34); s.selfl[BY0:DOORB, BX0:BX1] = 0
s.rect(BX0, DOORB - 3, BX1, DOORB, C(24, 22, 26)); s.rect(mid - 4, DOORB - 9, mid + 4, DOORB - 3, C(40, 40, 46))
# ---- pier between the bays: standpipe, conduit, a poster, breaker box
PXc = 78
s.rect(PXc - 1, 17, PXc + 1, 90, C(70, 74, 82)); s.rect(PXc - 1, 17, PXc, 90, C(104, 108, 116))
s.box(PXc - 6, 90, PXc + 6, 108, C(64, 70, 78)); s.rect(PXc - 2, 98, PXc + 2, 100, C(200, 180, 60))
for cx in (PXc - 4, PXc + 4):
    d = np.hypot(xx - cx, yy - 132); s.alb[d < 3.6] = C(184, 142, 60); s.alb[d < 2.2] = C(120, 84, 40); s.alb[(d < 3.6) & (yy < 130.5) & (d > 2.2)] = C(236, 200, 110)
s.rect(PXc - 8, 126, PXc + 8, 128, C(150, 40, 40))
# ---- the hose tower: stands proud of the wall on the right, runs up out of frame
TW0 = 244
s.bricks(TW0, 0, W, 74, [C(100, 50, 46), C(88, 44, 42), C(112, 58, 50), C(78, 40, 40)], C(56, 48, 52), 8, 77)
s.alb[0:74, TW0:] *= (noise(14, .2, 78) * noise(3, .06, 79))[0:74, TW0:, None]
for y in range(0, FL, 12):                                   # stone quoins up the corner
    w_ = 7 if (y // 12) % 2 == 0 else 4
    s.rect(TW0, y, TW0 + w_, y + 6, stone, noise(5, .12, 80)); s.mul(TW0, y + 5, TW0 + w_, y + 6, .7)
s.mul(TW0 - 6, 17, TW0, FL, .55)                             # its shadow on the main wall
s.rect(TW0, 70, W, 74, stone, noise(5, .12, 81)); s.mul(TW0, 73, W, 74, .7)
# tall louvred drying slot, round head lost above the frame
SLX0, SLX1 = 262, 284
s.rect(SLX0 - 3, 0, SLX1 + 3, 58, stone, noise(5, .12, 82)); s.rect(SLX0, 0, SLX1, 55, C(20, 18, 22))
for y in range(1, 55, 4): s.rect(SLX0, y, SLX1, y + 2, C(70, 52, 40)); s.rect(SLX0, y, SLX1, y + 1, C(104, 78, 56))
s.rect(SLX0 - 4, 55, SLX1 + 4, 59, stone * 1.1, noise(5, .12, 83)); s.mul(SLX0 - 4, 58, SLX1 + 4, 59, .65)
# a length of hose hung out to dry, and the iron rungs the probies climb
s.rect(SLX1 - 7, 40, SLX1 - 3, 70, C(170, 150, 100)); s.rect(SLX1 - 7, 40, SLX1 - 6, 70, C(206, 186, 130)); s.rect(SLX1 - 7, 66, SLX1 - 3, 70, C(150, 150, 150))
for y in range(4, 70, 9): s.rect(296, y, 303, y + 1, C(50, 52, 60)); s.rect(296, y + 1, 297, y + 3, C(50, 52, 60)); s.rect(302, y + 1, 303, y + 3, C(50, 52, 60))
# striped bollards guarding the bay jambs
for bx in (BX0 - 6, BX1 + 1):
    for k, y in enumerate(range(132, FL, 4)): s.rect(bx, y, bx + 5, y + 4, C(206, 160, 40) if k % 2 == 0 else C(30, 28, 32))
    s.rect(bx, 130, bx + 5, 132, C(230, 190, 70)); s.mul(bx + 4, 130, bx + 5, FL, .6)
# ---- right of the bay: side door in the tower's foot, lamp, camera, downpipe
DX0, DX1, DY0 = 256, 288, 78
stone_rect(DX0 - 3, DY0 - 4, DX1 + 3, FL, 9)
s.rect(DX0, DY0, DX1, FL, C(58, 78, 84), noise(6, .12, 41)); s.mul(DX0, DY0, DX0 + 1, FL, 1.5); s.mul(DX1 - 1, DY0, DX1, FL, .6)
s.mul(DX0 + 4, 132, DX1 - 4, 150, .86); s.mul(DX0 + 4, 132, DX1 - 4, 133, .7)
s.rect(DX0 + 9, DY0 + 5, DX1 - 9, DY0 + 21, C(30, 30, 34)); s.rect(DX0 + 10, DY0 + 6, DX1 - 10, DY0 + 20, C(230, 170, 100) * .5, emi=True)
for k in range(DX0 + 10, DX1 - 10, 3): s.emi[DY0 + 6:DY0 + 20, k] *= .5
for k in range(DY0 + 6, DY0 + 20, 3): s.emi[k, DX0 + 10:DX1 - 10] *= .5
s.rect(DX1 - 6, 118, DX1 - 3, 124, C(170, 172, 170)); s.rect(DX0 + 1, 150, DX1 - 1, FL, C(96, 104, 104))
s.rect(DX0 + 3, 104, DX1 - 3, 129, C(206, 198, 176), noise(4, .06, 51)); s.mul(DX0 + 3, 128, DX1 - 3, 129, .7)
cxm = (DX0 + DX1) // 2
s.text("31", cxm - 4, 106, C(168, 36, 40), F5); s.text("MEDIC", cxm - twidth("MEDIC", F3) // 2, 115, C(40, 40, 50), F3); s.text("KNOCK", cxm - twidth("KNOCK", F3) // 2, 122, C(40, 40, 50), F3)
LX, LY = cxm, 62
s.rect(LX - 1, 52, LX + 1, 62, C(40, 44, 50)); s.rect(LX - 5, 60, LX + 5, 64, C(48, 60, 64)); s.rect(LX - 4, 60, LX + 4, 61, C(90, 104, 106)); s.rect(LX - 6, 63, LX + 6, 64, C(34, 40, 46)); s.rect(LX - 3, 64, LX + 3, 66, C(255, 226, 170), emi=True)
s.box(DX1 + 6, 44, DX1 + 14, 49, C(40, 42, 50)); s.rect(DX1 + 4, 46, DX1 + 6, 48, C(20, 20, 24)); s.emi[46, DX1 + 13] = C(255, 40, 40)      # GERALD
s.rect(310, 74, 313, FL, C(60, 66, 76)); s.rect(310, 74, 311, FL, C(92, 98, 108))
# candles and a jar of flowers the street left by the door
for i, x in enumerate((294, 298, 301)):
    s.rect(x, FL - 5 + i % 2, x + 2, FL, C(220, 214, 196)); s.emi[FL - 6 + i % 2, x:x + 2] = C(255, 200, 110)
# ---- apron and street
s.rect(0, FL, W, 166, C(96, 96, 104), noise(10, .14, 81) * noise(2, .06, 82)); s.mul(0, FL, W, FL + 1, .55)
for x in range(26, W, 52): s.mul(x, FL + 1, x + 1, 166, .6)
for x in range(0, W): s.alb[166:168, x] = C(206, 160, 40) if (x // 8) % 2 == 0 else C(40, 36, 40)
s.alb[166:168] *= noise(3, .3, 83)[166:168, :, None]
s.rect(0, 168, W, H, C(34, 36, 48), noise(8, .2, 84) * noise(1, .1, 85))
s.cable(0, 30, 78, 19, 8); s.cable(79, 19, 244, 22, 3)
# ---- light
warm = (1.0, .74, .44)
s.point(LX, LY + 3, 22, warm, 1.8, sy=.75, cone='down')
gnd = (yy >= FL)
cx = (BX0 + BX1) / 2; half = (BX1 - BX0) / 2 + (yy - FL) * 1.6
s.wash(np.clip(1 - np.abs(xx - cx) / np.maximum(half, 1), 0, 1) ** .6 * np.clip(1.15 - (yy - FL) / 60, 0, 1) * gnd, warm, 2.2)
frame = np.zeros((H, W), np.float32); frame[DOORB:FL, BX0:BX1] = 1
s.wash(ndi.gaussian_filter(frame, 9) * (1 - frame), warm, 1.35)
s.wash(np.clip(1 - yy / 70, 0, 1), (.5, .6, 1.0), .12)                                   # sky glow on the upper wall
for x in range(LX0 + 10, LX1 - 14, 22):
    if x > -8: s.point(x + 7, 62, 9, warm, .35)
s.point(297, FL - 5, 10, (1.0, .7, .35), .6)
s.occ[17:20, :] = .6; s.occ[BY0:BY0 + 4, BX0:BX1] = .6
bs = np.zeros((H, W), np.float32); bs[DOORB:FL, BX0:BX1] = .5
out = s.finish('station2', (.30, .34, .54), inter=(1.15, .98, .78), bloom=(.5, .3), bloom_src=bs, wet=(FL, .2, 91, 3.4))
print('ok')
