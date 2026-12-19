"""More places in the v9 look, built on kit.py. Each build(var) takes '' (night), 'day', 'rain' or 'fire' where that makes sense."""
import sys
from kit import *
FL = 156
WARM = (1.0, .76, .46); COOL = (.4, .5, 1.0); FIRE = (1.0, .5, .2)
def sky(s, x0, y0, x1, y1, var, seed=3, base=None):
    r = np.random.default_rng(seed); day = var == 'day'
    for y in range(y0, y1):
        t = (y - y0) / max(y1 - y0 - 1, 1)
        c = (C(110, 140, 186) * (1 - t) + C(196, 200, 204) * t) if day else (C(12, 14, 34) * (1 - t) + C(46, 30, 62) * t)
        if var == 'fire': c = c + C(70, 26, 8) * t
        s.emi[y, x0:x1] = c * (.9 if day else 1)
    x = x0
    while x < x1:                                                  # far skyline
        w = int(r.integers(8, 22)); top = int(r.integers(y0 + (y1 - y0) * .25, y1 - 6))
        col = C(120, 130, 150) * .8 if day else C(24, 20, 40)
        s.emi[top:y1, x:min(x + w, x1)] = col
        if not day:
            for _ in range(w // 2):
                yy_, xx_ = int(r.integers(top + 2, y1)), int(r.integers(x, min(x + w, x1)))
                if r.random() < .6: s.emi[yy_, xx_] = [C(255, 200, 120), C(140, 220, 255), C(255, 90, 160)][int(r.integers(0, 3))] * .8
        x += w + int(r.integers(0, 3))
def pendant(s, x, y, k=1.2, r=56, col=WARM):
    s.rect(x, 0, x + 1, y, C(26, 26, 30)); s.rect(x - 5, y, x + 6, y + 3, C(70, 96, 80)); s.rect(x - 3, y + 3, x + 4, y + 5, C(255, 236, 180), emi=True); s.point(x, y + 5, r, col, k, sy=.9, cone='down')
def crate(s, x, y, w, h, c=None, seed=0):
    c = C(120, 90, 56) if c is None else c
    s.box(x, y, x + w, y + h, c, tex=noise(3, .12, seed)); s.mul(x, y + h // 2, x + w, y + h // 2 + 1, .7); s.mul(x + w // 2, y, x + w // 2 + 1, y + h, .8)
def concrete(s, y0, y1, c, seed=1, joints=40):
    s.rect(0, y0, W, y1, c, noise(8, .14, seed) * noise(1, .05, seed + 1)); s.mul(0, y0, W, y0 + 1, .5)
    for x in range(-10, W, joints): s.mul(x, y0, x + 1, y1, .7)
def amb_for(var, night, day=(.66, .68, .72)): return day if var == 'day' else night
def fin(s, name, var, night, wetbase=.06, fogc=None, **kw):
    if var == 'fire': s.wash(np.clip((xx - 60) / 260, 0, 1) * .9 + .25, FIRE, .75)
    if var == 'rain': s.alb[FL:] *= .8
    s.finish(name + ('_' + var if var else ''), amb_for(var, night), wet=(FL, {'rain': .42}.get(var, wetbase), 71, 2.4), **kw)

def bay(var=''):
    """Station 31's apparatus bay, looking across it: Engine 31 nosed in at the left, the roll-up door open onto Delgado, gear along the back wall."""
    s = Scene(11)
    s.bricks(0, 0, W, FL, [C(118, 62, 50), C(104, 54, 46), C(128, 70, 54)], C(70, 44, 40), bw=9, seed=2); s.streaks(0, W, [0, 4], 24, .7, 60)
    s.rect(0, 0, W, 8, C(40, 42, 46)); s.rect(0, 8, W, 10, C(90, 30, 28))                       # steel beam with the red stripe
    concrete(s, FL, H, C(92, 94, 98), 4, 52); s.rect(0, FL + 9, W, FL + 11, C(190, 160, 40)); s.mul(0, FL + 9, W, FL + 11, .8)
    # the open bay door and the street beyond
    DX0, DX1 = 196, 300
    s.rect(DX0 - 4, 22, DX1 + 4, FL, C(54, 56, 60)); s.rect(DX0, 26, DX1, FL, C(0, 0, 0)); sky(s, DX0, 26, DX1, 120, var, 5)
    s.emi[120:FL, DX0:DX1] = (C(150, 150, 150) * .7 if var == 'day' else C(26, 24, 40)); s.emi[119:121, DX0:DX1] = C(60, 58, 70) * (1.6 if var == 'day' else 1)
    if var != 'day': s.emi[96:120, DX0 + 62:DX0 + 64] = C(30, 30, 40); s.emi[94:96, DX0 + 58:DX0 + 66] = C(255, 214, 150)
    for y in range(26, 40, 3): s.rect(DX0, y, DX1, y + 2, C(150, 152, 150)); s.mul(DX0, y + 2, DX1, y + 3, .6)     # door rolled up
    s.box(DX0 - 4, 22, DX0, FL, C(190, 160, 40)); s.box(DX1, 22, DX1 + 4, FL, C(190, 160, 40))
    for y in range(26, FL, 10): s.mul(DX0 - 4, y, DX0, y + 5, .25); s.mul(DX1, y, DX1 + 4, y + 5, .25)
    # Engine 31, cab toward us at the left
    s.box(-6, 70, 96, 140, C(170, 34, 30)); s.rect(-6, 100, 96, 104, C(226, 222, 206)); s.rect(-6, 104, 96, 106, C(190, 160, 40))
    s.box(96, 84, 124, 140, C(176, 38, 32)); s.rect(100, 90, 120, 108, C(40, 60, 80), emi=False); s.rect(101, 91, 119, 107, C(60, 90, 120) * .5, emi=True)
    s.rect(124, 126, 130, 138, C(150, 152, 156)); s.rect(118, 118, 124, 124, C(255, 240, 200), emi=True)
    s.rect(104, 78, 116, 84, C(200, 40, 40)); s.rect(106, 79, 114, 83, C(255, 60, 50) * .6, emi=True)
    for (a, b) in ((6, 30), (36, 60), (66, 90)): s.box(a, 108, b, 134, C(150, 30, 28)); s.rect(a + 10, 120, a + 14, 122, C(200, 200, 196))
    s.text("31", 40, 80, C(236, 230, 210), F5, 2, 2)
    for cx in (18, 76, 108): s.disc(cx, 144, 11, C(22, 22, 26)); s.disc(cx, 144, 5, C(120, 122, 126)); s.disc(cx, 144, 2, C(50, 50, 54))
    s.rect(-6, 140, 130, 143, C(60, 62, 66)); s.occ[143:FL, 0:132] = .55
    # back wall: turnout lockers, hose rack, tool board, the door to the kitchen
    for i, x in enumerate(range(134, 190, 14)):
        s.box(x, 74, x + 13, 150, C(74, 84, 92)); s.rect(x + 2, 92, x + 11, 132, C(150, 126, 70), noise(2, .12, 20 + i)); s.rect(x + 2, 112, x + 11, 114, C(210, 220, 120)); s.disc(x + 6, 84, 4, C(30, 30, 34), ry=3)
    s.rect(134, 40, 190, 42, C(60, 62, 66))
    for x in range(138, 188, 10): s.disc(x, 52, 7, C(170, 150, 90)); s.disc(x, 52, 4, C(110, 96, 60)); s.disc(x, 52, 1, C(40, 40, 44))
    s.box(304, 96, 320, FL, C(96, 70, 48))
    pendant(s, 60, 30, 1.0, 60); pendant(s, 160, 30, 1.2, 60)
    if var != 'day': s.wash(np.clip(1 - np.abs(xx - 248) / 70, 0, 1) * (yy >= FL - 30), COOL, .35)
    else: s.wash(np.clip(1 - np.abs(xx - 248) / 110, 0, 1), (1, 1, .95), .5)
    fin(s, 'bay', var, (.24, .25, .32), wetbase=.1)

def alley(var=''):
    """The alley behind 31, running toward Kestrel: brick both sides, the steel back door with its camera, a dumpster, a fire escape."""
    s = Scene(12)
    sky(s, 120, 0, 210, 110, var, 7)
    s.emi[110:FL, 120:210] = (C(140, 140, 144) * .7 if var == 'day' else C(20, 18, 32))
    if var != 'day': s.emi[70:74, 160:176] = C(255, 70, 150); s.emi[76:78, 162:174] = C(80, 230, 240)       # far neon on Kestrel
    s.bricks(0, 0, 128, FL, [C(112, 58, 48), C(98, 52, 46), C(122, 66, 52)], C(64, 42, 40), bw=9, seed=3); s.streaks(0, 128, [0, 10], 26, .62, 80)
    s.bricks(202, 0, W, FL, [C(92, 78, 70), C(84, 72, 66), C(100, 84, 74)], C(56, 48, 46), bw=10, seed=4); s.streaks(202, W, [0, 10], 22, .62, 80)
    for x in (120, 202): s.mul(x, 0, x + 8, FL, .7)
    concrete(s, FL, H, C(70, 70, 78), 6, 46)
    # 31's back door: steel, a caged light, the camera
    s.box(34, 84, 70, FL, C(84, 92, 98)); s.rect(38, 90, 66, 120, C(74, 82, 88)); s.rect(60, 122, 64, 126, C(190, 170, 90)); s.rect(30, 80, 74, 84, C(50, 52, 56))
    s.rect(48, 68, 56, 74, C(60, 60, 64)); s.rect(50, 74, 54, 77, C(255, 220, 150), emi=True); s.point(52, 78, 40, WARM, 1.3, sy=.9, cone='down')
    s.rect(78, 70, 88, 75, C(40, 42, 48)); s.rect(88, 71, 91, 74, C(20, 20, 24)); s.emi[72, 80] = C(255, 40, 40)
    s.text("31", 44, 96, C(190, 60, 50), F5, 2, 2)
    # dumpster, crates, pipes, fire escape on the far wall
    s.box(88, 124, 124, FL, C(50, 86, 70), tex=noise(4, .14, 9)); s.rect(86, 120, 126, 125, C(40, 70, 58)); s.streaks(88, 124, [126], 8, .6, 26)
    crate(s, 212, 138, 20, 18, seed=5); crate(s, 226, 122, 18, 16, C(104, 80, 52), 6)
    s.rect(6, 0, 10, FL, C(60, 66, 70)); s.rect(4, 60, 12, 63, C(80, 86, 90)); s.rect(296, 0, 300, FL, C(70, 60, 54))
    for y in (40, 78):
        s.rect(232, y, 300, y + 2, C(36, 36, 42))
        for x in range(234, 300, 5): s.rect(x, y - 12, x + 1, y, C(36, 36, 42))
        s.rect(232, y - 12, 300, y - 11, C(36, 36, 42))
    s.line(262, 42, 240, 78, C(36, 36, 42)); s.line(266, 42, 244, 78, C(36, 36, 42))
    s.rect(244, 48, 262, 70, C(26, 30, 44)); s.rect(246, 50, 260, 68, C(255, 200, 120) * (.0 if var == 'day' else .55), emi=True)
    s.cable(100, 20, 240, 26, 9); s.cable(60, 34, 280, 30, 12)
    if var != 'day': s.point(168, 72, 60, (1.0, .35, .65), .5); s.wash(np.clip(1 - np.abs(xx - 165) / 60, 0, 1) * (yy >= FL), (1.0, .4, .7), .3)
    fin(s, 'alley', var, (.2, .21, .3), wetbase=.22, fog=(np.clip((110 - np.abs(yy - 96)) / 110, 0, 1) * np.clip(1 - np.abs(xx - 165) / 46, 0, 1) * .25, (.2, .2, .32)))

def street(var=''):
    """Delgado at night: shuttered storefronts, one working streetlight, a noodle stand's sign, the city behind."""
    s = Scene(13)
    sky(s, 0, 0, W, 96, var, 9)
    # storefront row
    for i, (x0, x1, top, c) in enumerate(((0, 70, 44, C(96, 84, 76)), (70, 150, 30, C(112, 62, 52)), (150, 214, 52, C(80, 88, 92)), (214, 320, 36, C(104, 96, 80)))):
        if i == 1: s.bricks(x0, top, x1, FL, [c, c * .9, c * 1.08], C(66, 44, 40), bw=9, seed=i)
        else: s.rect(x0, top, x1, FL, c, noise(10, .12, i) * noise(2, .05, i + 9))
        s.rect(x0, top, x1, top + 3, c * .6); s.mul(x1 - 2, top, x1, FL, .6); s.streaks(x0, x1, [top + 3], 8, .66, 60)
        s.rect(x0 + 8, 108, x1 - 8, FL - 2, C(70, 74, 78))
        for y in range(108, FL - 2, 4): s.mul(x0 + 8, y + 3, x1 - 8, y + 4, .6)
        for wx in range(x0 + 10, x1 - 14, 18):
            for wy in range(top + 10, 96, 20):
                lit = s.rng.random() < (.0 if var == 'day' else .3); s.rect(wx, wy, wx + 10, wy + 12, C(20, 24, 36)); 
                if lit: s.rect(wx + 1, wy + 1, wx + 9, wy + 11, C(255, 200, 120) * .6, emi=True)
    s.rect(84, 96, 136, 106, C(30, 20, 24)); s.text("NOODLES", 88, 98, C(255, 90, 60) if var != 'day' else C(150, 60, 50), F5, 1, 1, emi=var != 'day')
    s.rect(84, 108, 136, FL - 2, C(30, 26, 26)); s.rect(86, 110, 134, 140, C(255, 190, 110) * (.2 if var == 'day' else .6), emi=True); s.box(84, 140, 136, 146, C(120, 88, 58))
    s.rect(230, 92, 300, 104, C(190, 60, 50), noise(3, .1, 5))
    for x in range(230, 300, 10): s.mul(x, 92, x + 5, 104, .8)
    concrete(s, FL, H, C(58, 58, 66), 8, 60); s.rect(0, FL, W, FL + 3, C(110, 110, 112)); s.mul(0, FL + 3, W, FL + 4, .5)
    for x in range(10, W, 46): s.rect(x, FL + 14, x + 22, FL + 16, C(190, 180, 120) * .8)
    s.rect(176, 40, 179, FL, C(40, 42, 48)); s.rect(160, 40, 179, 43, C(40, 42, 48)); s.rect(158, 43, 168, 46, C(255, 230, 170), emi=var != 'day')
    if var != 'day': s.point(163, 48, 70, WARM, 1.5, sy=.8, cone='down'); s.point(110, 124, 40, WARM, .6); s.point(108, 100, 30, (1.0, .35, .25), .5)
    s.box(20, 134, 34, FL, C(50, 60, 54)); s.box(18, 130, 36, 134, C(40, 48, 44)); s.cable(0, 60, 176, 44, 10); s.cable(179, 44, 320, 58, 8)
    fin(s, 'street', var, (.2, .21, .31), wetbase=.2)

def roof(var=''):
    """31's roof by the hose tower: parapet, the relay dish, a water tank, the Zone and the bay beyond."""
    s = Scene(14)
    sky(s, 0, 0, W, 128, var, 11); s.emi[122:128, :] = (C(120, 150, 170) * .8 if var == 'day' else C(18, 24, 44))
    for x in (40, 150, 262):                                       # near megabuilding shapes with red lights
        w = 30 + (x % 7) * 3; top = 30 + (x % 5) * 8
        s.emi[top:128, x:x + w] = (C(110, 118, 136) * .8 if var == 'day' else C(20, 18, 34))
        if var != 'day':
            s.emi[top - 1, x + w // 2] = C(255, 40, 40)
            for _ in range(26): s.emi[int(s.rng.integers(top + 3, 126)), int(s.rng.integers(x + 2, x + w - 2))] = [C(255, 200, 120), C(140, 220, 255)][int(s.rng.integers(0, 2))] * .7
    s.rect(0, 128, W, FL, C(96, 84, 76), noise(6, .1, 2)); s.rect(0, 124, W, 129, C(126, 110, 96)); s.mul(0, 129, W, 130, .55)
    s.rect(0, FL, W, H, C(64, 62, 68), noise(5, .16, 3) * noise(1, .06, 4)); s.mul(0, FL, W, FL + 1, .5)
    for x in range(0, W, 28): s.mul(x, FL, x + 1, H, .75)
    # hose tower (brick, left), with the ladder and the relay dish on top
    s.bricks(0, 0, 58, FL, [C(118, 62, 50), C(104, 54, 46), C(128, 70, 54)], C(70, 44, 40), bw=9, seed=6); s.mul(54, 0, 58, FL, .6)
    s.rect(20, 40, 38, 76, C(20, 22, 30)); s.rect(18, 76, 40, 79, C(150, 130, 110))
    for y in range(84, FL, 8): s.rect(44, y, 54, y + 1, C(50, 52, 58))
    s.rect(44, 80, 45, FL, C(50, 52, 58)); s.rect(53, 80, 54, FL, C(50, 52, 58))
    s.rect(70, 96, 72, 128, C(50, 52, 58)); s.disc(71, 92, 9, C(150, 154, 160), ry=7); s.disc(73, 92, 6, C(100, 104, 110), ry=5); s.emi[90, 76] = C(60, 255, 120)
    # water tank on legs, vents, a folding chair
    s.box(216, 74, 276, 118, C(96, 78, 58), tex=noise(3, .14, 7)); s.rect(214, 70, 278, 75, C(70, 56, 44))
    for y in (86, 102): s.rect(216, y, 276, y + 1, C(50, 44, 40))
    for x in (220, 270): s.rect(x, 118, x + 3, FL, C(44, 44, 50))
    s.line(222, 120, 270, FL - 2, C(44, 44, 50)); s.line(270, 120, 222, FL - 2, C(44, 44, 50))
    s.box(120, 138, 146, FL, C(120, 124, 128)); s.rect(124, 142, 142, 150, C(40, 42, 46)); s.box(290, 132, 310, FL, C(110, 114, 118)); s.disc(300, 130, 8, C(90, 94, 98), ry=4)
    s.rect(170, 140, 172, FL, C(80, 84, 90)); s.rect(184, 140, 186, FL, C(80, 84, 90)); s.rect(168, 146, 188, 148, C(60, 110, 130)); s.rect(168, 130, 170, 148, C(80, 84, 90)); s.rect(168, 130, 186, 140, C(60, 110, 130))
    s.cable(58, 60, 216, 80, 12)
    if var != 'day': s.wash(np.clip((yy - 60) / 120, 0, 1) * .5, (.5, .45, .9), .5); s.point(71, 92, 30, (.3, 1.0, .5), .3)
    fin(s, 'roof', var, (.22, .23, .33), wetbase=.12)

def kess(var=''):
    """Kess's table in the old maternity wing: tile, a heavy steel table under a surgical light, monitors, flaked storks on the wall."""
    s = Scene(21)
    s.tiles(0, 0, W, 104, C(170, 188, 184), C(120, 136, 134), 8, 8, 3); s.streaks(0, W, [0, 8], 26, .7, 70)
    s.rect(0, 104, W, FL, C(98, 122, 120), noise(8, .1, 2)); s.rect(0, 102, W, 105, C(60, 76, 76)); s.rect(0, 0, W, 6, C(50, 54, 58))
    s.tiles(0, FL, W, H, C(120, 124, 128), C(84, 88, 92), 16, 8, 5, .05); s.mul(0, FL, W, FL + 1, .5)
    for (x, flip) in ((22, 1), (52, -1)):                              # two flaked storks
        s.disc(x, 52, 7, C(214, 206, 196), ry=5); s.rect(x + 5 * flip, 44, x + 6 * flip + 1, 50, C(214, 206, 196)); s.rect(x + 6 * flip, 43, x + 10 * flip, 44, C(220, 150, 90)); s.rect(x - 1, 57, x, 66, C(200, 150, 110))
    s.mul(14, 40, 64, 70, .92)
    # the table (rated 400 kg), light on an arm
    s.box(118, 118, 214, 126, C(170, 176, 182)); s.rect(120, 114, 212, 118, C(60, 110, 120)); s.box(156, 126, 176, FL - 2, C(110, 116, 122)); s.box(140, FL - 4, 192, FL, C(90, 96, 102))
    s.rect(165, 6, 167, 40, C(70, 74, 80)); s.line(166, 40, 190, 56, C(70, 74, 80), w=2); s.disc(192, 62, 15, C(150, 156, 162), ry=6); s.disc(192, 65, 11, C(255, 250, 230), emi=True, ry=3)
    s.point(192, 68, 46, (1.0, .97, .9), 2.0, sy=.8, cone='down')
    # monitors, drip stand, instrument tray, cabinet, sink
    s.box(232, 70, 262, 94, C(40, 44, 50)); s.rect(235, 73, 259, 91, C(10, 30, 26)); 
    for k, x in enumerate(range(236, 258)): s.emi[82 - (5 if k % 7 == 3 else -2 if k % 7 == 4 else 0), x] = C(80, 255, 140)
    s.rect(246, 94, 248, FL, C(90, 94, 100)); s.rect(238, FL - 2, 256, FL, C(90, 94, 100))
    s.rect(98, 60, 99, FL, C(150, 154, 160)); s.rect(92, 60, 106, 61, C(150, 154, 160)); s.box(93, 62, 98, 76, C(190, 210, 220)); s.rect(94, 70, 97, 75, C(200, 60, 60))
    s.box(216, 128, 236, 131, C(180, 186, 190)); s.rect(225, 131, 227, FL, C(120, 124, 130)); 
    for x in (218, 222, 226, 230): s.rect(x, 126, x + 2, 128, C(220, 224, 228))
    s.box(272, 60, 316, 118, C(200, 204, 200)); s.rect(293, 60, 294, 118, C(140, 144, 142)); s.rect(276, 66, 290, 86, C(120, 170, 190) * .6, emi=True); s.rect(297, 66, 312, 86, C(120, 170, 190) * .6, emi=True)
    s.box(272, 118, 316, FL, C(150, 156, 156)); s.box(4, 112, 60, 120, C(200, 204, 200)); s.box(8, 120, 56, FL, C(150, 156, 156)); s.rect(30, 104, 32, 112, C(170, 174, 180)); s.rect(30, 104, 38, 106, C(170, 174, 180))
    s.rect(70, 34, 110, 36, C(60, 64, 70)); s.rect(72, 36, 108, 40, C(230, 240, 255), emi=True); s.point(90, 42, 70, (.8, .9, 1.0), .7, cone='down')
    s.occ[126:130, 118:214] = .6
    fin(s, 'kess', var, (.3, .34, .38), wetbase=.14)

def pumphouse(var=''):
    """The old pump house: brick, big green pipes and a valve wheel, an I-beam overhead, and the hole in the rotten floor over the wet well."""
    s = Scene(22)
    s.bricks(0, 0, W, FL, [C(104, 70, 56), C(92, 62, 52), C(112, 78, 60)], C(58, 46, 42), bw=10, seed=5); s.streaks(0, W, [0, 20], 40, .58, 90)
    s.rect(0, 22, W, 30, C(60, 44, 40)); s.rect(0, 22, W, 23, C(96, 70, 60)); s.rect(0, 29, W, 30, C(30, 24, 24))            # I-beam
    for x in range(10, W, 40): s.rect(x, 23, x + 2, 29, C(40, 30, 30))
    # tall window with broken panes
    s.box(22, 44, 70, 116, C(50, 44, 42)); sky(s, 25, 47, 67, 113, var, 4)
    for x in (40, 54): s.rect(x, 47, x + 1, 113, C(50, 44, 42)); s.emi[47:113, x] = 0
    for y in (68, 90): s.rect(25, y, 67, y + 1, C(50, 44, 42)); s.emi[y, 25:67] = 0
    # the floor: old boards, with the hole
    s.rect(0, FL, W, H, C(86, 66, 48), noise(5, .2, 3) * noise(1, .08, 4)); s.mul(0, FL, W, FL + 1, .5)
    for y in (FL + 8, FL + 16): s.mul(0, y, W, y + 1, .6)
    for x in range(-6, W, 30): s.mul(x + 6, FL, x + 7, FL + 8, .55); s.mul(x + 20, FL + 8, x + 21, FL + 16, .55)
    s.rect(226, FL + 3, 286, FL + 20, C(8, 10, 14)); s.rect(232, FL + 12, 280, FL + 20, C(20, 50, 60) * .5, emi=True)
    for x in (226, 240, 262, 284): s.rect(x, FL + 2, x + 5, FL + 5 + (x % 3), C(60, 46, 34))
    # pipes and the wheel
    for (y, r_) in ((70, 9), (104, 12)):
        s.rect(92, y - r_, W, y + r_, C(60, 110, 96), noise(6, .12, y)); s.mul(92, y - r_, W, y - r_ + 2, 1.35); s.mul(92, y + r_ - 3, W, y + r_, .55)
        for x in (120, 200, 280): s.box(x, y - r_ - 2, x + 6, y + r_ + 2, C(50, 92, 82)); 
    s.box(84, 50, 100, 124, C(54, 100, 88)); s.rect(150, 116, 162, FL, C(60, 110, 96)); s.mul(150, 116, 152, FL, 1.3)
    WX, WY = 156, 86
    s.disc(WX, WY, 14, C(170, 40, 36)); s.disc(WX, WY, 11, C(0, 0, 0)); s.alb[np.hypot(xx - WX, yy - WY) < 11] = C(104, 70, 56) * .8
    for ang in range(0, 180, 45):
        a_ = np.radians(ang); s.line(int(WX - 12 * np.cos(a_)), int(WY - 12 * np.sin(a_)), int(WX + 12 * np.cos(a_)), int(WY + 12 * np.sin(a_)), C(170, 40, 36))
    s.disc(WX, WY, 3, C(120, 124, 128))
    s.box(8, 124, 40, FL, C(70, 76, 84)); s.rect(12, 130, 36, 142, C(40, 44, 50)); s.emi[134, 16] = C(60, 255, 120); s.emi[134, 22] = C(255, 180, 60)
    s.rect(60, 30, 61, 50, C(26, 26, 30)); s.rect(58, 50, 64, 53, C(60, 60, 60)); s.rect(59, 53, 63, 56, C(255, 226, 160), emi=True); s.point(61, 58, 60, WARM, 1.2, sy=.9)
    s.point(256, FL + 14, 30, (.3, .8, .9), .5); s.wash(np.clip(1 - np.abs(xx - 46) / 60, 0, 1) * np.clip((yy - 40) / 100, 0, 1), COOL, .4)
    fin(s, 'pumphouse', var, (.2, .21, .26), wetbase=.16)

def terminal(var=''):
    """The Saints' ward in the Kabuki ferry terminal: a long hall of cots under high windows, candles, bone masks on the pillars."""
    s = Scene(23)
    s.rect(0, 0, W, FL, C(118, 132, 124), noise(18, .14, 1) * noise(3, .05, 2)); s.streaks(0, W, [0, 6], 34, .66, 80)
    s.rect(0, 108, W, FL, C(78, 92, 88), noise(10, .1, 3)); s.rect(0, 106, W, 109, C(54, 62, 60)); s.rect(0, 0, W, 6, C(50, 54, 54))
    for x in (40, 132, 224):                                           # high arched windows
        s.box(x - 3, 16, x + 43, 74, C(60, 66, 64)); sky(s, x, 19, x + 40, 71, var, x)
        s.rect(x + 19, 19, x + 21, 71, C(60, 66, 64)); s.emi[19:71, x + 19:x + 21] = 0; s.rect(x, 44, x + 40, 45, C(60, 66, 64)); s.emi[44, x:x + 40] = 0
        s.wash(np.clip(1 - np.abs(xx - (x + 20)) / 30, 0, 1) * np.clip((yy - 60) / 90, 0, 1), COOL, .3)
    for x in (4, 100, 192, 284):                                       # pillars with masks
        s.box(x, 6, x + 18, FL, C(140, 150, 142), tex=noise(4, .08, x)); s.rect(x - 2, 6, x + 20, 12, C(110, 120, 114)); s.rect(x - 2, FL - 6, x + 20, FL, C(96, 104, 100))
        mx, my = x + 9, 60
        s.disc(mx, my, 5, C(226, 220, 200), ry=6); s.rect(mx - 3, my - 2, mx - 1, my, C(40, 30, 28)); s.rect(mx + 1, my - 2, mx + 3, my, C(40, 30, 28)); s.rect(mx - 2, my + 4, mx + 3, my + 5, C(40, 30, 28))
    s.tiles(0, FL, W, H, C(110, 104, 92), C(76, 72, 66), 20, 8, 6, .06); s.mul(0, FL, W, FL + 1, .5)
    for i, x in enumerate((30, 122, 214)):                             # cots with people under blankets, a candle between
        s.box(x, 132, x + 58, 138, C(120, 124, 126)); s.rect(x + 2, 138, x + 4, FL, C(84, 88, 92)); s.rect(x + 54, 138, x + 56, FL, C(84, 88, 92))
        s.rect(x + 2, 124, x + 56, 132, [C(150, 110, 90), C(96, 120, 150), C(140, 140, 110)][i], noise(3, .1, 30 + i)); s.rect(x + 2, 126, x + 14, 132, C(220, 216, 204)); s.disc(x + 8, 124, 4, [C(150, 104, 80), C(92, 60, 44), C(196, 150, 120)][i])
        s.rect(x + 56, 108, x + 58, 138, C(120, 124, 126))
        cx = x + 74
        s.box(cx - 5, 140, cx + 6, FL, C(90, 64, 44)); s.rect(cx, 134, cx + 2, 140, C(230, 224, 200)); s.rect(cx, 131, cx + 2, 134, C(255, 220, 140), emi=True); s.point(cx + 1, 132, 26, WARM, 1.2)
    s.cable(22, 12, 300, 12, 10); 
    for x in range(40, 290, 26): s.rect(x, 20 + int(8 * np.sin((x - 22) / 278 * np.pi)), x + 2, 23 + int(8 * np.sin((x - 22) / 278 * np.pi)), C(255, 220, 150), emi=True)
    s.point(160, 24, 120, WARM, .45, sy=1.6)
    fin(s, 'terminal', var, (.24, .27, .32), wetbase=.08)

def market(var=''):
    """The Pit Market: stalls on a parking-structure level, awnings, hanging bulbs and neon, a painted 3 on the pillar."""
    s = Scene(24)
    s.rect(0, 0, W, FL, C(70, 72, 80), noise(14, .14, 1) * noise(2, .05, 2)); s.streaks(0, W, [0, 14], 40, .62, 80)
    s.rect(0, 0, W, 14, C(46, 48, 54)); s.mul(0, 13, W, 14, .5)
    for x in range(0, W, 64): s.rect(x, 14, x + 4, 20, C(40, 42, 48))
    concrete(s, FL, H, C(74, 74, 82), 4, 44); s.rect(0, FL + 12, W, FL + 14, C(200, 190, 110) * .7)
    s.box(150, 14, 174, FL, C(96, 98, 106), tex=noise(5, .1, 7)); s.rect(150, 120, 174, 132, C(190, 160, 40)); s.text("3", 156, 60, C(200, 60, 50), F5, 2, 3)
    stalls = ((6, 66, C(170, 50, 44), "GUNS"), (76, 140, C(50, 110, 130), "PANTS"), (184, 248, C(160, 130, 40), "FOOD"), (256, 316, C(110, 60, 130), "FIX"))
    for i, (x0, x1, ac, name) in enumerate(stalls):
        s.rect(x0, 78, x1, FL, C(34, 30, 34)); s.rect(x0 + 2, 80, x1 - 2, 126, C(255, 190, 110) * (.3 + .08 * i), emi=True)
        for k in range(3):                                             # shelves of goods
            y = 90 + k * 12; s.rect(x0 + 2, y + 8, x1 - 2, y + 9, C(70, 50, 36)); s.emi[y + 8, x0 + 2:x1 - 2] = 0
            for x in range(x0 + 4, x1 - 6, 6):
                c = [C(220, 80, 60), C(240, 200, 90), C(120, 200, 120), C(120, 180, 230), C(230, 230, 220)][int(s.rng.integers(0, 5))]; h = int(s.rng.integers(3, 8)); s.rect(x, y + 8 - h, x + 4, y + 8, c * .7, emi=True)
        s.box(x0 - 2, 126, x1 + 2, 134, C(110, 82, 56)); s.rect(x0, 134, x1, FL, C(60, 50, 44), noise(3, .1, 40 + i))
        for x in range(x0 - 4, x1 + 4, 8): s.rect(x, 66, x + 8, 78, ac if (x // 8) % 2 else ac * .7)
        s.mul(x0 - 4, 76, x1 + 4, 78, .6); s.rect(x0 + 6, 56, x0 + 8 + twidth(name, F3) + 4, 64, C(20, 18, 24)); s.text(name, x0 + 9, 58, [C(255, 90, 70), C(90, 230, 240), C(255, 220, 110), C(230, 120, 255)][i], F3, emi=True)
        s.point((x0 + x1) // 2, 110, 44, WARM, .6)
    s.cable(0, 30, 320, 34, 14)
    for x in range(14, W, 30):
        y = 30 + int(14 * 4 * (x / 320) * (1 - x / 320)) + 2; s.rect(x, y, x + 2, y + 3, C(255, 226, 160), emi=True); s.point(x + 1, y + 3, 20, WARM, .35)
    crate(s, 142, 140, 16, 16, seed=3); s.box(250, 146, 256, FL, C(50, 86, 70))
    fin(s, 'market', var, (.22, .22, .3), wetbase=.2)

def achebe(var=''):
    """Dr. Achebe's revival clinic (an old vet hospital): clean tile, a row of cryo pods with green lights, one desk lamp."""
    s = Scene(25)
    s.tiles(0, 0, W, 96, C(196, 206, 210), C(150, 162, 168), 10, 8, 3, .04); s.rect(0, 96, W, FL, C(120, 146, 160), noise(10, .08, 2)); s.rect(0, 94, W, 97, C(70, 90, 100)); s.rect(0, 0, W, 6, C(60, 66, 72))
    s.tiles(0, FL, W, H, C(150, 156, 160), C(110, 116, 120), 16, 8, 5, .04); s.mul(0, FL, W, FL + 1, .5)
    for i, x in enumerate(range(12, 200, 52)):                         # cryo pods, upright, frosted glass
        s.box(x, 50, x + 40, FL, C(60, 68, 78)); s.rect(x + 4, 56, x + 36, 132, C(20, 40, 50)); s.rect(x + 5, 57, x + 35, 131, C(110, 190, 210) * .35, emi=True)
        s.disc(x + 20, 76, 7, C(140, 190, 200) * .5, emi=True, ry=8); s.rect(x + 12, 84, x + 28, 128, C(130, 180, 195) * .45, emi=True)
        for k in range(5): s.emi[60 + int(s.rng.integers(0, 68)), x + 6 + int(s.rng.integers(0, 28))] = C(230, 250, 255)
        s.rect(x + 4, 136, x + 36, 148, C(30, 34, 40)); s.rect(x + 8, 140, x + 12, 144, C(60, 255, 120), emi=True); s.rect(x + 16, 141, x + 32, 143, C(60, 200, 120) * .7, emi=True)
        s.text(str(i + 1) if str(i + 1) in F3 else "0", x + 17, 44, C(60, 80, 90), F3); s.rect(x + 14, 30, x + 26, 50, C(80, 88, 98)); s.rect(x + 18, 6, x + 22, 30, C(90, 98, 108))
        s.point(x + 20, 96, 30, (.4, .9, 1.0), .5)
    s.box(236, 116, 312, 122, C(200, 204, 206)); s.box(240, 122, 262, FL, C(170, 176, 180)); s.box(288, 122, 310, FL, C(170, 176, 180))
    s.box(250, 92, 280, 114, C(40, 44, 50)); s.rect(253, 95, 277, 111, C(60, 140, 200) * .6, emi=True); s.rect(264, 114, 268, 116, C(40, 44, 50))
    s.rect(300, 98, 302, 116, C(150, 154, 160)); s.rect(292, 94, 306, 99, C(90, 150, 130)); s.rect(294, 99, 304, 100, C(255, 240, 200), emi=True); s.point(299, 102, 22, WARM, 1.4, cone='down')
    s.box(236, 34, 312, 70, C(210, 214, 212)); s.rect(274, 34, 275, 70, C(150, 154, 152)); s.rect(248, 46, 262, 50, C(190, 60, 56)); s.rect(253, 41, 257, 55, C(190, 60, 56))
    for x in (60, 164, 268): s.rect(x - 14, 6, x + 14, 9, C(236, 244, 255), emi=True); s.point(x, 10, 80, (.85, .92, 1.0), .6, cone='down')
    fin(s, 'achebe', var, (.3, .34, .4), wetbase=.16)

SCENES = dict(bay=bay, alley=alley, street=street, roof=roof, kess=kess, pumphouse=pumphouse, terminal=terminal, market=market, achebe=achebe)
if __name__ == '__main__':
    for nm in sys.argv[1:]:
        n, _, v = nm.partition('_'); SCENES[n](v); print(nm)
