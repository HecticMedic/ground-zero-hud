"""Station 31's kitchen. Old firehouse day room: cable-spool table, Gil's bank chairs, the fridge with everything on it, roll-over whiteboard."""
from kit import *
s = Scene(13)
FL = 156
# wall: cream paint over brick up top, green wainscot below
s.rect(0, 0, W, 96, C(176, 164, 130), noise(20, .12, 1) * noise(3, .04, 2))
s.bricks(196, 8, 250, 60, [C(120, 64, 54), C(104, 54, 48), C(132, 74, 58)], C(74, 62, 60), 8, 3)        # paint fallen off, brick showing
s.rect(0, 96, W, FL, C(70, 104, 84), noise(12, .12, 4)); s.rect(0, 94, W, 97, C(204, 196, 164)); s.mul(0, 96, W, 97, .7)
for x in range(0, W, 10): s.mul(x, 97, x + 1, FL, .86)
s.rect(0, FL - 4, W, FL, C(52, 60, 54)); s.streaks(0, W, [0, 8], 22, .75, 50)
s.rect(0, 0, W, 5, C(70, 66, 60))
# floor: red/cream quarry tile
for j, y in enumerate(range(FL, H, 6)):
    for i, x in enumerate(range(-8, W, 8)):
        s.rect(x, y, x + 8, y + 6, C(146, 70, 56) if (i + j) % 2 else C(190, 176, 146))
s.alb[FL:] *= (noise(9, .2, 6) * noise(2, .06, 7))[FL:, :, None]; s.mul(0, FL, W, FL + 1, .5)
# fridge (left), covered in the house's life
FX = 14
s.box(FX, 62, FX + 36, FL - 1, C(212, 204, 180), tex=noise(8, .06, 9)); s.rect(FX, 92, FX + 36, 94, C(120, 114, 100)); s.rect(FX + 31, 70, FX + 33, 88, C(150, 150, 150)); s.rect(FX + 31, 98, FX + 33, 124, C(150, 150, 150))
s.rect(FX + 4, 66, FX + 14, 78, C(240, 236, 220)); s.line(FX + 5, 75, FX + 8, 69, C(70, 150, 80)); s.line(FX + 8, 69, FX + 12, 75, C(70, 150, 80)); s.rect(FX + 6, 75, FX + 12, 76, C(70, 150, 80))      # Bea's dinosaur
s.rect(FX + 17, 68, FX + 27, 74, C(238, 232, 214)); s.rect(FX + 20, 66, FX + 24, 69, C(230, 180, 60)); s.rect(FX + 21, 67, FX + 23, 68, C(200, 60, 50))                                       # the card under the taco magnet
s.rect(FX + 5, 100, FX + 17, 116, C(236, 230, 210)); 
for y in range(102, 115, 3): s.rect(FX + 7, y, FX + 15, y + 1, C(90, 90, 100))
s.rect(FX + 20, 102, FX + 28, 112, C(120, 170, 220)); s.rect(FX + 22, 106, FX + 26, 110, C(230, 220, 120)); s.disc(FX + 10, 84, 2, C(200, 60, 50)); s.disc(FX + 24, 82, 2, C(60, 110, 200))
s.rect(FX + 2, 56, FX + 14, 62, C(150, 110, 70)); s.rect(FX + 18, 52, FX + 32, 62, C(190, 60, 50)); s.rect(FX + 20, 55, FX + 30, 57, C(240, 230, 210))
# run of cabinets, counter, sink, stove, coffee
CX0, CX1 = 56, 190
s.box(CX0, 118, CX1, FL - 1, C(96, 128, 108), tex=noise(6, .08, 11)); s.box(CX0 - 2, 114, CX1 + 2, 119, C(200, 196, 186))
for x in range(CX0 + 2, CX1 - 20, 22):
    s.box(x, 122, x + 20, 150, C(110, 144, 120)); s.rect(x + 16, 134, x + 18, 138, C(190, 180, 120))
s.box(CX0, 30, CX0 + 50, 64, C(96, 128, 108)); s.box(CX0 + 2, 33, CX0 + 24, 61, C(110, 144, 120)); s.box(CX0 + 26, 33, CX0 + 48, 61, C(110, 144, 120)); s.rect(CX0 + 20, 46, CX0 + 22, 50, C(190, 180, 120)); s.rect(CX0 + 28, 46, CX0 + 30, 50, C(190, 180, 120))
s.mul(CX0 + 34, 33, CX0 + 64, 61, 1.0)
# mugs on hooks under the cabinet
for i, x in enumerate(range(CX0 + 4, CX0 + 46, 9)):
    s.rect(x + 2, 64, x + 3, 67, C(60, 60, 60)); s.rect(x, 67, x + 6, 73, [C(220, 214, 200), C(190, 60, 50), C(60, 110, 160), C(230, 200, 90)][i % 4]); s.rect(x + 6, 68, x + 7, 71, C(120, 120, 120))
# coffee maker
s.box(CX0 + 6, 94, CX0 + 22, 114, C(36, 36, 42)); s.rect(CX0 + 9, 103, CX0 + 19, 112, C(70, 40, 30)); s.rect(CX0 + 9, 101, CX0 + 19, 103, C(160, 170, 180)); s.rect(CX0 + 19, 97, CX0 + 20, 98, C(255, 60, 40), emi=True)
# sink + window over it
s.rect(CX0 + 34, 113, CX0 + 64, 115, C(150, 156, 160)); s.rect(CX0 + 47, 102, CX0 + 49, 113, C(190, 196, 200)); s.rect(CX0 + 47, 102, CX0 + 55, 104, C(190, 196, 200))
s.rect(CX0 + 58, 104, CX0 + 64, 113, C(230, 230, 220)); s.rect(CX0 + 60, 100, CX0 + 63, 104, C(60, 150, 90))
WX0, WX1 = CX0 + 56, CX0 + 94
s.box(WX0, 34, WX1, 92, C(196, 188, 160)); s.rect(WX0 + 3, 37, WX1 - 3, 89, C(14, 16, 36))
s.emi[37:89, WX0 + 3:WX1 - 3] = C(20, 22, 50)
r = np.random.default_rng(3)
for (a, b, top) in ((WX0 + 3, WX0 + 18, 58), (WX0 + 16, WX0 + 34, 46), (WX0 + 32, WX1 - 3, 64)):
    s.emi[top:89, a:b] = C(30, 24, 48)
    for _ in range(9): s.emi[r.integers(top + 2, 88), r.integers(a + 1, b - 1)] = [C(255, 200, 120), C(120, 220, 255), C(255, 100, 180)][r.integers(0, 3)]
s.emi[50:56, WX0 + 20:WX0 + 30] = C(255, 70, 170)
s.rect(WX0 + 18, 37, WX0 + 20, 89, C(196, 188, 160)); s.rect(WX0 + 3, 62, WX1 - 3, 64, C(196, 188, 160))
s.rect(WX0 + 2, 34, WX1 - 2, 44, C(150, 60, 50), noise(3, .1, 13))            # a short curtain
for x in range(WX0 + 2, WX1 - 2, 4): s.mul(x, 34, x + 1, 44, .75)
# stove
SVX = CX1 - 40
s.box(SVX, 108, SVX + 36, FL - 1, C(214, 210, 200)); s.rect(SVX + 3, 122, SVX + 33, 148, C(40, 40, 46)); s.rect(SVX + 5, 124, SVX + 31, 126, C(150, 150, 150)); s.rect(SVX, 106, SVX + 36, 109, C(40, 40, 46))
for x in (SVX + 6, SVX + 16, SVX + 26): s.disc(x, 113, 1.6, C(40, 40, 46))
s.box(SVX + 6, 96, SVX + 22, 106, C(150, 156, 162)); s.rect(SVX + 22, 99, SVX + 30, 101, C(40, 40, 46)); s.rect(SVX + 4, 95, SVX + 24, 97, C(190, 196, 200))
s.box(SVX - 2, 60, SVX + 38, 72, C(150, 154, 150)); s.rect(SVX + 2, 72, SVX + 34, 74, C(60, 60, 66))
# whiteboard: roll over
BX = 200
s.box(BX, 30, BX + 62, 78, C(150, 150, 150)); s.rect(BX + 2, 32, BX + 60, 76, C(232, 234, 228), noise(10, .04, 15))
s.text("ROLL OVER 0800", BX + 4, 34, C(30, 60, 150), F3)
for i, (c, n) in enumerate(((C(190, 40, 40), 5), (C(30, 30, 40), 4), (C(30, 120, 70), 4))):
    x = BX + 5 + i * 19; s.rect(x, 43, x + 14, 44, c)
    for k in range(n):
        y = 47 + k * 6; s.rect(x, y, x + 2, y + 2, c); s.rect(x + 4, y, x + 4 + int(s.rng.integers(6, 13)), y + 1, C(60, 60, 70))
s.rect(BX + 2, 76, BX + 60, 78, C(120, 120, 120)); s.rect(BX + 10, 75, BX + 16, 76, C(190, 40, 40)); s.rect(BX + 20, 75, BX + 26, 76, C(30, 60, 150))
# Maltese-ish cross plaque + clock
PX = 172
s.disc(PX, 22, 9, C(150, 40, 40)); s.rect(PX - 9, 19, PX + 9, 25, C(180, 50, 46)); s.rect(PX - 3, 13, PX + 3, 31, C(180, 50, 46)); s.disc(PX, 22, 4, C(220, 190, 110)); s.disc(PX, 22, 2, C(150, 40, 40))
# doorway to the bay (right): dark, a sliver of the engine's red
DX = 276
s.box(DX - 4, 34, W, FL, C(190, 180, 150)); s.rect(DX, 38, W, FL, C(14, 14, 20)); s.selfl[38:FL, DX:] = 1
s.rect(DX + 14, 70, W, 150, C(64, 16, 16)); s.rect(DX + 14, 100, W, 103, C(110, 104, 96)); s.rect(DX + 22, 78, W, 96, C(16, 22, 30)); s.rect(DX + 12, 128, DX + 30, 150, C(10, 10, 12)); s.rect(DX + 14, 122, W, 128, C(70, 72, 76))
s.rect(DX, FL - 2, W, FL, C(40, 38, 40))
s.rect(DX - 12, 60, DX - 6, 76, C(190, 50, 44)); s.rect(DX - 11, 58, DX - 7, 60, C(40, 40, 44))                  # extinguisher by the door
# pendant lamp over the table
TX = 232
s.rect(TX, 5, TX + 1, 84, C(30, 30, 34)); s.rect(TX - 9, 84, TX + 10, 86, C(50, 90, 74)); s.rect(TX - 7, 82, TX + 8, 84, C(60, 104, 86)); s.rect(TX - 4, 86, TX + 5, 88, C(255, 232, 170), emi=True)
# cable-spool table and Gil's four ugly bank chairs
s.rect(TX - 34, 122, TX + 36, 127, C(170, 130, 84), noise(3, .1, 17)); s.rect(TX - 34, 122, TX + 36, 123, C(210, 170, 110)); s.mul(TX - 34, 126, TX + 36, 127, .6)
s.rect(TX - 12, 127, TX + 14, 150, C(130, 96, 62), noise(3, .1, 18)); s.rect(TX - 30, 150, TX + 32, FL, C(150, 112, 72), noise(3, .1, 19)); s.rect(TX - 30, 150, TX + 32, 151, C(190, 150, 96))
for x in range(TX - 10, TX + 14, 5): s.mul(x, 127, x + 1, 150, .8)
s.disc(TX, 138, 3, C(40, 30, 24))
s.rect(TX - 20, 117, TX - 12, 122, C(220, 214, 200)); s.rect(TX + 6, 116, TX + 12, 122, C(190, 60, 50)); s.rect(TX + 18, 120, TX + 30, 122, C(236, 230, 210)); s.rect(TX - 6, 119, TX + 2, 122, C(70, 150, 80)); s.rect(TX - 4, 116, TX - 2, 119, C(70, 150, 80))
def chair(x, flip=False):
    a, b = (x, x + 3) if not flip else (x + 13, x + 16)
    s.rect(a, 100, b, FL, C(96, 44, 40)); s.rect(x, 130, x + 16, 134, C(150, 58, 50)); s.rect(x, 130, x + 16, 131, C(200, 90, 70))
    s.rect(x + (12 if not flip else 1), 134, x + (15 if not flip else 4), FL, C(80, 38, 36)); s.rect(a, 102, b, 122, C(150, 58, 50)); s.rect(a, 108, b, 110, C(210, 180, 90))
chair(TX - 56); chair(TX + 42, True)
# ---- light
s.point(TX, 90, 40, (1.0, .78, .46), 1.5, sy=.75, cone='down')
s.point(TX, 88, 110, (1.0, .8, .5), .45)
s.point(WX0 + 26, 60, 34, (.5, .45, 1.0), .35); s.point(WX0 + 26, 52, 22, (1.0, .3, .7), .35)
s.wash(np.clip(1 - np.abs(xx - (WX0 + 26)) / 40, 0, 1) * (yy >= FL), (.5, .5, 1.0), .25)
s.point(DX + 20, 100, 30, (1.0, .25, .2), .25)
s.occ[64:68, CX0:CX0 + 50] = .6; s.occ[119:122, CX0:CX1] = .7; s.occ[127:130, TX - 30:TX + 32] = .55; s.occ[5:7, :] = .6
s.finish('kitchen', (.30, .30, .40), inter=(.9, .8, .8), bloom=(.5, .28), wet=(FL, .08, 51, 2.4))
print('ok')
