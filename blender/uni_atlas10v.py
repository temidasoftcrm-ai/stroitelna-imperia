# uni_atlas10v.py — общо за атласите на част 10 (Кони Айлънд, 12.12.2026), върху uni_atlas3.py:
#   вписан текст с шрифт, неонови табели (ден — боядисана табела, нощ — светещ текст и рамка от крушки), линии/крушки в RGBA клетки.
from uni_atlas3 import *
from PIL import ImageFont, ImageFilter
FD = '/usr/share/fonts/opentype/urw-base35/'; DJ = '/usr/share/fonts/truetype/dejavu/'
FN = dict(sans=FD + 'NimbusSans-Bold.otf', sansi=FD + 'NimbusSans-BoldItalic.otf', narrow=FD + 'NimbusSansNarrow-Bold.otf', goth=FD + 'URWGothic-Demi.otf', serif=FD + 'C059-Bold.otf',
          book=FD + 'URWBookman-Demi.otf', script=FD + 'Z003-MediumItalic.otf', dj=DJ + 'DejaVuSans-Bold.ttf')
def font(k, s): return ImageFont.truetype(FN[k], max(6, int(s)))
def pishi(dr, txt, k, cx, cy, maxw, maxh, fill, stroke=0, sf=(0, 0, 0)):
    """Текст, вписан в maxw × maxh, центриран в (cx, cy)."""
    s = maxh * 1.4
    while s > 6:
        f = font(k, s); bb = dr.textbbox((0, 0), txt, font=f, stroke_width=stroke)
        if bb[2] - bb[0] <= maxw and bb[3] - bb[1] <= maxh: break
        s *= .94
    dr.text((cx - (bb[2] - bb[0]) / 2 - bb[0], cy - (bb[3] - bb[1]) / 2 - bb[1]), txt, font=f, fill=fill, stroke_width=stroke, stroke_fill=sf)
def krushki_ramka(dd, dg, w, h, m, krok, cd=(255, 236, 190), cn=(255, 226, 150), r=4):
    """Рамка от крушки на m пиксела от ръба: денем бледи, нощем светят."""
    pts = [(x, y) for x in np.arange(m, w - m + 1, krok) for y in (m, h - m)] + [(x, y) for y in np.arange(m + krok, h - m, krok) for x in (m, w - m)]
    for x, y in pts: dd.ellipse((x - r, y - r, x + r, y + r), fill=cd); dg.ellipse((x - r - 1, y - r - 1, x + r + 1, y + r + 1), fill=cn)
def neon(A, n, redove, fon, ramka=(250, 240, 220), krushki=True, den=1.0, glow=2.2, opaque=True):
    """Табела: redove = [(текст, шрифт, дял от височината, цвят ден, цвят нощ)]. Нощ: светещ текст с ореол + крушките."""
    _, _, w, h = A.R[n]; d = Image.new('RGB', (w, h), fon); g = Image.new('RGB', (w, h)); dd, dg = ImageDraw.Draw(d), ImageDraw.Draw(g)
    dd.rectangle((0, 0, w - 1, h - 1), outline=ramka, width=max(3, h // 22)); m = max(8, h // 9)
    tot = sum(r[2] for r in redove); y = h * (1 - tot) / 2; T = Image.new('RGB', (w, h)); dt = ImageDraw.Draw(T)
    for t, k, fr, cd, cn in redove:
        pishi(dd, t, k, w / 2, y + fr * h / 2, w - 2.6 * m, fr * h * .8, cd, 2, t3(cd, .45)); pishi(dt, t, k, w / 2, y + fr * h / 2, w - 2.6 * m, fr * h * .8, cn, 1, cn); y += fr * h
    G = np.asarray(T).astype(np.float32); B_ = np.asarray(T.filter(ImageFilter.GaussianBlur(h / 22))).astype(np.float32); g.paste(Image.fromarray(np.clip(G * .95 + B_ * glow * .6, 0, 255).astype(np.uint8)))
    dg = ImageDraw.Draw(g)
    if krushki: krushki_ramka(dd, dg, w, h, m * .55, max(14, h // 7), r=max(2, h // 40))
    if den != 1.0: d = Image.fromarray(np.clip(np.asarray(d).astype(np.float32) * den, 0, 255).astype(np.uint8))
    if A.alfa: d = d.convert('RGBA')
    A.put(n, d, g)
def lin(dd, a, b, w, c): dd.line((*a, *b), fill=c if len(c) == 4 else c + (255,), width=int(max(1, w)))
