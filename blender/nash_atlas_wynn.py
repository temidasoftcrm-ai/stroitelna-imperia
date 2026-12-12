# Атлас за НАШИТЕ кули „Бронз“ (по Wynn и Encore): бронзово стъкло, тъмни ленти и наши златни ръкописни надписи „Aurelia“ и „Solara“ (измислени имена, не марките). python3 nash_atlas_wynn.py
from uni_vegas import *
from PIL import ImageFont
A, rnd, K = vegas_atlas('wynn', 2005, (190, 132, 84), .4, (96, 66, 44), dict(napis1=(1160, 864, 768, 192), napis2=(1160, 1064, 768, 192)))
FN = ImageFont.truetype('/usr/share/fonts/opentype/urw-base35/Z003-MediumItalic.otf', 168)
for n, t in (('napis1', 'Aurelia'), ('napis2', 'Solara')):
    w, h, d, g, dd, dg, _ = A.cell(n, (132, 92, 58)); bb = dd.textbbox((0, 0), t, font=FN); x, y = (w - (bb[2] - bb[0])) / 2 - bb[0], (h - (bb[3] - bb[1])) / 2 - bb[1]
    dd.text((x + 4, y + 5), t, font=FN, fill=(60, 40, 24)); dd.text((x, y), t, font=FN, fill=(236, 198, 110)); dg.text((x, y), t, font=FN, fill=(255, 214, 130)); A.put(n, d, g)
A.zapishi(); webp('wynn')
