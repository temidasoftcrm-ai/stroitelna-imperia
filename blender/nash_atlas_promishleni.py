# Атлас 2048² за НАШИТЕ промишлени сгради и складове (nash_promishleni.py) — по ~/Documents/Games/shared/3D_STANDART.md, т. 3.
# Един атлас + нощна карта RGBA → един материал „nash_promishleni“ в играта (както nash_atlas_obshtestveni.py).
# Alpha на нощната карта = 255 − група (прозорецът свети, докато alpha ≥ 1 − k; k пада с часа): 255 = свети винаги (прожекторите по
# рампите и дворовете, лампите над вратите, табелите/логото, светлинниците на цеховете на смяна); прозорците — 6 групи (m0…m5),
# генераторът ги подрежда ПО ЕТАЖИ и БЛОКОВЕ от съседни оси (не шахматна дъска); t0/t1 — тъмни.
# Фасадни модули „една ос × един етаж“ (96 × 104 px) в 5 облика: tu червена тухла (стар завод, стар склад — стоманени многочастни
# прозорци), dz занемарена тухла (счупени стъкла, ръжда, мъх, петна), pa ламаринени панели (цехове — лента прозорци горе),
# bt бетонни панели (администрация, котелно — лентов прозорец), sk светли сандвич панели (складове — тясна лента горе, синя ивица).
# Партерът (128 × 104 = ос 6 м × 5 м): p0 светнал офис, p1, p2 тъмно; врата; ролетни врати; рампи (лампа + петно светлина отдолу).
#   python3 nash_atlas_promishleni.py <atlas.png> <nosht.png> <atlas.json>
import sys, json, math
import numpy as np
from PIL import Image, ImageDraw, ImageFont

OUT, NIGHT, JS = sys.argv[1:4]
S = 2048; PAD = 3
img = Image.new('RGB', (S, S), (120, 120, 118)); dr = ImageDraw.Draw(img)
nig = Image.new('RGB', (S, S), (0, 0, 0)); dn = ImageDraw.Draw(nig)
grp = Image.new('L', (S, S), 0); dg = ImageDraw.Draw(grp)   # група 0–255 (0 = винаги); alpha = 255 − група
rects = {}; cx = cy = rowh = 0
FB = '/usr/share/fonts/truetype/dejavu/DejaVuSansCondensed-Bold.ttf'; FS = '/usr/share/fonts/truetype/dejavu/DejaVuSerifCondensed-Bold.ttf'
def F(sz, f=FB): return ImageFont.truetype(f, sz)
def fit(t, w, sz, f=FB, h=None):
    while sz > 8 and (F(sz, f).getlength(t) > w * 0.9 or (h and sz > h * 0.7)): sz -= 1
    return F(sz, f)
def cell(name, w, h):
    global cx, cy, rowh
    if cx + w + PAD * 2 > S: cx, cy, rowh = 0, cy + rowh, 0
    x, y = cx + PAD, cy + PAD; cx += w + PAD * 2; rowh = max(rowh, h + PAD * 2)
    assert y + h <= S, 'атласът е пълен: ' + name
    rects[name] = [x, y, w, h]; return x, y, w, h
def newrow():
    global cx, cy, rowh
    if cx: cx, cy, rowh = 0, cy + rowh, 0
def dk(c, k): return tuple(max(0, min(255, int(v * k))) for v in c)
def add(c, k): return tuple(max(0, min(255, int(v + k))) for v in c)
def paste(a, x, y, im=None): (im or img).paste(Image.fromarray(np.clip(a, 0, 255).astype('uint8')), (x, y))
def noise(x, y, w, h, col, amp, seed):
    rs = np.random.RandomState(seed); a = np.zeros((h, w, 3)); a[:] = col; a += ((rs.rand(h, w) - 0.5) * amp)[..., None]
    lo = np.array(Image.fromarray((rs.rand(h // 12 + 2, w // 12 + 2) * 255).astype('uint8')).resize((w, h), Image.BILINEAR)) / 255.0 - 0.5
    a += (lo * amp * 0.7)[..., None]; paste(a, x, y)
def grad(x0, y0, x1, y1, col, top, bot, im=None):
    if x1 <= x0 or y1 <= y0: return
    a = np.zeros((y1 - y0, x1 - x0, 3)); a[:] = col; a += np.linspace(top, bot, y1 - y0)[:, None, None]; paste(a, x0, y0, im)
def brick(x, y, w, h, col, mortar, seed, course=3):
    rs = np.random.RandomState(seed); a = np.zeros((h, w, 3)); a[:] = mortar
    for r in range(0, h, course):
        off = (r // course % 2) * 4
        for k in range(-off, w, 8): a[r:min(h, r + course - 1), max(0, k):max(0, min(w, k + 7))] = np.array(col) * (0.86 + rs.rand() * 0.26) + rs.randint(-6, 6, 3)
    a += ((rs.rand(h, w) - 0.5) * 10)[..., None]; paste(a, x, y)
def ribs(x, y, w, h, col, seed, step=6, vert=True, amp=6):   # профилирана ламарина: светли/тъмни ребра
    noise(x, y, w, h, col, amp, seed)
    if vert:
        for k in range(0, w, step): dr.line([(x + k, y), (x + k, y + h)], fill=dk(col, 0.8), width=1); dr.line([(x + k + 2, y), (x + k + 2, y + h)], fill=add(col, 16), width=1)
    else:
        for k in range(0, h, step): dr.line([(x, y + k), (x + w, y + k)], fill=dk(col, 0.84), width=1); dr.line([(x, y + k + 2), (x + w, y + k + 2)], fill=add(col, 14), width=1)
def grime(x, y, w, h, seed, k=0.55, streaks=10, moss=True):   # занемареност: тъмни петна, стичания от ръжда, мъх долу
    rs = np.random.RandomState(seed); a = np.asarray(img.crop((x, y, x + w, y + h))).astype(np.float32)
    lo = np.array(Image.fromarray((rs.rand(h // 10 + 2, w // 10 + 2) * 255).astype('uint8')).resize((w, h), Image.BICUBIC)) / 255.0
    a *= (1 - (lo > 0.62)[..., None] * (lo[..., None] - 0.62) * k * 2.2)
    for _ in range(streaks):
        sx = rs.randint(w); sy = rs.randint(h // 2); L = rs.randint(h // 4, h); ww = rs.randint(1, 4)
        a[sy:sy + L, sx:sx + ww] = a[sy:sy + L, sx:sx + ww] * 0.7 + np.array([88, 52, 30]) * 0.3
    if moss:
        mh = h // 6; m = np.linspace(0, 1, mh)[:, None] * (rs.rand(mh, w) > 0.35); a[h - mh:] = a[h - mh:] * (1 - m[..., None] * 0.55) + np.array([70, 92, 46]) * m[..., None] * 0.55
    paste(a, x, y)
def flood(x, y, w, h, k_top, k_bot, tint=(1.0, 0.86, 0.62)):   # прожектори отдолу по празната стена (alpha 255)
    a = np.asarray(img.crop((x, y, x + w, y + h))).astype(np.float32); n = np.asarray(nig.crop((x, y, x + w, y + h))).astype(np.float32)
    g = np.asarray(grp.crop((x, y, x + w, y + h)))
    k = np.linspace(k_top, k_bot, h)[:, None, None] * np.array(tint)[None, None, :]
    m = ((n.sum(2) < 1) & (g == 0))[..., None]
    paste(np.where(m, a * k, n), x, y, nig)
def pool(x, y, w, h, cxr, cyr, rx, ry, col, k=1.0):   # петно светлина (прожектор): радиален градиент върху дневния цвят → нощната карта
    a = np.asarray(img.crop((x, y, x + w, y + h))).astype(np.float32); n = np.asarray(nig.crop((x, y, x + w, y + h))).astype(np.float32)
    yy, xx = np.mgrid[0:h, 0:w]; d = np.sqrt(((xx - cxr * w) / (rx * w)) ** 2 + ((yy - cyr * h) / (ry * h)) ** 2)
    f = np.clip(1 - d, 0, 1) ** 1.6 * k; lit = (a * 0.55 + np.array(col) * 0.6) * f[..., None]
    paste(np.maximum(n, lit), x, y, nig)

WARM = [(255, 214, 150), (255, 226, 176), (250, 200, 130)]; COOL = [(200, 222, 255), (226, 238, 255), (180, 206, 246)]; WHITE = (246, 246, 240)
NATRII = (255, 170, 80)   # натриевите лампи на дворовете
G = [30, 70, 110, 150, 190, 230]   # групите на m0…m5 (ниска група = гасне последна)
def pane(x0, y0, x1, y1, col, g, rs, office=False, people=True):
    if x1 - x0 < 3 or y1 - y0 < 3: return
    a = np.zeros((y1 - y0, x1 - x0, 3)); a[:] = col; a *= np.linspace(1.0, 0.72, y1 - y0)[:, None, None]
    paste(a, x0, y0, nig); dg.rectangle([x0, y0, x1 - 1, y1 - 1], fill=g)
    dn.rectangle([x0, y0, x1 - 1, y0 + max(1, (y1 - y0) // 10)], fill=add(col, 10))
    if people:
        for k in range(rs.randint(1, 3)):
            px = x0 + rs.randint(max(1, x1 - x0 - 9)); hh = 4 + rs.randint(max(2, (y1 - y0) // 3))
            dn.rectangle([px, y1 - hh, px + (9 if office else 6), y1 - 1], fill=dk(col, 0.45))
def glass(x0, y0, x1, y1, lit, rs, muntin=None, mcol=(70, 74, 76), base=(78, 98, 116), office=False, cur=True, people=True):
    grad(x0, y0, x1, y1, base, 34, -16)
    dr.line([(x0 + 3, y0 + 4), (x0 + (x1 - x0) // 2, y0 + (y1 - y0) // 2)], fill=add(base, 60), width=2)
    if cur and rs.rand() < 0.5: dr.rectangle([x0, y0, x0 + (x1 - x0) // 4, y1], fill=(176, 178, 176))
    if lit: pane(x0, y0, x1 + 1, y1 + 1, lit[0], lit[1], rs, office, people)
    if muntin:
        for mx in muntin.get('v', []): xx = int(x0 + (x1 - x0) * mx); dr.line([(xx, y0), (xx, y1)], fill=mcol, width=2); dn.line([(xx, y0), (xx, y1)], fill=(0, 0, 0), width=2); dg.line([(xx, y0), (xx, y1)], fill=0, width=2)
        for my in muntin.get('h', []): yy = int(y0 + (y1 - y0) * my); dr.line([(x0, yy), (x1, yy)], fill=mcol, width=2); dn.line([(x0, yy), (x1, yy)], fill=(0, 0, 0), width=2); dg.line([(x0, yy), (x1, yy)], fill=0, width=2)
def grid(n, m): return {'v': [k / n for k in range(1, n)], 'h': [k / m for k in range(1, m)]}

STY = {
    'tu': dict(wall=(156, 70, 50), mortar=(186, 170, 150), frame=(52, 58, 60), trim=(196, 180, 160), nc='w', flood=(0.16, 0.26)),   # стар тухлен завод/склад
    'dz': dict(wall=(138, 82, 64), mortar=(160, 150, 136), frame=(60, 52, 46), trim=(170, 156, 140), nc='w'),                          # занемарена тухла
    'pa': dict(wall=(150, 160, 166), frame=(64, 70, 76), trim=(196, 96, 40), nc='i'),                                                  # ламаринени панели (цехове)
    'bt': dict(wall=(178, 176, 168), frame=(70, 74, 80), trim=(140, 140, 134), nc='c'),                                                # бетонни панели (администрация, котелно)
    'sk': dict(wall=(214, 218, 220), frame=(90, 96, 104), trim=(40, 90, 160), nc='c'),                                                 # светли сандвич панели (складове)
}
def ncol(st, v):
    k = STY[st]['nc']
    if k == 'w': return (WARM + [COOL[0]] + WARM + [WARM[0]])[v]
    if k == 'c': return [COOL[0], COOL[1], WHITE, COOL[2], (236, 246, 236), COOL[1]][v]
    return [(255, 236, 196), COOL[1], WHITE, (255, 222, 170), COOL[0], (240, 240, 226)][v]   # цехове: халогенни/луминесцентни
MW, MH = 96, 104
def wall_fill(st, x, y, w, h, seed):
    s = STY[st]
    if st == 'tu': brick(x, y, w, h, s['wall'], s['mortar'], seed)
    elif st == 'dz': brick(x, y, w, h, s['wall'], s['mortar'], seed); grime(x, y, w, h, seed + 7)
    elif st == 'pa': ribs(x, y, w, h, s['wall'], seed)
    elif st == 'bt': noise(x, y, w, h, s['wall'], 9, seed); [dr.line([(x, y + r), (x + w, y + r)], fill=dk(s['wall'], 0.84), width=1) for r in (0, h // 2)]; dr.line([(x, y), (x, y + h)], fill=dk(s['wall'], 0.84), width=1)
    else: ribs(x, y, w, h, s['wall'], seed, step=13, vert=False, amp=4)
def modul(st, x, y, w, h, lit, seed):
    s = STY[st]; rs = np.random.RandomState(seed); wall_fill(st, x, y, w, h, seed); fr, tr = s['frame'], s['trim']
    X = lambda f: int(x + w * f); Y = lambda f: int(y + h * f)
    if st in ('tu', 'dz'):   # висок промишлен прозорец: стоманена решетка от малки стъкла, сегментна тухлена арка, каменен перваз
        x0, x1, y0, y1 = X(.18), X(.82), Y(.16), Y(.84)
        dr.chord([x0 - 4, y0 - 12, x1 + 4, y0 + 12], 180, 360, fill=dk(s['wall'], 0.78)); dr.rectangle([x0 - 4, y1, x1 + 4, y1 + 5], fill=tr)
        dr.rectangle([x0, y0, x1, y1], fill=fr)
        if st == 'tu': glass(x0 + 2, y0 + 2, x1 - 2, y1 - 2, lit, rs, grid(4, 5), fr, cur=False, people=False)
        else:   # счупени и заковани стъкла: тъмни дупки, мръсно стъкло, дъски
            glass(x0 + 2, y0 + 2, x1 - 2, y1 - 2, lit, rs, grid(4, 5), fr, base=(70, 78, 72), cur=False, people=False)
            cw, ch = (x1 - x0 - 4) / 4, (y1 - y0 - 4) / 5
            for i in range(4):
                for j in range(5):
                    r = rs.rand(); px0, py0 = int(x0 + 2 + i * cw) + 1, int(y0 + 2 + j * ch) + 1; px1, py1 = int(x0 + 2 + (i + 1) * cw) - 1, int(y0 + 2 + (j + 1) * ch) - 1
                    if r < 0.35: dr.rectangle([px0, py0, px1, py1], fill=(24, 24, 22)); (dn.rectangle([px0, py0, px1, py1], fill=(0, 0, 0)), dg.rectangle([px0, py0, px1, py1], fill=0)) if not lit else None
                    elif r < 0.55: dr.rectangle([px0, py0, px1, py1], fill=(150, 156, 140))
            if rs.rand() < 0.5:
                for k in range(3): yy = Y(.5) + k * 7; dr.rectangle([x0 - 2, yy, x1 + 2, yy + 5], fill=(118, 96, 70)); dn.rectangle([x0 - 2, yy, x1 + 2, yy + 5], fill=(0, 0, 0)); dg.rectangle([x0 - 2, yy, x1 + 2, yy + 5], fill=0)
            grime(x, y, w, h, seed + 11, k=0.4, streaks=6, moss=False)
    elif st == 'pa':   # лента прозорци горе (поликарбонат/стъкло), под нея — гола ламарина и оранжева ивица
        x0, x1, y0, y1 = x, x + w, Y(.12), Y(.46)
        dr.rectangle([x0, y0 - 3, x1, y1 + 3], fill=fr); glass(x0 + 1, y0, x1 - 1, y1, lit, rs, {'v': [0.25, 0.5, 0.75]}, fr, base=(120, 140, 150), cur=False, people=False)
        dr.rectangle([x, Y(.9), x + w, Y(.94)], fill=tr)
    elif st == 'bt':   # лентов прозорец по цялата ос
        x0, x1, y0, y1 = x, x + w, Y(.26), Y(.7)
        dr.rectangle([x0, y0 - 2, x1, y1 + 2], fill=fr); glass(x0 + 1, y0, x1 - 1, y1, lit, rs, {'v': [0.33, 0.66]}, fr, office=True)
    else:   # sk: тясна лента горе, синя ивица долу
        x0, x1, y0, y1 = x + 4, x + w - 4, Y(.08), Y(.22)
        dr.rectangle([x0 - 2, y0 - 2, x1 + 2, y1 + 2], fill=fr); glass(x0, y0, x1, y1, lit, rs, {'v': [0.5]}, fr, base=(110, 136, 156), cur=False, people=False)
        dr.rectangle([x, Y(.86), x + w, Y(.94)], fill=tr)
    if s.get('flood'): flood(x, y, w, h, *s['flood'])

STL = list(STY)
# ---------------------------------------------------------------- модулите: 5 облика × (6 светещи групи + 2 тъмни)
for si, st in enumerate(STL):
    for v in range(6):
        x, y, w, h = cell(f'{st}_m{v}', MW, MH); modul(st, x, y, w, h, (ncol(st, v), G[v]), 100 + si * 10 + v)
    for v in range(2):
        x, y, w, h = cell(f'{st}_t{v}', MW, MH); modul(st, x, y, w, h, None, 170 + si * 10 + v)
newrow()
for si, st in enumerate(STL):   # гладка стена
    x, y, w, h = cell(f'{st}_stena', MW, MH); wall_fill(st, x, y, w, h, 300 + si)
    if st == 'sk': dr.rectangle([x, y + int(h * .86), x + w, y + int(h * .94)], fill=STY[st]['trim'])
    if st == 'pa': dr.rectangle([x, y + int(h * .9), x + w, y + int(h * .94)], fill=STY[st]['trim'])
    if STY[st].get('flood'): flood(x, y, w, h, *STY[st]['flood'])
# LOD блокове 4 оси × 4 етажа (редовете — по етажи)
for si, st in enumerate(STL):
    x, y, w, h = cell(f'{st}_lod', 4 * MW // 2, 4 * MH // 2); rs = np.random.RandomState(1000 + si)
    for r in range(4):
        v = [f'm{rs.randint(6)}', f'm{rs.randint(6)}', 't0', f'm{rs.randint(6)}'][r] if st != 'dz' else ['t0', 't1', 'm0', 't0'][r]
        for q in range(4):
            sx, sy, sw, sh = rects[f'{st}_{v if q != 3 or r % 2 else "t1"}']
            for im in (img, nig, grp): im.paste(im.crop((sx, sy, sx + sw, sy + sh)).resize((MW // 2, MH // 2), Image.BILINEAR if im is not grp else Image.NEAREST), (x + q * MW // 2, y + r * MH // 2))
newrow()
# ---------------------------------------------------------------- партер (128 × 104 = ос ~6 м × 5 м)
PW, PH = 128, 104
for si, st in enumerate(STL):
    s = STY[st]
    for v, lit in enumerate([((255, 230, 190) if s['nc'] == 'w' else (226, 236, 250), 0), (ncol(st, 3), 150), None]):
        x, y, w, h = cell(f'{st}_p{v}', PW, PH); rs = np.random.RandomState(400 + si * 5 + v); wall_fill(st, x, y, w, h, 400 + si * 5 + v)
        if st in ('tu', 'dz'):
            x0, x1, y0, y1 = x + 22, x + w - 22, y + 22, y + h - 16
            dr.chord([x0 - 4, y0 - 12, x1 + 4, y0 + 12], 180, 360, fill=dk(s['wall'], 0.78)); dr.rectangle([x0, y0, x1, y1], fill=s['frame'])
            glass(x0 + 2, y0 + 2, x1 - 2, y1 - 2, lit if st == 'tu' or v == 1 else None, rs, grid(5, 4), s['frame'], cur=False, base=(78, 98, 116) if st == 'tu' else (62, 70, 64))
            if st == 'dz': grime(x, y, w, h, 450 + v)
        else:
            dr.rectangle([x + 6, y + 18, x + w - 6, y + h - 14], fill=s['frame']); glass(x + 9, y + 21, x + w - 9, y + h - 17, lit, rs, {'v': [0.33, 0.66]}, s['frame'], office=True)
            if st == 'sk': dr.rectangle([x, y + h - 10, x + w, y + h - 4], fill=s['trim'])
        if s.get('flood'): flood(x, y, w, h, s['flood'][1], 0.6)
# врата за хора (светнала лампа отгоре + петно на стената, alpha 255)
for si, st in enumerate(STL):
    s = STY[st]; x, y, w, h = cell(f'{st}_vrata', PW, PH); wall_fill(st, x, y, w, h, 500 + si); rs = np.random.RandomState(500 + si)
    dx0, dx1, dy0 = x + 42, x + w - 42, y + 34
    dr.rectangle([dx0 - 4, dy0 - 4, dx1 + 4, y + h], fill=dk(s['frame'], 0.9)); dr.rectangle([dx0, dy0, dx1, y + h], fill=(70, 82, 96) if st not in ('tu', 'dz') else (84, 62, 44))
    dr.rectangle([dx0 + 6, dy0 + 6, dx1 - 6, dy0 + 30], fill=(120, 140, 156)); dn.rectangle([dx0 + 6, dy0 + 6, dx1 - 6, dy0 + 30], fill=(255, 226, 180) if st != 'dz' else (0, 0, 0))
    dr.rectangle([dx0 - 10, dy0 - 16, dx1 + 10, dy0 - 8], fill=(60, 62, 66))   # козирка
    if st != 'dz':
        dr.rectangle([x + w // 2 - 6, dy0 - 8, x + w // 2 + 6, dy0 - 4], fill=(230, 230, 220)); pool(x, y, w, h, 0.5, 0.36, 0.42, 0.9, (255, 220, 160), 0.85)
    else: grime(x, y, w, h, 520)
newrow()
# ---------------------------------------------------------------- ролетни врати и рампи (свети винаги: лампата над вратата и петното по вратата)
def rolna(n_, c, wallc, seed, rust=False):
    x, y, w, h = cell(n_, PW, PH); ribs(x, y, w, h, wallc, seed, step=13, vert=False, amp=4) if not rust else (brick(x, y, w, h, (138, 82, 64), (160, 150, 136), seed), grime(x, y, w, h, seed))
    x0, x1, y0 = x + 12, x + w - 12, y + 22
    dr.rectangle([x0 - 4, y0 - 4, x1 + 4, y + h], fill=(70, 74, 78))
    for r in range(y0, y + h, 7): dr.rectangle([x0, r, x1, r + 5], fill=c); dr.line([(x0, r + 5), (x1, r + 5)], fill=dk(c, 0.62), width=2)
    if rust: grime(x0, y0, x1 - x0, y + h - y0, seed + 3, k=0.8, streaks=16, moss=False)
    else:
        dr.rectangle([x0, y0 + 30, x1, y0 + 38], fill=(110, 130, 146))   # прозорчета в ролетката
        for k in range(5): dr.line([(x0 + (x1 - x0) * k // 5, y0 + 30), (x0 + (x1 - x0) * k // 5, y0 + 38)], fill=dk(c, 0.6), width=2)
        dr.rectangle([x0 - 4, y + h - 6, x0 + 6, y + h], fill=(230, 190, 30)); dr.rectangle([x1 - 6, y + h - 6, x1 + 4, y + h], fill=(230, 190, 30))
        dr.rectangle([x + w // 2 - 10, y0 - 14, x + w // 2 + 10, y0 - 9], fill=(230, 230, 220))   # лампата над вратата
        pool(x, y, w, h, 0.5, 0.15, 0.6, 1.25, NATRII, 0.95)
        dn.rectangle([x + w // 2 - 10, y0 - 14, x + w // 2 + 10, y0 - 9], fill=(255, 236, 190))
rolna('rolna_siva', (176, 180, 184), (150, 160, 166), 600); rolna('rolna_sin', (52, 92, 156), (214, 218, 220), 601); rolna('rolna_ruzhda', (120, 72, 44), (138, 82, 64), 602, rust=True)
for n_, opn in (('rampa', False), ('rampa_otv', True)):   # товарна рампа: ролетка над платформата, черни уплътнения, гумени буфери, жълто-черно, лампа на рамо
    x, y, w, h = cell(n_, PW, PH); ribs(x, y, w, h, (214, 218, 220), 610 + opn, step=13, vert=False, amp=4)
    x0, x1, y0, yb = x + 18, x + w - 18, y + 18, y + h - 26   # yb — горе на платформата (рампата ~1,2 м)
    dr.rectangle([x0 - 8, y0 - 4, x1 + 8, yb], fill=(30, 30, 32))
    if opn:
        dr.rectangle([x0, y0 + 26, x1, yb], fill=(46, 44, 40)); dr.rectangle([x0, y0, x1, y0 + 26], fill=(196, 200, 204))
        a = np.zeros((yb - y0 - 26, x1 - x0, 3)); a[:] = (255, 226, 170); a *= np.linspace(0.55, 0.95, yb - y0 - 26)[:, None, None]; paste(a, x0, y0 + 26, nig)
        for k in range(3): px = x0 + 8 + k * 30; dr.rectangle([px, yb - 22, px + 22, yb], fill=(150, 116, 70)); dn.rectangle([px, yb - 22, px + 22, yb], fill=(120, 92, 56))   # палетите вътре
    else:
        for r in range(y0, yb, 7): dr.rectangle([x0, r, x1, r + 5], fill=(196, 200, 204)); dr.line([(x0, r + 5), (x1, r + 5)], fill=(130, 134, 138), width=2)
    noise(x, yb, w, h - (yb - y), (150, 148, 142), 8, 615)   # бетонът на рампата
    for k in range(x0 - 8, x1 + 8, 12): dr.polygon([(k, yb), (k + 6, yb), (k + 12, yb + 6), (k + 6, yb + 6)], fill=(230, 190, 30))
    for q in (x0 - 4, x1 - 6): dr.rectangle([q, yb + 4, q + 10, yb + 18], fill=(20, 20, 20))   # буферите
    dr.rectangle([x1 + 10, y0 + 2, x1 + 16, y0 + 12], fill=(230, 230, 220)); dn.rectangle([x1 + 10, y0 + 2, x1 + 16, y0 + 12], fill=(255, 236, 190))
    pool(x, y, w, h, 0.5, 0.75, 0.62, 0.7, NATRII, 0.9)
    dr.rectangle([x + w // 2 - 6, y + 4, x + w // 2 + 6, y + 9], fill=(60, 200, 80) if opn else (210, 40, 30)); dn.rectangle([x + w // 2 - 6, y + 4, x + w // 2 + 6, y + 9], fill=(60, 255, 90) if opn else (255, 50, 40))   # светофарчето
# тухлени: голяма сводеста порта (дървена) и стълб от товарни врати с макара (стар склад)
x, y, w, h = cell('tu_porta', PW, PH); brick(x, y, w, h, STY['tu']['wall'], STY['tu']['mortar'], 620)
x0, x1, y0 = x + 16, x + w - 16, y + 14
dr.ellipse([x0 - 6, y0 - 6, x1 + 6, y0 + (x1 - x0) * 0.6], fill=dk(STY['tu']['wall'], 0.75)); dr.ellipse([x0, y0, x1, y0 + (x1 - x0) * 0.6 - 6], fill=(70, 58, 44)); dr.rectangle([x0, y0 + 30, x1, y + h], fill=(70, 58, 44))
for k in range(x0, x1, 8): dr.line([(k, y0 + 30), (k, y + h)], fill=(52, 42, 32), width=2)
xm = (x0 + x1) // 2; dr.line([(xm, y0 + 10), (xm, y + h)], fill=(30, 24, 20), width=3)
dr.rectangle([x0 + 10, y0 + 10, x1 - 10, y0 + 24], fill=(90, 110, 124)); dn.rectangle([x0 + 10, y0 + 10, x1 - 10, y0 + 24], fill=(255, 206, 140))
for q in (x0 - 12, x1 + 5): dr.rectangle([q, y0 + 22, q + 7, y0 + 32], fill=(230, 220, 190)); dn.ellipse([q - 6, y0 + 16, q + 13, y0 + 38], fill=(255, 214, 150))
flood(x, y, w, h, 0.2, 0.55)
x, y, w, h = cell('tu_tovar', MW, MH); brick(x, y, w, h, STY['tu']['wall'], STY['tu']['mortar'], 621)   # товарна врата на етаж (дървена, с рамка)
x0, x1, y0, y1 = x + 22, x + w - 22, y + 10, y + h - 6
dr.rectangle([x0 - 4, y0 - 4, x1 + 4, y1], fill=(196, 180, 160)); dr.rectangle([x0, y0, x1, y1], fill=(96, 70, 46)); dr.line([((x0 + x1) // 2, y0), ((x0 + x1) // 2, y1)], fill=(50, 36, 24), width=2)
dr.line([(x0, y0), (x1, y1)], fill=(120, 90, 60), width=3); dr.line([(x1, y0), (x0, y1)], fill=(120, 90, 60), width=3); flood(x, y, w, h, 0.16, 0.26)
newrow()
# ---------------------------------------------------------------- контейнер (склад ниво 1): страница (гофрирана) и врати
for n_, c in (('kont_str', (40, 96, 160)), ('kont_str_o', (200, 96, 36))):
    x, y, w, h = cell(n_, 256, 104); ribs(x, y, w, h, c, 640 + len(n_), step=10)
    dr.rectangle([x, y, x + w, y + 6], fill=dk(c, 0.7)); dr.rectangle([x, y + h - 6, x + w, y + h], fill=dk(c, 0.7))
x, y, w, h = cell('kont_vrata', MW, MH); ribs(x, y, w, h, (40, 96, 160), 650, step=10)
for q in (x + 30, x + 64): dr.line([(q, y + 6), (q, y + h - 6)], fill=(200, 200, 200), width=3)
dr.line([(x + w // 2, y), (x + w // 2, y + h)], fill=(20, 40, 70), width=2)
dr.rectangle([x + w // 2 - 7, y + 4, x + w // 2 + 7, y + 10], fill=(230, 230, 220)); pool(x, y, w, h, 0.5, 0.1, 0.8, 1.2, NATRII, 0.85); dn.rectangle([x + w // 2 - 7, y + 4, x + w // 2 + 7, y + 10], fill=(255, 236, 190))
newrow()
# ---------------------------------------------------------------- табели (свети винаги) и място за лого
def logo_mark(d, x, y, s, c=(240, 120, 30), bg=None):   # родов знак: кутия със стрелка
    if bg: d.rectangle([x, y, x + s, y + s], fill=bg)
    m = s // 6; d.polygon([(x + m, y + 2 * m), (x + s // 2, y + m), (x + s - m, y + 2 * m), (x + s // 2, y + 3 * m)], fill=add(c, 40))
    d.polygon([(x + m, y + 2 * m), (x + s // 2, y + 3 * m), (x + s // 2, y + s - m), (x + m, y + s - 2 * m)], fill=c)
    d.polygon([(x + s // 2, y + 3 * m), (x + s - m, y + 2 * m), (x + s - m, y + s - 2 * m), (x + s // 2, y + s - m)], fill=dk(c, 0.75))
SIGNS = [('n_zavod', 'ЗАВОД', ((24, 54, 120), WHITE)), ('n_logistika', 'ЛОГИСТИЧЕН ЦЕНТЪР', ((240, 240, 236), (30, 70, 140))), ('n_sklad', 'СКЛАД', ((240, 240, 236), (30, 70, 140))),
         ('n_kombinat', 'МАШИНОСТРОИТЕЛЕН КОМБИНАТ', ((196, 40, 32), WHITE))]
for n_, t, (bg, fg) in SIGNS:
    x, y, w, h = cell(n_, 336, 56); dr.rectangle([x, y, x + w, y + h], fill=bg); logo_mark(dr, x + 6, y + 4, 48); f_ = fit(t, w - 60, 40, FB, h)
    dr.text((x + 30 + w // 2, y + h // 2), t, font=f_, fill=fg, anchor='mm')
    dn.rectangle([x, y, x + w, y + h], fill=dk(bg, 0.6)); logo_mark(dn, x + 6, y + 4, 48); dn.text((x + 30 + w // 2, y + h // 2), t, font=f_, fill=fg, anchor='mm')
for n_, t, faded in (('n_fabrika', 'ФАБРИКА 1924', False), ('n_tekstil', 'ТЕКСТИЛЕН КОМБИНАТ', True), ('n_sklad3', 'СКЛАД № 3', False)):   # изписани с боя по тухлата
    x, y, w, h = cell(n_, 336, 56); brick(x, y, w, h, STY['tu']['wall'] if not faded else STY['dz']['wall'], STY['tu']['mortar'], 700 + len(t)); f_ = fit(t, w, 44, FS, h)
    tl = Image.new('L', (w, h), 0); ImageDraw.Draw(tl).text((w // 2, h // 2), t, font=f_, fill=255, anchor='mm')
    a = np.asarray(img.crop((x, y, x + w, y + h))).astype(np.float32); m = np.asarray(tl)[..., None] / 255.0 * (0.45 if faded else 0.85)
    if faded: m = m * (np.random.RandomState(9).rand(h, w, 1) > 0.35)
    paste(a * (1 - m) + np.array([236, 226, 200]) * m, x, y)
    if faded: grime(x, y, w, h, 710)
    else: flood(x, y, w, h, 0.3, 0.3)
x, y, w, h = cell('logo', 128, 128); dr.rectangle([x, y, x + w, y + h], fill=(246, 246, 242)); dr.rectangle([x + 3, y + 3, x + w - 4, y + h - 4], outline=(30, 70, 140), width=3)
logo_mark(dr, x + 24, y + 14, 80); f_ = fit('ЛОГО', w, 22); dr.text((x + w // 2, y + h - 18), 'ЛОГО', font=f_, fill=(30, 70, 140), anchor='mm')
dn.rectangle([x, y, x + w, y + h], fill=(200, 206, 214)); logo_mark(dn, x + 24, y + 14, 80, (255, 140, 40)); dn.text((x + w // 2, y + h - 18), 'ЛОГО', font=f_, fill=(40, 90, 180), anchor='mm')   # мястото за логото на играча (светеща кутия)
newrow()
# ---------------------------------------------------------------- комини, цистерни, покриви
x, y, w, h = cell('komin_cb', 128, 256)   # червено-бял комин (7 ленти), ленти от ръжда/сажди горе
for k in range(7): dr.rectangle([x, y + k * h // 7, x + w, y + (k + 1) * h // 7], fill=(196, 40, 32) if k % 2 == 0 else (236, 234, 228))
a = np.asarray(img.crop((x, y, x + w, y + h))).astype(np.float32); a *= (1 - np.clip(np.linspace(0.5, -0.4, h), 0, 1))[:, None, None] * 1 + 0; a[:24] *= 0.5; paste(a, x, y)
for k in range(0, h, 32): dr.line([(x, y + k), (x + w, y + k)], fill=(120, 110, 100), width=1)
x, y, w, h = cell('komin_tuhla', 128, 256); brick(x, y, w, h, (150, 66, 46), (176, 160, 140), 800)
for k in (20, 96, 180): dr.rectangle([x, y + k, x + w, y + k + 6], fill=(70, 70, 72))
dr.rectangle([x, y, x + w, y + 14], fill=(40, 36, 34))
x, y, w, h = cell('komin_beton', 64, 256); noise(x, y, w, h, (176, 174, 166), 10, 801); [dr.line([(x, y + k), (x + w, y + k)], fill=(150, 148, 140), width=1) for k in range(0, h, 20)]; dr.rectangle([x, y, x + w, y + 16], fill=(60, 58, 56))
x, y, w, h = cell('tsisterna', 128, 128); noise(x, y, w, h, (226, 228, 228), 6, 810)
for k in range(0, h, 26): dr.line([(x, y + k), (x + w, y + k)], fill=(176, 178, 180), width=2)
dr.line([(x + 20, y), (x + 20, y + h)], fill=(120, 124, 128), width=3); [dr.line([(x + 14, y + k), (x + 26, y + k)], fill=(120, 124, 128), width=1) for k in range(0, h, 8)]   # стълбата
dr.rectangle([x + 60, y + 40, x + 110, y + 64], fill=(40, 90, 160))
def roof(n_, c, amp, seed, pat=None, sz=128):
    x, y, w, h = cell(n_, sz, sz); noise(x, y, w, h, c, amp, seed)
    if pat == 'shev': ribs(x, y, w, h, c, seed, step=10)
    elif pat == 'bitum':
        rs = np.random.RandomState(seed)
        for k in range(8): px, py = rs.randint(w - 40), rs.randint(h - 30); dr.rectangle([x + px, y + py, x + px + 16 + rs.randint(24), y + py + 10 + rs.randint(20)], fill=dk(c, 0.8 + rs.rand() * 0.4))
        for k in range(0, w, 32): dr.line([(x + k, y), (x + k, y + h)], fill=dk(c, 0.86), width=1)
    elif pat == 'ker':
        for r in range(0, h, 10):
            dr.line([(x, y + r), (x + w, y + r)], fill=dk(c, 0.62), width=2)
            for k in range(((r // 10) % 2) * 5, w, 10): dr.arc([x + k - 5, y + r - 2, x + k + 5, y + r + 7], 0, 180, fill=dk(c, 1.2), width=1)
    return x, y, w, h
roof('lamarina', (150, 156, 160), 8, 900, 'shev'); roof('krov_bitum', (92, 92, 94), 16, 901, 'bitum'); roof('krov_beton', (156, 154, 148), 20, 902)
x, y, w, h = roof('keremidi_star', (150, 70, 52), 18, 903, 'ker'); grime(x, y, w, h, 904, k=0.35, streaks=0, moss=False)
x, y, w, h = roof('lamarina_ruzhda', (128, 84, 58), 12, 905, 'shev'); grime(x, y, w, h, 906, k=0.6, streaks=10, moss=False)
rs = np.random.RandomState(907)
for k in range(5): px, py = rs.randint(10, w - 40), rs.randint(10, h - 30); dr.polygon([(x + px, y + py), (x + px + 20 + rs.randint(14), y + py + 4), (x + px + 26, y + py + 18 + rs.randint(10)), (x + px + 4, y + py + 22)], fill=(18, 16, 14))   # дупките в покрива
x, y, w, h = cell('shed_staklo', 128, 128); grad(x, y, x + w, y + h, (130, 156, 172), 30, -20)   # стъклената стена на назъбения покрив (светлинник на цеха — свети на смяна)
for k in range(0, w, 16): dr.rectangle([x + k, y, x + k + 2, y + h], fill=(70, 74, 78))
for k in range(0, h, 32): dr.line([(x, y + k), (x + w, y + k)], fill=(70, 74, 78), width=2)
a_ = np.zeros((h, w, 3), np.float32); a_[:] = (255, 236, 196); a_ *= np.linspace(0.5, 0.95, h)[:, None, None]; paste(a_, x, y, nig); dg.rectangle([x, y, x + w - 1, y + h - 1], fill=50)
for k in range(0, w, 16): dn.rectangle([x + k, y, x + k + 2, y + h], fill=(0, 0, 0)); dg.rectangle([x + k, y, x + k + 2, y + h], fill=0)
x, y, w, h = roof('lamarina_svetl', (176, 180, 184), 8, 910, 'shev')   # с ивици светлинници (поликарбонат) — нощем светят слабо (група 110)
for k in (30, 90):
    dr.rectangle([x, y + k, x + w, y + k + 14], fill=(210, 220, 214)); a_ = np.zeros((14, w, 3), np.float32); a_[:] = (210, 200, 160); paste(a_, x, y + k, nig); dg.rectangle([x, y + k, x + w - 1, y + k + 13], fill=110)
newrow()
# ---------------------------------------------------------------- двор, соларни панели, турбина, дребни материали
x, y, w, h = cell('dvor_svet', 128, 128); noise(x, y, w, h, (84, 86, 88), 14, 1000)   # асфалт с петно от прожектор (alpha 255)
for k in range(0, w, 32): dr.rectangle([x + k, y + h - 6, x + k + 18, y + h - 2], fill=(220, 220, 210))
pool(x, y, w, h, 0.5, 0.5, 0.5, 0.5, NATRII, 1.0)
x, y, w, h = cell('solar', 128, 128); dr.rectangle([x, y, x + w, y + h], fill=(210, 214, 220))   # соларни модули 2 × 4 с клетки
for i in range(4):
    for j in range(2):
        px, py = x + 2 + i * 31, y + 2 + j * 62; grad(px, py, px + 29, py + 60, (34, 54, 104), 26, -10)
        for q in range(1, 6): dr.line([(px + q * 5, py), (px + q * 5, py + 60)], fill=(70, 90, 140), width=1)
        for q in range(1, 10): dr.line([(px, py + q * 6), (px + 29, py + q * 6)], fill=(70, 90, 140), width=1)
for n_, c in (('beton', (176, 174, 168)), ('beton_tamen', (120, 120, 116)), ('metal_tamen', (44, 46, 50)), ('metal_svetal', (172, 176, 180)), ('ruzhda', (128, 76, 48)),
              ('zhalt', (232, 186, 40)), ('sin', (40, 74, 140)), ('cherven', (190, 36, 32)), ('bql', (240, 240, 236)), ('turbina', (232, 234, 236)), ('asfalt', (84, 86, 88)),
              ('treva', (84, 110, 54)), ('chakal', (140, 136, 126)), ('darvo', (120, 92, 62))):
    x, y, w, h = cell(n_, 64, 64); noise(x, y, w, h, c, 8 if n_ not in ('treva', 'chakal') else 40, 1030 + len(n_))
    if n_ == 'ruzhda': grime(x, y, w, h, 1040, moss=False)
    if n_ == 'darvo': [dr.line([(x, y + k), (x + w, y + k)], fill=(80, 60, 40), width=1) for k in range(0, h, 9)]
x, y, w, h = cell('zhalt_cheren', 64, 64)
for k in range(-64, 64, 16): dr.polygon([(x + k, y + h), (x + k + 8, y + h), (x + k + 8 + h, y), (x + k + h, y)], fill=(232, 186, 40))
dr.rectangle([x, y, x + w, y + h], outline=None); a = np.asarray(img.crop((x, y, x + w, y + h))).astype(np.float32); m = (a.sum(2) > 500)[..., None]; paste(np.where(m, a, np.array([30, 30, 30])), x, y)
for n_, c in (('svet_topl', (255, 214, 150)), ('svet_bql', (240, 246, 255)), ('svet_natrii', NATRII), ('svet_cherv', (255, 50, 40)), ('svet_zelen', (60, 255, 90))):
    x, y, w, h = cell(n_, 32, 32); dr.rectangle([x, y, x + w, y + h], fill=add(dk(c, 0.6), 70)); dn.rectangle([x, y, x + w, y + h], fill=c)
x, y, w, h = cell('klima', 64, 64); noise(x, y, w, h, (196, 198, 200), 6, 1060); dr.ellipse([x + 10, y + 10, x + 54, y + 54], fill=(80, 84, 88)); [dr.line([(x + 12, y + k), (x + 52, y + k)], fill=(150, 152, 156), width=1) for k in range(14, 52, 5)]
x, y, w, h = cell('ograda', 128, 48); dr.rectangle([x, y, x + w, y + h], fill=(150, 154, 150)); [dr.line([(x + k, y), (x + k + 12, y + h)], fill=(90, 94, 98), width=1) for k in range(-12, w, 6)]; [dr.line([(x + k + 12, y), (x + k, y + h)], fill=(90, 94, 98), width=1) for k in range(-12, w, 6)]; dr.rectangle([x, y, x + w, y + 4], fill=(70, 74, 78))
x, y, w, h = cell('kupchina', 64, 64); rs = np.random.RandomState(1070); noise(x, y, w, h, (120, 100, 84), 30, 1070)   # отломки (тухли, бетон)
for k in range(30): px, py = rs.randint(w - 8), rs.randint(h - 6); dr.rectangle([x + px, y + py, x + px + 4 + rs.randint(6), y + py + 3 + rs.randint(4)], fill=[(150, 70, 50), (170, 166, 156), (90, 86, 80)][rs.randint(3)])

# нощем стените — слабо (тъмно копие на дневния цвят ~10 %)
nig = Image.fromarray(np.maximum(np.asarray(nig), (np.asarray(img).astype(np.float32) * 0.10).astype('uint8')))
for n_, (x, y, w, h) in rects.items():
    for im in (img, nig, grp): reg = im.crop((x, y, x + w, y + h)); im.paste(reg.resize((w + PAD * 2, h + PAD * 2), Image.NEAREST), (x - PAD, y - PAD)); im.paste(reg, (x, y))
nA = nig.convert('RGBA'); nA.putalpha(Image.eval(grp, lambda v: 255 - v))
img.save(OUT); nA.save(NIGHT); json.dump({'size': S, 'rects': rects}, open(JS, 'w')); print('атлас OK, до y', cy + rowh, len(rects), 'клетки')
