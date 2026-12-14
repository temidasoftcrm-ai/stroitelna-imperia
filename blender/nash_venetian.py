# НАШИЯТ КУРОРТ „THE GONDOLIER“ (13.12.2026; по The Venetian, без имена и лога): кремава хотелска кула „Y“ (35 етажа, 145 м; две крила към булеварда),
#   тухлена камбанария (98 м) със зелен шпил и златна фигура, дворец с готически аркади и розово-бели ромбове, канал по булеварда (+Z) с мост на арка
#   и гондоли, цветни къщи по канала с керемиди.   ./vegas2.sh venetian
import math, random, os, sys
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from uni_geo6 import *
U.nachalo('venetian', seed=1999, grub=.7); b, l = B(), B()
TC = (0.0, -120.0)
for q in (b, l):
    d = q is b
    teren(q, d, (-230.0, 230.0, -230.0, 220.0), 186.0)
    # хотелската кула: три крила — едно назад, две напред под ъгъл (гледано отпред е „U“)
    kula_y(q, TC, -PI / 2, [(0, 62, 145), (62, 74, 133)] if d else [(0, 74, 145)], 13.5, HF=12.0, W=24, krona=5.0)
    if d:
        for i in range(3): a = -PI / 2 + i * 2 * PI / 3; c = (TC[0] + 66 * math.cos(a), TC[1] + 66 * math.sin(a)); dvuskat(b, (c[0] - 9, c[0] + 9, c[1] - 9, c[1] + 9), 145, 151, 'x', 'keremida', 6) if False else konus(b, 11, 133, 0, 141, 4, 'keremida', a + PI / 4, 4, c)
    # подиумът (казиното) между кулата и двореца
    r = (-170.0, 170.0, -40.0, 75.0); [stena(q, r, sd, 0, 22, 'kashti' if sd == '+z' else 'podium', 6, 1, 30, 22, sluch=False) for sd in ALL]; pokriv(q, r, 22, 'pokriv', 30 if d else None); pr(q, r, 0, 22, 1.4, 24, 'most') if d else None
    # дворецът: долу аркади, горе ромбове, зъбци
    r = (-10.0, 78.0, 75.0, 104.0); prosto(q, r, 0, 13, 'doz_ark', ('+z', '-x')) if not d else None
    if d:
        for sd in ('+z', '-x', '+x'): stena(b, r, sd, 0, 13, 'doz_ark', 1, 1, 30, 13, sluch=False); stena(b, r, sd, 13, 28, 'rombove', 1, 1, 22, 15, sluch=False)
        pr(b, r, 0, 13, .8, 13.6, 'most'); pr(b, r, 0, 28, .6, 29, 'most')
    else: prosto(q, r, 13, 28, 'rombove', ('+z', '-x', '+x'))
    pokriv(q, r, 28 if d else 28, 'pokriv')
    # камбанарията
    cx, cz = -55.0, 112.0; r = R_(6.5, 6.5, cx, cz); prosto(q, r, 0, 72, 'tuhla'); kutia(q, R_(7.3, 7.3, cx, cz), 72, 74, 'most', 'most') if d else None
    prosto(q, r, 74 if d else 72, 84, 'zvonica'); kutia(q, R_(7.6, 7.6, cx, cz), 84, 86.5, 'most', 'most') if d else pokriv(q, r, 84, 'most')
    konus(q, 6.5, 86.5 if d else 84, 0, 103, 4, 'spira', PI / 4, 4, (cx, cz))
    if d: figura(b, (cx, cz), 103, 4, 'zlato', 6, 0, krila=True)
    # цветните къщи по канала (вдясно от двореца) с керемидени покриви
    for i, (x0, x1, H) in enumerate(((84.0, 104.0, 22), (104.0, 120.0, 26), (120.0, 140.0, 20), (140.0, 158.0, 24), (158.0, 176.0, 21))):
        r = (x0, x1, 82.0, 106.0); stena(q, r, '+z', 0, H, 'kashti', 6, 1, 20, H, sluch=False, b0=i) if d else prosto(q, r, 0, H, 'kashti', ('+z',)); prosto(q, r, 0, H, 'podium', ('+x', '-x'))
        dvuskat(q, (x0 - .6, x1 + .6, 81.4, 106.6), H, H + 5, 'x', 'keremida', 8 if d else 40) if d else pokriv(q, r, H, 'keremida')
    # каналът по булеварда и мостът на арка (като Риалто)
    r = (-200.0, 200.0, 118.0, 150.0); pokriv(q, r, .3, 'voda', 40 if d else None)
    if d:
        prosto(b, r, -.4, .3, 'most', ('+z', '-z')); pateka(b, [(-200.0, 117.5), (200.0, 117.5)], .3, 1.4, 'most', 6); pateka(b, [(200.0, 150.5), (-200.0, 150.5)], .3, 1.4, 'most', 6)
        mx, N = 110.0, 10; Z = [112 + 44 * k / N for k in range(N + 1)]; Y = [1.4 + 8.5 * math.sin(PI * k / N) for k in range(N + 1)]
        for k in range(N): greda(b, (mx, Y[k], Z[k]), (mx, Y[k + 1], Z[k + 1]), 22, 'most', h=1.6)
        kutia(b, (mx - 6, mx + 6, 126, 136), 9.5, 14, 'kashti', 'most'); dvuskat(b, (mx - 7, mx + 7, 125, 137), 14, 17, 'z', 'keremida', 5)
        for k in range(N): kutia(b, (mx - 11, mx - 10, Z[k], Z[k + 1]), Y[k] + .7, Y[k] + 2, 'most', 'most'); kutia(b, (mx + 10, mx + 11, Z[k], Z[k + 1]), Y[k] + .7, Y[k] + 2, 'most', 'most')
        mx = -110.0; Y = [1.4 + 3 * math.sin(PI * k / N) for k in range(N + 1)]
        for k in range(N): greda(b, (mx, Y[k], Z[k]), (mx, Y[k + 1], Z[k + 1]), 8, 'most', h=1.0)
        for x in (-160, -60, -20, 30, 160):      # гондоли
            trba(b, [(x - 6, 1.3, 134), (x - 4, .6, 134), (x + 4, .6, 134), (x + 6.5, 1.8, 134)], [.15, .75, .75, .15], 5, 'gondola', 1, el=.5)
        for x in (-40, -20): kolona(b, (x, 112), 0, 16, .8, 8, 'most', 'most'); figura(b, (x, 112), 16, 3.5, 'zlato', 6, 0, krila=x == -40)      # двете колони на площада
        palmi(b, -220, 220, 170, 18, ((-130, 130),))
o0, o1 = kraj(b, l, 30)
if '--render' in ARGV:
    V = {'cyala': ((40, 90, 520), (0, 60, 0), 32, 1400, 800), 'kanal': ((150, 18, 230), (20, 20, 100), 32, 1400, 800), 'kambanaria': ((-20, 30, 190), (-55, 60, 100), 30, 900, 1200),
         'bok': ((460, 160, -60), (0, 60, -40), 32, 1400, 800), 'otgore': ((-300, 360, -300), (0, 40, 0), 30, 1400, 800)}
    snimki(o0, o1, V, ['cyala', 'kanal'], None, sila=1.1)
