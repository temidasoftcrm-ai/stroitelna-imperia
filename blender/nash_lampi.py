# Наш генератор: улични лампи — 55 модела в 7 семейства (параметри + сийд) за „Строителна империя“, по ~/Documents/Games/shared/3D_STANDART.md.
# Семейства: magistrala (високи, двойни рамена, пречупен/извит стълб), gradski (LED „кобри“, банери, саксии), parkovi (на стълбче: глобус, фенер,
# гъба, конус), istoricheski (чугунени: канелюрена основа, яки, 1–4 фенера, кръстачка, връх), moderni (тънки, „острие“, пръстен, колона),
# most (на парапет), tunel (на стена). Детайлите — от атласа nash_atlas_ulica.py: боя, основа с болтове, капак с номер, табелка, банери, саксии.
# Два материала: 'atlas' (всичко) и 'light' (абажурите — играта им дава своя светещ материал). Ос Y нагоре в three; рамото/абажурът — към +Z
# (тук −Y); стълбът в (0, 0). Всеки модел: обект lamp_<семейство>_<NN> + ред в lampi.json (вид за играта, височина, △).
#   blender -b --python nash_lampi.py -- <atlas.json> <изход.glb> <lampi.json>
import bpy, bmesh, sys, json, math, random
from mathutils import Vector
argv = sys.argv[sys.argv.index('--') + 1:]
A = json.load(open(argv[0])); OUT, OUTJ = argv[1], argv[2]; SZ = A['size']; R = A['rects']
bpy.ops.wm.read_factory_settings(use_empty=True)

import os; sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from ulica_geo import *
import ulica_geo; ulica_geo.setup(A); R = ulica_geo.R

# ---- части
def osnova(b, kind, paint, r=0.16, h=0.6, n=8):
    if kind == 'beton': b.box(-0.35, 0.35, -0.05, 0.35, -0.35, 0.35, 'beton_osnova'); b.cyl(0, 0.35, 0, 0.2, 0.2, 0.06, n, 'boya_pocink')   # фундамент + фланец
    elif kind == 'chugun': b.cyl(0, 0, 0, r * 1.6, r * 1.3, h * 0.35, n, 'osnova_' + paint); b.cyl(0, h * 0.35, 0, r * 1.3, r * 0.9, h * 0.65, n, 'osnova_' + paint); b.cyl(0, h, 0, r * 1.05, r * 1.05, 0.05, n, 'boya_' + paint)
    elif kind == 'flanec': b.cyl(0, 0, 0, r * 1.5, r * 1.5, 0.05, n, 'boya_' + paint); b.cyl(0, 0.05, 0, r * 1.15, r, 0.35, n, 'osnova_' + paint)
def stalb(b, H, r0, r1, paint, n=8, kapak=True, y0=0.0):
    cap = 'kapak_' + paint if ('kapak_' + paint) in R and kapak else 'boya_' + paint
    b.tube([(0, y0, 0), (0, y0 + 0.35, 0), (0, y0 + 1.4, 0), (0, H, 0)], [r0, r0 * 0.995, r0 * 0.97, r1], n, 'boya_' + paint, cells=['boya_' + paint, cap, 'boya_' + paint])
def tabelka(b, y, r, i):   # табелката с номера на стълба (към платното)
    b.box(-0.08, 0.08, y, y + 0.08, r + 0.005, r + 0.02, 'boya_pocink', front='nomer_%d' % (i % 4))
def kutia(b, y, r, paint):   # кутия за кабелите отстрани
    b.box(r, r + 0.12, y, y + 0.32, -0.08, 0.08, 'boya_' + paint)
def kabel(b, p0, p1, sag=0.25):
    m = ((p0[0] + p1[0]) / 2, (p0[1] + p1[1]) / 2 - sag, (p0[2] + p1[2]) / 2); b.tube([p0, m, p1], [0.012] * 3, 3, 'kabel', cap=False)
def rqmo(b, H, L, shape, paint, sign=1, r=0.045, n=6):   # рамо от стълба към +z (sign = −1 → към −z); shape: prav / kriv / pod_ygyl / dvoino
    s = sign
    if shape == 'prav': path = [(0, H - 0.15, 0), (0, H - 0.05, s * L)]
    elif shape == 'kriv': path = [(0, H - 0.6, 0), (0, H - 0.1, s * L * 0.25), (0, H + 0.05, s * L * 0.6), (0, H, s * L)]
    elif shape == 'pod_ygyl': path = [(0, H - 0.2, 0), (0, H + L * 0.25, s * L)]
    else: path = [(0, H - 0.25, 0), (0, H - 0.05, s * L)]
    b.tube(path, [r] * len(path), n, 'boya_' + paint)
    if shape == 'dvoino': b.tube([(0, H - 0.9, 0), (0, H - 0.12, s * L * 0.55)], [r * 0.7] * 2, n, 'boya_' + paint)   # подпората
    return path[-1]
def led_glava(b, p, paint, w=0.32, d=0.75, h=0.12, tilt=0.0):   # плоска LED глава, светлото — отдолу
    x, y, z = p; b.box(x - w / 2, x + w / 2, y - h, y, z - 0.1, z + d - 0.1, 'boya_' + paint); b.box(x - w / 2 + 0.03, x + w / 2 - 0.03, y - h - 0.02, y - h, z - 0.05, z + d - 0.15, 'steklo', 1)
def kobra(b, p, paint):   # „кобра“: удължена глава, леко заоблена
    x, y, z = p; b.tube([(x, y, z - 0.15), (x, y + 0.03, z + 0.3), (x, y, z + 0.75)], [0.1, 0.17, 0.08], 6, 'boya_' + paint); b.box(x - 0.12, x + 0.12, y - 0.12, y - 0.08, z + 0.05, z + 0.6, 'steklo', 1)
def fener(b, x, y, z, paint, w=0.34, h=0.48, n=6, kind='klasik'):
    b.cyl(x, y, z, w * 0.35, w * 0.45, 0.08, n, 'boya_' + paint)
    if kind == 'klasik': b.cyl(x, y + 0.08, z, w * 0.42, w * 0.56, h, n, 'steklo', 1); b.cyl(x, y + 0.08 + h, z, w * 0.66, 0.03, 0.2, n, 'boya_' + paint); b.cyl(x, y + 0.28 + h, z, 0.03, 0.01, 0.12, 4, 'boya_' + paint)
    elif kind == 'shestostenen': b.cyl(x, y + 0.08, z, w * 0.5, w * 0.5, h, n, 'steklo', 1); b.cyl(x, y + 0.08 + h, z, w * 0.62, w * 0.2, 0.12, n, 'boya_' + paint); b.ball(x, y + 0.25 + h, z, 0.05, 6, 3, 'boya_' + paint, 0)
    else: b.cyl(x, y + 0.08, z, w * 0.5, w * 0.3, h * 0.6, n, 'steklo', 1); b.cyl(x, y + 0.08 + h * 0.6, z, w * 0.7, w * 0.3, 0.1, n, 'boya_' + paint)   # „камбана“
def baneri(b, H, paint, i):
    y0, y1 = H * 0.55, H * 0.55 + 1.9; b.tube([(0, y1 + 0.05, 0), (0.65, y1 + 0.05, 0)], [0.02] * 2, 4, 'boya_' + paint); b.tube([(0, y0 - 0.05, 0), (0.65, y0 - 0.05, 0)], [0.02] * 2, 4, 'boya_' + paint)
    U0, U1, V0, V1 = uvr('baner_%d' % (i % 6))
    for zz, flip in ((0.01, False), (-0.01, True)):
        pts = [(0.05, y0, zz), (0.65, y0, zz), (0.65, y1, zz), (0.05, y1, zz)]; uv = [(U0, V0), (U1, V0), (U1, V1), (U0, V1)]
        b.face(pts if not flip else list(reversed(pts)), uv if not flip else list(reversed(uv)))
def saksia(b, H, i, r=0.32):
    y = H * 0.45; b.cyl(0, y, 0, r * 0.75, r, 0.28, 8, 'saksia_%d' % (i % 3)); b.ball(0, y + 0.3, 0, r * 0.95, 8, 3, 'saksia_%d' % (i % 3), 0)

LAMPS = []
def add(fam, i, kind, H, fn):
    b = L(); fn(b); o = b.obj(f'lamp_{fam}_{i:02d}')
    LAMPS.append(dict(name=o.name, fam=fam, kind=kind, h=round(H, 2), tris=sum(len(p.vertices) - 2 for p in o.data.polygons)))
rs = random.Random(2027)
# ---- магистрала (8): 10–12 м, поцинковани/сиви, единични и двойни рамена, пречупен и извит стълб
for i in range(8):
    H = rs.choice([10, 11, 12]); paint = rs.choice(['pocink', 'siv', 'antracit']); shape = ['prav', 'kriv', 'pod_ygyl', 'dvoino'][i % 4]; dbl = i >= 4
    def f(b, H=H, paint=paint, shape=shape, dbl=dbl, i=i):
        osnova(b, 'beton', paint); 
        if i % 3 == 2:   # пречупен стълб: горната част се накланя към платното
            b.tube([(0, 0.4, 0), (0, 1.4, 0), (0, H * 0.75, 0), (0, H, 0.9)], [0.13, 0.125, 0.1, 0.07], 8, 'boya_' + paint, cells=['kapak_' + paint if 'kapak_' + paint in R else 'boya_' + paint, 'boya_' + paint, 'boya_' + paint])
            led_glava(b, (0, H, 0.95), paint, 0.36, 0.8)
            if dbl: b.tube([(0, H * 0.75, 0), (0, H, -0.9)], [0.08, 0.07], 8, 'boya_' + paint); led_glava(b, (0, H, -1.65), paint, 0.36, 0.8)
        else:
            stalb(b, H, 0.13, 0.075, paint, y0=0.4); L_ = rs.uniform(1.8, 2.6)
            p = rqmo(b, H, L_, shape, paint); led_glava(b, p, paint, 0.36, 0.85)
            if dbl: p2 = rqmo(b, H, L_, shape, paint, -1); led_glava(b, (p2[0], p2[1], p2[2] - 0.65), paint, 0.36, 0.85)
        tabelka(b, 2.0, 0.12, i); kutia(b, 0.9, 0.12, paint)
    add('magistrala', i, 'cobra2' if dbl else 'cobra', H, f)
# ---- градски (10): 7–9 м LED/кобра; банери и саксии
for i in range(10):
    H = rs.choice([7, 8, 9]); paint = ['antracit', 'siv', 'zelen', 'cheren', 'pocink'][i % 5]; head = i % 3; extra = ['', 'baneri', 'saksia', '', 'baneri'][i % 5]; dbl = i in (6, 9)
    def f(b, H=H, paint=paint, head=head, extra=extra, dbl=dbl, i=i):
        osnova(b, 'flanec', paint if paint in ('antracit', 'pocink', 'zelen', 'cheren') else 'antracit', 0.11); stalb(b, H, 0.1, 0.06, paint)
        for sg in ((1, -1) if dbl else (1,)):
            p = rqmo(b, H, rs.uniform(1.2, 1.8), ['kriv', 'prav', 'pod_ygyl'][head], paint, sg)
            if head == 0: kobra(b, p if sg > 0 else (p[0], p[1], p[2] - 0.6), paint)
            else: led_glava(b, p if sg > 0 else (p[0], p[1], p[2] - 0.6), paint)
        if extra == 'baneri': baneri(b, H, paint, i)
        if extra == 'saksia': saksia(b, H, i)
        tabelka(b, 1.8, 0.1, i)
    add('gradski', i, 'cobra2' if dbl else 'cobra', H, f)
# ---- паркови (8): 3,5–4,5 м, връх: глобус / фенер / гъба / конус / цилиндър
for i in range(8):
    H = rs.uniform(3.4, 4.4); paint = ['cheren', 'zelen', 'antracit', 'bronz'][i % 4]; top = i % 5
    def f(b, H=H, paint=paint, top=top, i=i):
        osnova(b, 'flanec', paint if paint != 'bronz' else 'cheren', 0.08); stalb(b, H, 0.065, 0.05, paint, 6, kapak=False)
        if top == 0: b.ball(0, H + 0.25, 0, 0.25, 10, 6)
        elif top == 1: fener(b, 0, H, 0, paint)
        elif top == 2: b.cyl(0, H, 0, 0.05, 0.05, 0.1, 6, 'boya_' + paint); b.cyl(0, H + 0.1, 0, 0.5, 0.5, 0.05, 12, 'steklo', 1); b.cyl(0, H + 0.15, 0, 0.55, 0.05, 0.18, 12, 'boya_' + paint)
        elif top == 3: b.cyl(0, H, 0, 0.32, 0.08, 0.35, 8, 'steklo', 1); b.cyl(0, H + 0.35, 0, 0.1, 0.04, 0.08, 8, 'boya_' + paint)
        else: b.cyl(0, H, 0, 0.12, 0.12, 0.6, 8, 'steklo', 1); b.cyl(0, H + 0.6, 0, 0.15, 0.15, 0.05, 8, 'boya_' + paint)
    add('parkovi', i, ['globe', 'post', 'disc2', 'post', 'post'][top], H, f)
# ---- исторически (10): чугунени — основа, яки, 1–4 фенера на конзоли, кръстачка, връх
for i in range(10):
    H = rs.uniform(4.2, 6.0); paint = ['cheren', 'zelen', 'cheren', 'bronz'][i % 4]; nf = [1, 1, 2, 2, 3, 4, 1, 2, 3, 1][i]; fk = ['klasik', 'shestostenen', 'kambana'][i % 3]
    def f(b, H=H, paint=paint, nf=nf, fk=fk, i=i):
        op = paint if paint != 'bronz' else 'cheren'; osnova(b, 'chugun', op, 0.14, 0.9); stalb(b, H, 0.08, 0.055, paint, 8, kapak=False, y0=0.9)
        for yy in (1.6, H * 0.7): b.cyl(0, yy, 0, 0.1, 0.1, 0.06, 8, 'boya_' + paint)   # яките
        if nf == 1 and i % 2 == 0: fener(b, 0, H, 0, paint, kind=fk)
        elif nf == 1:   # фенер на извита конзола
            p = rqmo(b, H, 0.75, 'kriv', paint, 1, 0.03); fener(b, 0, p[1] - 0.6, p[2], paint, kind=fk); b.tube([(0, p[1], p[2]), (0, p[1] - 0.12, p[2])], [0.015] * 2, 4, 'boya_' + paint)
        else:
            for k in range(nf):
                a = 2 * math.pi * k / nf + (0 if nf != 2 else math.pi / 2); dx, dz = math.sin(a) * 0.55, math.cos(a) * 0.55
                b.tube([(0, H - 0.3, 0), (dx * 0.5, H - 0.1, dz * 0.5), (dx, H - 0.15, dz)], [0.025] * 3, 4, 'boya_' + paint); fener(b, dx, H - 0.6, dz, paint, 0.3, 0.42, kind=fk)
            b.cyl(0, H - 0.3, 0, 0.05, 0.02, 0.5, 6, 'boya_' + paint); b.ball(0, H + 0.25, 0, 0.06, 6, 3, 'boya_' + paint, 0)   # връхчето
    add('istoricheski', i, 'ornate' if nf == 1 and i % 2 == 0 and H > 5 else 'arm' if nf == 1 else 'double' if nf == 2 else 'triple', H, f)
# ---- модерни (8): тънки, „острие“, пръстен, светеща колона, двустранна Т-глава
for i in range(8):
    H = rs.uniform(5, 8); paint = ['antracit', 'pocink', 'bql', 'cheren'][i % 4]; kind = i % 4
    def f(b, H=H, paint=paint, kind=kind, i=i):
        osnova(b, 'flanec', paint if paint in ('antracit', 'pocink', 'cheren') else 'pocink', 0.09)
        if kind == 0: b.box(-0.06, 0.06, 0, H, -0.06, 0.06, 'boya_' + paint); b.box(-0.05, 0.05, H - 0.1, H, 0, 1.4, 'boya_' + paint); b.box(-0.04, 0.04, H - 0.12, H - 0.1, 0.2, 1.35, 'steklo', 1)
        elif kind == 1: stalb(b, H, 0.07, 0.05, paint, 8, kapak=False); [b.tube([(0.55 * math.cos(2 * math.pi * k / 10), H + 0.3, 0.55 * math.sin(2 * math.pi * k / 10)), (0.55 * math.cos(2 * math.pi * (k + 1) / 10), H + 0.3, 0.55 * math.sin(2 * math.pi * (k + 1) / 10))], [0.05] * 2, 4, 'steklo', 1, cap=False) for k in range(10)]; b.tube([(0, H, 0), (0, H + 0.3, 0.55)], [0.02] * 2, 4, 'boya_' + paint)
        elif kind == 2: b.box(-0.09, 0.09, 0, H * 0.55, -0.09, 0.09, 'boya_' + paint); b.box(-0.07, 0.07, H * 0.55, H * 0.55 + 1.2, -0.07, 0.07, 'steklo', 1); b.box(-0.09, 0.09, H * 0.55 + 1.2, H * 0.55 + 1.3, -0.09, 0.09, 'boya_' + paint)
        else: stalb(b, H, 0.08, 0.06, paint, 8); b.box(-0.06, 0.06, H, H + 0.08, -1.1, 1.1, 'boya_' + paint); [b.box(-0.05, 0.05, H - 0.02, H, sz * 0.4, sz * 1.05, 'steklo', 1) if sz > 0 else b.box(-0.05, 0.05, H - 0.02, H, -1.05, -0.4, 'steklo', 1) for sz in (1, -1)]
        tabelka(b, 1.6, 0.09, i)
    add('moderni', i, ['cobra', 'disc2', 'post', 'cobra2'][kind], H if kind != 2 else H * 0.55 + 1.3, f)
# ---- мост (4): на парапет — каменен/бетонен постамент + фенер или модерна
for i in range(4):
    H = rs.uniform(3.6, 4.6); paint = ['cheren', 'zelen', 'pocink', 'antracit'][i]
    def f(b, H=H, paint=paint, i=i):
        b.box(-0.3, 0.3, 0, 1.1, -0.3, 0.3, 'beton_osnova'); stalb(b, H, 0.07, 0.05, paint, 8, kapak=False, y0=1.1)
        if i < 2: [fener(b, sx * 0.4, H - 0.45, 0, paint, 0.3, 0.4) for sx in (-1, 1)]; b.tube([(-0.4, H - 0.05, 0), (0, H + 0.1, 0), (0.4, H - 0.05, 0)], [0.025] * 3, 4, 'boya_' + paint)
        else: p = rqmo(b, H, 0.9, 'kriv', paint); led_glava(b, p, paint, 0.26, 0.5)
    add('most', i, 'double' if i < 2 else 'arm', H, f)
# ---- тунел (3): на стена (за подлези/тунели) — конзола + кутия; стои в (0, 0) с гръб към стената
for i in range(3):
    H = 4.5 + i * 0.5; paint = ['siv', 'pocink', 'antracit'][i]
    def f(b, H=H, paint=paint, i=i):
        b.box(-0.2, 0.2, H - 0.3, H + 0.1, -0.06, 0, 'boya_' + paint); b.box(-0.04, 0.04, H - 0.15, H - 0.05, 0, 0.35, 'boya_' + paint)
        b.box(-0.5 + i * 0.1, 0.5 - i * 0.1, H - 0.25, H - 0.05, 0.3, 0.55, 'boya_' + paint); b.box(-0.46 + i * 0.1, 0.46 - i * 0.1, H - 0.27, H - 0.25, 0.32, 0.53, 'steklo', 1)
        kabel(b, (0.2, H - 0.2, -0.03), (1.6, H - 0.2, -0.03), 0.1)
    add('tunel', i, 'tunel', H, f)
# ---- износ
for o in bpy.context.scene.objects: o.select_set(True)
bpy.ops.export_scene.gltf(filepath=OUT, export_format='GLB', export_yup=True, export_apply=True, export_materials='EXPORT', export_image_format='NONE')
json.dump(LAMPS, open(OUTJ, 'w'), ensure_ascii=False, indent=0)
fams = {}
for l in LAMPS: fams.setdefault(l['fam'], []).append(l['tris'])
print('OK', len(LAMPS), 'лампи;', {k: (len(v), min(v), max(v)) for k, v in fams.items()})
