"""Named NPCs (Agnes, Dell) and rollable types (ganger, soldier, suit, borg, saint). One set of attributes drives both the sprite
(on the shared rig, so they get every move set) and a basic 64x64 portrait. roll(kind, seed) gives a repeatable random person."""
import numpy as np, random
from PIL import Image
import os
import rig2
if os.environ.get('GZ_2X'):
    import rigx2 as rigx
else:
    import rigx
import crew, portrait as PT
OUT_ = 'out2' if os.environ.get('GZ_2X') else 'out'
from rig2 import MATS, MID, hexc, Sprite

T = {
 'short': ["....KKKKKKK.....", "..KKHHHHHHhKK...", ".KHHHHHHHHhhhK..", ".KHHHHhhhSTTTK..", ".KHHhxSBBSTBBK..", ".KHhxsSWeSTeTTK.", ".KHxxxSSSSSxTTK.", ".KKxxSSSSSSSSK..", "..KKxsSSSMMSK...", "....KxssSSSK....", ".....KKssK......"],
 'bald':  ["....KKKKKKK.....", "..KKxxSSSSTKK...", ".KxxxSSSSSTTTK..", ".KxxxSSSSSTTTK..", ".KxxsxSBBSTBBK..", ".KxxxsSWeSTeTTK.", ".KxxxxSSSSSxTTK.", ".KKxxSSSSSSSSK..", "..KKxsSSSMMSK...", "....KxssSSSK....", ".....KKssK......"],
 'long':  ["....KKKKKKK.....", "..KKHHHHHHhKK...", ".KHHHHHHHHhhhK..", ".KHHHHhhhSTTTK..", ".KHHHhSBBSTBBK..", ".KHHHxSWeSTeTTK.", ".KHHHxxSSSSxTTK.", ".KHHHhxSSSSSSK..", ".KHHhKxsSMMSK...", ".KHhK.KssSSK....", "..KK...KssK....."],
 'helmet': ["....KKKKKKKK....", "..KKAAAAAAAaKK..", ".KAAAAAAAAAaaK..", ".KAAAAAAAAAAaaK.", ".KAAKKKKKKKKKKK.", ".KAAKVVVVVVVVvK.", ".KAAKKKKKKKKKK..", ".KKAAxSSSSSSSK..", "..KKAsSSSMMSK...", "....KxssSSSK....", ".....KKssK......"],
 'hood':  ["....KKKKKKKK....", "..KKOOOOOOOoKK..", ".KOOOOOOOOOooK..", ".KOOOOKKKKKOooK.", ".KOOOKsSBBSBBKK.", ".KOOKssWeSTeTK..", ".KOOKsxSSSSxTK..", ".KOOOKxSSSSSK...", ".KOOOOKsSMMSK...", "..KOOOOKKKKK....", "...KKKK........."],
 'pony': crew.HEADS['rina'][0], 'mohawk': crew.HEADS['rooster'][0],
}
T['firehelm'] = ["....KKKKKKK.....", "..KKAAAAAAaKK...", ".KAAAAAAAAaaaK..", "KKAAAAAAAAAaaKK.", "KaaaaaaaaaaaaaaK", ".KKKxSBBSTBBKKK.", ".KxxxsSWeSTeTTK.", ".KxxxxSSSSSxTTK.", ".KKxxSSSSSSSSK..", "..KKxsSSSMMSK...", "....KxssSSSK....", ".....KKssK......"]
assert all(len(r) == 16 for r in T['firehelm'])
T['buzz'] = [r.replace('H', 'z').replace('h', 'Z') for r in T['short']]
SK = "sxST"
def head(a):
    g = [list(r) for r in T[a['hair']]]
    n = len(g)
    if a.get('beard'):
        for r_ in (n - 1, n - 2, n - 3):
            cnt = 0
            for c_, ch in enumerate(g[r_]):
                if ch in SK:
                    nxt = g[r_][c_ + 1] if c_ + 1 < len(g[r_]) else '.'
                    if r_ == n - 1 or (r_ == n - 2 and nxt != 'M' and g[r_][c_ - 1] != 'M') or (r_ == n - 3 and cnt < 2): g[r_][c_] = 'b'
                    cnt += 1
    if a.get('mask') == 'bandana':
        for r_ in range(n - 4, n - 1):
            for c_, ch in enumerate(g[r_]):
                if ch in SK + 'M' and (r_ > n - 4 or c_ > 6): g[r_][c_] = 'm'
    if a.get('mask') == 'bone':
        for r_ in range(n):
            for c_, ch in enumerate(g[r_]):
                if ch in SK + 'B' and r_ >= 3 and r_ < n - 1: g[r_][c_] = 'n'
                elif ch in 'WeM': g[r_][c_] = 'K'
    sm = crew.skinmap(a['skin']); hr = MATS[a['hairmat']]
    cmap = dict(crew.BASE); cmap.update(sm)
    cmap.update({'H': hr[1], 'h': hr[3], 'z': tuple((p + q) // 2 for p, q in zip(sm['s'], hr[2])), 'Z': tuple((p + q) // 2 for p, q in zip(sm['S'], hr[3])),
                 'R': hr[2], 'r': hr[4], 'b': MATS['beard' if a['hairmat'] == 'hair' else a['hairmat']][1], 'e': hexc(a.get('eye', '2a1c14')),
                 'A': MATS[a.get('helmmat', 'armor')][2], 'a': MATS[a.get('helmmat', 'armor')][3], 'V': hexc(a.get('visor', '4fe8f0')), 'v': hexc('ffffff'),
                 'O': MATS[a.get('hoodmat', 'cardigan')][2], 'o': MATS[a.get('hoodmat', 'cardigan')][3], 'm': hexc(a.get('maskcol', '962428')), 'n': MATS['bone'][3]})
    if a['skin'] == 'steel': cmap['e'] = hexc('ff3030'); cmap['W'] = hexc('ff8a60')
    return ["".join(r) for r in g], cmap

def register(name, a):
    spec = dict(h=a['h'], kx=a['kx'], kr=a.get('kr', a['kx']), top=a['top'], sleeves=a.get('sleeves', True), pants=a['pants'], skin=a['skin'], boots=a.get('boots', 'boot'),
                open_shirt=a.get('open_shirt'), vest=a.get('vest'), belly=a.get('belly', 0), fem=a.get('fem', 0), extras=tuple(a.get('extras', ())), headgrid=head(a), style=a.get('style'))
    rigx.SPECS[name] = spec
    return spec

def port(a):
    sp = Sprite(); skin = a['skin']; hm = a['hairmat']; st = a['hair']
    PT.base(sp, skin, a['top'], neck_w=a.get('neck', 0))
    if a.get('open_shirt'): sp.repaint(PT.P_([(24, 43), (42, 43), (44, 66), (22, 66)]), a['open_shirt'])
    if a.get('vest'): sp.repaint(PT.P_([(12, 46), (50, 46), (54, 66), (8, 66)]), a['vest'])
    if 'apron' in a.get('extras', ()): sp.repaint(PT.P_([(22, 46), (42, 46), (46, 66), (18, 66)]), 'apron')
    if st == 'long': sp.add(PT.P_([(14, 14), (24, 4), (40, 4), (48, 12), (49, 28), (45, 28), (43, 16), (24, 16), (23, 42), (14, 43)]), hm, 5)
    if st == 'pony': sp.add(PT.E_(11, 22, 5, 8.5), hm, 4)
    if st == 'hood': sp.add(PT.P_([(10, 46), (11, 14), (22, 1), (42, 1), (51, 12), (52, 30), (48, 44), (40, 48), (22, 48)]), a.get('hoodmat', 'cardigan'), 6)
    PT.face(sp, skin, jaw=a.get('jaw', 0), rx=a.get('rx', 12.5), chin=a.get('chin', 40))
    cap_ = [(18, 21), (18.5, 10), (27, 4.5), (40, 5.5), (46.5, 12), (46, 15.5), (40, 12.5), (28, 13.5), (23.5, 18), (21.5, 25)]
    if st in ('short', 'buzz'): sp.add(PT.P_(cap_), hm, 6 if st == 'short' else 2.5)
    if st == 'pony': sp.add(PT.P_([(17, 23), (18, 11), (27, 4.5), (40, 5.5), (46, 12), (45.5, 15.5), (36, 13.5), (27, 15.5), (22.5, 23), (20, 26)]), hm, 6)
    if st == 'long': sp.add(PT.P_([(18, 12), (26, 5), (40, 5), (46.5, 11), (47, 17), (38, 14), (30, 15), (24.5, 21), (24, 40), (16, 42), (15, 22)]), hm, 5)
    if st == 'mohawk': sp.add(PT.P_([(26, 11.5), (27, -4), (32, -9), (38, -7), (41.5, -1), (42.5, 11.5), (38, 9), (30, 9)]), hm, 5)
    if st == 'helmet':
        sp.add(PT.P_([(15, 30), (15.5, 9), (25, 2), (41, 2), (48.5, 9), (49, 19), (22, 19), (22, 36), (17, 36)]), 'armor', 7)
    if st == 'hood': sp.add(PT.P_([(12, 30), (13, 12), (23, 2), (42, 2), (50, 11), (50.5, 18), (44, 12), (30, 11), (22, 17), (20, 34), (16, 40)]), a.get('hoodmat', 'cardigan'), 5)
    def after(img, mat, tone):
        O = PT.O
        if a.get('mask') != 'bone':
            PT.features(img, mat, tone, skin, a.get('eye', '2a1c14') if skin != 'steel' else 'ff3030', brow=('%02x%02x%02x' % MATS[hm][1]), nose=a.get('nose', 5), mouth_w=a.get('mouth', 7),
                        smile=a.get('smile', 0), brow_h=a.get('brow_h', 1), brow_tilt=a.get('brow_tilt', 0), eye_h=a.get('eye_h', 2), lips=a.get('lips'))
        if a.get('beard'): PT.tint(img, mat, tone, skin, lambda x, y: y <= 43 and ((y >= 31 and 21 <= x <= 46) or (y >= 26 and x <= 24)) and not (34 <= x <= 43 and 31 <= y <= 35), 'beard' if hm == 'hair' else hm)
        if st == 'buzz' or (st == 'bald' and a.get('stubble')): pass
        if a.get('old'):
            for (x, y) in [(28, 26), (29, 27), (43, 26), (26, 31), (27, 32), (36, 37), (35, 16), (37, 16), (39, 16)]:
                if mat[y + O, x + O] == MID.index(skin): img[y + O, x + O, :3] = MATS[skin][max(tone[y + O, x + O] - 1, 0)]
        if a.get('mask') == 'bandana':
            col = hexc(a.get('maskcol', '962428')); dk = tuple(int(c * .65) for c in col)
            for y in range(28, 44):
                for x in range(18, 50):
                    if mat[y + O, x + O] == MID.index(skin) and (y >= 30 or x > 36): img[y + O, x + O, :3] = col if tone[y + O, x + O] >= 2 else dk
        if a.get('mask') == 'bone':
            bi = MATS['bone']
            for y in range(12, 44):
                for x in range(18, 50):
                    if mat[y + O, x + O] == MID.index(skin) and x > 23: img[y + O, x + O, :3] = bi[min(tone[y + O, x + O] + 1, 4)]
            for (x0, x1, y0, y1) in ((28, 35, 20, 26), (39, 44, 20, 26), (38, 41, 28, 32), (32, 44, 35, 36)):
                img[y0 + O:y1 + O, x0 + O:x1 + O, :3] = hexc('1a1418')
            for x in range(33, 44, 2): img[34 + O:38 + O, x + O, :3] = hexc('1a1418')
        if st == 'helmet':
            vc = hexc(a.get('visor', '4fe8f0'))
            for y in range(19, 26):
                for x in range(23, 49):
                    if img[y + O, x + O, 3]: img[y + O, x + O, :3] = vc if 20 <= y <= 24 else hexc('0c0c12')
            for x in range(26, 34): img[21 + O, x + O, :3] = hexc('ffffff')
        if skin == 'steel':
            for (x, y) in [(24, 20), (24, 26), (24, 32), (30, 38), (46, 28)]: img[y + O, x + O, :3] = hexc('2a2e38'); img[y + O + 1, x + O, :3] = hexc('2a2e38')
            for y in range(16, 40): img[y + O, 27 + O, :3] = MATS['steel'][1] if img[y + O, 27 + O, 3] and mat[y + O, 27 + O] == MID.index('steel') else img[y + O, 27 + O, :3]
        if 'tie' in a.get('extras', ()): img[46 + O:64 + O, 32 + O:35 + O, :3] = hexc('962428')
        if 'rosary' in a.get('extras', ()):
            for (x, y) in [(22, 46), (22, 50), (24, 54), (27, 57), (31, 59), (35, 58), (39, 55), (41, 51), (42, 47)]: img[y + O:y + O + 2, x + O:x + O + 2, :3] = hexc('6a4026')
    return PT.finish(sp, a.get('bg', (50, 50, 60)), after)

NAMED = {
 'agnes': dict(h=61, kx=.58, kr=.56, skin='skin_dark', hair='buzz', hairmat='hair_gray', top='cardigan', style='jacket', open_shirt='scrubs', pants='scrubs', boots='black', fem=.4, extras=('cane', 'rosary'),
               eye='3a2416', old=True, rx=12, chin=38.5, jaw=-2, mouth=6, nose=4, eye_h=3, lips='6a3040', neck=-2, smile=1, bg=(40, 60, 80), brow_tilt=0),
 'dell':  dict(h=66, kx=.72, kr=.68, skin='skin', hair='buzz', hairmat='hair_gray', top='tank', style='tee', sleeves=None, pants='black', belly=2.2, extras=('apron', 'chromehand'),
               eye='4a5a6a', old=True, rx=13.5, chin=40.5, jaw=3, mouth=8, nose=6, brow_h=2, neck=2, bg=(70, 50, 40), beard=False),
}
NAMED.update({
 # the rest of the cast (looks from the campaign notes; Brandauer's is a GM invention, nothing was on record)
 'sayer':  dict(h=75, kx=.92, kr=.90, skin='skin', hair='short', hairmat='hair_blond', top='turnout', style='jacket', pants='turnout', boots='black', eye='4a6a8a', jaw=3, rx=13.5),
 'lowell': dict(h=76, kx=.94, kr=.92, skin='skin_pale', hair='bald', hairmat='hair', top='graysuit', style='suitcoat', open_shirt='white', pants='graysuit', boots='black', extras=('tie',), eye='5a6a7a', jaw=3, rx=13.5),
 'oscar':  dict(h=74, kx=.70, kr=.68, skin='skin', hair='short', hairmat='hair_brown', beard=True, top='charcoal', style='suitcoat', open_shirt='white', pants='charcoal', boots='oxblood', extras=('tie',), eye='3a2416'),
 'brandauer': dict(h=71, kx=.66, kr=.64, skin='skin_pale', hair='short', hairmat='hair_gray', top='coat', style='suitcoat', open_shirt='graysuit', pants='charcoal', boots='black', eye='4a5a6a', old=True),
 'iyer':   dict(h=64, kx=.50, kr=.50, skin='skin_tan', hair='long', hairmat='hair', top='charcoal', style='suitcoat', open_shirt='white', pants='charcoal', boots='black', fem=.8, eye='b8c0cc'),
 'kid':    dict(h=50, kx=.42, kr=.42, skin='skin_brown', hair='short', hairmat='hair', top='purple', style='hoodie', pants='denim', boots='black', eye='2a1c14'),
 'firefighter': dict(h=70, kx=.74, kr=.72, skin='skin', hair='firehelm', hairmat='hair', helmmat='charcoal', top='turnout', style='jacket', pants='turnout', boots='black', eye='3a2416'),
 'medic':  dict(h=67, kx=.54, kr=.54, skin='skin_tan', hair='pony', hairmat='hair_brown', top='white', style='tee', sleeves=None, pants='navy', boots='black', fem=.6, extras=('bag',), eye='3a2416'),
 'worker': dict(h=69, kx=.68, kr=.66, skin='skin_tan', hair='firehelm', hairmat='hair', helmmat='hivis', top='denim', style='jacket', vest='hivis', pants='pants', belly=1.2, beard=True, eye='2a1c14'),
 'civilian': dict(h=66, kx=.54, kr=.54, skin='skin_pale', hair='long', hairmat='hair_brown', top='cardigan', style='jacket', pants='denim', fem=.6, eye='3f7a4c'),
 'elder':  dict(h=62, kx=.54, kr=.54, skin='skin_brown', hair='bald', hairmat='hair_gray', beard=True, old=True, top='cardigan', style='jacket', pants='charcoal', extras=('cane',), eye='2a1c14'),
 'runner': dict(h=64, kx=.50, kr=.50, skin='skin', hair='short', hairmat='hair_violet', top='redj', style='jacket', pants='black', boots='black', eye='4a6a8a'),
})
def roll(kind, seed):
    r = random.Random(f'{kind}{seed}')
    skin = r.choice(['skin', 'skin_pale', 'skin_tan', 'skin_brown', 'skin_dark'])
    a = dict(skin=skin, eye=r.choice(['2a1c14', '3a2416', '4a6a8a', '3f7a4c', '5a4a3a']), rx=r.choice([11.5, 12, 12.5, 13, 13.5]), chin=r.choice([39, 40, 41, 42]), jaw=r.choice([-2, -1, 0, 1, 2, 3]),
             nose=r.choice([4, 5, 6]), mouth=r.choice([6, 7, 8]), brow_h=r.choice([1, 1, 2]), brow_tilt=r.choice([0, 0, -1]), smile=r.choice([0, 0, 0, 2]))
    if kind == 'ganger':
        a.update(h=r.randint(62, 72), kx=r.uniform(.52, .68), hair=r.choice(['mohawk', 'bald', 'short', 'long', 'buzz']), hairmat=r.choice(['hair', 'hair_red', 'hair_blond', 'hair_violet', 'hair_brown']),
                 top=r.choice(['leather', 'redj', 'denim', 'ratvest', 'gothtop']), sleeves=r.choice([True, True, False, None]), pants=r.choice(['denim', 'black', 'pants']),
                 beard=r.random() < .3, mask='bandana' if r.random() < .35 else None, maskcol=r.choice(['962428', '2e4268', '3e4a34', 'b8b2d0']), open_shirt=r.choice([None, None, 'tank', 'redj']),
                 belly=r.choice([0, 0, 0, 2]), style='jacket', bg=(74, 36, 44), weapon=r.choice(['pistol', 'unarmed', 'sword', 'shotgun']))
    elif kind == 'soldier':
        a.update(h=r.randint(68, 73), kx=r.uniform(.62, .70), hair='helmet', hairmat='hair', visor=r.choice(['4fe8f0', 'ff4040', 'ffb040']), top='armor', style='armor', sleeves=True, vest='charcoal', pants='armor', boots='black',
                 bg=(34, 44, 56), weapon='rifle', jaw=r.choice([0, 1, 2]))
    elif kind == 'suit':
        a.update(h=r.randint(66, 72), kx=r.uniform(.56, .64), hair=r.choice(['short', 'bald', 'long', 'pony', 'buzz']), hairmat=r.choice(['hair', 'hair_brown', 'hair_gray', 'hair_blond']), top='charcoal', style='suitcoat', sleeves=True,
                 open_shirt='tank', pants='charcoal', boots='black', extras=('tie',), bg=(44, 44, 60), weapon='pistol', fem=r.choice([0, 0, .8]))
    elif kind == 'borg':
        a.update(h=r.randint(74, 78), kx=r.uniform(.84, .96), skin='steel', hair='bald', hairmat='hair', top='armor', sleeves=False, pants='armor', boots='black', bg=(60, 30, 30), weapon=r.choice(['unarmed', 'shotgun']),
                 rx=13.5, jaw=3, extras=('chromeskin',))
    elif kind == 'saint':
        hm = r.choice(['cardigan', 'charcoal', 'ratvest'])
        a.update(h=r.randint(60, 70), kx=r.uniform(.5, .62), hair='hood', hairmat='hair', hoodmat=hm, top=hm, sleeves=True, pants=r.choice(['pants', 'black', 'denim']), mask='bone' if r.random() < .7 else None, style='hoodie',
                 bg=(40, 50, 46), weapon=r.choice(['sword', 'shotgun', 'unarmed']))
    a['kr'] = a['kx'] * .98
    return a
WPOSE = {'pistol': ('pistol_aim', 0), 'rifle': ('rifle_aim', 0), 'shotgun': ('shotgun_aim', 0), 'sword': ('sword_guard', 0), 'unarmed': ('block', 0)}

def build_all(n):
    for mv in rigx.MOVES:
        if rigx.skip(n, mv): continue
        fr = rigx.build(n, mv); Image.fromarray(np.concatenate(fr, axis=1), 'RGBA').save(f'{OUT_}/{n}_{mv}.png')
    Image.fromarray(np.concatenate(rigx.down(n), axis=1), 'RGBA').save(f'{OUT_}/{n}_down.png')
if __name__ == '__main__':
    import sys; FULL = len(sys.argv) > 1
    people = list(NAMED.items())
    for kind in ('ganger', 'soldier', 'suit', 'borg', 'saint'):
        for sd in (1, 2, 3): people.append((f'{kind}{sd}', roll(kind, sd)))
    cellw, cellh = 96 + 68, 92
    sheet = Image.new('RGB', (cellw * 6, cellh * 3), (46, 48, 62))
    if os.environ.get('GZ_2X'):
        sel = sys.argv[2:] or [n for n, _ in people]
        for n, a in people:
            register(n, a)
            if n in sel: build_all(n)
        print('ok2x'); raise SystemExit
    for i, (n, a) in enumerate(people):
        register(n, a)
        st = rigx.frame(n)
        mv = WPOSE.get(a.get('weapon'), None)
        act = rigx.build(n, mv[0])[mv[1]] if mv else None
        pr = port(a)
        if FULL: build_all(n)
        Image.fromarray(np.concatenate([st] + ([act] if act is not None else []), axis=1), 'RGBA').save(f'out/{n}_card.png')
        Image.fromarray(pr).resize((128, 128), Image.NEAREST).save(f'por_{n}.png')
        cx, cy = (i % 6) * cellw, (i // 6) * cellh
        cell = Image.new('RGBA', (cellw, cellh), (46, 48, 62, 255))
        cell.alpha_composite(Image.fromarray(act if act is not None else st, 'RGBA'), (-14, -6))
        cell.paste(Image.fromarray(pr), (96, 14))
        sheet.paste(cell.convert('RGB'), (cx, cy))
    sheet.resize((sheet.width * 2, sheet.height * 2), Image.NEAREST).save('v5_npcs.png')
    print('ok')
