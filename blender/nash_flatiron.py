# НАШИЯТ ФЛАТАЙРЪН (12.12.2026, Ню Йорк, 1902): триъгълен план между Пето авеню (−X) и Бродуей, основа на 22-ра ул. 26 м, страни 58 и 65 м,
#   обленият връх ~2 м сочи към +Z (23-та ул.); 22 етажа, 87 м: рустиран цокъл (1–4), теракотен ствол с еркери, „капител“ с арки, голям корниз, атики.
#   ./uni.sh flatiron
import math, os, sys
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from uni_geo_ny import *
U.nachalo('flatiron', seed=1902, grub=.8); b, l = B(), B()
V = [(-11.2, -29.0), (15.0, -29.0), (-15.0, 28.9)]; RAD = (1.2, 1.2, 1.0); W = 5.6
Y = dict(parter=5.5, baza=19.5, telo=20.5, kap=67.04, kor=78.04, atika=80.8, at2=84.3, vrah=87.3)
for q in (b, l):
    d = q is b; SEG = (2, 2, 4) if d else (1, 1, 2); K = lambda o: kontur(V, RAD, SEG, o)
    lofty(q, K(0), 0, Y['parter'], 'parter', 5.5, W); lofty(q, K(0), Y['parter'], Y['baza'], 'baza', 14.0, W)
    # пояс над цокъла
    if d: obrych(b, K(0), K(.45), Y['baza'], Y['baza'], 'kamyk', W=W); lofty(b, K(.45), Y['baza'], Y['telo'], 'kamyk', 1.0, W); obrych(b, K(.45), K(0), Y['telo'], Y['telo'], 'kamyk', W=W)
    else: lofty(q, K(0), Y['baza'], Y['telo'], 'kamyk', 1.0, W)
    lofty(q, K(0), Y['telo'], Y['kap'], 'telo', 3.58 * 4, W); lofty(q, K(0), Y['kap'], Y['kor'], 'kapitel', 11.0, W)
    # голямият корниз: наклонена долна страна с конзолите, чело, горна плоча
    if d: obrych(b, K(0), K(2.0), Y['kor'], Y['kor'] + 1.5, 'korniz', (0, .8), W); obrych(b, K(2.0), K(2.0), Y['kor'] + 1.5, Y['atika'], 'korniz', (.8, 1), W); obrych(b, K(2.0), K(-.4), Y['atika'], Y['atika'], 'teracota', W=W)
    else: obrych(q, K(0), K(1.6), Y['kor'], Y['atika'], 'korniz', W=W * 3); obrych(q, K(1.6), K(-.4), Y['atika'], Y['atika'], 'teracota', W=W * 3)
    lofty(q, K(-.4), Y['atika'], Y['at2'], 'atika', 3.5, W)
    if d:
        obrych(b, K(-.25), K(-.25), Y['at2'], Y['at2'] + .5, 'kamyk', W=W); obrych(b, K(-.25), K(-3.5), Y['at2'] + .5, Y['at2'] + .5, 'pokriv', W=W * 2); obrych(b, K(-.25), K(-.4), Y['at2'], Y['at2'], 'kamyk', W=W)
        lofty(b, kontur(V, RAD, SEG, -3.5), Y['at2'] + .5, Y['vrah'], 'atika2', 3.0, W); gore(b, K(-3.5), Y['vrah'], 'pokriv')
        # еркерите на двете дълги страни (етажи 6–17)
        O = sam_orient(list(V)); c = (sum(p[0] for p in V) / 3, sum(p[1] for p in V) / 3)
        for i in range(3):
            p0, p1 = O[i], O[(i + 1) % 3]
            if math.dist(p0, p1) > 40:
                for t in (.36, .58): izdatina(b, p0, p1, t - 2.8 / math.dist(p0, p1), t + 2.8 / math.dist(p0, p1), Y['telo'] + 3.58, Y['kap'] - 3.58, 1.0, 'telo', 3.58 * 4, W, c=c)
        # кутии на покрива: машинно и водни резервоари
        kutia(b, R_(2.2, 3.0, 2.0, -18.0), Y['vrah'], Y['vrah'] + 3.2, 'atika2', 'pokriv'); konus(b, 1.3, Y['vrah'], 1.3, Y['vrah'] + 3.0, 8, 'pokriv', 0, 2, (6.0, -21.0)); konus(b, 1.45, Y['vrah'] + 3.0, 0, Y['vrah'] + 4.0, 8, 'pokriv', 0, 2, (6.0, -21.0))
    else: gore(q, K(-.4), Y['at2'], 'pokriv')
    # тротоарът около острова (бордюр 15 см)
    lofty(q, K(4.5), 0, .15, 'kamyk', 1.0, W * 3); obrych(q, K(4.5), K(0), .15, .15, 'trotoar', W=W if d else None)
o0, o1 = kraj(b, l, 30)
if '--render' in ARGV:
    V_ = {'cyala': ((-165, 60, 120), (-2, 42, 0), 30, 900, 1200), 'vrah': ((-40, 6, 80), (-13, 36, 26), 28, 900, 1200), 'broadway': ((120, 40, 60), (0, 40, 0), 30, 900, 1200), 'korniz': ((-60, 95, 70), (-10, 80, 15), 30, 900, 1200),
          'otgore': ((-150, 210, 120), (0, 30, 0), 30, 1200, 900)}
    snimki(o0, o1, V_, ['cyala', 'vrah'], None, sila=1.1)
