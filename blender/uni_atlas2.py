# uni_atlas2.py — релефи (каменни фигури, фризове, розети) за атласите на уникалните сгради: рисува се височина, от нея светлосянка.
from uni_atlas import *
from PIL import ImageFilter, ImageFont
import math
SH = '/usr/share/fonts/truetype/dejavu/DejaVuSans-Bold.ttf'
def relef(d, risuvay, k=3.2, mek=1.3, osn=70):
    """Върху вече шуменото изображение d (RGB): risuvay(draw) рисува височината 0…255 → d се засенчва като барелеф (светлина горе-ляво)."""
    w, h = d.size; H = Image.new('L', (w, h), osn); risuvay(ImageDraw.Draw(H)); f = lambda r: np.asarray(H.filter(ImageFilter.GaussianBlur(r))).astype(np.float32) / 255
    a, b = f(mek), f(9); s = a - np.roll(np.roll(a, 2, 0), 2, 1); s[:2] = 0; s[:, :2] = 0; m = np.clip(0.97 + k * s + 0.75 * np.clip(a - b, -0.35, 0.3), 0.34, 1.32)
    d.paste(Image.fromarray(np.clip(np.asarray(d).astype(np.float32) * m[..., None], 0, 255).astype(np.uint8)))
def chovek(dr, x, y, h, rnd, f=None):
    """Релефна фигура: стъпила на y, висока h."""
    f = f or int(rnd.integers(175, 245)); n = rnd.uniform(-0.12, 0.12) * h; e = lambda cx, cy, rx, ry, c: dr.ellipse((cx - rx, cy - ry, cx + rx, cy + ry), fill=c)
    dr.polygon([(x - 0.15 * h, y), (x + 0.15 * h, y), (x + n + 0.10 * h, y - 0.52 * h), (x + n - 0.10 * h, y - 0.52 * h)], fill=f - 25)
    for q in (-0.06, 0.02, 0.09): dr.line((x + q * h * 1.5, y, x + n + q * h, y - 0.5 * h), fill=f - 70, width=max(1, int(h * 0.02)))
    dr.polygon([(x + n - 0.09 * h, y - 0.48 * h), (x + n + 0.09 * h, y - 0.48 * h), (x + n + 0.14 * h, y - 0.80 * h), (x + n - 0.14 * h, y - 0.80 * h)], fill=f); e(x + n * 1.1, y - 0.90 * h, 0.065 * h, 0.085 * h, f)
    for s in (-1, 1): a = rnd.uniform(-0.5, 0.9); x1, y1 = x + n + s * 0.13 * h, y - 0.77 * h; x2, y2 = x1 + s * 0.17 * h * math.cos(a), y1 - 0.17 * h * math.sin(a) + 0.05 * h; dr.line((x1, y1, x2, y2), fill=f, width=max(2, int(h * 0.06))); dr.line((x2, y2, x2 + s * 0.12 * h, y2 - rnd.uniform(-0.15, 0.2) * h), fill=f, width=max(2, int(h * 0.05)))
def tylpa(dr, w, h, y, hh, n, rnd):
    for i in range(n): chovek(dr, (i + 0.5) * w / n + rnd.uniform(-0.1, 0.1) * w / n, y, hh * rnd.uniform(0.86, 1.04), rnd)
def kon(dr, x, y, h, f=215, s=1):
    e = lambda cx, cy, rx, ry: dr.ellipse((x + s * cx * h - rx * h, y - cy * h - ry * h, x + s * cx * h + rx * h, y - cy * h + ry * h), fill=f); e(0, 0.52, 0.34, 0.15); e(0.40, 0.78, 0.09, 0.16); e(0.50, 0.88, 0.12, 0.06)
    for q in (-0.26, -0.16, 0.2, 0.3): dr.line((x + s * q * h, y - 0.5 * h, x + s * (q + 0.06) * h, y), fill=f - 15, width=max(2, int(0.06 * h)))
def ramka(dr, w, h, t, f=235): dr.rectangle((0, 0, w - 1, h - 1), outline=f, width=t); dr.rectangle((t + 3, t + 3, w - t - 4, h - t - 4), outline=40, width=2)
def patina(A, d, n, k=(0.86, 0.97), r=(3, 13)):      # потеци от дъжд
    a = np.asarray(d).astype(np.float32); h, w = a.shape[:2]; yy, xx = np.mgrid[0:h, 0:w]
    for _ in range(n): x, y, rx, ry = A.rnd.uniform(0, w), A.rnd.uniform(0, h), A.rnd.uniform(*r), A.rnd.uniform(*r) * 7; a *= (1 - (1 - A.rnd.uniform(*k)) * np.exp(-(((xx - x) / rx) ** 2 + ((yy - y) / ry) ** 2)))[..., None]
    d.paste(Image.fromarray(np.clip(a, 0, 255).astype(np.uint8)))
def kaneli(d, col, n=8, k=0.30):      # канелюри на колона
    w, h = d.size; x = (np.arange(w) + 0.5) / w * n * 2 * math.pi; m = 0.97 + k * np.sin(x) * 0.5 - k * 0.6 * (np.cos(x) > 0.7); a = np.asarray(d).astype(np.float32) * m[None, :, None]; d.paste(Image.fromarray(np.clip(a, 0, 255).astype(np.uint8)))
