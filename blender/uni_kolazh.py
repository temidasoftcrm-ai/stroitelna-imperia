# python3 uni_kolazh.py <име> "файл:надпис" … (до 4 горе високи + 4 долу) → out/<име>/<име>_kolazh.jpg;  --shir → клетки 3:2 (ниски широки сгради, 2 колони)
import os, sys; from PIL import Image, ImageDraw, ImageFont
ime = sys.argv[1]; A = [a for a in sys.argv[2:] if a != '--shir']; shir = '--shir' in sys.argv
d = os.path.join(os.path.dirname(os.path.abspath(__file__)), 'out', ime); F = ImageFont.truetype('/usr/share/fonts/truetype/dejavu/DejaVuSans-Bold.ttf', 26)
if shir: C = [(1205 * (i % 2), 805 * (i // 2), 1200, 800) for i in range(len(A))]
else: C = [(600 * i, 0, 595, 1100) for i in range(4)] + [(600 * i, 1105, 595, 905) for i in range(4)]
W = Image.new('RGB', (max(x + w for x, y, w, h in C[:len(A)]), max(y + h for x, y, w, h in C[:len(A)])), (20, 22, 26))
for a, (x, y, w, h) in zip(A, C):
    n, t = a.split(':', 1); i = Image.open(os.path.join(d, n + '.png')).convert('RGB'); k = max(w / i.width, h / i.height); i = i.resize((round(i.width * k), round(i.height * k)), Image.LANCZOS); i = i.crop(((i.width - w) // 2, (i.height - h) // 2, (i.width - w) // 2 + w, (i.height - h) // 2 + h)); g = ImageDraw.Draw(i); g.rectangle((0, 0, g.textlength(t, F) + 22, 40), fill=(20, 22, 26)); g.text((10, 5), t, font=F, fill='white'); W.paste(i, (x, y))
W.save(os.path.join(d, ime + '_kolazh.jpg'), quality=90)
