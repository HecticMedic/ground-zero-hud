"""Text-box portraits cut from the double-size sprites, so the face in the box is the face on screen."""
import sys, glob, os, numpy as np
from PIL import Image
BG = dict(dec=(58, 40, 44), keys=(44, 34, 70), keys_home=(44, 34, 70), rina=(52, 58, 44), mateo=(62, 54, 40), rooster=(64, 40, 36), nico=(36, 50, 70), agnes=(40, 58, 74), dell=(60, 52, 46))
KIND = dict(ganger=(64, 38, 34), soldier=(38, 44, 54), suit=(44, 42, 58), borg=(34, 46, 50), saint=(54, 50, 40))
def portrait(name, src='out2', n=42):
    a = np.array(Image.open(f'{src}/{name}_stand.png'))[:, :192]
    ys, xs = np.where(a[..., 3] > 0); top = ys.min()
    hx = xs[ys < top + 26]; cx = int(round((hx.min() + hx.max()) / 2)) + 1
    y0 = max(top - 4, 0); x0 = cx - n // 2
    crop = a[y0:y0 + n, x0:x0 + n]
    bg = BG.get(name) or KIND.get(name.rstrip('0123456789'), (48, 48, 56))
    out = np.zeros((n, n, 3), np.float32)
    for y in range(n): out[y] = np.array(bg) * (1.12 - .3 * y / n) * (1.0 if (y // 2) % 2 else .94)
    al = crop[..., 3:4] / 255.0; out = out * (1 - al) + crop[..., :3] * al
    im = Image.fromarray(out.clip(0, 255).astype(np.uint8)).resize((n * 3, n * 3), Image.NEAREST)
    full = Image.new('RGB', (128, 128), tuple(int(c * .5) for c in bg)); full.paste(im, (1, 1)); return full
if __name__ == '__main__':
    names = sorted({os.path.basename(f)[:-10] for f in glob.glob('out2/*_stand.png')})
    os.makedirs('por2', exist_ok=True)
    for nme in names: portrait(nme).save(f'por2/{nme}.png')
    show = ['dec', 'keys', 'keys_home', 'rina', 'mateo', 'rooster', 'nico', 'agnes', 'dell', 'ganger1', 'soldier1', 'saint1']
    s = Image.new('RGB', (128 * 6, 128 * 2))
    for i, nme in enumerate(show): s.paste(Image.open(f'por2/{nme}.png'), ((i % 6) * 128, (i // 6) * 128))
    s.resize((s.width * 2, s.height * 2), Image.NEAREST).save('t/por2.png'); print(len(names))
