# Атлас за НАШИЯ курорт „Obsidian Pyramid“ (по Luxor, без имена и лога): тъмно стъкло с диагонална мрежа, пясъчник, лицето на сфинкса, йероглифи (измислени знаци), лъчът. python3 nash_atlas_luxor.py
from uni_vegas2 import *
A, rnd, K = vegas2('luxor', 1993, (40, 44, 56), .35, (60, 62, 70), dict(piram='e1', piram2='e2', pesyk='e3', lice='e4', nemes='e5', hierogl='e6', luch='w1', vhod2='e7'))
stuklo(A, 'piram', (52, 58, 74), 8, 4, (96, 100, 112), .2, dijag=True); stuklo(A, 'piram2', (40, 44, 58), 8, 4, (22, 24, 30), .45)
PS = np.array((204, 176, 128))
w, h, d, g, dd, dg, _ = A.cell('pesyk'); A.shum(d, PS, 18, 40, 6, 3, .9); A.svetni(d, g, (0, 1), (.7, .45), ((1, .85, .6),) * 2); A.put('pesyk', d, g)
# лицето на сфинкса (стилизирано, наше): очи с черна линия, нос, уста, брада с ивици
w, h, d, g, dd, dg, _ = A.cell('lice'); A.shum(d, PS * 1.03, 12, 24, 4, 2, .98); cx = w / 2
for s in (-1, 1): dd.polygon([(cx + s * 40, 92), (cx + s * 92, 86), (cx + s * 100, 96), (cx + s * 44, 104)], fill=(40, 34, 30)); dd.ellipse((cx + s * 66 - 9, 88, cx + s * 66 + 9, 102), fill=(236, 226, 200)); dd.line((cx + s * 36, 70, cx + s * 100, 62), fill=(120, 96, 66), width=6)
dd.polygon([(cx - 12, 108), (cx + 12, 108), (cx + 20, 168), (cx - 20, 168)], fill=t3(PS, .84)); dd.line((cx - 34, 196, cx + 34, 196), fill=(110, 80, 56), width=6)
dd.rectangle((cx - 22, 226, cx + 22, h), fill=t3(PS, .9)); [dd.line((cx - 22, y, cx + 22, y), fill=t3(PS, .66), width=3) for y in range(232, h, 10)]
A.svetni(d, g, (0, 1), (.75, .5), ((1, .85, .6),) * 2); A.put('lice', d, g)
ivici(A, 'nemes', ((206, 178, 128), (170, 140, 96)), 14, True, None, (.7, .5))
w, h, d, g, dd, dg, _ = A.cell('hierogl'); A.shum(d, PS * .98, 24, 48, 5, 2, .92)
for x in range(20, w - 20, 54):      # измислени знаци в колони (не истински надписи)
    for y in range(14, h - 30, 40):
        k = int(rnd.integers(0, 5)); c = t3(PS, .6)
        [lambda: dd.ellipse((x, y, x + 26, y + 26), outline=c, width=4), lambda: dd.polygon([(x, y + 28), (x + 14, y), (x + 28, y + 28)], outline=c, width=4), lambda: dd.line((x, y + 14, x + 28, y + 14), fill=c, width=5),
         lambda: dd.arc((x, y, x + 28, y + 28), 0, 180, fill=c, width=4), lambda: dd.rectangle((x + 6, y, x + 20, y + 28), outline=c, width=4)][k]()
    dd.line((x - 8, 0, x - 8, h), fill=t3(PS, .8), width=2)
A.svetni(d, g, (0, 1), (.7, .45), ((1, .85, .6),) * 2); A.put('hierogl', d, g)
w, h, d, g, dd, dg, _ = A.cell('luch', (236, 244, 255)); dg.rectangle((0, 0, w, h), fill=(255, 255, 255)); A.put('luch', d, g)
w, h, d, g, dd, dg, _ = A.cell('vhod2', (190, 162, 116)); dd.rectangle((60, 60, w - 60, h), fill=(50, 40, 30)); dg.rectangle((60, 60, w - 60, h), fill=(255, 200, 120)); [dd.rectangle((x, 0, x + 26, h), fill=(214, 186, 136)) for x in (20, w - 46)]; dd.rectangle((0, 0, w, 40), fill=(170, 140, 90)); dg.rectangle((0, 10, w, 30), fill=(255, 190, 90)); A.put('vhod2', d, g)
A.zapishi(); webp('luxor')
