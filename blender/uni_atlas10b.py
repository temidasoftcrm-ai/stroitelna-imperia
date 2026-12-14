# uni_atlas10b.py — атлас с алфа маска (импостори на дървета от библиотеката, балюстради, решетки) + общи паркови клетки (12.12.2026, част 10: sentral_park, arka_vashington).
#   Импосторите идват от nash_darveta_imp.py (out/darveta_imp/) — рендери на готовите дървета от ~/3D_biblioteka/nashi/priroda/darveta, не нови.
import json
from uni_atlas_ny import *
from PIL import ImageFilter
IMPD = os.path.join(HERE, 'out', 'darveta_imp')
class AtlasA(Atlas):
    """Atlas (RGB) + отделна маска M; zapishi() записва RGBA. maska(n, m) — маската на клетка n (L, размерът на клетката), с ръб 4 px."""
    def __init__(s, *a, **k): super().__init__(*a, **k); s.M = Image.new('L', (s.S, s.S), 255); s.IMP = {}
    def maska(s, n, m, p=4):
        x, y, w, h = s.R[n]; e = np.pad(np.asarray(m), ((p, p), (p, p)), 'edge'); x0, y0 = max(0, x - p), max(0, y - p); s.M.paste(Image.fromarray(e[y0 - (y - p):, x0 - (x - p):]), (x0, y0))
    def zapishi(s):
        s.D = Image.merge('RGBA', (*s.D.convert('RGB').split(), s.M)); super().zapishi()
        json.dump(s.IMP, open(os.path.join(HERE, 'out', f'atlas_{s.ime}_imp.json'), 'w'), indent=1)
def izlej(im):
    """RGBA → RGB, в който прозрачните пиксели са разлети от съседите (без тъмен ореол при mipmap) + маска L."""
    a = np.asarray(im).astype(np.float32); al = a[..., 3:] / 255; rgb = a[..., :3]
    pm = Image.fromarray(np.clip(rgb * al, 0, 255).astype(np.uint8)); am = Image.fromarray((al[..., 0] * 255).astype(np.uint8))
    for r in (2, 6, 18):
        b = np.asarray(pm.filter(ImageFilter.GaussianBlur(r))).astype(np.float32); ba = np.asarray(am.filter(ImageFilter.GaussianBlur(r))).astype(np.float32)[..., None] / 255
        f = b / np.maximum(ba, 1e-3); m = (al < .5) & (ba > .02); rgb = np.where(m, f, rgb); al = np.where(m, 1.0, al)
    return Image.fromarray(np.clip(rgb, 0, 255).astype(np.uint8)), Image.fromarray(a[..., 3].astype(np.uint8))
def impostor(A, vid, nb, ng, ton=1.0):
    """Клетки nb (отстрани) и ng (отгоре) от рендерите на дървото vid; изрязва по алфата, записва размерите в метри в A.IMP[vid]."""
    J = json.load(open(os.path.join(IMPD, 'darveta_imp.json')))[vid]; o = {'h': J['h']}
    for n, f, key in ((nb, 'bok', 'bok'), (ng, 'gore', 'gore')):
        im = Image.open(os.path.join(IMPD, f'{vid}_{f}.png')).convert('RGBA'); W, H = im.size; x0, y0, x1, y1 = im.getchannel('A').point(lambda v: 255 if v > 24 else 0).getbbox(); x0, y0, x1, y1 = max(0, x0 - 2), max(0, y0 - 2), min(W, x1 + 2), min(H, y1 + 2)
        if key == 'bok': fw, fh = J['bok']; o['bok'] = [(x0 / W - .5) * fw, (x1 / W - .5) * fw, (1 - y1 / H) * fh, (1 - y0 / H) * fh]
        else: g = J['gore']; o['gore'] = [(x0 / W - .5) * g, (x1 / W - .5) * g, (.5 - y1 / H) * g, (.5 - y0 / H) * g]      # blender x, y (y = −z в three)
        _, _, cw, ch = A.R[n]; c = im.crop((x0, y0, x1, y1)).resize((cw, ch), Image.LANCZOS); rgb, al = izlej(c)
        if ton != 1.0: rgb = Image.fromarray(np.clip(np.asarray(rgb).astype(np.float32) * ton, 0, 255).astype(np.uint8))
        A.put(n, rgb, Image.new('RGB', (cw, ch))); A.maska(n, al)
    A.IMP[vid] = [round(v, 3) for v in o['bok']] + [round(v, 3) for v in o['gore']] + [o['h']]
def treva(A, n, col=(78, 118, 56), LZ=None):
    w, h, d, g, dd, dg, _ = A.cell(n); A.shum(d, np.array(col), 4, 4, 7, 9, 1.0); a = np.asarray(d).astype(np.float32); yy, xx = np.mgrid[0:h, 0:w]
    for _ in range(14): x, y, r = A.rnd.uniform(0, w), A.rnd.uniform(0, h), A.rnd.uniform(14, 40); a *= (1 + A.rnd.uniform(-.12, .1) * np.exp(-(((xx - x) / r) ** 2 + ((yy - y) / r) ** 2)))[..., None]
    d.paste(Image.fromarray(np.clip(a, 0, 255).astype(np.uint8))); A.put(n, d, g)
def alea(A, n, col=(128, 126, 120), heks=True):
    """Алея: шестоъгълни плочки (както в Сентрал Парк), по края бордюр; v — по дължината."""
    w, h, d, g, dd, dg, _ = A.cell(n); A.shum(d, np.array(col), 6, 6, 4, 5, 1.0)
    if heks:
        s = 9
        for j in range(-1, int(h // (s * 1.5)) + 2):
            for i in range(-1, int(w // (s * 1.73)) + 2):
                cx, cy = i * s * 1.732 + (j % 2) * s * .866, j * s * 1.5; dd.polygon([(cx + s * math.cos(math.radians(30 + 60 * k)), cy + s * math.sin(math.radians(30 + 60 * k))) for k in range(6)], outline=t3(col, .78))
    dd.rectangle((0, 0, 7, h), fill=t3(col, 1.18)); dd.rectangle((w - 8, 0, w, h), fill=t3(col, 1.18)); A.put(n, d, g); return d
def luch(A, n, den, sv=(255, 214, 150), k=1.0):
    """Светло петно под лампа: денем = клетката den (алеята), нощем — топъл кръг."""
    w, h = A.R[n][2:]; d = den.crop((0, 0, w, h)) if den.size[0] >= w else den.resize((w, h)); yy, xx = np.mgrid[0:h, 0:w]; r = np.hypot((xx + .5 - w / 2) / (w / 2), (yy + .5 - h / 2) / (h / 2))
    f = np.clip(1 - r, 0, 1) ** 1.6 * k; g = Image.fromarray((np.array(sv)[None, None] * f[..., None]).astype(np.uint8)); A.put(n, d, g)
def voda(A, n, col=(46, 74, 70), noshtno=(6, 10, 16), vylni=True):
    w, h, d, g, dd, dg, _ = A.cell(n, col); a = np.zeros((h, w, 3), np.float32) + col; yy, xx = np.mgrid[0:h, 0:w]
    if vylni: a *= (1 + .06 * np.sin(xx / w * 2 * math.pi * 3 + np.sin(yy / h * 2 * math.pi * 2) * 1.3) + .04 * np.sin(yy / h * 2 * math.pi * 5))[..., None]
    a += A.rnd.normal(0, 2, (h, w, 1)); d.paste(Image.fromarray(np.clip(a, 0, 255).astype(np.uint8))); dg.rectangle((0, 0, w, h), fill=noshtno); A.put(n, d, g)
def shist(A, n, col=(104, 104, 100)):
    """Манхатънски шист: сив, с наклонени тъмни ивици и искри слюда."""
    w, h, d, g, dd, dg, _ = A.cell(n); a = np.zeros((h, w, 3), np.float32) + col; yy, xx = np.mgrid[0:h, 0:w]; t = (xx * .35 + yy) / h
    a *= (1 + .16 * np.sin(t * 2 * math.pi * 7 + np.sin(xx / w * 9) * 1.4) + .07 * np.sin(t * 2 * math.pi * 23))[..., None]; a += A.rnd.normal(0, 7, (h, w, 1))
    sp = A.rnd.random((h, w)) > .985; a[sp] = 215; a *= (.85 + .3 * (1 - yy / h))[..., None] * .95 + .05
    d.paste(Image.fromarray(np.clip(a, 0, 255).astype(np.uint8))); A.put(n, d, g)
def kamak_red(A, n, col, red=16, blok=34, LZ=None, sila=(.0, .0)):
    w, h, d, g, dd, dg, _ = A.cell(n); A.shum(d, np.array(col), red, blok, 9, 4, .82)
    if LZ and sila[0]: A.svetni(d, g, (0, 1), sila, LZ)
    A.put(n, d, g)
def balust(A, n, col, LZ=None, sila=(.5, .3), stalb=4, ograda=False):
    """Балюстрада (алфа): горен и долен ръб, стълбчета; ograda=True — чугунена решетка с преплетени кръгове (Bow Bridge)."""
    w, h, d, g, dd, dg, _ = A.cell(n); A.shum(d, np.array(col), 8, 16, 4, 3, .95); m = Image.new('L', (w, h), 0); dm = ImageDraw.Draw(m)
    if ograda:
        dm.rectangle((0, 0, w, 7), fill=255); dm.rectangle((0, h - 7, w, h), fill=255); r = (h - 14) / 2 - 1; s = r * 1.1
        for i in range(-1, int(w / s) + 2): cx = i * s; dm.ellipse((cx - r, 7, cx + r, h - 7), outline=255, width=3)
        for i in range(0, int(w / (s * 4)) + 1): x = i * s * 4; dm.rectangle((x - 3, 0, x + 3, h), fill=255)
    else:
        dm.rectangle((0, 0, w, h * .16), fill=255); dm.rectangle((0, h * .86, w, h), fill=255); bw = w / (stalb * 4)
        for i in range(stalb * 4):
            cx = (i + .5) * bw
            if i % 4 == 0: dm.rectangle((cx - bw * .5, 0, cx + bw * .5, h), fill=255); continue
            dm.ellipse((cx - bw * .36, h * .40, cx + bw * .36, h * .78), fill=255); dm.rectangle((cx - bw * .16, h * .14, cx + bw * .16, h * .88), fill=255); dm.rectangle((cx - bw * .3, h * .76, cx + bw * .3, h * .88), fill=255)
        a = np.asarray(d).astype(np.float32); xx = np.arange(w); sh = .85 + .25 * np.cos(((xx % bw) / bw - .35) * math.pi)[None, :, None]; d.paste(Image.fromarray(np.clip(a * sh, 0, 255).astype(np.uint8)))
    if LZ: A.svetni(d, g, (0, 1), sila, LZ)
    A.put(n, d, g); A.maska(n, m)
def prosta(A, n, col, noshtno=None):
    w, h, d, g, dd, dg, _ = A.cell(n, col); A.shum(d, np.array(col), 8, 8, 3, 3, 1.0)
    if noshtno: dg.rectangle((0, 0, w, h), fill=noshtno)
    A.put(n, d, g)
def proveri(R, S=2048):
    """Застъпване/излизане на клетките (като overlap.py, но за R, сглобен в кода)."""
    L = list(R.items())
    for i, (a, (x, y, w, h)) in enumerate(L):
        if x + w > S or y + h > S: print('ВЪН', a)
        for b, (X, Y, W, H) in L[i + 1:]:
            if x - 4 < X + W and X - 4 < x + w and y - 4 < Y + H and Y - 4 < y + h: print('ЗАСТЪПВАНЕ', a, b)
