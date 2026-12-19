"""One pose-driven rig for the whole cast. A character is a SPEC (build, clothes, head); a move is a list of POSES (joint angles)
plus an optional weapon. Any character can play any move set: unarmed, pistol, rifle, shotgun, sword, throw."""
import numpy as np, math
from PIL import Image
import rig2
import os
G = int(os.environ.get("GZ_G", "2"))
rig2.W = rig2.H = 96 * G; rig2.S = 8 // G
import dec2, crew
N = 96 * G
from rig2 import Sprite, render, MATS, MID, OUT, hexc

def J(p, ang, L):
    a = math.radians(ang); return (p[0] + L * math.sin(a), p[1] + L * math.cos(a))
def rot(pts, o, ang, k=1.0):
    a = math.radians(-ang); c, s_ = math.cos(a), math.sin(a)
    return [(o[0] + (x * c - y * s_) * k, o[1] + (x * s_ + y * c) * k) for x, y in pts]

SPECS = {
 'dec':     dict(legshape=.45, h=77, kx=1.07, kr=1.07, top='tank', tank=True, sleeves=False, pants='pants', skin='skin', tattoos=True, head='dec'),
 'keys_home': dict(legx=1.12, legshape=1.1, legw=.8, thighf=.1, h=61, kx=.62, kr=.56, top='hoodie', style='hoodie', sleeves=True, pants='black', legs='skin_pale', belt='hoodie', skin='skin_pale', boots='black', bs=.9, fem=1.5, pose0=dict(nua=-10, nfa=8, fua=14, ffa=2), extras=('shorts',), head_dx=1, head='keys_up'),
 'keys':    dict(legx=1.12, legshape=1.1, legw=.8, thighf=.1, h=61, kx=.60, kr=.56, top='suit', sleeves=True, pants='suit', skin='skin_pale', boots='black', bs=.9, fem=1.7, belt='suit', pose0=dict(nua=-14, nfa=6, fua=16, ffa=0), extras=('deck', 'suitlines'), head_dx=1),
 'rina':    dict(h=62, kx=.48, kr=.52, top='navy', sleeves=None, pants='pants', skin='skin', vest='ratvest', style='tee', fem=0, extras=('crutch', 'stump')),
 'mateo':   dict(h=69, kx=.60, kr=.60, top='tanj', style='jacket', sleeves=True, pants='black', skin='skin_tan', vest='vest', extras=('slung',)),
 'rooster': dict(h=67, kx=.68, kr=.66, top='leather', style='jacket', sleeves=True, pants='denim', skin='skin', open_shirt='tank', belly=2.6),
 'nico':    dict(h=66, kx=.52, kr=.52, top='navy', style='tee', sleeves=None, pants='black', skin='skin_brown', extras=('stetho', 'bag')),
}
STAND = dict(lean=0, crouch=0, nth=-4, nsh=-2, fth=4, fsh=2, nua=-2, nfa=15, fua=6, ffa=8, far_front=False, dx=0, head=(0, 0), nfoot=0, ffoot=0, cr=0)
INKT = {t: 1 for t in ('nua', 'nfa', 'fua', 'ffa')}
FOLD = {
 'th': ["..-..", ".-...", "-...+", "....+", "...+.", ".....", "-....", ".-...", "..-..", "....+", ".--..", "--.+."],
 'sh': ["--...", ".-..+", "....+", ".....", "...+.", ".....", "-....", ".....", "..-..", ".-..+", "--...", ".--.+"],
 'ua': ["....+", "-...+", ".-...", ".....", "..-..", ".....", "-....", ".--.."],
 'fa': [".-...", "-....", "....+", "....+", ".....", "..-..", ".-...", "--..."],
}
MUSC = {
 'ua': ["...++", "...++", "-..++", "-...+", ".-...", "..-..", "-....", "....."],
 'fa': ["...+.", "-..+.", "-..+.", ".-...", ".....", ".....", ".....", "....."],
}
DETAIL = {   # (x, y, tone nudge) in torso space, hand-placed per character
 'dec': [(40, 30, -1), (41, 31, -1), (58, 31, -1), (59, 32, -1), (45, 34, +1), (54, 33, +1), (47, 36, +1), (51, 36, +1)],
 'keys': [(46, 33, +1), (47, 34, +1), (56, 33, +1), (57, 34, +1), (48, 44, -1), (49, 45, -1), (55, 45, -1), (56, 44, -1), (44, 47, -1), (58, 47, -1), (50, 47, +1), (53, 47, +1)],
 'keys_home': [(44, 36, -1), (45, 37, -1), (46, 38, -1), (58, 36, -1), (57, 37, -1), (47, 41, +1), (55, 41, +1)],
 'mateo': [(43, 33, +1), (44, 33, +1), (57, 33, +1), (58, 33, +1), (43, 34, -1), (58, 34, -1), (42, 39, -1), (43, 39, -1), (44, 39, -1), (56, 39, -1), (57, 39, -1), (58, 39, -1),
           (43, 45, +1), (44, 45, +1), (50, 45, +1), (56, 45, +1), (45, 46, -1), (51, 46, -1), (57, 46, -1)],
 'rooster': [(52, 37, -1), (53, 39, -1), (55, 42, -1), (57, 44, -1), (54, 46, +1), (56, 47, +1), (47, 33, +1), (48, 34, +1), (48, 36, -1), (48, 40, -1), (48, 44, -1)],
 'nico': [(55, 36, -1), (56, 36, -1), (57, 36, -1), (55, 39, -1), (57, 39, -1), (55, 37, +1), (48, 46, -1), (52, 47, -1), (44, 41, -1), (45, 42, -1)],
 'rina': [(46, 31, -1), (54, 31, -1), (48, 49, -1), (49, 50, -1), (50, 49, -1), (51, 50, +1), (43, 38, -1), (44, 39, -1)],
}
PIX = {      # (x, y, colour) in torso space
 'mateo': [(44, 35, 'c0c8d0'), (45, 35, '566646'), (58, 37, '1a1a22'), (59, 37, '1a1a22'), (59, 36, 'ff4040')],
 'nico': [(56, 37, 'c84a40'), (56, 38, 'c84a40'), (55, 38, 'c84a40'), (57, 38, 'c84a40')],
 'rooster': [(52, 51, 'd8dce0'), (53, 51, 'd8dce0'), (52, 52, '9aa0a8'), (53, 52, '9aa0a8'), (47, 38, 'b8b0a0'), (47, 42, 'b8b0a0'), (47, 46, 'b8b0a0')],
 'keys': [(52, 31, 'c8d0d8'), (52, 32, '8a90a0')],
 'dec': [(46, 30, 'd0d6e0'), (47, 31, 'd0d6e0'), (55, 30, 'd0d6e0'), (54, 31, 'd0d6e0')],
}
TAT = {  # American-traditional sleeve, drawn along each limb: rows run shoulder->wrist, 5 columns across. I ink, R red, G green
 'nua': ["..I..", ".IRI.", "IRRRI", ".IRI.", "G.I.G", ".....", "I...I", ".I.I.", "..I..", ".....", ".I...", "....."],
 'nfa': [".....", "I.I.I", ".....", "..I..", ".III.", "..I..", "..I..", ".....", ".R...", "...I.", ".....", "....."],
 'fua': [".....", ".I.I.", "..R..", ".I.I.", ".....", "..I..", ".....", "...G.", ".....", "I....", ".....", "....."],
 'ffa': [".....", "..I..", ".....", ".I.I.", ".....", "...R.", ".....", "I....", ".....", ".....", ".....", "....."],
}

def frame(who, pose=None, breath=0, weapon=None, wounded=False):
    sp_ = dict(boots='boot', sleeve_mat=None, open_shirt=None, vest=None, belly=0.0, extras=(), head_dx=0, fem=0.0, bs=1.0, tank=False, tattoos=False, head=None)
    sp_.update(SPECS[who]); c = sp_
    p = dict(STAND); p.update(c.get('pose0') or {}) if not pose or not any(k in pose for k in ('nua', 'fua')) else None; p.update(pose or {})
    kx, ky, kr = c['kx'] * G, c['h'] / 72.0 * G, c['kr'] * G; kb = (kr + ky) / 2 * c['bs']
    skin, top, pants, ex, fem, belly = c['skin'], c['top'], c['pants'], c['extras'], c['fem'], c['belly']
    if wounded: ex = tuple(ex) + ('wounded',)
    arm = (c['sleeve_mat'] or top) if c['sleeves'] else skin
    legs = c.get('legs') or pants; hand_mat = 'steel' if 'chromeskin' in ex else skin; style = c.get('style')
    upper = (c['sleeve_mat'] or top) if (c['sleeves'] or c['sleeves'] is None) else skin
    lean, cr, dx = p['lean'], p['crouch'], p['dx']
    Q = lambda q: (48 * G + (q[0] - 48) * kx, 90.5 * G + (q[1] - 90.5) * ky)
    # skeleton in screen space
    hipy = 57 + cr
    nh, fh = Q((44.0 + dx, hipy)), Q((54.2 + dx, hipy))
    legx = c.get('legx', 1.0); Lt, Ls = 14.5 * ky * legx, 12.5 * ky * legx
    nk, fk = J(nh, p['nth'], Lt), J(fh, p['fth'], Lt)
    na, fa = J(nk, p['nsh'], Ls), J(fk, p['fsh'], Ls)
    stump = 'stump' in ex
    soles = [fa[1] + 6.5 * kb * (1 if abs(p['ffoot']) < 30 else .4)] + ([] if stump else [na[1] + 6.5 * kb * (1 if abs(p['nfoot']) < 30 else .4)])
    gy = 90.5 * G - max(soles)
    S = lambda pt: (pt[0], pt[1] + gy)
    def M(x, y):
        k = max(0.0, (52 - y) / 22.0); a, b = Q((x + dx + lean * k / max(kx / G, .6), y + cr - (breath * G / ky if y < 47 else 0))); return (a, b + gy)
    P_ = lambda pts: rig2.poly(pts); mp = lambda pts: rig2.poly([M(*q) for q in pts])
    sp = Sprite(); segs = {}
    def limb(a, b, r0, r1, mat, R, pid=None, tag=None, ts=0):
        q = sp.add(rig2.cap(a, b, r0 * kr, r1 * kr), mat, R * kr, pid=pid, tone_shift=ts)
        if tag: segs.setdefault(q, []).append((a, b, (r0 + r1) / 2 * kr, tag))
        return q
    def boot(ank, sh_ang, foot_ang, pid):
        bare = 'skirt' in ex or 'shorts' in ex
        sp.add(P_(rot([(-5.2, -4.4), (5.0, -4.4), (5.6, -.2), (-5.8, -.2)], ank, sh_ang * .6, kb)), pants if not bare else c['boots'], 2.4, pid=None if bare else pid)
        sp.add(P_(rot([(-5, -1.4), (4.4, -1.4), (5.4, 1.4), (10.8, 3.2), (11.4, 6.5), (-5.6, 6.5), (-5.6, 1)], ank, foot_ang, kb)), c['boots'], 2.8)
        if bare: sp.add(P_(rot([(-4.6, -9 if 'skirt' in ex else -6), (4.6, -9 if 'skirt' in ex else -6), (5.2, -1), (-5.2, -1)], ank, sh_ang, kb)), c['boots'] if 'skirt' in ex else 'tank', 2.4)
    nsho = M(38.2 + fem * 1.5, 36.5); fsho = M(59.0 - fem * 1.0, 34.5)
    La, Lf, Lh = 9.4 * ky, 9.8 * ky, 4.2 * ky
    ne = J(nsho, p['nua'], La); nw = J(ne, p['nfa'], Lf); nf = J(nw, p['nfa'], Lh)
    fe = J(fsho, p['fua'], La + 1); fw = J(fe, p['ffa'], Lf); ff = J(fw, p['ffa'], Lh)
    hands = {'near': (nf, p['nfa']), 'far': (ff, p['ffa'])}
    FAh = [None]
    def far_arm(up, lo):
        fts = 0 if p['far_front'] else -1
        if up: FAh[0] = limb(fsho, fe, 4.4, 3.9, arm, 4.2, tag='fua', ts=fts)
        if lo:
            limb(fe, fw, 3.8, 3.0, arm, 3.6, pid=FAh[0], tag='ffa', ts=fts); sp.add(rig2.ell(ff[0], ff[1], 3.3 * kr, 3.9 * kr), hand_mat, 3.0 * kr, pid=FAh[0], tone_shift=fts)
    def draw_weapon(layer):
        if not weapon or weapon.get('layer', 'front') != layer: return
        w = weapon['kind']; kw = (ky / G + 1) / 2 * G
        if w in ('rifle', 'shotgun'):
            st = M(*weapon.get('stock', (49, 39))); d = math.atan2(ff[0] - st[0], ff[1] - st[1]); ang = math.degrees(d)
            Lw = (38 if w == 'rifle' else 34) * kw; mz = J(st, ang, Lw)
            sp.add(rig2.cap(J(st, ang, -5 * kw), J(st, ang, 7 * kw), 2.4 * kw, 1.8 * kw), 'wood' if w == 'shotgun' else 'gun', 1.8)
            sp.add(rig2.cap(J(st, ang, 6 * kw), J(st, ang, Lw * .62), 2.4 * kw, 2.0 * kw), 'gun', 1.8)
            sp.add(rig2.cap(J(st, ang, Lw * .6), mz, 1.3 * kw, 1.3 * kw), 'gun', 1.2)
            if w == 'rifle':
                mg = J(st, ang, Lw * .42); sp.add(rig2.cap(mg, J(mg, ang - 80, 5 * kw), 1.4 * kw, 1.2 * kw), 'gun', 1.2)
                sc = J(J(st, ang, Lw * .3), ang + 90, 2.6 * kw); sp.add(rig2.cap(sc, J(sc, ang, 7 * kw), 1.1 * kw, 1.1 * kw), 'gun', 1.0)
            else:
                pm = J(st, ang, Lw * (.5 + weapon.get('pump', 0) * -.12)); sp.add(rig2.cap(pm, J(pm, ang, 6 * kw), 1.9 * kw, 1.9 * kw), 'wood', 1.6)
            sp.add(rig2.ell(ff[0], ff[1] + 1.2 * kr, 2.8 * kr, 2.6 * kr), skin if 'chromeskin' not in ex else 'steel', 2.4 * kr)
            weapon['_muzzle'] = (mz, ang)
        else:
            hp, ha = hands[weapon.get('hand', 'far')]; ang = ha + weapon.get('off', 0)
            if w == 'pistol':
                g0 = J(hp, ang, -1 * kw); mz = J(hp, ang, 8.5 * kw)
                sp.add(rig2.cap(g0, mz, 2.1 * kw, 1.9 * kw), 'gun', 1.7); sp.add(rig2.cap(g0, J(g0, ang - 95, 3.6 * kw), 1.5 * kw, 1.4 * kw), 'gun', 1.3)
                weapon['_muzzle'] = (mz, ang)
            elif w == 'sword':
                sp.add(rig2.cap(J(hp, ang, -3.5 * kw), J(hp, ang, 2 * kw), 1.3 * kw, 1.3 * kw), 'wood', 1.2)
                g = J(hp, ang, 2.4 * kw); sp.add(rig2.cap(J(g, ang + 90, 3 * kw), J(g, ang - 90, 3 * kw), 1.0 * kw, 1.0 * kw), 'gun', 1.0)
                sp.add(rig2.cap(g, J(g, ang, 22 * kw), 1.5 * kw, .7 * kw), 'blade', 1.3)
                weapon['_tip'] = (J(g, ang, 22 * kw), g)
            elif w == 'rock':
                sp.add(rig2.ell(*J(hp, ang, 3.5 * kw), 2.4 * kw, 2.4 * kw), 'gun', 2.0)
            elif w == 'fly':                                      # the thrown thing, just out of the hand
                d_ = weapon.get('d', 10) * kw; sp.add(rig2.ell(ff[0] + d_, ff[1] - d_ * .2 + (d_ / (30 * kw)) ** 2 * 5 * kw, 2.4 * kw, 2.4 * kw), 'gun', 2.0)
    # ---- back to front
    if 'slung' in ex and not weapon:
        sp.add(rig2.cap(M(33, 60), M(60, 22), 1.3, 1.1), 'black', 1.2); sp.add(rig2.cap(M(33, 60), M(38, 53), 2.2, 1.8), 'black', 1.6)
    if 'crutch' in ex and not weapon:
        sp.add(rig2.cap(M(66, 44), (M(69 + p['cr'], 44)[0], 90 * G), 1.0 * G, 1.0 * G), 'steel', 1.0)
    draw_weapon('back')
    far_arm(p['far_front'] != 'all', not p['far_front'])
    lw = c.get('legw', 1.0); tf = (1 + fem * c.get('thighf', .16)) * lw
    fl_ts = -1 if abs(p['fth']) < 40 else 0
    ls = c.get('legshape', 1.0)                                  # 0 = straight tubes (baggy), 1 = shaped: tapered thigh, calf, slim ankle
    def calf(k_, a_, pid, ts=0):
        dx_, dy_ = a_[0] - k_[0], a_[1] - k_[1]; n_ = max((dx_ * dx_ + dy_ * dy_) ** .5, 1e-6); bx, by = -dy_ / n_, dx_ / n_
        if by < -.5: bx, by = -bx, -by
        o = 1.1 * ls * kr; P1 = (k_[0] + dx_ * .16 + bx * o, k_[1] + dy_ * .16 + by * o); P2 = (k_[0] + dx_ * .5 + bx * o * .8, k_[1] + dy_ * .5 + by * o * .8)
        if ls > .2: sp.add(rig2.cap(P1, P2, (4.6 + .25 * ls) * kr * lw, 4.0 * kr * lw), legs, 4.4 * kr, pid=pid, tone_shift=ts)
    kn = (5.2 - .75 * ls) * lw; an = kn - .95 * ls * lw
    FLg = limb(fh, fk, (6.2 + .2 * ls) * tf, kn - .2, legs, 5.2, tag='fth', ts=fl_ts); limb(fk, fa, kn - .3, an - .1, legs, 4.4, pid=FLg, tag='fsh', ts=fl_ts); calf(fk, fa, FLg, fl_ts); boot(fa, p['fsh'], p['ffoot'], FLg)
    NLg = limb(nh, nk, (6.4 + .2 * ls) * tf, kn, legs, 5.4, tag='nth')
    if stump: sp.add(rig2.cap(nk, J(nk, p['nsh'], 3 * ky), 5.0 * kr, 4.2 * kr), legs, 3.0 * kr, pid=NLg)
    else: limb(nk, na, kn - .1, an, legs, 4.5, pid=NLg, tag='nsh'); calf(nk, na, NLg); boot(na, p['nsh'], p['nfoot'], NLg)
    w_in, h_out = fem * 3.4, fem * 2.6
    sp.add(mp([(39.4 - h_out, 49.5), (59.4 + h_out, 49.5), (60.8 + h_out, 56), (57.0, 60.5), (49.4, 58.0), (44, 60.5), (37.6 - h_out, 57)]), pants, 6.0 * kr)
    tpts = [(44.4, 30.2), (40.4 + fem, 31), (37.4 + fem * 1.5, 34), (37.2 + fem * 1.5, 40), (38.6 + w_in, 46), (39.6 - h_out * .3, 51.5),
            (59.2 + h_out * .3, 51.5), (60.6 + belly - w_in, 46), (62.0 + belly * .5 - fem, 40.5), (61.4 - fem, 35.5), (58.6 - fem, 31.2), (54, 30.4)]
    torso = mp(tpts)
    T = sp.add(torso, skin if c['tank'] else top, 7.0 * kr)
    if c['tank']:
        tank = mp([(39.6, 30), (44.4, 30), (45.6, 33.4), (48.8, 35.2), (52.2, 35.0), (54.4, 33), (54.8, 30), (59.0, 30.6), (60.6, 35.6), (62.6, 41), (61.6, 47), (60.4, 52), (38.4, 52), (37.4, 47), (36.6, 42), (39.0, 37.4)])
        sp.repaint(tank, 'tank')
    if fem:
        b0 = M(55.5, 38.6); sp.add(rig2.ell(b0[0], b0[1], 5.2 * kr * fem + 1.2, 4.2 * kr * fem + 1.0) & (torso | rig2.ell(b0[0] + 1.5, b0[1], 4.4 * kr, 3.6 * kr)), top, 3.4 * kr, pid=T)
        sp.shift(mp([(50, 41.6), (62, 41), (62, 43), (50, 43.6)]), -1)
        sp.shift(rig2.ell(b0[0] + .5, b0[1] - 1, 2.6 * kr * fem, 1.8 * kr * fem), +1)
        sp.shift(mp([(56, 52), (64, 52), (64, 58), (58, 58)]), +1)
    if belly:
        b0 = M(55 + belly * .4, 45.5); b1 = M(56 + belly * .5, 46)
        sp.add(rig2.ell(b0[0], b0[1], 7.5 * kr, 6.5 * kr) & torso | rig2.ell(b1[0], b1[1], 6.5 * kr, 5.5 * kr), c['open_shirt'] or top, 5.0 * kr, pid=T)
    if c['open_shirt']:
        sp.repaint(mp([(49, 30), (55.5, 30), (58 + belly, 40), (58.5 + belly, 51.5), (50.5, 51.5), (50, 40)]), c['open_shirt'])
        sp.shift(mp([(49, 30), (50.6, 30), (51.6, 40), (52, 51.5), (50.4, 51.5), (50, 40)]), -1)
    if c['vest']:
        vm = mp([(40.5, 32.5), (58.8, 32.5), (61.4, 40), (60.8, 48.5), (38.8, 48.5), (37.6, 40)]); sp.repaint(vm, c['vest'])
        sp.shift(mp([(40, 43), (61, 43), (61, 44), (40, 44)]) & vm, -1)
        for px in (42.5, 49, 55.5): sp.shift(mp([(px, 44.5), (px + 4.6, 44.5), (px + 4.6, 48), (px, 48)]) & vm, +1)
    sp.shift(mp([(36, 39), (42.4, 40), (43.4, 52), (37, 52)]) & (sp.pid == T), -1)
    sp.add(mp([(39.5 - h_out * .3, 49.8), (59.4 + belly * .6 + h_out * .3, 49.8), (59.9 + belly * .6 + h_out * .3, 52.6), (39.2 - h_out * .3, 52.6)]), c.get('belt', 'belt'), 1.6)
    if 'skirt' in ex: sp.add(mp([(41, 50), (58, 50), (64.5, 64), (33.5, 64)]), c.get('skirt_mat', 'charcoal'), 3.0 * kr)
    if style == 'hoodie': sp.add(mp([(39.5, 27.5), (46, 25.5), (50, 28), (50.5, 33.5), (40.5, 34.5)]), top, 3.0 * kr)
    sp.add(mp([(45.6, 26), (53.6, 27), (54.2, 31.4), (44.6, 31.4)]), skin, 4.0 * kr, pid=T)
    if 'bag' in ex:
        sp.add(mp([(41, 31), (43, 31), (60, 50), (58, 51)]), 'black', 1.0); sp.add(mp([(55, 50), (66, 50), (67, 61), (56, 61)]), 'bag', 2.6)
    if 'deck' in ex: sp.add(mp([(58, 56), (64.5, 56), (65, 62), (58.4, 62)]), 'steel', 1.4)
    if 'apron' in ex:
        sp.repaint(mp([(45, 33), (58, 33), (62 + belly, 46), (62 + belly, 66), (42, 66), (43, 46)]) & (sp.mat >= 0), 'apron')
    if 'cane' in ex and not weapon:
        sp.add(rig2.cap((nf[0] + 1, nf[1] - 2), (nf[0] + 2, 90 * G), 1.0 * G, 1.0 * G), 'wood', 1.0)
    draw_weapon('mid')
    if p['far_front']: far_arm(p['far_front'] == 'all', True)
    draw_weapon('front')
    NA = limb(nsho, ne, 5.0, 4.4, upper if c['sleeves'] is not None else upper, 4.6, tag='nua'); limb(ne, nw, 4.6, 3.3, arm, 4.0, pid=NA, tag='nfa')
    sp.add(rig2.ell(nf[0], nf[1], 3.8 * kr, 4.4 * kr), 'steel' if 'chromehand' in ex else hand_mat, 3.2 * kr, pid=NA)
    sp.add(rig2.ell(nsho[0] + .6 * kx, nsho[1] - 1.1 * ky, (5.8 - fem * 1.2) * kr, (5.6 - fem) * kr), upper, 5.0 * kr, pid=NA)
    if c['sleeves'] is None:                                    # short sleeves: lower half of the upper arm is bare
        for (a_, b_, pid_) in ((nsho, ne, NA), (fsho, fe, FAh[0])):
            mid = ((a_[0] + b_[0]) / 2, (a_[1] + b_[1]) / 2)
            if pid_ is not None: sp.repaint(rig2.cap(mid, b_, 6 * kr, 6 * kr) & (sp.pid == pid_), skin)
    if style == 'armor':
        sp.add(rig2.ell(nsho[0] + .4 * kx, nsho[1] - 2.0 * ky, 6.6 * kr, 4.6 * kr), 'charcoal', 3.0 * kr)
        for kp in ((nk, p['nth']), (fk, p['fth'])): sp.add(rig2.ell(kp[0][0] + 1.0 * kr, kp[0][1] + gy * 0, 3.6 * kr, 4.2 * kr), 'charcoal', 2.4 * kr)
    draw_weapon('top')
    if 'wounded' in ex:                                          # field dressing on the near upper arm
        B0 = (nsho[0] + (ne[0] - nsho[0]) * .52, nsho[1] + (ne[1] - nsho[1]) * .52); B1 = (nsho[0] + (ne[0] - nsho[0]) * .74, nsho[1] + (ne[1] - nsho[1]) * .74)
        WB = sp.add(rig2.cap(B0, B1, 4.9 * kr, 4.6 * kr), 'bone', 2.0 * kr)
    if 'crutch' in ex:                                            # the near crutch stays tucked under the arm even when she aims
        sp.add(rig2.cap(M(36, 46), (M(31 + p['cr'], 46)[0], 90 * G), 1.0 * G, 1.0 * G), 'steel', 1.0); sp.add(rig2.cap(M(35, 44), M(40, 47), 1.4, 1.4), 'steel', 1.2)
    mat, tone, pid, nx = sp.down()
    img = render(mat, tone, pid, nx)
    # ---- details
    def qi(x, y):
        a, b = M(x + .5, y + .5); return int(a), int(b)
    def T_(x, y, dt):
        x0, y0 = qi(x, y)
        for yy_ in range(y0 - G // 2, y0 - G // 2 + G):
            for xx_ in range(x0 - G // 2, x0 - G // 2 + G):
                if 0 <= xx_ < N and 0 <= yy_ < N and mat[yy_, xx_] >= 0 and img[yy_, xx_, 3]: img[yy_, xx_, :3] = MATS[MID[mat[yy_, xx_]]][int(np.clip(tone[yy_, xx_] + dt, 0, 4))]
    def PX(x, y, col):
        x0, y0 = qi(x, y)
        for yy_ in range(y0 - G // 2, y0 - G // 2 + G):
            for xx_ in range(x0 - G // 2, x0 - G // 2 + G):
                if 0 <= xx_ < N and 0 <= yy_ < N: img[yy_, xx_, :3] = col; img[yy_, xx_, 3] = 255
    if who == 'dec':
        for q in [(44, 40), (45, 41), (46, 41), (47, 41), (48, 41), (49, 41), (50, 41), (51, 40), (53, 40), (54, 41), (55, 41), (56, 41), (57, 41), (58, 41), (59, 40), (52, 36), (52, 37), (52, 38),
                  (57, 43), (56, 44), (55, 45), (59, 45), (58, 46), (57, 47), (56, 48), (48, 44), (49, 45), (50, 46), (45, 49), (46, 48), (50, 49), (54, 49), (55, 48), (59, 49), (52, 53), (52, 55), (52, 57)]: T_(*q, -1)
        for q in [(58, 43), (57, 44), (60, 45), (59, 46), (49, 44), (50, 45), (55, 37), (56, 37), (57, 38), (58, 38)]: T_(*q, +1)
    else:
        for q in [(52, 53), (52, 55), (52, 57)]: T_(*q, -1)
    if c.get('belt', 'belt') == 'belt': PX(53, 51, hexc('9db6c2')); PX(52, 51, hexc('4f6474'))
    for (dx_, dy_, dt_) in DETAIL.get(who, ()): T_(dx_, dy_, dt_)
    for (dx_, dy_, col_) in PIX.get(who, ()): PX(dx_, dy_, hexc(col_))
    if style in ('jacket', 'suitcoat'):
        for q in [(45, 31), (46, 31), (47, 32), (48, 33), (55, 31), (56, 32), (57, 33)]: T_(*q, +1)            # collar
        for q in [(41, 49), (43, 49), (45, 49), (47, 49), (55, 49), (57, 49), (59, 49)]: T_(*q, -1)             # hem
        for q in [(44, 44), (45, 44), (46, 44), (47, 44), (57, 44), (58, 44), (59, 44)]: T_(*q, -1)             # pocket welts
        if not c['open_shirt']:
            for yy_ in range(32, 49): T_(53, yy_, -1)
            for yy_ in range(33, 49, 3): T_(54, yy_, +1)
    if style == 'tee':
        for q in [(46, 31), (47, 32), (48, 32), (49, 33), (50, 33), (51, 33), (52, 32), (53, 32), (54, 31)]: T_(*q, -1)
        for q in [(42, 47), (44, 48), (47, 48), (50, 47), (55, 48), (58, 47)]: T_(*q, -1)
    if style == 'hoodie':
        for q in [(44, 43), (45, 43), (46, 43), (47, 43), (48, 43), (49, 43), (50, 43), (51, 43), (52, 43), (53, 43), (54, 43), (55, 43), (56, 43), (57, 43), (43, 44), (58, 44), (42, 45), (59, 45), (42, 46), (59, 46), (42, 47), (59, 47)]: T_(*q, -1)
        for q in [(41, 49), (43, 49), (45, 49), (47, 49), (49, 49), (51, 49), (53, 49), (55, 49), (57, 49), (59, 49), (41, 50), (44, 50), (47, 50), (50, 50), (53, 50), (56, 50), (59, 50)]: T_(*q, -1)
        for yy_ in range(32, 39): PX(50, yy_, hexc('c8c4dc')) if yy_ % 2 == 0 else None; PX(54, yy_, hexc('c8c4dc')) if yy_ % 2 else None
        if who.startswith('keys'):
            for q in [(55, 37), (56, 36), (57, 37), (56, 38), (55, 39), (57, 39)]: PX(*q, hexc('a86ae8'))
    if style == 'armor':
        for q in [(44, 36), (45, 36), (46, 36), (47, 36), (48, 36), (55, 36), (56, 36), (57, 36), (58, 36), (51, 33), (51, 35), (51, 37), (51, 39), (51, 41)]: T_(*q, -1)
        for q in [(44, 35), (45, 35), (46, 35), (56, 35), (57, 35)]: T_(*q, +1)
    if 'chromeskin' in ex:
        for q in [(44, 33), (45, 34), (46, 35), (58, 33), (57, 34), (56, 35), (51, 36), (51, 38), (51, 40), (51, 42), (51, 44), (45, 42), (46, 42), (56, 42), (57, 42), (47, 46), (55, 46)]: T_(*q, -1)
        for q in [(47, 28), (49, 28), (51, 29), (47, 30), (49, 30)]: PX(*q, hexc('2a2e38'))
    if 'bag' in ex:
        for q in [(60, 54), (61, 54), (62, 54), (61, 53), (61, 55)]: PX(*q, hexc('e8e4d8'))
    if 'deck' in ex:
        PX(60, 58, hexc('4fe0e8')); PX(62, 58, hexc('4fe0e8')); PX(61, 60, hexc('e85a9a'))
    if 'stetho' in ex:
        for q in [(46, 31), (46, 33), (47, 35), (48, 37), (55, 31), (55, 33), (54, 35), (53, 37), (51, 38), (50, 38), (52, 38)]: PX(*q, hexc('1a1a22'))
        PX(51, 40, hexc('b8c0c8'))
    if c['vest'] == 'ratvest':
        for q in [(55, 36), (56, 36), (55, 37), (56, 37)]: PX(*q, hexc('e8d8a0'))
    if 'suitlines' in ex:
        for yy_ in range(31, 44): PX(52, yy_, hexc('5a5680'))
        for xx_ in range(43, 58): PX(xx_, 50, hexc('5a5680'))
        PX(52, 50, hexc('c8d0d8')); PX(53, 50, hexc('c8d0d8'))
        for xx_ in range(46, 54): PX(xx_, 30, hexc('201e30'))
    if 'tie' in ex:
        for yy_ in range(31, 46): PX(53, yy_, hexc('962428'))
        PX(52, 32, hexc('962428')); PX(54, 32, hexc('962428'))
    if 'rosary' in ex:
        for q in [(47, 32), (46, 34), (46, 36), (47, 38), (49, 40), (51, 41), (53, 40)]: PX(*q, hexc('6a4026'))
        PX(51, 43, hexc('8e5c38')); PX(51, 44, hexc('8e5c38'))
    if 'skirt' in ex:
        ti, st_ = MID.index('tights'), MID.index('stripe')
        for y in range(N):
            for x in range(N):
                if not img[y, x, 3]: continue
                if mat[y, x] == ti and (x + y) % 3 == 0: img[y, x, :3] = MATS['skin_pale'][max(tone[y, x] - 1, 0)]
        for x_ in range(46, 54): PX(x_, 30, hexc('0c0a12'))
        PX(50, 31, hexc('b8c0c8'))
        for q in [(57, 44), (58, 45), (57, 46)]: PX(*q, hexc('a86ae8'))
    INK = [hexc(k) for k in ('191d32', '222a44', '2e3a56', '3a4a62', '48596e')]; RED = [hexc(k) for k in ('5c1a2c', '7c2030', 'a82c36', 'c8403c', 'dc5a48')]
    si = MID.index(skin); pi_ = MID.index(pants); st_i = MID.index('stripe')
    for y in range(N):
        for x in range(N):
            sg = segs.get(int(pid[y, x]))
            if not sg or not img[y, x, 3]: continue
            best = None
            for (a, b, r, tag) in sg:
                vx, vy = b[0] - a[0], b[1] - a[1]; L2 = vx * vx + vy * vy + 1e-6
                t = max(0, min(1, ((x + .5 - a[0]) * vx + (y + .5 - a[1]) * vy) / L2))
                d = math.hypot(x + .5 - a[0] - vx * t, y + .5 - a[1] - vy * t)
                u = ((x + .5 - a[0]) * vy - (y + .5 - a[1]) * vx) / math.sqrt(L2) / r
                if best is None or d < best[0]: best = (d, t, u, tag, math.sqrt(L2))
            d, t, u, tag, L = best
            mname = MID[mat[y, x]]
            if tag:
                key = tag[1:]; ui = int(np.clip((u + 1) * 2.5, 0, 4))
                is_skin = mname.startswith('skin')
                gmap = (MUSC if is_skin else FOLD).get(key)
                if gmap and mname not in ('steel', 'stripe') and not (is_skin and key in ('th', 'sh')):
                    chf = gmap[min(int(t * len(gmap)), len(gmap) - 1)][ui]
                    if chf != '.':
                        img[y, x, :3] = MATS[mname][int(np.clip(tone[y, x] + (1 if chf == '+' else -1), 0, 4))]
            if 'suitlines' in ex and mname == 'suit' and tag and abs(u - .45) < .16 and tone[y, x] > 0:
                img[y, x, :3] = hexc('7a3fc0') if tag[1:] in ('th', 'sh') else hexc('4fe8f0')
            elif mat[y, x] == st_i and tag in INKT:
                if int(t * L / 1.6) % 2 == 0: img[y, x, :3] = hexc(['3a3550', '5a5478', '8a84a8', 'b8b2d0', 'dcd8ee'][tone[y, x]])
            elif c['tattoos'] and mat[y, x] == si and tag in TAT:
                g = TAT[tag]; ch = g[min(int(t * len(g)), len(g) - 1)][int(np.clip((u + 1) * 2.5, 0, 4))]
                if tag in ('nfa', 'ffa') and abs(u) < .2 and .16 < t < .9: img[y, x, :3] = hexc('d6eaee') if abs(t - .5) < .06 else hexc('7f97a6')
                elif ch == 'I': img[y, x, :3] = INK[tone[y, x]]
                elif ch == 'R': img[y, x, :3] = RED[tone[y, x]]
                elif ch == 'G': img[y, x, :3] = hexc(['1c3a34', '25503c', '327048', '458a54', '5ca462'][tone[y, x]])
            elif 'chromeskin' in ex and mname == 'steel' and (t < .07 or t > .93 or abs(t - .5) < .03):
                img[y, x, :3] = MATS['steel'][max(tone[y, x] - 2, 0)]
            elif tag in ('nfa', 'ffa') and mat[y, x] != si and c['sleeves'] is True:
                if .86 < t < .93: img[y, x, :3] = MATS[mname][max(tone[y, x] - 1, 0)]
                elif t < .1 and u > 0: img[y, x, :3] = MATS[mname][max(tone[y, x] - 1, 0)]
            elif tag in ('nua', 'fua') and mat[y, x] == si and abs(t - .55) < .05 and u < -.1:
                img[y, x, :3] = MATS[mname][max(tone[y, x] - 1, 0)]                              # bicep / tricep split on bare arms
            elif 'shorts' in ex and tag in ('nth', 'fth') and mat[y, x] == MID.index(legs):
                if t < .5: img[y, x, :3] = MATS[pants][max(tone[y, x] - (1 if t > .44 else 0), 0)]
            elif mat[y, x] == pi_ and who not in ('keys',) and 'suitlines' not in ex:
                dk = False
                if who == 'dec' and tag == 'nth' and abs(u) < .62 and (abs(t - .44) < .035 or abs(t - .86) < .035): dk = True
                if who == 'dec' and tag == 'nth' and .44 < t < .86 and abs(abs(u) - .62) < .1: dk = True
                if who != 'dec' and tag in ('nth', 'fth') and .12 < t < .3 and abs(u - .45) < .12: dk = True       # hip pocket
                if tag in ('nsh', 'fsh') and t > .72 and int(t * L) % 3 == 0 and u > -.3: dk = True
                if tag in ('nsh', 'fsh') and t < .12 and abs(u) < .5: dk = True
                if tag in ('nth', 'fth') and .9 < t and u > .2: img[y, x, :3] = MATS[pants][min(tone[y, x] + 1, 4)]  # knee catches light
                if dk: img[y, x, :3] = MATS[pants][max(tone[y, x] - 1, 0)]
    for bm in set((c['boots'],)):
        bi = MID.index(bm)
        for x in range(N):
            col = np.where((mat[:, x] == bi) & (img[:, x, 3] > 0))[0]
            if col.size and col.max() > 80 * G:
                yb = col.max(); img[yb - 1:yb + 1, x, :3] = MATS[bm][0]
                if col.size > 5: img[yb - 2, x, :3] = MATS[bm][max(tone[yb - 2, x] - 1, 0)]
    # hands: a knuckle line and a thumb
    for (hp, ha) in ((nf, p['nfa']), (ff, p['ffa'])):
        hx, hy = int(hp[0]), int(hp[1])
        for (ddx, ddy, dt) in ((2, 2, -1), (1, 3, -1), (0, 4, -1), (-1, 1, -1), (-2, -2, +1), (-1, -3, +1), (3, 0, -1)):
            xx_, yy_ = hx + ddx, hy + ddy
            if 0 <= xx_ < N and 0 <= yy_ < N and img[yy_, xx_, 3] and mat[yy_, xx_] == MID.index(hand_mat): img[yy_, xx_, :3] = MATS[hand_mat][int(np.clip(tone[yy_, xx_] + dt, 0, 4))]
    # muzzle flash / blade smear, drawn raw
    if weapon and weapon.get('flash') and '_muzzle' in weapon:
        (mx, my), ang = weapon['_muzzle']; n = weapon['flash']
        for r_ in range(1, int(5 * n * G) + 2):
            for sprd in (-28, 0, 28):
                q = J((mx, my), ang + sprd, r_ * (1 if sprd == 0 else .55)); xi, yi = int(q[0]), int(q[1])
                if 0 <= xi < N - 1 and 0 <= yi < N - 1: img[yi:yi + 2, xi:xi + 2] = (*hexc('fff4c0' if r_ < 3 * n * G else 'ffb040'), 255)
    if weapon and weapon.get('smear') and '_tip' in weapon:      # blade trail: a crescent behind the swing, drawn only on empty pixels
        tip, g = weapon['_tip']; a0 = math.degrees(math.atan2(tip[0] - g[0], tip[1] - g[1])); Lb = math.hypot(tip[0] - g[0], tip[1] - g[1]); sm_ = float(weapon['smear'])
        for da in np.arange(1.0, sm_, .8):
            f_ = da / sm_
            for rr in np.arange(Lb * (.45 + .5 * f_), Lb + .5, .6):
                q = J(g, a0 + da, rr); xi, yi = int(q[0]), int(q[1])
                if 0 <= xi < N and 0 <= yi < N and not img[yi, xi, 3]: img[yi, xi] = (*hexc('eef4f8' if f_ < .25 else 'a8bccc' if f_ < .55 else '5c6e88'), 255 if f_ < .55 else 200)
    if 'wounded' in ex:                                          # blood: soaked side, a drip, a spot on the dressing
        RED = [hexc('4a0a0e'), hexc('74101a'), hexc('a01a20'), hexc('c02a28')]
        def blot(cx_, cy_, r_, only=None, drip=0):
            for yy_ in range(int(cy_ - r_ - 1), int(cy_ + r_ + drip + 2)):
                for xx_ in range(int(cx_ - r_ - 1), int(cx_ + r_ + 2)):
                    if not (0 <= xx_ < N and 0 <= yy_ < N) or not img[yy_, xx_, 3] or mat[yy_, xx_] < 0: continue
                    if only is not None and pid[yy_, xx_] != only: continue
                    h_ = ((xx_ * 73856093) ^ (yy_ * 19349663)) % 100 / 100.0
                    d_ = math.hypot(xx_ - cx_, (yy_ - cy_) * .9)
                    if d_ < r_ * (.62 + .5 * h_) or (drip and abs(xx_ - cx_ - 1) < 1.2 and cy_ < yy_ < cy_ + r_ + drip * (.6 + .4 * h_)):
                        img[yy_, xx_, :3] = RED[int(np.clip(tone[yy_, xx_] - (1 if d_ > r_ * .5 else 0), 0, 3))]
        bx_, by_ = M(45.5, 43.5); blot(bx_, by_, 4.4 * kr, drip=5 * kr)
        blot((B0[0] + B1[0]) / 2 + .6 * kr, (B0[1] + B1[1]) / 2, 2.3 * kr, only=WB)
    # head: hand-pixelled at 2x (heads2.py), riding the chest
    import heads2
    grid, cmap = heads2.get(who, c)
    cx, cy = M(49.5 + lean * .25, 30.2)
    gx = int(round(cx)) - 8 * G + int(round((c['head_dx'] + p['head'][0]) * G)); gy_ = int(round(cy)) - (len(grid) - G) + int(round(p['head'][1] * G)) + (G if c['head'] == 'dec' else 0)
    for r_, row in enumerate(grid):
        for c_, ch in enumerate(row):
            if ch != '.' and 0 <= gy_ + r_ < N and 0 <= gx + c_ < N: img[gy_ + r_, gx + c_, :3] = cmap[ch]; img[gy_ + r_, gx + c_, 3] = 255
    return img

_ku = ["....KKKKKKKK....", "..KKHHHHHHHHKK..", ".KHHHggggggggHK.", ".KHHgGGGgGGGgHK.", ".KHHHggggggggHK.", ".KHHHHHHvvHHHHK.", ".KHHHHHhvVHhHHTK", ".KHHHHvSBBSTBBTK", ".KHHHvxSLeSTeLTK",
       ".KHHHHxSSSSSSTTK", ".KHHHHhxSSSSSSK.", ".KHHhHHxSSMMSK..", ".KHhKHHKxSSSK...", "..KK.KK.KccK....", "........KssK...."]
_kc = dict(crew.BASE); _kc.update(crew.skinmap('skin_pale')); _kc.update({k: hexc(v) for k, v in {'H': '0b0912', 'h': '26203a', 'g': '2e3040', 'G': '4fe8f0', 'v': '7a3fc0', 'V': 'a86ae8', 'e': '8a6ad8', 'L': '120c18', 'M': '3a1040', 'c': '0c0a12'}.items()})
KEYS_UP = (_ku, _kc)
# ------------------------------------------------------------------ the shared move sets
def walk(i, n=8):
    ph = 2 * math.pi * i / n; s_, c_ = math.sin(ph), math.cos(ph)
    nb = 46 * max(0, c_) ** 1.2; fb = 46 * max(0, -c_) ** 1.2
    return dict(lean=1.6, nth=24 * s_, nsh=24 * s_ - nb - 4, fth=-24 * s_, fsh=-24 * s_ - fb - 4, nua=-20 * s_, nfa=-20 * s_ + 26, fua=20 * s_ + 4, ffa=20 * s_ + 30, nfoot=-(nb * .5), ffoot=-(fb * .5), crouch=.6 * abs(s_))
SH = dict(fth=14, fsh=2, nth=-12, nsh=-18, crouch=1)            # shooting stance for the legs
def P(**k): d = dict(SH); d.update(k); return d
MOVES = {
 # unarmed
 'stand': [(dict(), None, 0), (dict(), None, 0), (dict(), None, 1), (dict(), None, 1)],
 'walk': [(walk(i), None, 0) for i in range(8)],
 'punch': [(dict(lean=-1.5, fua=-34, ffa=84, nua=30, nfa=150, far_front='all', fth=10, fsh=0, nth=-10, nsh=-16, crouch=1), None, 0),
           (dict(lean=3.5, fua=66, ffa=84, nua=24, nfa=150, far_front='all', fth=20, fsh=4, nth=-18, nsh=-30, crouch=1.5), None, 0),
           (dict(lean=4.5, fua=88, ffa=90, nua=22, nfa=150, far_front='all', fth=22, fsh=4, nth=-20, nsh=-32, crouch=1.5), None, 0),
           (dict(lean=2.5, fua=46, ffa=118, nua=28, nfa=150, far_front='all', fth=14, fsh=2, nth=-12, nsh=-20, crouch=1), None, 0)],
 'kick': [(dict(lean=-2, fth=66, fsh=-34, ffoot=-20, nth=-6, nsh=-10, nua=20, nfa=120, fua=-10, ffa=60, crouch=.5, dx=-3), None, 0),
          (dict(lean=-4.5, fth=80, fsh=58, ffoot=40, nth=-8, nsh=-12, nua=-24, nfa=40, fua=-30, ffa=20, dx=-5), None, 0),
          (dict(lean=-5, fth=84, fsh=76, ffoot=60, nth=-8, nsh=-12, nua=-30, nfa=30, fua=-34, ffa=10, dx=-6), None, 0),
          (dict(lean=-2, fth=50, fsh=-30, ffoot=-10, nth=-6, nsh=-10, nua=10, nfa=100, fua=-10, ffa=60, dx=-3), None, 0)],
 'block': [(dict(lean=1, crouch=2.5, nua=34, nfa=152, fua=44, ffa=156, far_front=True, nth=-12, nsh=-22, fth=14, fsh=-2, head=(0, 1)), None, 0)],
 'hit': [(dict(lean=-5, crouch=3, nth=14, nsh=-30, fth=28, fsh=-36, nua=-40, nfa=-10, fua=-30, ffa=10, head=(-1, 1)), None, 0)],
 # handgun: one hand out, the other tucked
 'pistol_aim': [(P(lean=1, fua=84, ffa=90, nua=24, nfa=128, far_front='all'), dict(kind='pistol', layer='front'), 0)],
 'pistol_shoot': [(P(lean=1, fua=84, ffa=90, nua=24, nfa=128, far_front='all'), dict(kind='pistol', layer='front', flash=1.0), 0),
                  (P(lean=-.5, fua=92, ffa=104, nua=24, nfa=128, far_front='all', head=(-1, 0)), dict(kind='pistol', layer='front', flash=.4), 0),
                  (P(lean=.5, fua=86, ffa=94, nua=24, nfa=128, far_front='all'), dict(kind='pistol', layer='front'), 0)],
 # long guns: stock in the shoulder, far hand on the fore-end
 'rifle_aim': [(P(lean=2, fua=58, ffa=96, nua=30, nfa=112, far_front='all', head=(1, 1)), dict(kind='rifle', layer='front'), 0)],
 'rifle_shoot': [(P(lean=2, fua=58, ffa=96, nua=30, nfa=112, far_front='all', head=(1, 1)), dict(kind='rifle', layer='front', flash=1.0), 0),
                 (P(lean=1, fua=58, ffa=100, nua=30, nfa=112, far_front='all', head=(0, 1), dx=-1), dict(kind='rifle', layer='front', flash=.4), 0),
                 (P(lean=2, fua=58, ffa=96, nua=30, nfa=112, far_front='all', head=(1, 1)), dict(kind='rifle', layer='front'), 0)],
 'shotgun_aim': [(P(lean=2, fua=54, ffa=96, nua=30, nfa=112, far_front='all', head=(1, 1)), dict(kind='shotgun', layer='front'), 0)],
 'shotgun_shoot': [(P(lean=2, fua=54, ffa=96, nua=30, nfa=112, far_front='all', head=(1, 1)), dict(kind='shotgun', layer='front', flash=1.5), 0),
                   (P(lean=-1.5, fua=60, ffa=110, nua=30, nfa=112, far_front='all', head=(-1, 0), dx=-2), dict(kind='shotgun', layer='front', flash=.5), 0),
                   (P(lean=1, fua=44, ffa=100, nua=30, nfa=112, far_front='all', head=(0, 1)), dict(kind='shotgun', layer='front', pump=1), 0),
                   (P(lean=2, fua=54, ffa=96, nua=30, nfa=112, far_front='all', head=(1, 1)), dict(kind='shotgun', layer='front'), 0)],
 # blade in the lead hand
 'sword_guard': [(P(lean=1, fua=40, ffa=118, nua=10, nfa=60, far_front='all'), dict(kind='sword', layer='front', off=40), 0)],
 'sword_slash': [(P(lean=-2, fua=150, ffa=200, nua=20, nfa=80, far_front='all'), dict(kind='sword', layer='front', off=10), 0),
                 (P(lean=3, fua=100, ffa=96, nua=0, nfa=40, far_front='all', dx=1), dict(kind='sword', layer='front', off=-6), 0),
                 (P(lean=5, fua=46, ffa=40, nua=-20, nfa=20, far_front='all', dx=2, crouch=2.5), dict(kind='sword', layer='front', off=-10), 0),
                 (P(lean=2, fua=44, ffa=100, nua=6, nfa=50, far_front='all'), dict(kind='sword', layer='front', off=30), 0)],
 # throwing
 'throw': [(P(lean=-3, fua=-150, ffa=-100, nua=60, nfa=80, far_front='all', head=(-1, 0)), dict(kind='rock', layer='front'), 0),
           (P(lean=1, fua=150, ffa=120, nua=30, nfa=60, far_front='all'), dict(kind='rock', layer='front'), 0),
           (P(lean=5, fua=84, ffa=70, nua=-10, nfa=30, far_front='all', dx=2, crouch=2), None, 0),
           (P(lean=3, fua=40, ffa=30, nua=-20, nfa=20, far_front='all', dx=1, crouch=1.5), None, 0)],
}
# ------------------------------------------------------------------ smoothing: in-betweens with timing
KEYS_ = MOVES
ANG = ('nua', 'nfa', 'fua', 'ffa', 'nth', 'nsh', 'fth', 'fsh')
def _full(p):
    d = dict(STAND); d.update(p); return d
def _lerp(a, b, t):
    a, b = _full(a), _full(b); o = {}
    for k in set(a) | set(b):
        x, y = a.get(k, STAND.get(k, 0)), b.get(k, STAND.get(k, 0))
        if k == 'head': o[k] = (x[0] + (y[0] - x[0]) * t, x[1] + (y[1] - x[1]) * t)
        elif isinstance(x, (int, float)) and isinstance(y, (int, float)) and not isinstance(x, bool) and not isinstance(y, bool):
            d = y - x
            if k in ANG: d = (d + 180) % 360 - 180
            o[k] = x + d * t
        else: o[k] = x if t < .5 else y
    return o
def _wl(a, b, t):
    """weapon for an in-between: nearest key's weapon, no flash; blade angle eased"""
    w = a if t < .5 else b
    if not w: return None
    w = {k: v for k, v in w.items() if k not in ('flash', 'pump', 'smear')}
    if a and b and 'off' in a and 'off' in b: w['off'] = a['off'] + (b['off'] - a['off']) * t
    return w
EIN = lambda t: t * t
EOUT = lambda t: 1 - (1 - t) ** 2
LIN = lambda t: t
def seq(keys, plan, loop_to=None):
    """plan[i] = (in-betweens after key i, easing, extra holds of key i).  loop_to: pose to settle back into."""
    out = []; ks = list(keys) + ([loop_to] if loop_to else [])
    for i, (p, w, br) in enumerate(keys):
        nb, ease, hold = plan[i] if i < len(plan) else (0, LIN, 0)
        out.append((p, w, br))
        for _ in range(hold): out.append((p, {k: v for k, v in w.items() if k not in ('flash', 'smear')} if w else None, br))
        if i + 1 < len(ks):
            p2, w2, _ = ks[i + 1]
            for j in range(nb):
                t = ease((j + 1) / (nb + 1)); out.append((_lerp(p, p2, t), _wl(w, w2, t), br))
    return out
def breathe(key, n=6, amp=.5):
    p, w, _ = key
    return [(p, w, amp * (.5 - .5 * math.cos(2 * math.pi * i / n))) for i in range(n)]
K = KEYS_
K['sword_slash'][1][1]['smear'] = 46; K['sword_slash'][2][1]['smear'] = 64
for _k in K['sword_slash'] + K['sword_guard']: _k[0]['dx'] = _k[0].get('dx', 0) - 9          # stand back in the frame so the blade and its trail fit
K['throw'][2] = (K['throw'][2][0], dict(kind='fly', d=9), 0); K['throw'][3] = (K['throw'][3][0], dict(kind='fly', d=21), 0)
HURT = dict(lean=3.5, crouch=2, head=(1, 1.5), nua=20, nfa=100, fua=2, ffa=14, nth=-6, nsh=-14, fth=8, fsh=-4)
def limp(i, n=12):
    ph = 2 * math.pi * i / n; w = walk(i, n)
    w.update(lean=4.5, nua=20, nfa=100, head=(1, 1.5), nth=w['nth'] * .45, crouch=1.5 + 1.6 * max(0, math.sin(ph)), fua=w['fua'] * .5, ffa=w['ffa'] * .5 + 8)
    w['nsh'] = w['nth'] - 12; return w
def crwalk(i, n=10):                                             # Rina: plant both crutches, swing the leg through
    ph = 2 * math.pi * i / n; s_, c_ = math.sin(ph), math.cos(ph)
    return dict(lean=2 + s_, cr=8 * s_, fth=-15 * s_, fsh=-15 * s_ - 20 * max(0, c_), nth=-4 - 6 * s_, crouch=1.2 * abs(c_), dx=0)
SPRAWL = dict(lean=0, crouch=0, nua=8, nfa=34, fua=162, ffa=176, far_front='all', nth=6, nsh=-2, fth=42, fsh=-34, ffoot=-20, head=(0, 0))
GUARD = (dict(lean=.5, fua=30, ffa=110, nua=26, nfa=140, far_front='all', fth=10, fsh=0, nth=-10, nsh=-16, crouch=1), None, 0)
MOVES = {
 'stand': [(dict(), None, b) for b in (0, 0, .25, .5, .75, 1, 1, 1, .75, .5, .25, 0)],
 'walk': [(walk(i, 12), None, 0) for i in range(12)],
 'punch': seq([GUARD] + K['punch'], [(1, EIN, 0), (1, EIN, 0), (0, LIN, 0), (1, EOUT, 1), (1, EOUT, 0)], loop_to=GUARD),
 'kick': seq([GUARD] + K['kick'], [(1, EIN, 0), (1, EIN, 0), (0, LIN, 0), (1, EOUT, 1), (1, EOUT, 0)], loop_to=GUARD),
 'block': K['block'], 'hit': K['hit'],
 'hurt': [(HURT, None, 1.0 * (.5 - .5 * math.cos(2 * math.pi * i / 8))) for i in range(8)],
 'limp': [(limp(i), None, 0) for i in range(12)],
 'pistol_aim': breathe(K['pistol_aim'][0]),
 'pistol_shoot': seq(K['pistol_shoot'], [(0, LIN, 0), (1, EOUT, 0), (1, EOUT, 0)], loop_to=K['pistol_aim'][0]) + [K['pistol_aim'][0]],
 'rifle_aim': breathe(K['rifle_aim'][0]),
 'rifle_shoot': seq(K['rifle_shoot'], [(0, LIN, 0), (1, EOUT, 0), (0, LIN, 1)]),
 'shotgun_aim': breathe(K['shotgun_aim'][0]),
 'shotgun_shoot': seq(K['shotgun_shoot'], [(0, LIN, 0), (1, EOUT, 0), (1, LIN, 1), (0, LIN, 1)]),
 'sword_guard': breathe(K['sword_guard'][0]),
 'sword_slash': seq([K['sword_guard'][0]] + K['sword_slash'], [(1, EIN, 0), (1, EIN, 1), (0, LIN, 0), (2, EOUT, 1), (1, EOUT, 0)], loop_to=K['sword_guard'][0]),
 'throw': seq(K['throw'], [(2, EIN, 1), (0, LIN, 0), (1, EOUT, 0), (2, EOUT, 0)], loop_to=(P(lean=1, far_front='all'), None, 0)),
}
WOUNDED = ('hurt', 'limp')
def skip(who, move):
    ex = SPECS[who].get('extras', ())
    return 'crutch' in ex and move in ('kick', 'limp')
def build(who, move):
    seq_ = MOVES[move]
    if move == 'walk' and 'crutch' in SPECS[who].get('extras', ()): seq_ = [(crwalk(i), None, 0) for i in range(10)]
    return [frame(who, pose, breath=br, weapon=dict(wpn) if wpn else None, wounded=move in WOUNDED) for (pose, wpn, br) in seq_]
def down(who):
    """hit, topple backwards in three steps, land flat on the back with a small bounce"""
    hit = MOVES['hit'][0][0]; out = [frame(who, hit)]
    def tilt(pose, ang, lift=0):
        st = frame(who, pose); big = Image.new('RGBA', (3 * N, 2 * N), (0, 0, 0, 0)); big.paste(Image.fromarray(st, 'RGBA'), (N, N // 2))
        r = np.array(big.rotate(ang, resample=Image.NEAREST, center=(N + N // 2, N // 2 + 91 * G - 1)))
        ys, xs = np.where(r[..., 3] > 0); cxb = (xs.min() + xs.max()) / 2; f_ = min(1.0, ang / 90.0)
        cx_ = (N + N // 2) * (1 - f_) + cxb * f_; x0 = int(round(cx_ - N / 2)); y1 = ys.max() + 1 + lift; y0 = y1 - (91 * G)
        o = np.zeros((N, N, 4), np.uint8); src = r[max(y0, 0):y0 + N, x0:x0 + N]; o[:src.shape[0], :src.shape[1]] = src
        return o
    for t_, ang in ((.35, 24), (.7, 52), (1.0, 78)): out.append(tilt(_lerp(hit, SPRAWL, t_), ang))
    out += [tilt(SPRAWL, 90, lift=2 * G // 2), tilt(SPRAWL, 90), tilt(SPRAWL, 90)]
    return out
if __name__ == '__main__':
    import sys, time
    t0 = time.time(); who = sys.argv[1]
    for mv in MOVES:
        if skip(who, mv): continue
        fr = build(who, mv); Image.fromarray(np.concatenate(fr, axis=1), 'RGBA').save(f'out2/{who}_{mv}.png')
    Image.fromarray(np.concatenate(down(who), axis=1), 'RGBA').save(f'out2/{who}_down.png')
    print(who, round(time.time() - t0, 1))
