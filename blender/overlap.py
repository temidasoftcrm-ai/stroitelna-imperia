# Застъпване на клетките в атласите: python3 overlap.py <име> ...
import re, sys
for n in sys.argv[1:]:
    s = open(f'nash_atlas_{n}.py').read(); R = list(eval(re.search(r"^R = (dict\(.*?\))$", s, re.S | re.M)[1]).items())
    for i, (a, (x, y, w, h)) in enumerate(R):
        if x + w > 2048 or y + h > 2048: print(n, a, 'вън')
        for b, (X, Y, W, H) in R[i + 1:]:
            if x - 4 < X + W and X - 4 < x + w and y - 4 < Y + H and Y - 4 < y + h: print('ЗАСТЪПВАНЕ', n, a, b)
