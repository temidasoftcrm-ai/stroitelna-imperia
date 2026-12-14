# Проверка за празни снимки (13.12.2026): при недостиг на видеопамет EEVEE понякога записва само небе. python3 vegas_prazni.py <име> → изход 1, ако има празна
import sys, os, glob, numpy as np; from PIL import Image
lo = []
for f in sorted(glob.glob(os.path.join(os.path.dirname(os.path.abspath(__file__)), 'out', sys.argv[1], '*.png'))):
    a = np.asarray(Image.open(f).convert('RGB').resize((200, 130))).astype(int); m = np.median(a.reshape(-1, 3), 0)
    if (np.abs(a - m).sum(2) > 40).mean() < .01: lo.append(os.path.basename(f))
print('ПРАЗНИ:', ' '.join(lo)) if lo else None; sys.exit(1 if lo else 0)
