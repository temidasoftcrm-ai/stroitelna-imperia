# uni_atlas3.py — прозорци с арки (обли и готически) и готова каменна клетка за атласите (11.12.2026).
from uni_atlas2 import *
def arka(x0, y0, x1, y1, ostra=False, n=14):
    """Контур на отвор: правоъгълник с арка отгоре (y надолу; y0 е върхът)."""
    w = x1 - x0
    if ostra: ys = y0 + w * 0.95; L = [(x1 - w * math.cos(t) * 1.0, ys - w * 0.95 * math.sin(t) / math.sin(math.pi / 3)) for t in np.linspace(0, math.pi / 3, n)]; return [(x0, y1)] + [(x, y) for x, y in L] + [(x0 + x1 - x, y) for x, y in L[::-1]] + [(x1, y1)]
    ys = y0 + w / 2; return [(x0, y1)] + [((x0 + x1) / 2 - w / 2 * math.cos(t), ys - w / 2 * math.sin(t)) for t in np.linspace(0, math.pi, n)] + [(x1, y1)]
def proz(dd, dg, x0, y0, x1, y1, ram, st=(50, 58, 66), sv=(255, 200, 120), t=5, ostra=False, pr=0, red=0, sramka=1.12):
    """Прозорец: рамка, стъкло, нощна светлина, прътове."""
    if t: dd.polygon(arka(x0 - t, y0 - t, x1 + t, y1, ostra), fill=t3(ram, sramka)); dd.line(arka(x0 - t, y0 - t, x1 + t, y1, ostra), fill=t3(ram, 0.66), width=2)
    dd.polygon(arka(x0, y0, x1, y1, ostra), fill=st)
    if sv: dg.polygon(arka(x0, y0, x1, y1, ostra), fill=sv)
    for k in range(1, pr + 1): x = x0 + (x1 - x0) * k / (pr + 1); dd.line((x, y0 + (x1 - x0) * 0.3, x, y1), fill=t3(ram, 0.9), width=max(2, t // 2)); sv and dg.line((x, y0 + (x1 - x0) * 0.3, x, y1), fill=t3(sv, 0.3), width=max(2, t // 2))
    for k in range(1, red + 1): y = y0 + (x1 - x0) * 0.4 + (y1 - y0 - (x1 - x0) * 0.4) * k / (red + 1); dd.line((x0, y, x1, y), fill=t3(ram, 0.75), width=2); sv and dg.line((x0, y, x1, y), fill=t3(sv, 0.35), width=2)
class Kam:
    """Каменни клетки с общ тон T и прожекторна светлина LZ."""
    def __init__(s, A, T, LZ): s.A, s.T, s.LZ = A, np.array(T, float), LZ
    def st(s, n, k=1.0, red=24, blok=64, sm=5, fuga=0.9): w, h, d, g, _, dg, _n = s.A.cell(n); s.A.shum(d, s.T * k, red, blok, sm, 1.8, fuga); return w, h, d, g, ImageDraw.Draw(d), dg
    def kr(s, n, d, g, sila=(0.7, 0.45)):
        m = np.asarray(g).sum(2) < 60; s.A.svetni(d, g, (0, 1), sila, s.LZ, m, base=0.12); s.A.put(n, d, g)
