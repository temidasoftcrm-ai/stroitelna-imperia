# НАШИЯТ КУРОРТ „ИЗУМРУДЪТ“ (11.12.2026; по MGM Grand, без имена, лъв и лога): 4 крила в кръст, дългото крило (112 м) е към булеварда (+Z), 30 етажа зелено стъкло, бели корони, стъпаловидни краища, подиум с казиното и входа, палми.
#   ./uni.sh mgm
import math, random, os, sys
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from uni_geo5 import *
U.nachalo('mgm', seed=1993, grub=.4, metal=.05); b, l = B(), B(); PI = math.pi; HF = 12.0
STEP = ((0, 58, 88), (58, 66, 77), (66, 72, 66))
STEP_DALGO = ((0, 40, 88),) + tuple((40 + 8 * k, 48 + 8 * k, 80 - 8 * k) for k in range(9))      # стъпалата 80 → 16 м      # дългото крило към булеварда (+Z)       # (от, до, височина) по дължината на крилото
for q in (b, l):
    d = q is b
    for k in range(4):
        a = PI / 2 + k * PI / 2
        for x0, x1, H in (STEP_DALGO if k == 0 else STEP):
            C = sam_orient(rot_rect((0, 0), a, x0 if x0 else 4, x1, 12.5)); ys = [0.0] + [y for y in range(int(HF), int(H - 3), int(HF))] + [H - 3]
            loft(q, lambda y, C=C: C, ys, 'fas', HF, W=25); loft(q, lambda y, C=C: C, [H - 3, H], 'krona', 3, kapak='pokriv', W=25)
    C = sam_orient(rot_rect((0, 0), 0, -16, 16, 16)); loft(q, lambda y: C, [0, 92, 96], 'krona', 4, kapak='pokriv', W=16) if False else (loft(q, lambda y: C, [0.0] + list(range(12, 92, 12)) + [92], 'fas2', HF, W=32), loft(q, lambda y: C, [92, 96], 'krona', 4, kapak='pokriv', W=32))
    # подиумът: казиното (16 м) отпред и встрани; входът към +Z
    for r in ((-130.0, -13.0, 20.0, 100.0), (13.0, 130.0, 20.0, 100.0)): [stena(q, r, sd, 0, 16, 'vhod' if sd == '+z' else 'podium', 1, 1, 24 if sd == '+z' else 30, 16, sluch=False) for sd in ALL]; pokriv(q, r, 16, 'pokriv', 30 if d else None); pr(q, r, 0, 16, 1.2, 17.2, 'krona')
    r = (-150.0, 150.0, -110.0, 165.0); prosto(q, r, -.4, .02, 'plaza'); pokriv(q, r, .02, 'plaza', 30 if d else None)
    r = (-150.0, 150.0, 132.0, 165.0); pokriv(q, r, .05, 'asf', 30 if d else None)
    if d:
        for x in range(-140, 141, 14): abs(x) > 16 and palma(b, x, 124, random.uniform(9, 12))
        for k in range(4):
            a = PI / 2 + k * PI / 2
            for t in range(22, 70, 12): [palma(b, t * math.cos(a) - s * 20 * math.sin(a), t * math.sin(a) + s * 20 * math.cos(a), random.uniform(8, 11)) for s in (-1, 1) if t * math.sin(a) + s * 20 * math.cos(a) < 16]
o0, o1 = kraj(b, l, 4)
if '--render' in ARGV:
    V = {'cyala': ((150, 90, 360), (0, 45, 0), 32, 1400, 800), 'lice': ((0, 20, 200), (0, 40, 30), 32, 1200, 800), 'bok': ((280, 100, -60), (0, 40, 0), 32, 1400, 800), 'otgore': ((-200, 260, -220), (0, 30, 0), 30, 1400, 800)}
    snimki(o0, o1, V, ['cyala', 'lice'], None, sila=1.1)
