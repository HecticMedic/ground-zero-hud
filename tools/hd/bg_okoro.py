"""Mama Okoro's, ripper on Fifth. Old clinic room: tile, a surgical chair under a cold lamp, a warm desk, neon through the blinds."""
from kit import *
s = Scene(5)
FL = 156
# walls: paint over plaster above, old teal tile below
s.rect(0, 0, W, FL, C(150, 146, 122), noise(18, .14, 1) * noise(3, .05, 2))
s.streaks(0, W, [0, 0, 20], 30, .7, 60)
for _ in range(26):                                     # peeling paint
    x = s.rng.integers(0, W - 8); y = s.rng.integers(4, 70)
    s.rect(x, y, x + s.rng.integers(2, 9), y + s.rng.integers(1, 5), C(118, 112, 100))
s.tiles(0, 84, W, FL, C(64, 128, 122), C(40, 74, 76), 7, 7, 3, .1)
s.rect(0, 82, W, 85, C(196, 190, 160)); s.mul(0, 84, W, 85, .7)
s.mul(0, 140, W, FL, .78)
s.rect(0, FL - 3, W, FL, C(40, 46, 50))
# ceiling strip + fluorescent tube
s.rect(0, 0, W, 6, C(60, 58, 56)); s.rect(120, 6, 200, 9, C(90, 92, 92)); s.rect(124, 9, 196, 11, C(210, 240, 235), emi=True)
s.emi[9:11, 150:158] *= .35
# floor: worn checker lino
for y in range(FL, H, 6):
    for x in range(-6, W, 12):
        o = 6 if ((y - FL) // 6) % 2 else 0
        s.rect(x + o, y, x + o + 6, y + 6, C(170, 164, 140)); s.rect(x + o + 6, y, x + o + 12, y + 6, C(60, 84, 84))
s.alb[FL:] *= (noise(10, .22, 7) * noise(2, .06, 8))[FL:, :, None]
s.mul(0, FL, W, FL + 1, .5)
# window with blinds (left), neon outside
s.box(14, 22, 62, 76, C(52, 50, 48)); s.rect(17, 25, 59, 73, C(18, 16, 30))
for y in range(26, 73, 3):
    s.rect(17, y, 59, y + 2, C(120, 116, 100)); s.emi[y + 2, 17:59] = C(255, 70, 170) * .9
s.emi[40:46, 17:59] *= np.array([.3, 1.6, 1.8])
s.rect(58, 25, 59, 73, C(200, 196, 180))
# pegboard with spare chrome
s.box(74, 20, 126, 70, C(120, 100, 78), tex=noise(2, .08, 11))
for y in range(24, 68, 4): s.alb[y, 77:124:4] *= .6
for (x, y, l) in ((80, 26, 30), (92, 26, 36), (106, 28, 24)):
    s.rect(x, y, x + 5, y + l, C(150, 158, 168)); s.rect(x, y, x + 1, y + l, C(210, 216, 222)); s.rect(x - 1, y + l // 2, x + 6, y + l // 2 + 3, C(70, 76, 88))
    s.rect(x - 1, y + l, x + 6, y + l + 5, C(110, 116, 128)); s.rect(x, y - 2, x + 5, y, C(40, 40, 46))
s.rect(116, 30, 122, 48, C(60, 64, 72)); s.rect(117, 48, 121, 60, C(150, 158, 168))
# the chair: ripper recliner on a steel post, cold surgical lamp over it
CX = 118
s.rect(CX - 3, 132, CX + 3, FL, C(96, 100, 110)); s.rect(CX - 14, FL - 4, CX + 14, FL, C(70, 74, 84)); s.rect(CX - 14, FL - 4, CX + 14, FL - 3, C(140, 146, 152))
s.box(CX - 30, 122, CX + 22, 133, C(44, 70, 62)); s.box(CX + 18, 92, CX + 30, 130, C(44, 70, 62)); s.box(CX + 19, 84, CX + 29, 94, C(56, 86, 76))
s.box(CX - 44, 126, CX - 28, 134, C(44, 70, 62)); s.rect(CX - 32, 112, CX - 12, 115, C(150, 156, 162)); s.rect(CX - 30, 115, CX - 28, 124, C(96, 100, 110))
s.rect(CX - 26, 124, CX + 10, 125, C(86, 120, 104))
for x in (CX - 20, CX + 4): s.rect(x, 121, x + 6, 124, C(120, 86, 60))               # straps
# lamp arm from the ceiling
s.rect(96, 6, 99, 40, C(70, 74, 84)); s.line(98, 40, 112, 54, C(70, 74, 84), w=2); s.rect(104, 54, 128, 59, C(180, 186, 190)); s.rect(104, 54, 128, 55, C(230, 232, 234))
s.rect(107, 59, 125, 61, C(225, 250, 255), emi=True)
# vitals monitor + IV pole
s.rect(156, 96, 158, FL, C(120, 126, 132)); s.rect(150, FL - 3, 164, FL, C(70, 74, 84)); s.box(146, 78, 170, 98, C(40, 42, 50))
s.rect(149, 81, 167, 95, C(8, 30, 22), emi=True)
pts = [(149, 89), (153, 89), (154, 84), (156, 93), (157, 89), (161, 89), (162, 85), (164, 92), (165, 89), (167, 89)]
for a, b in zip(pts[:-1], pts[1:]): s.line(*a, *b, C(80, 255, 150), emi=True)
s.rect(138, 70, 139, FL, C(150, 156, 162)); s.rect(133, 70, 145, 71, C(150, 156, 162)); s.box(132, 72, 138, 86, C(170, 200, 210)); s.line(135, 86, 128, 118, C(170, 190, 200))
# glass-front drug cabinet
s.box(184, 60, 226, FL - 2, C(170, 174, 172)); s.rect(187, 63, 223, 118, C(36, 52, 58)); s.rect(205, 63, 206, 118, C(170, 174, 172))
for y in (78, 94, 110):
    s.rect(187, y, 223, y + 1, C(150, 156, 156))
    for x in range(189, 222, 4):
        if x in (205,): continue
        col = [C(200, 60, 60), C(230, 200, 90), C(90, 170, 220), C(220, 220, 220), C(120, 200, 120)][s.rng.integers(0, 5)]
        h = int(s.rng.integers(5, 10)); s.rect(x, y - h, x + 2, y, col); s.rect(x, y - h, x + 2, y - h + 1, C(240, 240, 240))
s.rect(187, 122, 223, 123, C(110, 114, 114)); s.rect(187, 138, 223, 139, C(110, 114, 114)); s.rect(203, 128, 207, 130, C(90, 94, 96)); s.rect(203, 144, 207, 146, C(90, 94, 96))
# desk, lamp, papers, stool
s.box(238, 118, 300, 124, C(120, 84, 56)); s.rect(240, 124, 244, FL, C(86, 60, 44)); s.rect(294, 124, 298, FL, C(86, 60, 44)); s.box(270, 124, 298, 148, C(104, 72, 50))
s.rect(280, 134, 288, 136, C(180, 150, 90))
s.rect(246, 114, 262, 118, C(226, 220, 200)); s.rect(248, 112, 264, 114, C(200, 196, 180)); s.rect(266, 110, 272, 118, C(60, 120, 110))
s.rect(288, 96, 290, 118, C(40, 44, 50)); s.line(289, 96, 280, 90, C(40, 44, 50), w=2); s.box(272, 86, 284, 92, C(60, 110, 80)); s.rect(274, 92, 282, 93, C(255, 220, 150), emi=True)
s.rect(226, 140, 238, 143, C(60, 64, 70)); s.rect(231, 143, 233, FL, C(110, 114, 120))
# door (right) with pebbled glass, name backwards
s.box(304, 60, W + 4, FL, C(92, 70, 52)); s.rect(308, 66, W, 106, C(60, 80, 90)); s.emi[66:106, 308:] = C(120, 60, 110) * .5
s.emi[66:106, 308:] *= noise(2, .3, 21)[66:106, 308:, None]
# biohazard bin, sharps box, wall chart, cross
s.box(64, 136, 76, FL, C(190, 50, 44)); s.rect(64, 134, 76, 136, C(120, 30, 30)); s.rect(68, 142, 72, 146, C(240, 220, 90))
s.box(228, 30, 262, 72, C(214, 208, 186)); s.rect(243, 34, 247, 68, C(190, 120, 110)); s.rect(236, 42, 254, 44, C(190, 120, 110))
for y in range(36, 70, 5): s.rect(231, y, 239, y + 1, C(120, 116, 110)); s.rect(251, y, 259, y + 1, C(120, 116, 110))
s.rect(272, 34, 290, 52, C(230, 226, 210)); s.rect(279, 37, 283, 49, C(60, 150, 110)); s.rect(275, 41, 287, 45, C(60, 150, 110))
s.cable(170, 86, 200, 60, 6); s.cable(0, 10, 96, 8, 3)
# ---- light
s.point(116, 62, 26, (.75, 1.0, 1.05), 1.15, sy=.5, cone="down")
s.point(278, 93, 22, (1.0, .7, .36), 2.2, sy=.8, cone='down')
s.point(160, 10, 70, (.8, 1.0, .95), .45, sy=1.2)
s.point(157, 88, 14, (.3, 1.0, .6), .5)
band = ((yy - 60 - (xx - 60) * .5) % 7 < 3) & (xx > 60) & (xx < 190) & (yy > 40) & (yy < 150)       # blind stripes thrown across the wall
s.wash(band * np.clip(1 - (xx - 60) / 130, 0, 1), (1.0, .25, .7), .55)
s.point(38, 50, 40, (1.0, .3, .75), .5)
s.occ[6:8, :] = .6; s.occ[125:132, CX - 30:CX + 22] = .9; s.occ[134:FL, CX - 40:CX + 20] = .7; s.occ[124:FL, 244:294] = .6
s.finish('okoro', (.26, .36, .42), wet=(FL, .16, 33, 2.4), bloom=(.55, .3))
print('ok')
