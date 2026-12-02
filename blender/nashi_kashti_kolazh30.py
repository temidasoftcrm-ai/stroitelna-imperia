# Витрина на 30-те къщи по стилове (nashi_kashti.py --views 34_den,34_nosht): 3 реда × 10 (¾ ден) + по една нощна на стил.
#   python3 nashi_kashti_kolazh30.py <папка с рендерите> <kashti.json> <изход.jpg> [нощни: iztochnoevr:02,amerikanski:05,sredizemnomorski:01]
import sys, json, os
from PIL import Image, ImageDraw, ImageFont
RD, JS, OUT = sys.argv[1:4]
NOSHT = dict(x.split(':') for x in (sys.argv[4] if len(sys.argv) > 4 else 'iztochnoevr:02,amerikanski:05,sredizemnomorski:01').split(','))
info = json.load(open(JS)); TW, TH, LAB, HEAD = 288, 216, 40, 50
F = ImageFont.truetype('/usr/share/fonts/truetype/dejavu/DejaVuSans-Bold.ttf', 22); f2 = ImageFont.truetype('/usr/share/fonts/truetype/dejavu/DejaVuSans.ttf', 13)
IME = {'iztochnoevr': 'Източноевропейски', 'amerikanski': 'Американски (предградие)', 'sredizemnomorski': 'Средиземноморски'}
K = Image.new('RGB', (TW * 11, (HEAD + TH + LAB) * 3), (30, 32, 36)); d = ImageDraw.Draw(K)
for r, st in enumerate(IME):
    y = r * (HEAD + TH + LAB); hs = [m for m in info if m['stil'] == st]
    d.text((12, y + HEAD // 2), f"{IME[st]} — {len(hs)} къщи, LOD0 {min(m['tris'] for m in hs)}–{max(m['tris'] for m in hs)} △", font=F, fill=(240, 240, 230), anchor='lm')
    d.text((10 * TW + TW // 2, y + HEAD // 2), 'нощ', font=F, fill=(200, 210, 255), anchor='mm')
    for c, m in enumerate(hs[:10]):
        p = os.path.join(RD, f"{m['name']}_34_den.png")
        if os.path.exists(p): K.paste(Image.open(p).convert('RGB').resize((TW, TH), Image.LANCZOS), (c * TW, y + HEAD))
        d.text((c * TW + 6, y + HEAD + TH + 4), f"{m['name'].split('_')[-1]} {m['tip']} · {m['tris']}△ · {m['floors']} ет.", font=f2, fill=(220, 220, 200))
        d.text((c * TW + 6, y + HEAD + TH + 21), f"{m['w']}×{m['d']} м, h {m['h']} м, парцел {m['lot'][0]:g}×{m['lot'][1]:g}", font=f2, fill=(170, 170, 160))
    n = f"kashta_{st}_{NOSHT.get(st, '01')}"; p = os.path.join(RD, f'{n}_34_nosht.png')
    if os.path.exists(p): K.paste(Image.open(p).convert('RGB').resize((TW, TH), Image.LANCZOS), (10 * TW, y + HEAD)); d.text((10 * TW + 6, y + HEAD + TH + 4), n.split('_')[-1] + ' нощем', font=f2, fill=(200, 210, 255))
K.save(OUT, quality=88); print(OUT, K.size)
