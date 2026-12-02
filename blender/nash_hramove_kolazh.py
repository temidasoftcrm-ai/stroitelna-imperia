# Колаж за одобрение на НАШИТЕ храмове (nash_hramove.py): свалените (assets/heavy/churches) до нашите, ¾ ден + нощ, △ и KB под всеки.
#   python3 nash_hramove_kolazh.py <рендери свалени> <рендери наши> <info.json свалени> <hramove.json> <папка heavy/churches> <папка nashi/hramove> <изход.jpg>
import sys, json, os
from PIL import Image, ImageDraw, ImageFont
RO, RN, IO, JS, OLD, NEW, OUTF = sys.argv[1:8]
F = ImageFont.truetype('/usr/share/fonts/truetype/dejavu/DejaVuSans-Bold.ttf', 17); f2 = ImageFont.truetype('/usr/share/fonts/truetype/dejavu/DejaVuSans.ttf', 15)
FT = ImageFont.truetype('/usr/share/fonts/truetype/dejavu/DejaVuSans-Bold.ttf', 24)
info = {m['name']: m for m in json.load(open(JS))}; oi = json.load(open(IO))
OLDN = {'boyana': 'Боянската църква (скан, Sketchfab)', 'bojidarkn': 'малка каменна църква (скан, Sketchfab)', 'karelian': 'карелски дървен параклис (Sketchfab)'}
REG = {'bg': 'православни държави', 'eu': 'Европа', 'us': 'САЩ', 'mid-east': 'Близкия изток', 'all': 'навсякъде'}
TW = 250; TH = 250; LAB = 62; HEAD = 30; BW = TW * 4 + 24; COLS = 2; names = list(info); ROWS = (len(names) + COLS - 1) // COLS
K = Image.new('RGB', (BW * COLS, 56 + (HEAD + TH + LAB) * ROWS + 30), (28, 30, 34)); d = ImageDraw.Draw(K)
d.text((BW * COLS // 2, 28), 'Храмове: свалените (assets/heavy/churches) → НАШИТЕ (assets/nashi/hramove) — ¾ ден / нощ', font=FT, fill=(240, 240, 240), anchor='mm')
kb = lambda p: os.path.getsize(p) // 1024
for i, nm in enumerate(names):
    m = info[nm]; x0 = (i % COLS) * BW + 10; y0 = 56 + (i // COLS) * (HEAD + TH + LAB)
    d.text((x0, y0 + HEAD // 2), f"{m['rol']} — {REG.get(m['region'], m['region'])}", font=F, fill=(255, 220, 150), anchor='lm')
    olds = [z.split('/')[-1] for z in m['zamenya']]; o = olds[0] if olds else None
    for j, (src, nmf) in enumerate(((RO, o), (RO, o), (RN, nm), (RN, nm))):
        t = 'den' if j % 2 == 0 else 'nosht'; xx = x0 + j * TW + (8 if j >= 2 else 0)
        if nmf is None:
            d.rectangle([xx, y0 + HEAD, xx + TW - 2, y0 + HEAD + TH - 2], fill=(44, 46, 52)); d.text((xx + TW // 2, y0 + HEAD + TH // 2), 'няма свален —\nнов модел', font=f2, fill=(170, 170, 180), anchor='mm', align='center'); continue
        p = os.path.join(src, f'{nmf}_{t}.png')
        if os.path.exists(p): K.paste(Image.open(p).convert('RGB').resize((TW, TH), Image.LANCZOS), (xx, y0 + HEAD))
    yl = y0 + HEAD + TH + 4
    if o:
        d.text((x0 + 4, yl), f"СВАЛЕНО: {o} — {OLDN.get(o, '')}", font=f2, fill=(230, 150, 150))
        d.text((x0 + 4, yl + 20), f"{oi[o]['tris']:,} △ · {kb(os.path.join(OLD, o + '.glb')):,} KB (вградени текстури)".replace(',', ' '), font=f2, fill=(230, 200, 200))
    nk = kb(os.path.join(NEW, nm + '.glb')); n1 = kb(os.path.join(NEW, nm + '_lod1.glb'))
    xn = x0 + 2 * TW + 12
    d.text((xn, yl), f"НАШЕ: {nm} · {m['w']:g}×{m['d']:g} м, h {m['h']:g} м", font=f2, fill=(150, 230, 150))
    d.text((xn, yl + 20), f"{m['tris']} △ / LOD1 {m['lod1']} △ · {nk}+{n1} KB + общ атлас", font=f2, fill=(200, 240, 200))
at = sum(os.path.getsize(os.path.join(NEW, f)) for f in ('atlas_hramove.webp', 'atlas_hramove_nosht.webp')) // 1024
d.text((14, K.size[1] - 18), f"Общ атлас 2048² за всички 6: atlas_hramove.webp + atlas_hramove_nosht.webp (RGBA, алфа = група за гасене) = {at} KB · 1 материал · нощ: прожектори отдолу, куполи, кръстове/полумесец, витражи", font=f2, fill=(180, 190, 180), anchor='lm')
K.save(OUTF, quality=88); print('kolazh', OUTF, K.size)
