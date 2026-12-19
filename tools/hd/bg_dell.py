"""Dell's noodle counter, east side of the old Arasaka plaza. A stall wedged under a dead colonnade; the red lantern hasn't lit in years."""
from kit import *
s = Scene(9)
FL = 156
# far: night sky, the ruined core, haze
t = np.clip(yy / 120, 0, 1)[..., None]
s.emi[:] = C(10, 10, 24) * (1 - t) + C(74, 36, 48) * t
r = np.random.default_rng(4)
for (x0, x1, top) in ((0, 30, 30), (22, 54, 58), (250, 290, 44), (284, 320, 20), (200, 236, 70)):
    s.emi[top:140, x0:x1] = C(26, 20, 36)
    for _ in range(18):                                  # broken floors, rebar
        y = r.integers(top, 130); x = r.integers(x0, x1 - 4); s.emi[y, x:x + r.integers(2, 8)] = C(14, 10, 22)
    for x in range(x0, x1, 5): s.emi[top - r.integers(0, 9):top, x] = C(26, 20, 36)
    for _ in range(4):
        s.emi[r.integers(top + 6, 120), r.integers(x0 + 1, x1 - 1)] = C(255, 150, 80)
s.emi[18, 300] = C(255, 40, 40)
fog = np.clip((yy - 70) / 70, 0, 1)[..., None] * .6
s.emi[:] = s.emi * (1 - fog) + C(110, 50, 56) * fog
# plaza colonnade: two huge concrete columns and a beam, the stall between them
conc = C(118, 116, 122); tex = noise(14, .16, 3) * noise(2, .05, 4)
s.rect(0, 0, W, 26, conc * .8, tex); s.mul(0, 24, W, 26, .6); s.mul(0, 0, W, 2, .7)
for (a, b) in ((40, 78), (236, 274)):
    s.rect(a, 26, b, FL, conc, tex); s.mul(a, 26, a + 3, FL, 1.2); s.mul(b - 5, 26, b, FL, .7)
    s.rect(a - 3, 26, b + 3, 32, conc * 1.1, tex); s.rect(a - 4, FL - 8, b + 4, FL, conc * .9, tex)
    for _ in range(8):
        y = s.rng.integers(40, 140); x = s.rng.integers(a + 2, b - 6); s.line(x, y, x + s.rng.integers(-4, 5), y + s.rng.integers(6, 16), conc * .5)
s.streaks(40, 78, [32], 10, .6, 80); s.streaks(236, 274, [32], 10, .6, 80); s.streaks(0, W, [0], 20, .7, 24)
m = s.disc(59, 62, 12, conc * .78); s.disc(59, 62, 9, conc * .92)                      # where the old tenant's emblem was chiselled off
for k in range(4): s.rect(48 + k * 6, 82, 52 + k * 6, 84, conc * .7)
s.rect(244, 100, 266, 128, C(170, 160, 130), noise(3, .12, 31)); s.rect(247, 104, 263, 112, C(150, 40, 44)); s.rect(247, 116, 259, 118, C(60, 60, 70)); s.rect(247, 121, 256, 123, C(60, 60, 70))
# the stall body between the columns
SX0, SX1 = 78, 236
s.rect(SX0, 40, SX1, 110, C(52, 44, 40), noise(6, .12, 5)); s.selfl[52:110, SX0:SX1] = 1          # inside, lit by its own bulbs
back = C(96, 72, 54)
s.rect(SX0, 52, SX1, 110, back, noise(5, .1, 6))
for x in range(SX0, SX1, 9): s.mul(x, 52, x + 1, 110, .86)
# shelves: bowls, jars, a pot rack, small TV
for y in (66, 82):
    s.rect(SX0 + 4, y, SX1 - 60, y + 2, C(60, 44, 34))
    for x in range(SX0 + 7, SX1 - 64, 9):
        k = s.rng.integers(0, 4)
        if k == 0: s.rect(x, y - 4, x + 7, y, C(220, 214, 200)); s.rect(x + 1, y - 5, x + 6, y - 4, C(240, 236, 224)); s.rect(x, y - 2, x + 7, y - 1, C(70, 110, 170))
        elif k == 1: s.rect(x + 1, y - 9, x + 6, y, C(150, 60, 40)); s.rect(x + 1, y - 10, x + 6, y - 9, C(40, 40, 44))
        elif k == 2: s.rect(x, y - 6, x + 6, y, C(190, 170, 90)); s.rect(x, y - 7, x + 6, y - 6, C(200, 60, 50))
        else: s.rect(x + 1, y - 7, x + 5, y, C(60, 110, 80))
s.box(SX1 - 54, 58, SX1 - 30, 76, C(36, 36, 42)); s.rect(SX1 - 52, 60, SX1 - 32, 74, C(60, 120, 190), emi=True)
s.emi[60:74:2, SX1 - 52:SX1 - 32] *= .6; s.rect(SX1 - 47, 64, SX1 - 41, 71, C(180, 220, 255), emi=True)
for i, x in enumerate(range(SX1 - 24, SX1 - 4, 7)):                                               # ladles on hooks
    s.rect(x, 56, x + 1, 70 + i * 2, C(170, 174, 178)); s.disc(x, 72 + i * 2, 2.4, C(150, 154, 160))
s.rect(SX1 - 26, 54, SX1 - 2, 56, C(60, 44, 34))
# stock pots on the back burner + steam source
for x in (SX0 + 18, SX0 + 44):
    s.box(x, 92, x + 18, 108, C(150, 154, 160)); s.rect(x - 1, 91, x + 19, 93, C(196, 200, 204)); s.rect(x + 3, 96, x + 5, 106, C(220, 224, 226))
# counter
s.selfl[108:120, SX0 - 4:SX1 + 4] = 0
s.box(SX0 - 4, 108, SX1 + 4, 114, C(150, 110, 70), tex=noise(3, .08, 8)); s.rect(SX0 - 2, 114, SX1 + 2, FL, C(70, 76, 84), noise(6, .14, 9))
for x in range(SX0 + 4, SX1, 18): s.mul(x, 114, x + 1, FL, .7)
s.mul(SX0 - 2, 114, SX1 + 2, 117, .55)
for _ in range(60): x = s.rng.integers(SX0, SX1 - 3); y = s.rng.integers(118, FL - 2); s.rect(x, y, x + s.rng.integers(1, 4), y + 1, C(56, 60, 70))
s.rect(SX0 + 20, 126, SX0 + 60, 146, C(190, 180, 150), noise(3, .1, 12)); s.text("NOODLES", SX0 + 23, 129, C(150, 36, 40), F3)             # taped menu
for y in (137, 141): s.rect(SX0 + 23, y, SX0 + 52, y + 1, C(70, 70, 80)); s.rect(SX0 + 54, y, SX0 + 58, y + 1, C(150, 36, 40))
# things on the counter: bowls, chopstick can, sauce, napkin box
for x in (SX0 + 30, SX0 + 96):
    s.rect(x, 104, x + 12, 108, C(226, 220, 206)); s.rect(x + 1, 103, x + 11, 104, C(200, 150, 90)); s.rect(x, 106, x + 12, 107, C(70, 110, 170))
s.rect(SX0 + 64, 98, SX0 + 70, 108, C(60, 110, 80)); s.line(SX0 + 65, 98, SX0 + 63, 91, C(210, 180, 130)); s.line(SX0 + 68, 98, SX0 + 70, 90, C(210, 180, 130)); s.line(SX0 + 67, 98, SX0 + 67, 90, C(210, 180, 130))
s.rect(SX0 + 122, 100, SX0 + 126, 108, C(170, 40, 36)); s.rect(SX0 + 122, 98, SX0 + 126, 100, C(60, 150, 80)); s.rect(SX0 + 130, 101, SX0 + 134, 108, C(40, 30, 28))
s.box(SX0 + 142, 102, SX0 + 154, 108, C(180, 184, 190))
# awning: corrugated sheet + tarp patch, bulb string
for x in range(SX0 - 10, SX1 + 10, 4):
    s.rect(x, 34, x + 2, 50, C(96, 104, 112)); s.rect(x + 2, 34, x + 4, 50, C(62, 68, 80))
s.alb[34:50, SX0 - 10:SX1 + 10] *= noise(8, .25, 14)[34:50, SX0 - 10:SX1 + 10, None]
s.rect(SX0 + 60, 34, SX0 + 110, 50, C(40, 90, 120), noise(4, .12, 15)); s.mul(SX0 - 10, 49, SX1 + 10, 51, .5)
s.rect(SX0 - 10, 33, SX1 + 10, 35, C(140, 146, 152))
bulbs = []
for i, x in enumerate(range(SX0 + 6, SX1 - 2, 22)):
    y = 53 + int(3 * np.sin(i * 1.3) + 2)
    s.rect(x, 50, x + 1, y, C(20, 20, 24)); 
    if i == 4: s.rect(x - 1, y, x + 2, y + 3, C(70, 66, 60)); continue
    s.rect(x - 1, y, x + 2, y + 3, C(255, 226, 160), emi=True); bulbs.append((x, y))
s.cable(SX0 + 6, 50, SX1 - 6, 50, 2)
# sign board over the awning, hand lettered; and the dead red lantern
s.box(SX0 + 30, 16, SX0 + 110, 33, C(60, 40, 36)); s.text("DELL", SX0 + 36, 20, C(230, 200, 140), F5, 2, 1, 2); s.rect(SX0 + 86, 20, SX0 + 104, 29, C(150, 40, 40)); s.text("OPEN", SX0 + 88, 22, C(230, 200, 140), F3)
LNX = SX1 + 2
s.rect(LNX, 50, LNX + 1, 60, C(20, 20, 24)); s.disc(LNX, 70, 8, C(54, 18, 24), ry=10); s.disc(LNX - 2, 68, 4, C(70, 24, 28), ry=6)
for y in range(62, 79, 3): s.mul(LNX - 8, y, LNX + 8, y + 1, .7)
s.rect(LNX - 3, 59, LNX + 4, 61, C(30, 26, 26)); s.rect(LNX - 3, 79, LNX + 4, 81, C(30, 26, 26)); s.rect(LNX, 81, LNX + 1, 88, C(150, 120, 60))
# stools
for x in (SX0 + 22, SX0 + 56, SX0 + 96, SX0 + 134):
    s.rect(x, 136, x + 14, 139, C(150, 50, 44)); s.rect(x, 136, x + 14, 137, C(200, 90, 70)); s.rect(x + 6, 139, x + 8, FL, C(140, 146, 152)); s.rect(x + 2, FL - 2, x + 12, FL, C(90, 96, 104)); s.rect(x + 3, 148, x + 11, 149, C(120, 126, 132))
# left: a dead vending box and crates; right: gas bottle
s.box(6, 96, 34, FL, C(60, 80, 110), tex=noise(5, .14, 17)); s.rect(10, 100, 30, 126, C(20, 22, 30)); s.rect(10, 130, 30, 134, C(30, 30, 36)); s.line(12, 104, 26, 122, C(60, 66, 80))
s.line(9, 140, 30, 150, C(230, 90, 170), w=1); s.line(9, 150, 30, 140, C(230, 90, 170), w=1)
s.box(280, 138, 300, FL, C(150, 120, 80), tex=noise(3, .1, 18)); s.box(284, 122, 304, 138, C(130, 104, 70), tex=noise(3, .1, 19)); s.rect(280, 146, 300, 147, C(90, 70, 50))
s.box(302, 130, 312, FL, C(170, 60, 50)); s.rect(305, 126, 309, 130, C(150, 150, 150))
# ground: big cracked plaza pavers, wet
s.rect(0, FL, W, H, C(92, 92, 102), noise(10, .16, 21) * noise(2, .06, 22))
for x in range(-10, W, 40): s.line(x, FL, x - 14, H, C(50, 50, 60))
for y in (FL, FL + 9, FL + 19): s.mul(0, y, W, y + 1, .55)
s.line(150, FL, 172, H, C(40, 40, 50)); s.line(160, FL + 8, 190, FL + 12, C(40, 40, 50))
# ---- light
for (x, y) in bulbs: s.point(x, y + 2, 24, (1.0, .74, .42), .7, sy=.9)
inside = np.zeros((H, W), np.float32); inside[52:110, SX0:SX1] = 1
halo = ndi.gaussian_filter(inside, 8) * (1 - inside)
s.wash(halo, (1.0, .74, .42), 1.4)
cx = (SX0 + SX1) / 2; half = (SX1 - SX0) / 2 + (yy - FL) * 1.4
s.wash(np.clip(1 - np.abs(xx - cx) / np.maximum(half, 1), 0, 1) ** .7 * (yy >= FL) * np.clip(1.1 - (yy - FL) / 50, 0, 1), (1.0, .74, .42), 1.3)
s.point(SX1 - 42, 67, 26, (.3, .6, 1.0), .5)
s.wash(np.clip(1 - yy / 60, 0, 1) * ((xx < 40) | (xx > 274)), (1.0, .35, .3), .18)
s.occ[50:52, SX0 - 10:SX1 + 10] = .5; s.occ[114:118, SX0:SX1] = .7; s.occ[26:30, :] = .6
bs = np.zeros((H, W), np.float32); bs[52:110, SX0:SX1] = .35
# steam
st = np.zeros((H, W), np.float32)
for (x, w_) in ((SX0 + 27, 9), (SX0 + 53, 9)):
    st += np.exp(-((xx - x - np.sin(yy / 5.0) * 3) / w_) ** 2) * np.clip((92 - yy) / 40, 0, 1) * (yy < 92) * (yy > 48)
s.finish('dell', (.27, .30, .48), inter=(1.18, .98, .74), bloom=(.5, .3), bloom_src=bs, wet=(FL, .3, 44, 3.4), fog=(np.clip(st, 0, 1) * .22, (1.0, .9, .78)))
print('ok')
