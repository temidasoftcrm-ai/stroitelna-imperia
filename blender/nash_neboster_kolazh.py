# Колажи за одобрение на НАШИТЕ небостъргачи (nash_neboster.py):
#  1) out/kolazh_neboster.jpg — свалените (assets/_svaleni/sky, бивши heavy/sky) до нашите по роля, ¾ ден + нощ, △ и KB под всеки
#  2) out/kolazh_neboster_silue.jpg — група от 12-те: ден / залез / нощ + отблизо върховете нощем (nash_neboster_silue.py)
#   python3 nash_neboster_kolazh.py <рендери старо> <рендери ново> <рендери силует> <neboster.json> <папка heavy/sky> <папка nashi/neboster>
import sys, json, os, glob
from PIL import Image, ImageDraw, ImageFont
RO, RN, RS, JS, OLD, NEW = sys.argv[1:7]
F = ImageFont.truetype('/usr/share/fonts/truetype/dejavu/DejaVuSans-Bold.ttf', 17); f2 = ImageFont.truetype('/usr/share/fonts/truetype/dejavu/DejaVuSans.ttf', 14)
FT = ImageFont.truetype('/usr/share/fonts/truetype/dejavu/DejaVuSans-Bold.ttf', 26)
MAP = {'neb_sin': ['sky-blue'], 'neb_zlato': ['gold2', 'gold'], 'neb_srebro': ['sky-white'], 'neb_violet': ['sky-violet'], 'neb_toplo': ['sky-warm'],
       'neb_shpil': ['bluespire', 'blue'], 'neb_dvoini': ['twin'], 'neb_stapala': ['ny256'], 'neb_usukana': ['skyspire', 'skyspire2', 'cocoon'],
       'neb_korona': ['usb'], 'neb_jilishte': ['nightres', 'sing'], 'neb_rebra': ['rand', 'night']}
OLDTRI = {'blue': 26211, 'bluespire': 80079, 'cocoon': 9126, 'gold': 76043, 'gold2': 76043, 'night': 328, 'nightres': 60, 'ny256': 22134, 'rand': 15052, 'sing': 26391,
          'sky-blue': 22996, 'skyspire': 80877, 'skyspire2': 60867, 'sky-violet': 11171, 'sky-warm': 10512, 'sky-white': 80849, 'twin': 180, 'usb': 1492}
info = {m['name']: m for m in json.load(open(JS))}
TW, TH, LAB, HEAD = 170, 300, 58, 30; BW = TW * 4 + 16; COLS = 3; ROWS = 4
K = Image.new('RGB', (BW * COLS, 60 + (HEAD + TH + LAB) * ROWS), (28, 30, 34)); d = ImageDraw.Draw(K)
d.text((BW * COLS // 2, 30), 'Небостъргачи: свалените (assets/_svaleni/sky, бивши heavy/sky) → НАШИТЕ (assets/nashi/neboster) — ¾ ден / нощ', font=FT, fill=(240, 240, 240), anchor='mm')
kb = lambda p: os.path.getsize(p) // 1024
for i, (nm, olds) in enumerate(MAP.items()):
    m = info[nm]; x0 = (i % COLS) * BW + 8; y0 = 60 + (i // COLS) * (HEAD + TH + LAB)
    d.text((x0, y0 + HEAD // 2), f"{m['rol']}", font=F, fill=(255, 220, 150), anchor='lm')
    o = olds[0]
    for j, (src, nmf) in enumerate(((RO, o), (RO, o), (RN, nm), (RN, nm))):
        t = 'den' if j % 2 == 0 else 'nosht'; p = os.path.join(src, f'{nmf}_{t}.png')
        if os.path.exists(p): K.paste(Image.open(p).convert('RGB').resize((TW, TH), Image.LANCZOS), (x0 + j * TW, y0 + HEAD))
    yl = y0 + HEAD + TH + 4
    ot = sum(OLDTRI[q] for q in olds); ok = sum(kb(os.path.join(OLD, q + '.glb')) for q in olds)
    d.text((x0 + 4, yl), f"СТАРО: {', '.join(olds)}", font=f2, fill=(230, 150, 150)); d.text((x0 + 4, yl + 18), f"{OLDTRI[o]:,} △ · {kb(os.path.join(OLD, o + '.glb'))} KB" , font=f2, fill=(230, 200, 200))
    if len(olds) > 1: d.text((x0 + 4, yl + 36), f"всички {len(olds)}: {ot:,} △ · {ok} KB", font=f2, fill=(200, 170, 170))
    nk = kb(os.path.join(NEW, nm + '.glb')); n1 = kb(os.path.join(NEW, nm + '_lod1.glb'))
    d.text((x0 + 2 * TW + 4, yl), f"НАШЕ: {nm} · {m['h']:g} м · {m['floors']} ет.", font=f2, fill=(150, 230, 150)); d.text((x0 + 2 * TW + 4, yl + 18), f"{m['tris']} △ / LOD1 {m['lod1']} △ · {nk}+{n1} KB", font=f2, fill=(200, 240, 200))
    d.text((x0 + 2 * TW + 4, yl + 36), '+ общ атлас (3 webp)', font=f2, fill=(160, 180, 160))
K.save(os.path.join(os.path.dirname(os.path.abspath(__file__)), 'out', 'kolazh_neboster.jpg'), quality=88); print('kolazh_neboster', K.size)
# 2) силует
W, H = 960, 540; S2 = Image.new('RGB', (W * 2, 50 + (H + 30) * 2 + 30 + 240 * 2), (20, 22, 26)); d = ImageDraw.Draw(S2)
d.text((W, 25), 'НАШИТЕ небостъргачи — група: ден / залез (свети ~45 % от прозорците, маска в алфата) / нощ  ·  долу: върховете нощем', font=FT, fill=(240, 240, 240), anchor='mm')
for i, (t, lb) in enumerate((('den', 'ден'), ('zalez', 'залез'), ('nosht', 'нощ'))):
    x, y = (i % 2) * W, 50 + (i // 2) * (H + 30); S2.paste(Image.open(os.path.join(RS, f'silue_{t}.png')).convert('RGB').resize((W, H), Image.LANCZOS), (x, y + 30)); d.text((x + 10, y + 15), lb, font=F, fill=(255, 220, 150), anchor='lm')
vs = sorted(glob.glob(os.path.join(RS, 'vrah_*.png'))); x, y = W, 50 + H + 30 + 30
for k, p in enumerate(vs[:8]):
    S2.paste(Image.open(p).convert('RGB').resize((240, 240), Image.LANCZOS), (x + (k % 4) * 240, y + (k // 4) * 240))
d.text((W + 10, 50 + H + 30 + 15), 'отблизо: корони, шпилове, наклонен кристал, хеликоптерни площадки, авиационни светлини (avia_*)', font=f2, fill=(255, 220, 150), anchor='lm')
S2 = S2.crop((0, 0, W * 2, 50 + (H + 30) * 2 + 30))
S2.save(os.path.join(os.path.dirname(os.path.abspath(__file__)), 'out', 'kolazh_neboster_silue.jpg'), quality=88); print('silue', S2.size)
