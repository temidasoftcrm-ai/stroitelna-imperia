# uni_atlas.py — общи инструменти за атласите на „Нови сгради — уникални“ (11.12.2026; извадени от nash_atlas_empire.py, който е ТОП и не се пипа).
import json, os
import numpy as np
from PIL import Image, ImageDraw
HERE = os.path.dirname(os.path.abspath(__file__))
t3 = lambda c, k=1.0: tuple(int(min(255, max(0, v * k))) for v in c)
class Atlas:
    """Карти: ден (RGB или RGBA), нощ (готова емисия), по желание nightdata (R тип, G номер/височина, B номер/сила — за empirenight.js)."""
    def __init__(s, ime, R, size=2048, seed=1, fon=(150, 148, 142), alfa=False, nd=False):
        s.ime, s.R, s.S, s.alfa = ime, R, size, alfa; s.rnd = np.random.default_rng(seed)
        s.D = Image.new('RGBA' if alfa else 'RGB', (size, size), fon + ((255,) if alfa else ())); s.N = Image.new('RGB', (size, size)); s.ND = np.zeros((size, size, 3), np.uint8) if nd else None
    def cell(s, n, fon=None):
        _, _, w, h = s.R[n]; d = Image.new(s.D.mode, (w, h), (fon or (0, 0, 0)) + ((255,) if s.alfa and len(fon or ()) < 4 else ())); g = Image.new('RGB', (w, h))
        return w, h, d, g, ImageDraw.Draw(d), ImageDraw.Draw(g), np.zeros((h, w, 3), np.uint8)
    def put(s, n, d, g=None, nd=None, p=4):
        x, y, w, h = s.R[n]
        def lepi(a):
            e = np.pad(np.asarray(a), ((p, p), (p, p), (0, 0)), 'edge'); x0, y0 = max(0, x - p), max(0, y - p); return Image.fromarray(e[y0 - (y - p):, x0 - (x - p):]), (x0, y0)
        s.D.paste(*lepi(d))
        if g is not None: s.N.paste(*lepi(g))
        if s.ND is not None and nd is not None: im, (x0, y0) = lepi(nd); a = np.asarray(im); hh, ww = min(a.shape[0], s.S - y0), min(a.shape[1], s.S - x0); s.ND[y0:y0 + hh, x0:x0 + ww] = a[:hh, :ww]
    def shum(s, im, col, red=12, blok=32, petna=4.5, zarno=1.6, fuga=0.94):
        """Камък/тухла: блокове с леко различен тон, зърно и едва видими фуги."""
        w, h = im.size; a = np.zeros((h, w, 3), np.float32); a[:] = col; b = s.rnd.normal(0, petna, (h // red + 1, w // blok + 2)); off = (np.arange(h) // red % 2) * (blok // 2)
        k = np.repeat(np.repeat(b, red, 0), blok, 1)[:h]; a += np.stack([np.roll(k[i], off[i])[:w] for i in range(h)])[..., None]; a += s.rnd.normal(0, zarno, (h, w, 1)); a[::red] *= fuga
        r = Image.fromarray(np.clip(a, 0, 255).astype(np.uint8)); im.paste(r if im.mode == 'RGB' else r.convert('RGBA'))
    def svetni(s, d, g, zona=(0, 1), sila=(0.9, 0.6), cvyat=((1.0, 0.8, 0.52), (1.0, 0.8, 0.52)), maska=None, base=0.10):
        """Прожектор върху материала: силата и цветът — от долу нагоре."""
        a = np.asarray(d.convert('RGB')).astype(np.float32) / 255; h = a.shape[0]; v = (1 - (np.arange(h) + 0.5) / h)[:, None]; lum = a @ np.array((0.299, 0.587, 0.114))
        k = sila[0] + (sila[1] - sila[0]) * v; c = np.array(cvyat[0]) * (1 - v) + np.array(cvyat[1]) * v; fl = c[:, None] * (k * (base + 1.15 * lum ** 1.6))[..., None]
        G = np.asarray(g).astype(np.float32) / 255; m = np.ones(lum.shape, bool) if maska is None else maska; G = G.copy(); G[m] = np.maximum(G[m], np.clip(fl[m], 0, 1)); g.paste(Image.fromarray((G * 255).astype(np.uint8)))
    def zapishi(s):
        o = os.path.join(HERE, 'out', 'atlas_' + s.ime); s.D.save(o + '.png'); s.N.save(o + '_nosht.png')
        if s.ND is not None: Image.fromarray(s.ND).save(o + '_nightdata.png')
        json.dump(dict(size=s.S, rects=s.R), open(o + '.json', 'w')); print('OK атлас', s.ime)
def webp(ime):
    """out/atlas_<име>*.png → out/<име>/*.webp"""
    o = os.path.join(HERE, 'out', ime); os.makedirs(o, exist_ok=True)
    for suf, k in (('', dict(quality=88)), ('_nosht', dict(quality=84)), ('_nightdata', dict(lossless=True))):
        p = os.path.join(HERE, 'out', f'atlas_{ime}{suf}.png')
        if os.path.exists(p): Image.open(p).save(os.path.join(o, f'atlas_{ime}{suf}.webp'), method=6, **k)
