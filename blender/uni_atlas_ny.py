# uni_atlas_ny.py — общи неща за атласите на Ню Йорк, част 9 (12.12.2026): правоъгълни прозорци с крила и случайна нощна светлина, рустика, надпис.
from uni_atlas3 import *
NOSHT = ((255, 214, 150), (255, 196, 120), (250, 230, 190), (210, 220, 255))
def okno(dd, dg, rnd, x0, y0, x1, y1, ram=(236, 232, 222), st=(52, 62, 74), t=4, krila=2, red=1, pal=0.6, ostra=None, lit=None):
    """Прозорец: рамка, стъкло с отблясък, крила; нощем свети с вероятност pal (различни тонове)."""
    if t: dd.rectangle((x0 - t, y0 - t, x1 + t, y1 + t), fill=t3(ram, 1.08)); dd.line((x0 - t, y1 + t, x1 + t, y1 + t), fill=t3(ram, .6), width=2)
    dd.rectangle((x0, y0, x1, y1), fill=st); dd.polygon([(x0, y0), (x0 + (x1 - x0) * .55, y0), (x0, y0 + (y1 - y0) * .5)], fill=t3(st, 1.25))
    sv = (rnd.random() < pal) if lit is None else lit
    if sv: c = NOSHT[int(rnd.integers(0, len(NOSHT)))]; dg.rectangle((x0, y0, x1, y1), fill=t3(c, rnd.uniform(.65, 1.0)))
    for k in range(1, krila): x = x0 + (x1 - x0) * k / krila; dd.line((x, y0, x, y1), fill=t3(ram, .9), width=max(2, t // 2)); dg.line((x, y0, x, y1), fill=(0, 0, 0), width=max(2, t // 2))
    for k in range(1, red + 1): y = y0 + (y1 - y0) * k / (red + 1); dd.line((x0, y, x1, y), fill=t3(ram, .9), width=max(2, t // 2)); dg.line((x0, y, x1, y), fill=(0, 0, 0), width=max(2, t // 2))
def rustika(d, krok, sh=0.62, sv=1.18, vert=0, off=0):
    """Хоризонтални (и по желание вертикални, на шахмат) фуги на рустиката: сянка отдолу, светлина отгоре."""
    w, h = d.size; img = np.asarray(d).astype(np.float32)
    for i, y in enumerate(range(off, h, krok)):
        img[y:y + 3] *= sh; img[y + 3:y + 5] *= sv
        if vert:
            for x in range((i % 2) * vert // 2, w, vert): img[y:y + krok, x:x + 2] *= sh; img[y:y + krok, x + 2:x + 3] *= sv
    d.paste(Image.fromarray(np.clip(img, 0, 255).astype(np.uint8)))
def nadpis(d, tekst, box, cvyat=(60, 54, 48), shrift=SH):
    """Врязан надпис, вписан в box (x0, y0, x1, y1)."""
    x0, y0, x1, y1 = box; dd = ImageDraw.Draw(d); s = int(y1 - y0)
    while s > 6:
        F = ImageFont.truetype(shrift, s)
        if dd.textlength(tekst, F) <= x1 - x0: break
        s -= 1
    tw = dd.textlength(tekst, F); x = (x0 + x1 - tw) / 2; y = y0 + (y1 - y0 - s) / 2 - s * .12
    dd.text((x + 1, y + 1), tekst, font=F, fill=t3(cvyat, 2.6)); dd.text((x, y), tekst, font=F, fill=cvyat)
