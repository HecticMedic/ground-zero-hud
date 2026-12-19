"""2x heads: the 1x hand-pixelled grids run through Scale2x (rounds the stair-steps), then finished by hand per character."""
import dec2, crew
from rig2 import hexc, MATS
HOME_ = ['................................', '.........KKKKKKKKKKKKKK.........', '.......KKHHHHHHHHHHHHHHKK.......', '.....KKHHHHHHHHHHHHHHHHHKKK.....', '....KHHHHHHgggggggggggggggHK....', '...KHHHHHgggggggggggggggggHHK...', '...KHHHHggGGGGGGggGGGGGGggHHK...', '...KHHHHggGGGGGGggGGGGGGggHHK...', '...KHHHHHgggggggggggggggggHHK...', '...KHHHHHHHggggggggggggggHHHK...', '...KHHHHHHHHHHHHvvvvHHHHHHHHK...', '...KHHHHHHHHHHHHvvvVHHHHHHHHK...', '...KHHHHHHHHHHHhvvVVHHhHHHHHK...', '...KHHHHHHHHHHSSSvVSSSHHHHTTK...', '...KHHHHHHHHHxSSSSSSSSSTTTTTK...', '...KHHHHHHHHvxSBBBBSSSSTBBBTK...', '...KHHHHHHHvvxSLLLLSSSSTLLLTK...', '...KHHHHHHHvxxSWepWSSSSTWepTK...', '...KHHHHHHHHxxSSSSSSSxSTTTTTK...', '...KHHHHHHHHxxSSSSSSSxTTTTTK....', '...KHHHHHHHHhxxSSSSSjjTSSSTK....', '...KHHHHHHHHHxxSSSSSSSSSSSK.....', '...KHHHHhHHHHhxxSSSMMMMSSK......', '...KHHHhhHHHHHxxSSSSmmSSSK......', '...KHHHhhKHHHHKxxSSSSSSSK.......', '....KHhK..KHHK.KKxSSSSKK........', '.....KK....KK....KccccK.........', '.................KccccK.........', '.................KssssK.........', '..................KssK..........']
def scale2x(g):
    h, w = len(g), max(len(r) for r in g); g = [r.ljust(w, '.') for r in g]
    P = lambda y, x: g[y][x] if 0 <= y < h and 0 <= x < w else '.'
    out = [[''] * (w * 2) for _ in range(h * 2)]
    for y in range(h):
        for x in range(w):
            p, a, b, c, d = P(y, x), P(y - 1, x), P(y, x + 1), P(y, x - 1), P(y + 1, x)
            out[y * 2][x * 2] = a if (c == a and c != d and a != b) else p
            out[y * 2][x * 2 + 1] = b if (a == b and a != c and b != d) else p
            out[y * 2 + 1][x * 2] = c if (d == c and d != b and c != a) else p
            out[y * 2 + 1][x * 2 + 1] = d if (b == d and b != a and d != c) else p
    return [list(r) for r in out]
EDITS = {}
EXTRA = {}
HAND = {
 'dec': ([
 ".............KKKKKKKKKKKKK..........",
 "..........KKKCCCCCCCCCCCLLKKK.......",
 "........KKCCCCCCCCCCCCCCCLLLLKK.....",
 ".......KCCCCCCCCCCCCCCCCCCLLLLLK....",
 "......KcCCCRRRRRRCCCCCRRRCCLLLLK....",
 "......KcCCCRRRRRRRCCCRRRRCCCLLLLK...",
 ".....KccCCCCCCCCRRCCRRRRRCCCCLLLK...",
 ".....KccCCCCCCCCRRCCCCRRRCCCCCLLK...",
 ".....KccCCCCCRRRRRCCCCRRRCCCCCLLK...",
 ".....KccCCCCCRRRRRCCCCRRRCCCCCCLK...",
 ".....KccCCCCCCCCRRCCCCRRRCCCCCCCK...",
 ".....KccCCCCCCCCRRCCCCRRRCCCCCCCK...",
 ".....KccCCCRRRRRRRCCRRRRRRRCCCCCK...",
 ".....KcccCCRRRRRRCCCRRRRRRRCCCCcK...",
 "...KKKccccccccccccccccccccccccccK...",
 "..KccccKccccccccccccccccccccccccK...",
 "..KcccccKHhHHiHxSSSSSSTTTTTTTTUTK...",
 "...KKccKHhHHiHxxSSSSSSSTTTTTTTTTK...",
 ".....KKHHhHiHHxSBBBBBBSSTTTBBBBBK...",
 "......KHhHHiHxsSSSSSSSSSSTTSSSSTK...",
 "......KHhHiHHssSSWWWeepSSTTWeepTK...",
 "......KHHhHiHsdSSSWWeepSSSTTeepTTK..",
 "......KHhHHiHddsSSSSSSSSSSSTSSTTTK..",
 ".....KHhHHiHHsdxSSSSSSSSSSSSsnnTK...",
 ".....KHHhHiHHKxxSSSSSSSSSSSSSsssK...",
 "....KHhHHiHHK.KxxSSSSSSSSSSSMSsK....",
 "....KHHhHHKK..KxxbSSSSmMMMMMSSSK....",
 ".....KHhKK....KxbbbSSSSmmmmmSSK.....",
 ".....KKK......KxbbbbbSSSSSSSSK......",
 "...............KbbbbbbbSSSSSK.......",
 "................KKbbbbbbbbKK........",
 "..................KKKKKKKK..........",
 ], {'i': '4a4460', 'U': 'ebc19e', 'p': '10140e', 'm': '8a4c48', 'n': '703f45', 'e': '3f9a5a', 'W': 'e4dfd6'}),
 'keys': ([
 ".........KKKKKKKKKKKKK..........",
 "......KKKHHHHHHHHHHHHHKKK.......",
 "....KKHHHHHHHiHHHHHHHHHHHKK.....",
 "...KHHHHHHHiiHHHHvVHHHHHHHHK....",
 "..KHHHHHHiiHHHHHvvVVHHHHHHHHK...",
 "..KHHHHHiHHHHHHHvvVVHHHiHHHHK...",
 ".KHHHHHiHHHHHHhhvvVVHHHhiHHHHK..",
 ".KHHHHiHHHHHHhhHvvVVHHhhHiHHHK..",
 ".KHHHHiHHHHHhhHHvvVSSSTTTTHHHK..",
 ".KHHHHiHHHHHhHHHvVSSSSTTTTTTHK..",
 ".KggggggggggggggggggggggggggggK.",
 ".KgkkkkggGGGGGGGGGGgGGGGGGGGGgK.",
 ".KgkkkkggGwGGGGGGGGgGwGGGGGGGgK.",
 ".KgkkkkggGGGGGGGGGGgGGGGGGGGGgK.",
 ".KggggggggggggggggggggggggggggK.",
 ".KHHHHiHHHHHxSSSSSSSSxSTTTTTK...",
 ".KHHHHiHHHHHxSSSSSSSSxTTTTTTK...",
 ".KHHHHiHHHHHxxSSSSSSnnTSSSTTK...",
 ".KHHHiHHHHHHxxSSSSSSSSSSSSTK....",
 ".KHHHiHHhHHHHxSSSSSMMMMSSSK.....",
 ".KHHiHHhhHHHHxxSSSSSmmSSSK......",
 ".KHHiHHhKHHHHKxxSSSSSSSSK.......",
 "..KHiHKK.KHHK..KKSSSSSKK........",
 "..KKKK....KK...KccccccK.........",
 "...............KcccwccK.........",
 "...............KssssssK.........",
 "................KssssK..........",
 "................................",
 ], {'i': '3a3458', 'k': '14141c', 'w': 'e8fdff', 'm': '6a2a70', 'n': '5a3a4a', 'M': '3a1040'}),
}
def thin(g):
    """2 px outline -> 1 px: drop outline cells that face the outside when another outline cell backs them up."""
    hh, w = len(g), len(g[0]); out = [r[:] for r in g]
    P = lambda y, x: g[y][x] if 0 <= y < hh and 0 <= x < w else '.'
    for y in range(hh):
        for x in range(w):
            if g[y][x] != 'K': continue
            nb = [(y - 1, x), (y + 1, x), (y, x - 1), (y, x + 1)]
            if any(P(*q) == '.' for q in nb):
                inner = [q for q in nb if P(*q) == 'K' and not any(P(q[0] + dy, q[1] + dx) == '.' for dy, dx in ((-1, 0), (1, 0), (0, -1), (0, 1)))]
                if inner: out[y][x] = '.'
    return out
def stamp(g1, g):
    """hand-drawn 2x features placed from where the 1x head has its eyes and mouth"""
    for y, row in enumerate(g1):
        es = [x for x, ch in enumerate(row) if ch == 'e']
        if len(es) >= 1 and 'M' not in row:
            ix = es[0]; Y, X = 2 * y, 2 * ix
            if row[ix - 1] == 'W':
                g[Y][X - 2] = 'W'; g[Y][X - 1] = 'W'; g[Y + 1][X - 2] = 'S'; g[Y + 1][X - 1] = 'W'
            g[Y][X] = 'e'; g[Y][X + 1] = 'p'; g[Y + 1][X] = 'e'; g[Y + 1][X + 1] = 'p'
            if len(es) > 1:
                fx = es[1]; X2 = 2 * fx
                g[Y][X2] = 'W'; g[Y][X2 + 1] = 'e'; g[Y + 1][X2] = 'e'; g[Y + 1][X2 + 1] = 'p'
            for xx in range(len(g[0])):                      # brows: one clean row, not a doubled slab
                if g[Y - 1][xx] == 'B' and g[Y - 2][xx] == 'B': g[Y - 1][xx] = 'S' if xx < X + 4 else 'T'
        ms = [x for x, ch in enumerate(row) if ch == 'M']
        if ms:
            Y = 2 * y
            for xx in range(2 * ms[0], 2 * ms[-1] + 2):
                g[Y][xx] = 'M'; g[Y + 1][xx] = 'm' if 2 * ms[0] < xx < 2 * ms[-1] + 1 else 'S'
            g[Y][2 * ms[0]] = 'm'
    return g
def clean(g):
    """after thinning: drop stray outline pixels, then close any gap they leave in the silhouette"""
    hh, w = len(g), len(g[0])
    P = lambda y, x: g[y][x] if 0 <= y < hh and 0 <= x < w else '.'
    for y in range(hh):
        for x in range(w):
            if g[y][x] == 'K' and all(P(*q) == '.' for q in ((y - 1, x), (y + 1, x), (y, x - 1), (y, x + 1))): g[y][x] = '.'
    for y in range(hh):
        for x in range(w):
            if g[y][x] not in '.K' and any(P(*q) == '.' for q in ((y - 1, x), (y, x - 1), (y, x + 1))): g[y][x] = 'K'
    return g
def inner_nose(g, Y, X2, skin='STxs'):
    """nose drawn inside the face (shadow side, lit tip, nostril) instead of sticking out of the outline"""
    def put(y, x, ch):
        if 0 <= y < len(g) and 0 <= x < len(g[0]) and g[y][x] in skin + 'nU': g[y][x] = ch
    for yy in range(Y + 2, Y + 6):                      # wipe any old nose marks near the far cheek
        for x in range(X2 - 1, len(g[0])):
            if g[yy][x] in 'ns': g[yy][x] = 'T'
    put(Y + 2, X2 - 4, 'x'); put(Y + 3, X2 - 4, 'x')
    put(Y + 4, X2 - 4, 'x'); put(Y + 4, X2 - 3, 'j'); put(Y + 4, X2 - 2, 'j')
    return g
def flat(g, Y):
    """pull the far cheek back to a smooth line: nothing may stick out past the brow-row edge"""
    w = len(g[0])
    def right(yy):
        xs = [x for x in range(w) if g[yy][x] != '.']; return max(xs) if xs else -1
    base = right(Y - 2)
    if base < 4: return g
    for yy in range(Y - 1, min(Y + 10, len(g))):
        if right(yy) > base:
            for x in range(base + 1, w): g[yy][x] = '.'
            g[yy][base] = 'K'
    return g
def nose(g1, g):
    ey = next((y for y, row in enumerate(g1) if 'e' in row and 'M' not in row), None)
    g = clean(g)
    if ey is None: return g
    es = [x for x, ch in enumerate(g1[ey]) if ch == 'e']
    g = flat(g, 2 * ey)
    if len(es) > 1: g = inner_nose(g, 2 * ey, 2 * es[1])
    return g
HAND['keys_home'] = (HOME_, {'p': '10100e', 'm': '71485e', 'j': '6e4a56', 'B': '6e4a56'})
def get(who, c):
    if c.get('headgrid'): grid, cmap = c['headgrid']
    elif c['head'] == 'dec': grid, cmap = dec2.HEAD, dict(dec2.HCOL)
    elif c['head'] == 'keys_up':
        import rigx2; grid, cmap = rigx2.KEYS_UP
    else:
        grid, smat, cols = crew.HEADS[who]; cmap = dict(crew.BASE); cmap.update(crew.skinmap(smat)); cmap.update({k: hexc(v) for k, v in cols.items()})
    cmap = dict(cmap)
    if who in HAND:
        g0, ex = HAND[who]; w = max(len(r) for r in g0); cmap.update({k: hexc(v) for k, v in ex.items()}); g0 = [r.ljust(w, '.') for r in g0]
        import rigx2
        if who == 'dec':
            gg = inner_nose(flat([list(r) for r in g0], 20), 20, 27); g0 = ["".join(r) for r in gg]; cmap['j'] = cmap['n']
        if rigx2.G == 4: g0 = ["".join(r) for r in scale2x(g0)]
        return g0, cmap
    g = nose(list(grid), stamp(list(grid), thin(scale2x(list(grid))))); cmap.update(EXTRA.get(who, {}))
    S_ = cmap.get('S', (160, 110, 90)); M_ = cmap.get('M', (90, 44, 52))
    cmap['j'] = cmap.get('s', S_); cmap.setdefault('p', (16, 16, 14)); cmap.setdefault('W', hexc('e4dfd6')); cmap.setdefault('n', cmap.get('s', S_)); cmap['m'] = tuple((a_ + b_) // 2 for a_, b_ in zip(S_, M_))
    for (x, y, ch) in EDITS.get(who, ()):
        if 0 <= y < len(g) and 0 <= x < len(g[0]): g[y][x] = ch
    return ["".join(r) for r in g], cmap
