"""Shared kit for hi-bit backdrops: flat pixel-art albedo + coloured light pass + bloom + wet mirror."""
import numpy as np
from PIL import Image
from scipy import ndimage as ndi
W, H = 320, 180
yy, xx = np.mgrid[0:H, 0:W].astype(np.float32)
def C(r, g, b): return np.array([r, g, b], np.float32) / 255
def noise(scale, amp, seed=0):
    r = np.random.default_rng(seed).random((H // scale + 2, W // scale + 2)).astype(np.float32)
    return 1 + (ndi.zoom(r, scale, order=1)[:H, :W] - 0.5) * 2 * amp
F5 = {'E': ["11111", "10000", "10000", "11110", "10000", "10000", "11111"], 'N': ["10001", "11001", "10101", "10101", "10011", "10001", "10001"],
      'G': ["01110", "10001", "10000", "10111", "10001", "10001", "01110"], 'I': ["111", "010", "010", "010", "010", "010", "111"],
      '3': ["11110", "00001", "00001", "01110", "00001", "00001", "11110"], '1': ["010", "110", "010", "010", "010", "010", "111"], ' ': ["00"] * 7,
      'O': ["01110", "10001", "10001", "10001", "10001", "10001", "01110"], 'K': ["10001", "10010", "10100", "11000", "10100", "10010", "10001"],
      'R': ["11110", "10001", "10001", "11110", "10100", "10010", "10001"], 'P': ["11110", "10001", "10001", "11110", "10000", "10000", "10000"],
      '4': ["10010", "10010", "10010", "11111", "00010", "00010", "00010"], '6': ["01110", "10000", "10000", "11110", "10001", "10001", "01110"],
      'D': ["11110", "10001", "10001", "10001", "10001", "10001", "11110"], 'L': ["10000"] * 6 + ["11111"], 'S': ["01111", "10000", "10000", "01110", "00001", "00001", "11110"],
      'F': ["11111", "10000", "10000", "11110", "10000", "10000", "10000"], 'H': ["10001", "10001", "10001", "11111", "10001", "10001", "10001"],
      'T': ["11111", "00100", "00100", "00100", "00100", "00100", "00100"], 'A': ["01110", "10001", "10001", "11111", "10001", "10001", "10001"],
      'C': ["01110", "10001", "10000", "10000", "10000", "10001", "01110"], 'U': ["10001"] * 6 + ["01110"], 'M': ["10001", "11011", "10101", "10101", "10001", "10001", "10001"],
      'Y': ["10001", "10001", "01010", "00100", "00100", "00100", "00100"],
      '0': ["01110", "10001", "10011", "10101", "11001", "10001", "01110"], '8': ["01110", "10001", "10001", "01110", "10001", "10001", "01110"]}
F3 = {'M': ["101", "111", "111", "101", "101"], 'E': ["111", "100", "110", "100", "111"], 'D': ["110", "101", "101", "101", "110"], 'I': ["1"] * 5,
      'C': ["111", "100", "100", "100", "111"], 'K': ["101", "101", "110", "101", "101"], 'N': ["111", "101", "101", "101", "101"], 'O': ["111", "101", "101", "101", "111"],
      '3': ["111", "001", "011", "001", "111"], '1': ["01", "11", "01", "01", "01"], ' ': ["0"] * 5, 'R': ["110", "101", "110", "101", "101"], 'L': ["100"] * 4 + ["111"],
      'V': ["101", "101", "101", "101", "010"], '0': ["111", "101", "101", "101", "111"], '8': ["111", "101", "111", "101", "111"], 'P': ["111", "101", "111", "100", "100"],
      'S': ["111", "100", "111", "001", "111"], 'A': ["111", "101", "111", "101", "101"], 'T': ["111", "010", "010", "010", "010"], 'H': ["101", "101", "111", "101", "101"],
      'F': ["111", "100", "110", "100", "100"], 'U': ["101", "101", "101", "101", "111"], '4': ["101", "101", "111", "001", "001"], '6': ["111", "100", "111", "101", "111"],
      'X': ["101", "101", "010", "101", "101"], 'W': ["101", "101", "111", "111", "101"], 'B': ["110", "101", "110", "101", "110"], 'G': ["111", "100", "101", "101", "111"], ':': ["0", "1", "0", "1", "0"]}
def twidth(s, font, sx=1, gap=1): return sum(len(font[ch][0]) * sx + gap for ch in s) - gap

class Scene:
    def __init__(self, seed=1):
        self.alb = np.zeros((H, W, 3), np.float32); self.emi = np.zeros((H, W, 3), np.float32)
        self.selfl = np.zeros((H, W), np.float32); self.L = np.zeros((H, W, 3), np.float32)
        self.occ = np.ones((H, W), np.float32); self.rng = np.random.default_rng(seed)
    # ---- drawing
    def rect(self, x0, y0, x1, y1, c, tex=None, emi=False):
        x0, y0, x1, y1 = max(x0, 0), max(y0, 0), min(x1, W), min(y1, H)
        a = self.emi if emi else self.alb
        a[y0:y1, x0:x1] = c if tex is None else c * tex[y0:y1, x0:x1, None]
        if not emi: self.emi[y0:y1, x0:x1] = 0
    def box(self, x0, y0, x1, y1, c, hi=1.3, lo=.6, tex=None):
        x0, y0, x1, y1 = max(x0, 0), max(y0, 0), min(x1, W), min(y1, H)
        self.rect(x0, y0, x1, y1, c, tex); self.alb[y0, x0:x1] *= hi; self.alb[y0:y1, x0] *= (hi + 1) / 2
        self.alb[y1 - 1, x0:x1] *= lo; self.alb[y0:y1, x1 - 1] *= (lo + 1) / 2
    def mul(self, x0, y0, x1, y1, k): self.alb[max(y0, 0):y1, max(x0, 0):x1] *= k
    def disc(self, cx, cy, r, c, emi=False, ry=None):
        m = np.hypot(xx - cx, (yy - cy) * (r / (ry or r))) < r
        (self.emi if emi else self.alb)[m] = c
        if not emi: self.emi[m] = 0
        return m
    def line(self, x0, y0, x1, y1, c, emi=False, w=1):
        n = int(max(abs(x1 - x0), abs(y1 - y0), 1))
        for i in range(n + 1):
            x = int(round(x0 + (x1 - x0) * i / n)); y = int(round(y0 + (y1 - y0) * i / n))
            if 0 <= x < W and 0 <= y < H:
                (self.emi if emi else self.alb)[y:y + w, x:x + w] = c
                if not emi: self.emi[y:y + w, x:x + w] = 0
    def cable(self, x0, y0, x1, y1, sag, c=None):
        c = C(14, 14, 20) if c is None else c
        for x in range(x0, x1 + 1):
            t = (x - x0) / max(x1 - x0, 1); y = int(round(y0 + (y1 - y0) * t + sag * 4 * t * (1 - t)))
            if 0 <= y < H and 0 <= x < W: self.alb[y, x] = c; self.emi[y, x] = 0; self.selfl[y, x] = 0
    def text(self, s, x, y, c, font=F5, sx=1, sy=1, gap=1, emi=False):
        a = self.emi if emi else self.alb
        for ch in s:
            g = font[ch]
            for r, row in enumerate(g):
                for k, v in enumerate(row):
                    if v == '1': a[y + r * sy:y + r * sy + sy, x + k * sx:x + k * sx + sx] = c
            x += len(g[0]) * sx + gap
        return x
    def bricks(self, x0, y0, x1, y1, tones, mortar, bw=8, seed=0):
        r = np.random.default_rng(seed)
        for row, y in enumerate(range(y0, y1, 3)):
            off = bw // 2 if row % 2 else 0
            for x in range(x0 - bw + off, x1, bw):
                c = tones[r.integers(0, len(tones))] * r.uniform(.9, 1.08)
                xa, xb = max(x, x0), min(x + bw - 1, x1)
                if xb > xa: self.alb[y:min(y + 2, y1), xa:xb] = c
            if y + 2 < y1: self.alb[y + 2, x0:x1] = mortar
            for x in range(x0 - bw + off + bw - 1, x1, bw):
                if x0 <= x < x1: self.alb[y:min(y + 2, y1), x] = mortar
        self.emi[y0:y1, x0:x1] = 0
    def tiles(self, x0, y0, x1, y1, c, grout, tw=6, th=6, seed=0, jitter=.08):
        r = np.random.default_rng(seed)
        for y in range(y0, y1, th):
            for x in range(x0, x1, tw):
                k = r.uniform(1 - jitter, 1 + jitter)
                cc = c * k if r.random() > .04 else c * .7
                self.alb[y:min(y + th, y1), x:min(x + tw, x1)] = cc
                self.alb[y, x:min(x + tw, x1)] = grout; self.alb[y:min(y + th, y1), x] = grout
        self.emi[y0:y1, x0:x1] = 0
    def streaks(self, x0, x1, ys, n, lo=.62, maxlen=50):
        for _ in range(n):
            x = self.rng.integers(x0, x1); y0 = int(self.rng.choice(ys)); ln = int(self.rng.integers(8, maxlen))
            seg = self.alb[y0:y0 + ln, x]; seg *= np.linspace(lo, 1, ln)[:seg.shape[0], None]
    # ---- light
    def point(self, x, y, r, col, k, sy=1.0, cone=None, mask=None):
        d = np.hypot(xx - x, (yy - y) * sy)
        v = k / (1 + (d / r) ** 2)
        if cone == 'down': v = v * np.clip((yy - y) / 5, 0, 1)
        if mask is not None: v = v * mask
        self.L += v[..., None] * np.array(col, np.float32)
    def wash(self, mask, col, k): self.L += (mask * k)[..., None] * np.array(col, np.float32)
    def finish(self, name, amb, inter=(1.1, .98, .82), bloom=(.5, .3), wet=None, vign=.22, fog=None, bloom_src=None, gamma=1.06):
        a = np.array(amb, np.float32)
        img = self.alb * np.where(self.selfl[..., None] > 0, np.array(inter, np.float32), (a + self.L) * self.occ[..., None]) + self.emi
        src = self.emi.copy()
        if bloom_src is not None: src += img * bloom_src[..., None]
        bl = np.dstack([ndi.gaussian_filter(src[..., k], 3.5) for k in range(3)]) * bloom[0] + np.dstack([ndi.gaussian_filter(src[..., k], 10) for k in range(3)]) * bloom[1]
        img = img + bl
        if fog is not None:
            f, col = fog; img = img * (1 - f[..., None]) + np.array(col, np.float32) * f[..., None]
        if wet is not None:
            y0, base, pud_seed, kk = wet
            r2 = np.random.default_rng(5); ref = np.zeros_like(img)
            for y in range(y0, H):
                sy = int(np.clip(y0 - (y - y0) * kk, 0, y0 - 1))
                ref[y] = np.roll(img[sy], int(np.sin(y * 2.1) * 1.3 + r2.normal(0, .6)), axis=0)
            ref = np.dstack([ndi.gaussian_filter1d(ref[..., k], 1.0, axis=0) for k in range(3)])
            wm = np.zeros((H, W), np.float32); wm[y0:] = base
            pud = (noise(14, 1.0, pud_seed) > 1.22) & (yy >= y0 + 3)
            wm[pud] = min(base * 2.6, .8)
            img[y0:] = img[y0:] * (1 - wm[y0:, :, None] * .6) + ref[y0:] * wm[y0:, :, None]
        v = 1 - vign * (((xx - W / 2) / (W / 2)) ** 2 * .7 + ((yy - H / 2) / (H / 2)) ** 2 * .5)
        img *= v[..., None]
        out = (np.clip(img, 0, 1) ** (1 / gamma) * 255).astype(np.uint8)
        Image.fromarray(out).save(f'bg_{name}.png')
        Image.fromarray(out).resize((W * 3, H * 3), Image.NEAREST).save(f'bg_{name}_3x.png')
        return out
