"""Hi-bit sprite builder: parts are vector shapes rasterised at 8x, inflated into
rounded volumes, lit by one key light, cut to 5 hand-picked tones per material,
then sampled down to 1x pixels. Details are hand-placed at 1x afterwards."""
import numpy as np
from PIL import Image, ImageDraw
from scipy import ndimage as ndi

S = 8
W = H = 96

def hexc(h):
    h = h.lstrip('#'); return tuple(int(h[i:i+2], 16) for i in (0, 2, 4))

OUT = hexc('120e1a')
MATS = {
 'skin':  ['40243a', '703f45', 'a46856', 'cd9577', 'ebc19e'],
 'tank':  ['25242f', '41414f', '626473', '8b8fa0', 'b9bfcc'],
 'pants': ['242026', '3b3729', '575231', '777042', '989158'],
 'boot':  ['141017', '241b20', '38292b', '51403c', '74604f'],
 'belt':  ['171216', '271d20', '3c2e2a', '55433a', '6f5a4c'],
 'cap':   ['111326', '1a2040', '27325f', '394a84', '5468a8'],
 'hair':  ['0b0910', '15121c', '221d2c', '342d42', '4b4460'],
 'skin_pale':  ['3c2a40', '6e4a56', 'a8807c', 'd2ae9e', 'eed6c6'],
 'skin_tan':   ['3a2230', '66392f', '965a3e', 'bd8256', 'dcaa7c'],
 'skin_brown': ['2a1a26', '4a2c2c', '6e4434', '936046', 'b98460'],
 'charcoal': ['141319', '23232c', '353743', '4c5060', '6a7084'],
 'black':    ['0d0c12', '17161e', '24242e', '353642', '4c4e5e'],
 'tanj':     ['2e2420', '4e3c2c', '74593a', '98784c', 'b99a66'],
 'leather':  ['120e12', '221a1c', '382a28', '524038', '6e5a4c'],
 'denim':    ['141a2e', '1f2c4a', '2e4268', '42608a', '5c80a8'],
 'navy':     ['0e1022', '161c38', '212b52', '30406e', '46588c'],
 'vest':     ['1a1e1a', '2a3226', '3e4a34', '566646', '70825a'],
 'ratvest':  ['2c1614', '4c2418', '78381e', 'a45228', 'c87038'],
 'steel':    ['2a2e38', '4a5260', '727c8a', 'a0aab4', 'd0d8de'],
 'hair_brown': ['1c100e', '321c14', '50301e', '74482c', '98663e'],
 'hair_red':   ['3a1016', '6a1c1e', 'a0302a', 'd05a3e', 'ee8a5a'],
 'hair_violet': ['2a1450', '48228a', '7a3fc0', 'a86ae8', 'd0a0ff'],
 'beard':      ['0e0a10', '1c1418', '2c2024', '40302e', '584440'],
 'suit':     ['0c0b16', '1a1828', '2a2742', '403c62', '5e5a8a'],
 'scrubs':   ['14243a', '1f3a58', '2e5a7e', '4a80a4', '74a8c6'],
 'cardigan': ['2e2622', '4a3e36', '6e5e50', '907e6c', 'b0a08c'],
 'apron':    ['3a342e', '5e564a', '8c8270', 'b4aa94', 'd8d0bc'],
 'redj':     ['3a0e14', '64161c', '962428', 'c43c34', 'e4644c'],
 'armor':    ['101418', '1c242c', '2c3844', '425262', '5e7084'],
 'bone':     ['4a4438', '7a7260', 'aaa08a', 'd0c8b0', 'eee8d4'],
 'turnout':  ['3a2c18', '5e4a26', '86703a', 'b0985a', 'd4c080'],
 'hivis':    ['4a5210', '7a8a14', 'a8c020', 'd0e83c', 'f0ff80'],
 'graysuit': ['24262e', '3a3e4a', '565c6a', '7a8290', 'a4acb8'],
 'white':    ['5a6070', '8a92a0', 'b4bcc8', 'd8dee6', 'f4f6f8'],
 'oxblood':  ['1e0a0c', '381014', '561a1e', '78282a', '9c3e3c'],
 'coat':     ['0e0e14', '1a1a22', '282832', '3c3c48', '565664'],
 'purple':   ['1e1230', '34204e', '4e3272', '6c4a98', '8e6cbe'],
 'skin_dark': ['1e1220', '38202a', '563430', '744a3c', '96684e'],
 'hair_gray': ['2a2a32', '44444e', '6a6a76', '9494a0', 'c0c0ca'],
 'hair_blond': ['4a3418', '7a5a28', 'a8843c', 'd0b05c', 'eed890'],
 'hoodie':   ['15121c', '241f30', '383248', '504a66', '6e6888'],
 'gun':      ['0a0a10', '181a22', '2a2e38', '424756', '646a7a'],
 'wood':     ['2a1810', '46281a', '6a4026', '8e5c38', 'b07e52'],
 'blade':    ['3a4250', '6a7684', '9aa6b2', 'c8d2da', 'f0f6fa'],
 'stripe':   ['0c0b12', '14131c', '1e1e2a', '2c2d3c', '3e4052'],
 'tights':   ['120f1a', '1e1a2c', '2e2942', '423c5c', '5a5478'],
 'gothtop':  ['0d0b14', '18141f', '241f30', '352e46', '4a4262'],
 'bag':      ['2a1014', '4c1a1c', '7a2624', 'a43a30', 'c85a44'],
}
MATS = {k: [hexc(c) for c in v] for k, v in MATS.items()}
RIM = {'skin': hexc('8fb0c8'), 'tank': hexc('93b9d4'), 'pants': hexc('6d8f9a'), 'boot': hexc('4d6a82'),
       'belt': hexc('5d7482'), 'cap': hexc('5f8fd0'), 'hair': hexc('4a5f8c')}
MID = list(MATS.keys())

def _img():
    return Image.new('L', (W * S, H * S), 0)

def poly(pts):
    im = _img(); ImageDraw.Draw(im).polygon([(x * S, y * S) for x, y in pts], fill=255)
    return np.array(im) > 0

def ell(cx, cy, rx, ry):
    im = _img(); ImageDraw.Draw(im).ellipse([(cx - rx) * S, (cy - ry) * S, (cx + rx) * S, (cy + ry) * S], fill=255)
    return np.array(im) > 0

def cap(p0, p1, r0, r1, n=40):
    im = _img(); d = ImageDraw.Draw(im)
    for i in range(n + 1):
        t = i / n; x = p0[0] + (p1[0] - p0[0]) * t; y = p0[1] + (p1[1] - p0[1]) * t; r = r0 + (r1 - r0) * t
        d.ellipse([(x - r) * S, (y - r) * S, (x + r) * S, (y + r) * S], fill=255)
    return np.array(im) > 0

L = np.array([0.50, -0.62, 0.60]); L = L / np.linalg.norm(L)

def shade(mask, R, bias=0.0, light=L):
    """tone index 0..4 for every hi-res pixel of mask. R = roundness radius in px."""
    t = np.zeros(mask.shape, np.int16); nxa = np.zeros(mask.shape + (3,), np.float32)
    ys, xs = np.where(mask)
    if ys.size == 0: return t, nxa
    y0, y1, x0, x1 = max(ys.min() - 2 * S, 0), min(ys.max() + 2 * S, mask.shape[0]), max(xs.min() - 2 * S, 0), min(xs.max() + 2 * S, mask.shape[1])
    m = mask[y0:y1, x0:x1]
    d = ndi.distance_transform_edt(m) / S
    dd = np.minimum(d, R)
    z = np.sqrt(np.maximum(R * R - (R - dd) ** 2, 0))
    z = ndi.gaussian_filter(z, S * 0.6)
    gy, gx = np.gradient(z * S)
    n = np.dstack([-gx, -gy, np.ones_like(z)]); n /= np.linalg.norm(n, axis=2, keepdims=True)
    I = n @ light + bias
    t[y0:y1, x0:x1] = np.digitize(I, [0.08, 0.36, 0.66, 0.9])
    nxa[y0:y1, x0:x1] = n
    return t, nxa

class Sprite:
    def __init__(self):
        self.mat = np.full((H * S, W * S), -1, np.int16)
        self.tone = np.zeros((H * S, W * S), np.int16)
        self.pid = np.full((H * S, W * S), -1, np.int16)
        self.nx = np.zeros((H * S, W * S), np.float32)
        self.n = 0
    def add(self, mask, mat, R=4.0, bias=0.0, tone_shift=0, clip=None, pid=None):
        t, n = shade(mask, R, bias)
        if clip is not None: mask = mask & clip
        t = np.clip(t + tone_shift, 0, 4)
        self.n += 1
        self.mat[mask] = MID.index(mat); self.tone[mask] = t[mask]; self.pid[mask] = self.n if pid is None else pid
        self.nx[mask] = n[..., 0][mask]
        return self.n if pid is None else pid
    def repaint(self, mask, mat):
        """change material inside mask, keep the volume shading already there"""
        m = mask & (self.mat >= 0)
        self.mat[m] = MID.index(mat)
    def shift(self, mask, dt):
        m = mask & (self.mat >= 0)
        self.tone[m] = np.clip(self.tone[m] + dt, 0, 4)
    def down(self):
        """mode-sample to 1x. returns mat, tone, pid, nx arrays (H,W)"""
        code = np.where(self.mat >= 0, (self.pid.astype(np.int64) * 1024 + self.mat * 8 + self.tone), -1)
        B = code.reshape(H, S, W, S).transpose(0, 2, 1, 3).reshape(H, W, S * S)
        lo, hi = B.min(-1), B.max(-1)
        k = np.where(lo == hi, lo, -2)
        for y, x in zip(*np.where(lo != hi)):
            b = B[y, x]; c = b[b >= 0]
            if c.size * 2 < b.size: k[y, x] = -1; continue
            v, cnt = np.unique(c, return_counts=True); k[y, x] = v[cnt.argmax()]
        op = k >= 0
        pid = np.where(op, k // 1024, -1).astype(np.int16); mat = np.where(op, (k % 1024) // 8, -1).astype(np.int16); tone = np.where(op, k % 8, 0).astype(np.int16)
        nx = self.nx.reshape(H, S, W, S).mean(axis=(1, 3)) * op
        return mat, tone, pid, nx

def render(mat, tone, pid, nx, front=None, rim=True, sep=True):
    """mat/tone -> RGBA with contact lines between parts, cool rim on the back edge, selective outline."""
    img = np.zeros((H, W, 4), np.uint8)
    op = mat >= 0
    tone = tone.copy()
    if sep:
        for y in range(1, H - 1):
            for x in range(1, W - 1):
                if not op[y, x]: continue
                for dx, dy in ((1, 0), (-1, 0), (0, 1), (0, -1)):
                    q = pid[y + dy, x + dx]
                    if q > pid[y, x] and op[y + dy, x + dx] and mat[y + dy, x + dx] != -1:
                        if front is None or (pid[y, x], q) not in front:
                            tone[y, x] = min(tone[y, x], 0 if mat[y, x] == mat[y + dy, x + dx] else 1)
    for y in range(H):
        for x in range(W):
            if op[y, x]:
                img[y, x, :3] = MATS[MID[mat[y, x]]][tone[y, x]]; img[y, x, 3] = 255
    if rim:
        for y in range(1, H - 1):
            for x in range(1, W - 1):
                if op[y, x] and not op[y, x - 1] and nx[y, x] < -0.25 and not op[y, max(x - 9, 0):x].any():
                    _r = RIM.get(MID[mat[y, x]], tuple(min(255, int(c * .6 + 90)) for c in MATS[MID[mat[y, x]]][3])); _b = MATS[MID[mat[y, x]]][min(tone[y, x] + 1, 4)]; img[y, x, :3] = tuple((a_ * 2 + b_ * 3) // 5 for a_, b_ in zip(_r, _b))
    # outline
    o = img.copy()
    for y in range(1, H - 1):
        for x in range(1, W - 1):
            if op[y, x]: continue
            nb = [(dx, dy) for dx, dy in ((1, 0), (-1, 0), (0, 1), (0, -1)) if op[y + dy, x + dx]]
            if not nb: continue
            dx, dy = nb[0]
            lit = (dy == 1) or (dx == -1 and False)
            m = MID[mat[y + dy, x + dx]]
            if ((dy == 1) or (dx == -1 and dy == 0)) and tone[y + dy, x + dx] >= 3 and not m.startswith(('hair', 'black', 'boot', 'suit', 'gun')):
                c = MATS[m][0]
            else:
                c = OUT
            o[y, x, :3] = c; o[y, x, 3] = 255
    return o

def save_preview(arr, path, scale=8, bg=(46, 48, 62)):
    im = Image.fromarray(arr, 'RGBA')
    b = Image.new('RGBA', im.size, bg + (255,)); b.alpha_composite(im)
    ys, xs = np.where(arr[..., 3] > 0)
    box = (max(xs.min() - 4, 0), max(ys.min() - 4, 0), min(xs.max() + 5, W), min(ys.max() + 5, H))
    b.crop(box).resize(((box[2] - box[0]) * scale, (box[3] - box[1]) * scale), Image.NEAREST).save(path)
