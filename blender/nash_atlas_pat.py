# Атлас 2048² за НАШИТЕ пътни парчета (по ~/Documents/Games/shared/3D_STANDART.md): всяко парче (pat_shapes.py) е нарисувано отгоре
# в клетка 512 × 512 (8 м → 64 px/м): асфалт със зърно и кръпки, тротоарни плочи, бордюр, маркировка (осева, стоп линии, зебра, щриховка).
# + клетки за страните: бордюр, бетон (мостове, колони), мантинела. roadlook.js в играта добавя зърното по света (тъмното/светлосивото).
#   python3 nash_atlas_pat.py <atlas.png> <atlas.json>
import sys, json, math, random, os
import numpy as np
from PIL import Image, ImageDraw
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__))); import pat_shapes as PS
OUT, JS = sys.argv[1], sys.argv[2]; S = 2048; C = 512
img = Image.new('RGB', (S, S), (60, 62, 64)); rects = {}
ASF = (58, 60, 63); WALK = (168, 166, 160); WHITE = (236, 236, 230)
def noise(w, h, amp, seed, scale=6):
    rs = np.random.RandomState(seed); n = rs.rand(h // scale + 2, w // scale + 2)
    n = np.array(Image.fromarray((n * 255).astype('uint8')).resize((w, h), Image.BILINEAR)) / 255.0
    return (n - 0.5) * amp + (rs.rand(h, w) - 0.5) * amp * 0.6
def P(x, z, ox, oy): return (ox + (x + 0.5) * C, oy + (z + 0.5) * C)
def draw_piece(name, ox, oy, seed):
    pc = PS.PIECES[name]; rs = random.Random(seed)
    a = np.zeros((C, C, 3)); a[:] = ASF; a += noise(C, C, 18, seed)[..., None]
    if pc['kind'] == 'most': a[:] = (74, 76, 78); a += noise(C, C, 14, seed)[..., None]
    img.paste(Image.fromarray(np.clip(a, 0, 255).astype('uint8')), (ox, oy)); d = ImageDraw.Draw(img)
    for _ in range(6):   # кръпки
        x, y = rs.randint(0, C - 80), rs.randint(0, C - 60); d.rectangle([ox + x, oy + y, ox + x + rs.randint(30, 90), oy + y + rs.randint(20, 50)], fill=tuple(c - 6 for c in ASF))
    # тротоарите: плочи 0,5 м (32 px) + бордюр
    mask = Image.new('L', (C, C), 0); md = ImageDraw.Draw(mask)
    for w in pc['walks']: md.polygon([P(x, z, 0, 0) for x, z in w], fill=255)
    walk = Image.new('RGB', (C, C), WALK); wd = ImageDraw.Draw(walk)
    for gy in range(0, C, 32):
        for gx in range(0, C, 32): sh = rs.randint(-10, 8); wd.rectangle([gx + 1, gy + 1, gx + 30, gy + 30], fill=tuple(c + sh for c in WALK))
    img.paste(walk, (ox, oy), mask)
    for w in pc['walks']: d.line([P(x, z, ox, oy) for x, z in w] + [P(*w[0], ox, oy)], fill=(196, 194, 188), width=5)   # ръбът на бордюра
    for st, pts in pc['marks']:
        q = [P(x, z, ox, oy) for x, z in pts]
        if st == 'solid': d.line(q, fill=WHITE, width=6)
        elif st == 'dash':
            L = 0
            for (x0, y0), (x1, y1) in zip(q, q[1:]):
                n = max(1, int(math.hypot(x1 - x0, y1 - y0) / 2))
                for k in range(n):
                    t0, t1 = k / n, (k + 1) / n
                    if (L // 24) % 2 == 0: d.line([(x0 + (x1 - x0) * t0, y0 + (y1 - y0) * t0), (x0 + (x1 - x0) * t1, y0 + (y1 - y0) * t1)], fill=WHITE, width=6)
                    L += math.hypot(x1 - x0, y1 - y0) / n
        elif st == 'zebra':
            (x0, y0), (x1, y1) = q
            for yy in range(int(y0) + 6, int(y1) - 6, 26): d.rectangle([x0, yy, x1, yy + 14], fill=WHITE)
        elif st == 'stop':
            (x0, y0), (x1, y1) = q; d.rectangle([ox + 0.1 * C, min(y0, y1), ox + 0.9 * C, max(y0, y1) + 4], fill=WHITE)
        elif st == 'hatch':
            (x0, y0), (x1, y1) = q
            for k in range(0, int(abs(y1 - y0)), 22): d.line([(x0, y0 + k), (x0 + (x1 - x0) * k / abs(y1 - y0), y0 + k + 18)], fill=WHITE, width=5)
    if name == 'krugovo':   # тревата на острова
        md2 = Image.new('L', (C, C), 0); ImageDraw.Draw(md2).ellipse([(0.5 - 0.16) * C, (0.5 - 0.16) * C, (0.5 + 0.16) * C, (0.5 + 0.16) * C], fill=255)
        g = np.zeros((C, C, 3)); g[:] = (70, 118, 52); g += noise(C, C, 30, seed + 5)[..., None]; img.paste(Image.fromarray(np.clip(g, 0, 255).astype('uint8')), (ox, oy), md2)
    rects[name] = [ox, oy, C, C]
names = list(PS.PIECES)
for i, n in enumerate(names): draw_piece(n, (i % 4) * C, (i // 4) * C, 100 + i)
# страните (в последния ред: 4 клетки 256 × 256 в свободните места)
free = [(len(names) % 4 + k) for k in range(16 - len(names))]
side = {}
def cellxy(k): i = len(names) + k; return ((i % 4) * C, (i // 4) * C)
ox, oy = cellxy(0)
def sub(name, x, y, w, h): rects[name] = [x, y, w, h]
d = ImageDraw.Draw(img)
a = np.zeros((256, 256, 3)); a[:] = (178, 176, 170); a += noise(256, 256, 22, 7)[..., None]; img.paste(Image.fromarray(np.clip(a, 0, 255).astype('uint8')), (ox, oy)); sub('bordyur', ox, oy, 256, 256)
a = np.zeros((256, 256, 3)); a[:] = (168, 166, 158); a += noise(256, 256, 26, 8)[..., None]; img.paste(Image.fromarray(np.clip(a, 0, 255).astype('uint8')), (ox + 256, oy))
for yy in range(0, 256, 64): d.line([(ox + 256, oy + yy), (ox + 512, oy + yy)], fill=(140, 138, 130), width=2)
sub('beton', ox + 256, oy, 256, 256)
a = np.zeros((256, 256, 3)); a[:] = (170, 176, 180); a += noise(256, 256, 12, 9)[..., None]; img.paste(Image.fromarray(np.clip(a, 0, 255).astype('uint8')), (ox, oy + 256))
d.rectangle([ox, oy + 256 + 40, ox + 256, oy + 256 + 120], fill=(196, 202, 206)); d.line([(ox, oy + 256 + 80), (ox + 256, oy + 256 + 80)], fill=(150, 156, 160), width=6); sub('mantinela', ox, oy + 256, 256, 256)
a = np.zeros((256, 256, 3)); a[:] = (82, 112, 56); a += noise(256, 256, 34, 10)[..., None]; img.paste(Image.fromarray(np.clip(a, 0, 255).astype('uint8')), (ox + 256, oy + 256)); sub('treva', ox + 256, oy + 256, 256, 256)
img.save(OUT); json.dump({'size': S, 'rects': rects}, open(JS, 'w'), ensure_ascii=False, indent=0); print('парчета:', len(names), 'клетки:', len(rects))
