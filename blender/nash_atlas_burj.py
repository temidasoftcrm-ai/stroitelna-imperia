# Атлас за НАШАТА Бурж Халифа (11.12.2026): стъкло и стоманени ребра, механични пояси, иглата, водата и градината. python3 nash_atlas_burj.py
from uni_atlas2 import *
R = dict(fas=(0, 0, 768, 1152), meh=(776, 0, 512, 96), stoman=(776, 104, 256, 256), igla=(1040, 104, 128, 384), ter=(776, 368, 256, 256), pod=(776, 632, 512, 192), plaza=(1296, 0, 256, 256), voda=(1296, 264, 256, 256), treva=(1296, 528, 128, 128), palma=(1432, 528, 120, 128), granit=(1560, 0, 256, 128), svetlo=(1560, 136, 64, 64), avia=(1632, 136, 64, 64), stab=(1560, 208, 64, 128))
A = Atlas('burj', R, seed=828); rnd = A.rnd; ST = np.array((188, 198, 208)); SL = ((1, .97, .9),) * 2
w, h, d, g, dd, dg, _ = A.cell('fas', (104, 130, 152)); fh = h / 32      # 32 етажа × 16 модула, вертикални ребра
gr = np.linspace(0, 1, h)[:, None, None]
for f in range(32):
    y = f * fh
    for i in range(16):
        a = i * 48; s = rnd.uniform(.78, 1.22); dd.rectangle((a, y + 10, a + 47, y + fh), fill=t3((58, 80, 100), s)); dd.polygon([(a, y + fh), (a + 20, y + 10), (a + 34, y + 10), (a + 14, y + fh)], fill=t3((92, 120, 142), s))
        if rnd.random() < .42: dg.rectangle((a + 5, y + 12, a + 43, y + fh - 2), fill=t3(((255, 218, 150), (255, 236, 196), (220, 232, 255))[int(rnd.integers(0, 3))], rnd.uniform(.5, 1)))
    dd.rectangle((0, y, w, y + 9), fill=t3(ST, 1.0)); dd.rectangle((0, y + 8, w, y + 10), fill=(58, 72, 84)); dg.rectangle((0, y + 2, w, y + 5), fill=(46, 48, 52))
for i in range(17): x = i * 48; dd.rectangle((x - 5, 0, x + 4, h), fill=t3(ST, 1.2)); dd.rectangle((x + 5, 0, x + 8, h), fill=(62, 78, 92)); dg.rectangle((x - 5, 0, x + 4, h), fill=(30, 32, 36))
A.put('fas', d, g)
w, h, d, g, dd, dg, _ = A.cell('meh', (92, 100, 110)); [dd.rectangle((0, y, w, y + 5), fill=(142, 152, 162)) for y in range(0, h, 12)]; [dd.rectangle((x, 0, x + 6, h), fill=t3(ST, 1.1)) for x in range(0, w, 32)]; A.svetni(d, g, (0, 1), (.9, .9), SL); A.put('meh', d, g)
w, h, d, g, dd, dg, _ = A.cell('stoman', t3(ST, 1.05)); [dd.rectangle((x, 0, x + 6, h), fill=t3(ST, 1.25)) for x in range(0, w, 32)]; [dd.rectangle((x + 12, 0, x + 26, h), fill=(112, 138, 160)) for x in range(0, w, 32)]; [dd.rectangle((0, y, w, y + 6), fill=t3(ST, .8)) for y in range(0, h, 32)]; A.svetni(d, g, (0, 1), (.8, .8), SL); A.put('stoman', d, g)
w, h, d, g, dd, dg, _ = A.cell('igla', t3(ST, 1.1)); [dd.line((x, 0, x, h), fill=t3(ST, .8 if x % 32 else 1.3), width=4) for x in range(0, w, 16)]; A.svetni(d, g, (0, 1), (1, 1.1), SL, base=.2); A.put('igla', d, g)
w, h, d, g, dd, dg, _ = A.cell('ter'); A.shum(d, np.array((170, 166, 158)), 32, 32, 5, 4, .9); A.put('ter', d, g)
w, h, d, g, dd, dg, _ = A.cell('pod', (172, 162, 146)); [(dd.rectangle((x + 4, y + 12, x + 60, y + 60), fill=t3((84, 116, 138), rnd.uniform(.8, 1.25))), dg.rectangle((x + 4, y + 12, x + 60, y + 60), fill=t3((255, 214, 144), rnd.uniform(.6, 1)))) for y in (0, 64, 128) for x in range(0, w, 64)]; A.put('pod', d, g)
w, h, d, g, dd, dg, _ = A.cell('plaza'); A.shum(d, np.array((200, 186, 162)), 32, 32, 5, 3, .88); dd = ImageDraw.Draw(d); [dd.rectangle((0, y, w, y + 8), fill=(160, 136, 112)) for y in (0, 128)]; A.svetni(d, g, (0, 1), (.2, .2)); A.put('plaza', d, g)
w, h, d, g, dd, dg, _ = A.cell('voda'); A.shum(d, np.array((52, 136, 156)), 256, 256, 1, 4, 1); dd = ImageDraw.Draw(d); [dd.arc((x, y, x + s, y + s * .35), 200, 340, fill=(122, 190, 202), width=2) for x, y, s in zip(rnd.uniform(0, w, 60), rnd.uniform(0, h, 60), rnd.uniform(14, 50, 60))]; g.paste((18, 74, 100), (0, 0, w, h)); A.put('voda', d, g)
w, h, d, g, dd, dg, _ = A.cell('treva'); A.shum(d, np.array((84, 124, 56)), 8, 8, 12, 7, 1); A.put('treva', d, g)
w, h, d, g, dd, dg, _ = A.cell('palma'); A.shum(d, np.array((66, 108, 48)), 8, 8, 20, 10, 1); A.put('palma', d, g)
w, h, d, g, dd, dg, _ = A.cell('granit'); A.shum(d, np.array((186, 172, 150)), 32, 64, 5, 4, .9); A.svetni(d, g, (0, 1), (.5, .3)); A.put('granit', d, g)
w, h, d, g, dd, dg, _ = A.cell('svetlo', (244, 244, 240)); dg.rectangle((0, 0, w, h), fill=(235, 244, 255)); A.put('svetlo', d, g)
w, h, d, g, dd, dg, _ = A.cell('avia', (190, 20, 16)); dg.rectangle((0, 0, w, h), fill=(255, 30, 20)); A.put('avia', d, g)
w, h, d, g, dd, dg, _ = A.cell('stab', (122, 96, 66)); [dd.line((0, y, w, y + 6), fill=(92, 70, 48), width=3) for y in range(0, h, 12)]; A.put('stab', d, g)
A.zapishi(); webp('burj')
