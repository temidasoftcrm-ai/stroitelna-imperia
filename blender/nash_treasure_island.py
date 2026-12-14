# НАШИЯТ КУРОРТ „CORSAIR COVE“ (13.12.2026; по Treasure Island, без имена и лога): кула „Y“ (36 етажа, 109 м) в цвят пясък-сьомга, отпред лагуна
#   с два кораба (пиратски с черни платна и военен с бели), карибско селце по скалите, табела „CORSAIR COVE“ (НАШЕ име) към булеварда (+Z).   ./vegas2.sh treasure_island
import math, random, os, sys
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from uni_geo6 import *
U.nachalo('treasure_island', seed=1993, grub=.65); b, l = B(), B()
TC = (0.0, -80.0); ST = [(0, 54, 109), (54, 62, 100), (62, 70, 90)]
def korab(q, c, a, L, platno, n_m=3):
    """Ветроходен кораб: корпус (тръба, сплескана), висока кърма, мачти с напречни платна; a — посоката на носа."""
    f = (math.cos(a), math.sin(a)); s = (-f[1], f[0]); p = lambda u, y, v=0.0: (c[0] + f[0] * u * L + s[0] * v, y + 2.2, c[1] + f[1] * u * L + s[1] * v)      # +2,2 м: дъното на корпуса е на нивото на водата
    trba(q, [p(-.5, 3.5), p(-.4, 2.2), p(0, 1.6), p(.38, 2.2), p(.5, 4)], [L * .1, L * .14, L * .15, L * .11, L * .02], 8, 'darvo', 2, el=.55)
    kutia_o = lambda u0, u1, y0, y1, hw: [q.q([p(u0, y0, -hw), p(u1, y0, -hw), p(u1, y1, -hw), p(u0, y1, -hw)][::-1], 'darvo'), q.q([p(u0, y0, hw), p(u1, y0, hw), p(u1, y1, hw), p(u0, y1, hw)], 'darvo'), q.q([p(u0, y1, -hw), p(u1, y1, -hw), p(u1, y1, hw), p(u0, y1, hw)], 'darvo'), q.q([p(u0, y0, -hw), p(u0, y0, hw), p(u0, y1, hw), p(u0, y1, -hw)], 'darvo')]
    kutia_o(-.5, -.3, 3, 7.5, L * .11)      # кърмата
    for k in range(n_m):
        u = -.2 + .25 * k; Hm = L * (.62 if k == 1 else .52); trba(q, [p(u, 3), p(u, 3 + Hm)], .35, 4, 'darvo')
        for j in range(3):
            y0 = 3 + Hm * (.25 + .25 * j); y1 = y0 + Hm * .22; wj = L * (.16 - .03 * j)
            q.q([p(u + .01, y0, -wj), p(u + .01, y0, wj), p(u + .015, y1, wj * .85), p(u + .015, y1, -wj * .85)], platno); q.q([p(u + .015, y1, -wj * .85), p(u + .015, y1, wj * .85), p(u + .01, y0, wj), p(u + .01, y0, -wj)], platno)
    trba(q, [p(.45, 3.5), p(.7, 6)], .25, 4, 'darvo')
for q in (b, l):
    d = q is b
    teren(q, d, (-230.0, 230.0, -200.0, 220.0), 192.0)
    kula_y(q, TC, -PI / 2, ST if d else [(0, 70, 109)], 12.0, HF=12.0, W=24, krona=4.0)
    r = (-170.0, 170.0, -45.0, 50.0); [stena(q, r, sd, 0, 16, 'podium', 1, 1, 30, 16, sluch=False) for sd in ALL]; pokriv(q, r, 16, 'pokriv', 30 if d else None)
    # лагуната и селцето по скалите
    r = (-150.0, 150.0, 85.0, 165.0); pokriv(q, r, .3, 'voda', 40 if d else None)
    for i, (x0, x1, H) in enumerate(((-150.0, -120.0, 16), (-120.0, -96.0, 20), (-96.0, -70.0, 14), (70.0, 96.0, 18), (96.0, 122.0, 13), (122.0, 150.0, 17))):
        r = (x0, x1, 58.0, 84.0); kutia(q, (x0, x1, 58.0, 86.0), 0, 5, 'skala2', 'skala2') if d else None
        stena(q, r, '+z', 5 if d else 0, 5 + H, 'kashti', 6, 1, 26, H, sluch=False, b0=i, off=2 if d else 0) if d else prosto(q, r, 0, 5 + H, 'kashti', ('+z',))
        prosto(q, r, 5 if d else 0, 5 + H, 'kashti', ('+x', '-x')); dvuskat(q, (x0 - .5, x1 + .5, 57.5, 88.5), 5 + H, 10 + H, 'x', 'keremida', 8) if d else pokriv(q, r, 5 + H, 'keremida')
    if d:
        korab(b, (-55.0, 125.0), 0.15, 42, 'cheren'); korab(b, (60.0, 128.0), PI - .1, 46, 'platno')
        kutia(b, (-150.0, 150.0, 165.0, 167.0), 0, 1.2, 'darvo', 'darvo')
        X0 = 160.0      # табелата е встрани, за да не скрива лагуната
        lice(b, [(X0 - 45, 12, 178.1), (X0 + 45, 12, 178.1), (X0 + 45, 26, 178.1), (X0 - 45, 26, 178.1)], 'tabela', (X0, 178.1), (1, 0), 90, 12, 14)
        kutia(b, (X0 - 46, X0 + 46, 177.0, 178.0), 11.5, 26.5, 'darvo', 'darvo'); [kutia(b, (x - 1, x + 1, 176.5, 178.5), 0, 12, 'darvo', 'darvo') for x in (X0 - 36, X0 + 36)]
        palmi(b, -220, 220, 182, 16, ((X0 - 50, X0 + 50),))
o0, o1 = kraj(b, l, 30)
if '--render' in ARGV:
    V = {'cyala': ((40, 80, 500), (0, 50, 0), 32, 1400, 800), 'laguna': ((20, 30, 250), (0, 12, 125), 32, 1400, 800), 'bok': ((440, 150, -40), (0, 40, -20), 32, 1400, 800), 'otgore': ((-300, 340, -300), (0, 30, 20), 30, 1400, 800)}
    snimki(o0, o1, V, ['cyala', 'laguna'], None, sila=1.1)
