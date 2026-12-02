# Колаж за одобрение на нашите къщи (nashi_kashti.py --render …): редове — къщите, колони — ¾ / профил / отгоре, ден и нощ.
#   python3 nashi_kashti_kolazh.py <папка с рендерите> <kashti.json> <изход.jpg>
import sys, json, os
from PIL import Image, ImageDraw, ImageFont
RD, JS, OUT = sys.argv[1:4]
info = json.load(open(JS)); TW, TH = 400, 300; HEAD = 44; LAB = 34
F = ImageFont.truetype('/usr/share/fonts/truetype/dejavu/DejaVuSans-Bold.ttf', 20); f2 = ImageFont.truetype('/usr/share/fonts/truetype/dejavu/DejaVuSans.ttf', 16)
cols = [('34', 'den', '¾ ден'), ('profil', 'den', 'профил ден'), ('gore', 'den', 'отгоре ден'), ('34', 'nosht', '¾ нощ'), ('profil', 'nosht', 'профил нощ'), ('gore', 'nosht', 'отгоре нощ')]
K = Image.new('RGB', (TW * len(cols), HEAD + (TH + LAB) * len(info)), (30, 32, 36)); d = ImageDraw.Draw(K)
for c, (_, _, t) in enumerate(cols): d.text((c * TW + TW // 2, HEAD // 2), t, font=F, fill=(240, 240, 240), anchor='mm')
for r, m in enumerate(info):
    y = HEAD + r * (TH + LAB)
    d.text((10, y + LAB // 2), f"{m['name']} — {m['tris']} △ / LOD1 {m['lod1']} △ — {m['w']}×{m['d']} м, h {m['h']} м, парцел {m['lot'][0]:g}×{m['lot'][1]:g} м, покрив: {m['pokriv']}, гараж: {m['garaj'] or 'няма'}, балкон: {'да' if m['balkon'] else 'не'}", font=f2, fill=(220, 220, 200), anchor='lm')
    for c, (v, t, _) in enumerate(cols):
        p = os.path.join(RD, f"{m['name']}_{v}_{t}.png")
        if os.path.exists(p): K.paste(Image.open(p).convert('RGB').resize((TW, TH), Image.LANCZOS), (c * TW, y + LAB))
K.save(OUT, quality=88); print(OUT, K.size)
