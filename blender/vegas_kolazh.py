# Общ колаж на част от Вегас (13.12.2026): python3 vegas_kolazh.py <изход.jpg> "<сграда>/<кадър>:надпис" ...  → out/<изход>.jpg, 4 колони, клетки 700 × 450
import os, sys; from PIL import Image, ImageDraw, ImageFont
HERE = os.path.dirname(os.path.abspath(__file__)); F = ImageFont.truetype('/usr/share/fonts/truetype/dejavu/DejaVuSans-Bold.ttf', 22)
izh, A = sys.argv[1], sys.argv[2:]; CW, CH, K = 700, 450, 4; R = (len(A) + K - 1) // K
W = Image.new('RGB', (K * CW + (K - 1) * 4, R * CH + (R - 1) * 4), (20, 22, 26))
for i, a in enumerate(A):
    p, t = a.split(':', 1); im = Image.open(os.path.join(HERE, 'out', p + '.png')).convert('RGB'); k = max(CW / im.width, CH / im.height); im = im.resize((round(im.width * k), round(im.height * k)), Image.LANCZOS)
    im = im.crop(((im.width - CW) // 2, (im.height - CH) // 2, (im.width - CW) // 2 + CW, (im.height - CH) // 2 + CH)); g = ImageDraw.Draw(im); g.rectangle((0, 0, g.textlength(t, F) + 20, 34), fill=(20, 22, 26)); g.text((10, 4), t, font=F, fill='white')
    W.paste(im, ((i % K) * (CW + 4), (i // K) * (CH + 4)))
W.save(os.path.join(HERE, 'out', izh if izh.endswith('.jpg') else izh + '.jpg'), quality=88); print('ok', izh)
