# Наш генератор: товарен контейнер 20' за „Строителна империя“ (по ~/Documents/Games/shared/3D_STANDART.md) — вместо sf-container (11 098 △).
# Атлас 1024² (рисува се тук, с PIL): ребрата на страните, вратите с лостовете, краят, покривът, ъгловите отливки — СВЕТЛО-СИВО,
# за да се умножи по цвета в играта (boatsreal.js оцветява контейнерите: червен / син / зелен). Кутия 2,44 × 2,59 × 6,06 м, по z.
#   1) python3 nash_kontejner.py atlas <atlas.png> <atlas.json>      2) blender -b --python nash_kontejner.py -- <atlas.json> <изход.glb>
import sys, json, os, math, random
if len(sys.argv) > 1 and sys.argv[1] == 'atlas':
    from PIL import Image, ImageDraw, ImageFont
    import numpy as np
    S = 1024; img = Image.new('RGB', (S, S), (200, 200, 200)); d = ImageDraw.Draw(img); R = {}
    FB = '/usr/share/fonts/truetype/dejavu/DejaVuSansCondensed-Bold.ttf'
    def base(x, y, w, h, seed):
        rs = np.random.RandomState(seed); a = np.zeros((h, w, 3)); a[:] = 222; a += ((rs.rand(h, w) - 0.5) * 16)[..., None]
        for _ in range(14):   # ръждиви потеци (тъмни, оцветяват се с цвета)
            sx = rs.randint(0, w); sy = rs.randint(0, h // 3); L = rs.randint(h // 6, h // 2); a[sy:sy + L, sx:sx + 3] *= 0.78
        img.paste(Image.fromarray(np.clip(a, 0, 255).astype('uint8')), (x, y))
    # страна: 1024 × 256 (12,19 × 2,59 м), вертикални ребра + надпис
    x, y, w, h = 0, 0, 1024, 256; base(x, y, w, h, 1)
    for xx in range(0, w, 14): d.rectangle([x + xx, y + 10, x + xx + 6, y + h - 10], fill=(196, 196, 196)); d.line([(x + xx + 7, y + 10), (x + xx + 7, y + h - 10)], fill=(240, 240, 240), width=2)
    d.rectangle([x, y, x + w, y + 10], fill=(150, 150, 150)); d.rectangle([x, y + h - 10, x + w, y + h], fill=(140, 140, 140))
    f = ImageFont.truetype(FB, 72); d.text((x + w // 2, y + h // 2), 'IMPERIA LINES', font=f, fill=(250, 250, 250), anchor='mm', stroke_width=3, stroke_fill=(120, 120, 120))
    d.text((x + 70, y + 30), 'IMPU 402718 3', font=ImageFont.truetype(FB, 22), fill=(40, 40, 40)); R['strana'] = [x, y, w, h]
    # врати: 256 × 272 (2,44 × 2,59)
    x, y, w, h = 0, 260, 256, 272; base(x, y, w, h, 2)
    for xx in (0, 128): d.rectangle([x + xx + 4, y + 8, x + xx + 124, y + h - 8], outline=(150, 150, 150), width=4)
    for xx in (30, 96, 160, 226): d.rectangle([x + xx - 3, y + 8, x + xx + 3, y + h - 8], fill=(110, 110, 110)); [d.rectangle([x + xx - 7, y + yy, x + xx + 7, y + yy + 10], fill=(90, 90, 90)) for yy in (60, 190)]
    d.text((x + 64, y + 40), 'MAX GR 30480', font=ImageFont.truetype(FB, 12), fill=(40, 40, 40)); R['vrati'] = [x, y, w, h]
    # край (без врати): ребра хоризонтални
    x, y, w, h = 260, 260, 256, 272; base(x, y, w, h, 3)
    for yy in range(10, h, 16): d.rectangle([x + 6, y + yy, x + w - 6, y + yy + 7], fill=(198, 198, 198))
    R['kray'] = [x, y, w, h]
    # покрив: 1024 × 240, напречни вълни
    x, y, w, h = 0, 540, 1024, 240; base(x, y, w, h, 4)
    for xx in range(0, w, 24): d.rectangle([x + xx, y, x + xx + 10, y + h], fill=(205, 205, 205))
    R['pokriv'] = [x, y, w, h]
    # ъглови отливки — тъмни
    x, y, w, h = 520, 260, 64, 64; d.rectangle([x, y, x + w, y + h], fill=(80, 80, 80)); d.ellipse([x + 20, y + 20, x + 44, y + 44], fill=(30, 30, 30)); R['ygyl'] = [x, y, w, h]
    img.save(sys.argv[2]); json.dump({'size': S, 'rects': R}, open(sys.argv[3], 'w')); print('атлас OK'); sys.exit(0)
import bpy
argv = sys.argv[sys.argv.index('--') + 1:]
A = json.load(open(argv[0])); OUT = argv[1]
bpy.ops.wm.read_factory_settings(use_empty=True)
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__))); import ulica_geo; ulica_geo.setup(A); from ulica_geo import L, uvr
W, H, D = 2.44, 2.59, 6.06   # 20' (кутията на играта е с пропорциите на 20-футов)
b = L(); x0, x1, z0, z1 = -W / 2, W / 2, -D / 2, D / 2
def q(pts, cell, flip=False):
    U0, U1, V0, V1 = uvr(cell); uv = [(U0, V0), (U1, V0), (U1, V1), (U0, V1)]
    b.face(pts, uv)
q([(x1, 0, z1), (x1, 0, z0), (x1, H, z0), (x1, H, z1)], 'strana'); q([(x0, 0, z0), (x0, 0, z1), (x0, H, z1), (x0, H, z0)], 'strana')   # страните (+x, −x)
q([(x0, 0, z1), (x1, 0, z1), (x1, H, z1), (x0, H, z1)], 'vrati'); q([(x1, 0, z0), (x0, 0, z0), (x0, H, z0), (x1, H, z0)], 'kray')      # вратите (+z), краят (−z)
q([(x0, H, z1), (x1, H, z1), (x1, H, z0), (x0, H, z0)], 'pokriv'); q([(x0, 0, z0), (x1, 0, z0), (x1, 0, z1), (x0, 0, z1)], 'pokriv')    # покрив, дъно
for sx in (x0, x1):   # ъгловите отливки
    for sy in (0, H - 0.12):
        for sz in (z0, z1): b.box(sx - 0.07 if sx > 0 else sx - 0.01, sx + 0.01 if sx > 0 else sx + 0.07, sy, sy + 0.12, sz - 0.01 if sz < 0 else sz - 0.08, sz + 0.08 if sz < 0 else sz + 0.01, 'ygyl')
o = b.obj('nash_kontejner'); o.data.materials[0].name = 'nash_kont'
print('OK △', sum(len(p.vertices) - 2 for p in o.data.polygons)); o.select_set(True)
bpy.ops.export_scene.gltf(filepath=OUT, export_format='GLB', use_selection=True, export_yup=True, export_apply=True, export_materials='EXPORT', export_image_format='NONE')
