# uni_vegas2.py — общ атлас за Вегас, част 2 (13.12.2026), върху uni_vegas.py (който НЕ се пипа — ползван от заключените caesars/mgm/wynn/bellagio).
#   Добавя свободни „слотове“ в атласа (2048²) за клетки на всяка сграда + готови рисувачи: едноцветна, ивици, стъклена решетка, фасада в цвят,
#   неонова табела (само НАШИ измислени имена), решетка с алфа, LED картина. Без истински имена и лога.
import math
from uni_vegas import *
from uni_atlas10v import font, pishi, neon, krushki_ramka
# свободните места в атласа на vegas_atlas() (проверено: не се застъпват с неговите клетки)
SLOT = dict(e1=(1160, 864, 440, 288), e2=(1608, 864, 440, 288), e3=(1160, 1160, 440, 288), e4=(1608, 1160, 440, 288),
            e5=(1160, 1456, 440, 288), e6=(1608, 1456, 440, 288), e7=(1160, 1752, 440, 288), e8=(1608, 1752, 440, 288),
            y1=(0, 1552, 376, 488), y2=(384, 1552, 376, 488), y3=(768, 1552, 384, 488), y=(0, 1552, 1152, 488),
            z1=(784, 768, 368, 160), z2=(784, 936, 368, 168), w1=(1696, 664, 160, 184), w2=(1864, 664, 176, 184))
def vegas2(ime, seed, fas_col, fas_sv=.5, bandi=(214, 216, 212), kletki=None, krem=False, alfa=False):
    """kletki = {име на клетка: слот}. alfa — атласът става RGBA (всичко плътно, освен клетките, рисувани с прозрачност)."""
    ex = {n: SLOT[s] for n, s in (kletki or {}).items()}; A, rnd, K = vegas_atlas(ime, seed, fas_col, fas_sv, bandi, ex, krem)
    R = list(A.R.items())
    for i, (a, (x, y, w, h)) in enumerate(R):      # застъпване на новите клетки с всички останали
        assert x + w <= 2048 and y + h <= 2048, a
        for b_, (X, Y, W, H) in R[i + 1:]:
            if a in ex or b_ in ex: assert not (x - 4 < X + W and X - 4 < x + w and y - 4 < Y + H and Y - 4 < y + h), ('застъпване', a, b_)
    if alfa: A.D = A.D.convert('RGBA'); A.alfa = True
    return A, rnd, K
def _dg(A, n, d, g): A.put(n, d.convert('RGBA') if A.alfa and d.mode != 'RGBA' else d, g)
def edno(A, n, col, nosht=None, shum=(8, 8, 6, 3), sv=None):
    """Едноцветна клетка; nosht — цвят на светене (или None); sv — прожектор (сила долу, горе)."""
    w, h, d, g, dd, dg, _ = A.cell(n); A.shum(d, np.array(col), *shum, 1)
    if nosht: g.paste(nosht, (0, 0, w, h))
    if sv: A.svetni(d, g, (0, 1), sv)
    _dg(A, n, d, g)
def ivici(A, n, cols, k=8, vert=True, nosht=None, sv=(.5, .4)):
    """Ивици (шатри, тенти): cols се редуват, k ивици; nosht — множител на светене."""
    w, h, d, g, dd, dg, _ = A.cell(n)
    for i in range(k):
        c = cols[i % len(cols)]; r = (i * w / k, 0, (i + 1) * w / k, h) if vert else (0, i * h / k, w, (i + 1) * h / k); dd.rectangle(r, fill=c)
        if nosht: dg.rectangle(r, fill=t3(c, nosht))
    if sv: A.svetni(d, g, (0, 1), sv)
    _dg(A, n, d, g)
def stuklo(A, n, col, kol=8, red=4, ram=None, sv=.35, nc=((255, 220, 160), (255, 236, 200), (220, 230, 255)), dijag=False, odr=(0.5, 0.9)):
    """Стъклена фасада: решетка kol × red, леко различни стъкла, случайно светнали прозорци нощем; dijag — диагонална мрежа (пирамида)."""
    w, h, d, g, dd, dg, _ = A.cell(n, t3(col)); rnd = A.rnd; ram = ram or t3(col, .7); bw, bh = w / kol, h / red
    for j in range(red):
        for i in range(kol):
            x, y = i * bw, j * bh; dd.rectangle((x + 2, y + 2, x + bw - 2, y + bh - 2), fill=t3(col, rnd.uniform(.82, 1.18)))
            if rnd.random() < sv: dg.rectangle((x + 3, y + 3, x + bw - 3, y + bh - 3), fill=t3(nc[int(rnd.integers(0, len(nc)))], rnd.uniform(*odr)))
    [dd.line((i * bw, 0, i * bw, h), fill=ram, width=3) for i in range(kol + 1)]; [dd.line((0, j * bh, w, j * bh), fill=ram, width=4) for j in range(red + 1)]
    if dijag: [dd.line((x, 0, x + h, h), fill=t3(ram, 1.2), width=2) for x in range(-h, w, int(bw * 2))]
    _dg(A, n, d, g)
def fasada(A, n, col, sv=.5, bandi=(214, 216, 212), kol=16, red=4, lenta=10, nc=((255, 226, 170), (255, 240, 210), (230, 236, 255))):
    """Фасада от прозорци (като в uni_vegas.vegas_atlas, но в произволна клетка и цвят)."""
    w, h, d, g, dd, dg, _ = A.cell(n, t3(col, 1.15)); rnd = A.rnd; fh = h / red
    for f in range(red):
        y = f * fh
        for i in range(kol):
            x = i * w / kol; dd.rectangle((x + 2, y + 14, x + w / kol - 2, y + fh - 4), fill=t3(col, rnd.uniform(.86, 1.14)))
            rnd.random() < sv and dg.rectangle((x + 3, y + 16, x + w / kol - 3, y + fh - 6), fill=t3(nc[int(rnd.integers(0, len(nc)))], rnd.uniform(.4, .85)))
        if lenta: dd.rectangle((0, y, w, y + lenta), fill=bandi)
    [dd.line((x, 0, x, h), fill=t3(col, 1.3), width=2) for x in np.arange(0, w, w / kol)]; _dg(A, n, d, g)
def tabela(A, n, redove, fon=(30, 24, 40), ramka=(250, 240, 220), krushki=True, glow=2.2):
    """Неонова табела — redove = [(текст, шрифт, дял от височината, цвят ден, цвят нощ)]; САМО наши измислени имена."""
    neon(A, n, redove, fon, ramka, krushki, 1.0, glow)
def reshetka(A, n, col, krok=48, deb=7, ram=10, kryst=True, nosht=None):
    """Ажурна решетка (алфа = 0 в дупките): рамка + кръстосани диагонали; за Айфеловата кула и колелото."""
    w, h, d, g, dd, dg, _ = A.cell(n, (0, 0, 0)); a = Image.new('RGBA', (w, h), (0, 0, 0, 0)); da = ImageDraw.Draw(a); c = tuple(col) + (255,)
    da.rectangle((0, 0, w - 1, h - 1), outline=c, width=ram)
    for y in range(0, h + 1, krok): da.line((0, y, w, y), fill=c, width=deb)
    if kryst:
        for x in range(-h, w + h, krok): da.line((x, 0, x + krok, krok), fill=c, width=deb - 2)
        for y in range(0, h, krok):
            for x in range(0, w, krok): da.line((x, y, x + krok, y + krok), fill=c, width=deb - 2); da.line((x + krok, y, x, y + krok), fill=c, width=deb - 2)
    if nosht: g.paste(Image.new('RGB', (w, h), nosht), mask=a.split()[3])      # нощем светят самите пръти
    A.put(n, a, g)
def led_kartina(A, n, den=.75):
    """LED картина на сферата (НАШ рисунък): нощно небе, планета с пръстен, луна, звезди и вълни — равноъгълна проекция (u — около, v — отдолу нагоре)."""
    w, h, d, g, dd, dg, _ = A.cell(n, (8, 10, 30)); rnd = A.rnd; I = Image.new('RGB', (w, h), (6, 8, 30)); di = ImageDraw.Draw(I)
    for y in range(h): di.line((0, y, w, y), fill=t3((20 + 60 * (1 - y / h), 10 + 20 * (1 - y / h), 60 + 80 * (y / h))))
    for _ in range(500): x, y, r = rnd.uniform(0, w), rnd.uniform(0, h * .7), rnd.uniform(.8, 2.6); di.ellipse((x - r, y - r, x + r, y + r), fill=(255, 250, 230))
    for cx in (w * .25, w * .75):      # планетата — по една на всяка половина (вижда се отвсякъде)
        cy = h * .42; R = h * .22
        for k in range(30, 0, -1): t = k / 30; di.ellipse((cx - R * t, cy - R * t, cx + R * t, cy + R * t), fill=t3((255, 150, 60), .55 + .5 * (1 - t)))
        for k, c in ((0, (255, 210, 120)), (6, (190, 90, 40)), (12, (255, 230, 170))): di.arc((cx - R * 2.0, cy - R * .5 + k, cx + R * 2.0, cy + R * .5 + k), 160, 380, fill=c, width=5)
    m = (w * .5, h * .3, h * .07); di.ellipse((m[0] - m[2], m[1] - m[2], m[0] + m[2], m[1] + m[2]), fill=(240, 240, 255)); di.ellipse((m[0] - m[2] * .6, m[1] - m[2] * 1.1, m[0] + m[2] * 1.3, m[1] + m[2] * .7), fill=(40, 40, 90))
    for k in range(5):      # вълни долу
        y0 = h * (.78 + k * .045); pts = [(x, y0 + 8 * math.sin(x / w * 12 * math.pi + k)) for x in range(0, w + 1, 8)]; di.line(pts, fill=((60, 200, 255), (120, 90, 255), (255, 90, 200), (60, 230, 180), (255, 220, 120))[k], width=6)
    pishi(di, 'THE ORB', 'goth', w * .5, h * .62, w * .3, h * .08, (255, 255, 255))
    g.paste(I); d.paste(Image.fromarray((np.asarray(I).astype(np.float32) * den).astype(np.uint8)))
    for y in range(0, h, 4): ImageDraw.Draw(d).line((0, y, w, y), fill=(10, 10, 14))      # LED редове (денем)
    _dg(A, n, d, g)
