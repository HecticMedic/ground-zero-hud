"""The Abbess's office: the old ticket office of the Kabuki ferry terminal. One window onto the ward, one onto the water."""
from kit import *
s = Scene(41)
FL = 156
# walls: institutional green over dark wood wainscot, water-stained
s.rect(0, 0, W, 100, C(132, 150, 134), noise(18, .14, 1) * noise(3, .05, 2)); s.streaks(0, W, [0, 6], 30, .68, 70)
s.rect(0, 100, W, FL, C(84, 60, 44), noise(10, .12, 3)); s.rect(0, 98, W, 101, C(120, 90, 62)); s.mul(0, 100, W, 101, .6)
for x in range(0, W, 16): s.mul(x, 101, x + 1, FL, .75); s.mul(x + 1, 101, x + 2, FL, 1.12)
s.rect(0, FL - 4, W, FL, C(52, 38, 30)); s.rect(0, 0, W, 5, C(58, 60, 56))
# floor: old boards
s.rect(0, FL, W, H, C(104, 80, 58), noise(6, .18, 5) * noise(1, .07, 6)); s.mul(0, FL, W, FL + 1, .5)
for y in (FL + 8, FL + 16): s.mul(0, y, W, y + 1, .6)
for x in range(-10, W, 34): s.mul(x + 8, FL, x + 9, FL + 8, .55); s.mul(x + 24, FL + 8, x + 25, FL + 16, .55); s.mul(x, FL + 16, x + 1, H, .55)
# ticket window (left) with its brass grille, looking into the ward: beds, a lamp, someone walking the row
TX0, TX1 = 16, 92
s.box(TX0 - 4, 30, TX1 + 4, 96, C(96, 70, 48)); s.rect(TX0, 34, TX1, 92, C(30, 26, 26))
s.rect(TX0, 34, TX1, 92, C(120, 90, 60) * .5, emi=True)
for bx in (TX0 + 6, TX0 + 30, TX0 + 54):
    s.rect(bx, 74, bx + 18, 80, C(200, 196, 180) * .7, emi=True); s.rect(bx, 80, bx + 18, 82, C(60, 50, 40) * .6, emi=True); s.rect(bx, 68, bx + 5, 74, C(160, 150, 130) * .6, emi=True)
s.rect(TX0 + 22, 50, TX0 + 26, 54, C(255, 220, 150), emi=True); s.rect(TX0 + 44, 58, TX0 + 50, 80, C(40, 60, 80) * .6, emi=True); s.rect(TX0 + 45, 53, TX0 + 49, 58, C(120, 90, 70) * .6, emi=True)
for x in range(TX0 + 3, TX1, 6): s.rect(x, 34, x + 1, 92, C(170, 140, 70)); s.emi[34:92, x] = 0
s.rect(TX0, 60, TX1, 61, C(170, 140, 70)); s.emi[60, TX0:TX1] = 0
s.box(TX0 - 6, 92, TX1 + 6, 97, C(130, 96, 64)); s.rect(TX0 + 28, 84, TX0 + 48, 92, C(20, 16, 16)); s.emi[84:92, TX0 + 28:TX0 + 48] *= .2
s.text("TICKETS", TX0 + 22, 22, C(70, 80, 70), F3)
# departures board, long dead, a few slats still hanging
s.box(110, 14, 178, 50, C(30, 30, 34))
for y in range(18, 48, 6):
    for x in range(113, 176, 5):
        if s.rng.random() < .75: s.rect(x, y, x + 4, y + 4, C(18, 18, 22))
        if s.rng.random() < .25: s.rect(x + 1, y + 1, x + 3, y + 3, C(200, 196, 170))
s.text("KABUKI", 114, 8, C(70, 80, 70), F3)
# crucifix, and beside it the first bone mask
s.rect(196, 22, 199, 50, C(70, 46, 30)); s.rect(189, 30, 206, 33, C(70, 46, 30)); s.rect(197, 22, 198, 50, C(110, 76, 50))
MX, MY = 222, 36
s.disc(MX, MY, 7, C(226, 220, 200), ry=9); s.rect(MX - 5, MY - 3, MX - 1, MY + 1, C(40, 30, 28)); s.rect(MX + 2, MY - 3, MX + 6, MY + 1, C(40, 30, 28)); s.rect(MX, MY + 2, MX + 1, MY + 5, C(40, 30, 28)); s.rect(MX - 3, MY + 7, MX + 4, MY + 8, C(40, 30, 28))
s.rect(MX, MY - 12, MX + 1, MY - 9, C(40, 40, 44))
# window onto the docks (right)
WX0, WX1 = 248, 300
s.box(WX0 - 3, 26, WX1 + 3, 92, C(96, 70, 48)); s.rect(WX0, 29, WX1, 89, C(16, 20, 40), emi=True)
r = np.random.default_rng(6)
s.emi[60:89, WX0:WX1] = C(14, 22, 40)
for (a, b, top) in ((WX0, WX0 + 14, 44), (WX0 + 12, WX0 + 30, 50), (WX0 + 34, WX1, 40)):
    s.emi[top:60, a:b] = C(30, 26, 50)
    for _ in range(7): s.emi[r.integers(top + 2, 59), r.integers(a + 1, b - 1)] = [C(255, 200, 120), C(140, 220, 255)][r.integers(0, 2)]
s.emi[30:60, WX0 + 24:WX0 + 27] = C(20, 20, 32); s.emi[30:32, WX0 + 10:WX0 + 44] = C(20, 20, 32); s.emi[29, WX0 + 25] = C(255, 40, 40)
for y in range(62, 89, 3): s.emi[y, WX0 + 4:WX1 - 4:2] = C(60, 60, 90)
s.rect(WX0 + 25, 29, WX0 + 27, 89, C(96, 70, 48)); s.rect(WX0, 58, WX1, 60, C(96, 70, 48)); s.emi[29:89, WX0 + 25:WX0 + 27] = 0; s.emi[58:60, WX0:WX1] = 0
s.rect(WX0 - 5, 90, WX1 + 5, 94, C(130, 96, 64)); s.rect(WX0 + 6, 82, WX0 + 12, 90, C(150, 80, 50)); s.rect(WX0 + 7, 76, WX0 + 11, 82, C(60, 130, 70))
# locked medicine cabinet with the cross, filing cabinets, strongbox
s.box(118, 60, 152, 98, C(206, 204, 194)); s.rect(134, 60, 135, 98, C(140, 140, 136)); s.rect(124, 72, 130, 84, C(180, 50, 46)); s.rect(121, 76, 133, 80, C(180, 50, 46)); s.rect(136, 77, 139, 81, C(190, 160, 60))
s.box(160, 96, 186, FL - 1, C(92, 100, 96)); 
for y in (100, 119, 138): s.box(162, y, 184, y + 16, C(104, 112, 108)); s.rect(170, y + 6, 176, y + 8, C(170, 170, 160)); s.rect(169, y + 2, 177, y + 5, C(220, 214, 196))
s.box(190, 132, 216, FL - 1, C(50, 56, 54)); s.rect(201, 141, 205, 145, C(190, 160, 60)); s.rect(192, 134, 214, 135, C(90, 96, 94))
s.box(192, 118, 212, 132, C(170, 150, 120), tex=noise(3, .1, 9)); s.rect(192, 124, 212, 125, C(120, 100, 76))      # folded wool blankets
# her desk: ledger, lamp, kettle, the rosary; her chair with the cardigan on it; a cane
DX0, DX1 = 222, 304
s.box(DX0, 116, DX1, 122, C(110, 76, 50)); s.box(DX0 + 2, 122, DX0 + 26, FL - 1, C(96, 66, 44)); s.box(DX1 - 26, 122, DX1 - 2, FL - 1, C(96, 66, 44)); s.rect(DX0 + 26, 122, DX1 - 26, 126, C(80, 54, 38))
for y in (128, 140): s.rect(DX0 + 10, y, DX0 + 18, y + 2, C(180, 150, 80)); s.rect(DX1 - 18, y, DX1 - 10, y + 2, C(180, 150, 80))
s.rect(DX0 + 8, 112, DX0 + 30, 116, C(60, 30, 30)); s.rect(DX0 + 9, 111, DX0 + 29, 112, C(230, 224, 204)); s.rect(DX0 + 19, 111, DX0 + 20, 116, C(40, 20, 20))
s.rect(DX0 + 34, 114, DX0 + 44, 116, C(236, 230, 210))
for k, x in enumerate(range(DX0 + 48, DX0 + 60, 2)): s.alb[115 - (k % 2), x] = C(120, 80, 50)
s.rect(DX1 - 14, 96, DX1 - 12, 116, C(150, 120, 60)); s.rect(DX1 - 18, 114, DX1 - 8, 116, C(150, 120, 60)); s.rect(DX1 - 20, 90, DX1 - 6, 97, C(60, 110, 86)); s.rect(DX1 - 18, 97, DX1 - 8, 98, C(255, 226, 160), emi=True)
s.box(DX0 + 62, 106, DX0 + 72, 116, C(150, 156, 162)); s.rect(DX0 + 72, 109, DX0 + 75, 111, C(150, 156, 162)); s.rect(DX0 + 65, 104, DX0 + 69, 106, C(40, 40, 44))
s.rect(DX0 + 34, 96, DX0 + 37, FL, C(70, 46, 32)); s.rect(DX0 + 52, 100, DX0 + 55, FL, C(70, 46, 32)); s.box(DX0 + 33, 94, DX0 + 56, 114, C(90, 60, 40)); s.rect(DX0 + 34, 95, DX0 + 55, 112, C(150, 140, 130), noise(2, .1, 12))
s.rect(DX0 - 8, 104, DX0 - 6, FL, C(60, 40, 30)); s.rect(DX0 - 12, 103, DX0 - 6, 105, C(60, 40, 30))
# visitor's bench, coat hooks with scrubs
s.box(20, 134, 86, 139, C(120, 88, 58)); s.rect(24, 139, 28, FL, C(90, 64, 44)); s.rect(78, 139, 82, FL, C(90, 64, 44)); s.rect(20, 112, 86, 116, C(110, 80, 54)); s.rect(22, 116, 25, 134, C(90, 64, 44)); s.rect(81, 116, 84, 134, C(90, 64, 44))
s.rect(98, 62, 110, 64, C(60, 44, 34)); s.rect(100, 64, 108, 92, C(90, 150, 180), noise(3, .1, 14)); s.mul(100, 64, 101, 92, .7)
# pendant bulb
s.rect(150, 5, 151, 30, C(30, 30, 34)); s.rect(148, 30, 153, 33, C(60, 60, 60)); s.rect(149, 33, 152, 36, C(255, 232, 170), emi=True)
# ---- light
warm = (1.0, .76, .46)
s.point(150, 36, 60, warm, 1.1, sy=.9); s.point(DX1 - 13, 100, 24, warm, 1.7, sy=.8, cone='down')
s.point(TX0 + 38, 64, 40, warm, .35); s.point(WX0 + 26, 60, 34, (.4, .5, 1.0), .35)
s.wash(np.clip(1 - np.abs(xx - (WX0 + 26)) / 44, 0, 1) * (yy >= FL), (.4, .5, 1.0), .25)
s.occ[5:7, :] = .6; s.occ[122:126, DX0:DX1] = .6; s.occ[139:142, 20:86] = .6; s.occ[97:99, TX0 - 6:TX1 + 6] = .7
s.finish('agnes', (.24, .27, .34), bloom=(.5, .28), wet=(FL, .05, 71, 2.4))
print('ok')
