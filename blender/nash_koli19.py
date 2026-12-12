# Наш генератор v19 (2.12, потребителят: модерните — ОТДЕЛНИ НОВИ ПРОФИЛИ по съвременни пропорции: sedan_m (фастбек), hatch_m (4,05 м, скосена задна врата), kombi_m, suv_m (висок, голям просвет, черни вежди на калниците), pikap_m (двойна кабина, висок нос) — легнало предно стъкло, покрив-дъга, големи колела, къси надвеси, висока талия; 80-те — както v18; надписът на автобуса — отделен, четим от двете страни; v18: одобрено 2.12: истински модерно купе за стил 'mod' — по-къси надвеси, по-висока талия, по-нисък и наклонен покрив, по-обли сечения и меко изглаждане, по-големи колела с по-тънки гуми, тесни дълги стопове; номерата — отделна част 'nomer' (играта слага различни); автобусът — плътни тъмни стъкла; без дъгите на калниците; v17: параметър СТИЛ за леките коли: '80' — носът от края на 80-те (както комбито v16) и 'mod' — модерен: по-тесни наклонени фарове с увиване, без хром, гладка броня в цвета, по-наклонено предно стъкло, многоспицови джанти; в града — смес 30 % / 70 %; v16: комбито, поправка на носа: решетката ~3 см навътре — носът около фаровете е панел 3 см напред, фаровете са вградени в него, решетката — в тъмен отвор; оранжевите мигачи обхващат ъгъла на калника към страната; v15: комбито: семпла предница от края на 80-те — правоъгълни фарове, ниска хоризонтална решетка, тъмна броня, калниците обхващат фаровете, без кръгли халогени; по-тъмна тапицерия; v14: стъклата: седалки без райета (те даваха диагоналните ивици), без повтарящия се отблясък, колонката B — при фугата, по-светло стъкло; салонът — отделна част; v12: C2 покрив с напречна извивка, по-тънки рамки на задните стъкла; C3 прибран праг, по-ясни фуги; C4 по-мек лак; v11: C1: по-малки джанти, по-висок борд на гумата, колелата леко навътре в арките; v10: капковидни огледала на краче от вратата, вратите от A-колоната, по-тънко чело на капака, бронята се прибира към арките, по-меки линии на капака; v9: предница: светли рамки на фаровете, вдлъбната леща и светъл рефлектор, лещите — lamp_head_*/lamp_tail_* (играта ги пали), ръб на капака над решетката, скосен горен ръб на бронята, две линии на капака; v8: по-тънка рамка на задното стъкло, извит капак на багажника, заоблени седалки с отделни подглавници, тъмни кухини на джантите; v7: прозрачни стъкла + салон, фарове/стопове с дълбочина (рефлектор + леща), кухина зад решетката, гуми с рамо, калници, диск и апарат, сянка, скосени ръбове; v6: рамки на стъклата, 3D решетки и халогени, по-аеродинамични силуети, плътни гуми; v5: брони в тялото, решетки и извити фарове по модел, двукрили задни врати на буса/камиона; v4: рамки на прозорците, дръжки към задния ръб, фуги на капака/багажника, 3D джанти, релеф от нормална карта; v3: заоблени и гладки — подразделяне Catmull-Clark ×1 + гладко осветяване по ъгъл; силуети по истинските модели; чистачки, антена): коли и камиони за трафика на „Строителна империя“ (по ~/Documents/Games/shared/3D_STANDART.md).
# Заоблени форми: тялото е от напречни сечения (закръглен правоъгълник: долни ъгли, страни, рамо, купе, извит покрив) по ~12 станции по дължината —
# меки ръбове отпред/отзад и извит капак/покрив. Стъклата — по мястото (страните между рамото и покрива; предното/задното — където купето
# започва/свършва). Вратите, дръжките, калниците — в текстурата на боята (бяла клетка × цвета на модела). Фаровете и стоповете — отделни
# части lamp_head_* / lamp_tail_* (играта ги пали нощем), огледала, брони; колелата — отделни (wheel_*, джанта по модел, гума с профил).
# LOD1 (~200 △) — същото тяло с по-малко станции, без огледала/фарове. Предницата към +z, колелата на y = 0, мерки в метри.
#   1) python3 nash_koli2.py atlas <atlas.png> <atlas.json>   2) blender -b --python nash_koli2.py -- <atlas.json> <изходна папка>
import sys, json, os, math
import math as _m
def PROF(L, W, H, Pn, Pz, T, K, P, ws, hb, rear, rang, style, th=None, tl=None, cab=None, rr=0.0):
    # v19: сеченията от пропорциите (м): L дължина, W ширина, H височина, Pn/Pz надвеси, T талия, K колело, P просвет,
    # ws — наклон на предното стъкло от вертикалата (°), hb — от предната ос назад до основата на стъклото,
    # rear: 'trunk' (багажник; th височина, tl дължина), 'fast' (фастбек + къс багажник), 'vert' (отвесна задница), 'slope' (скосена задна врата), 'bed' (пикап; cab — дължина на покрива)
    # rang — наклон на задното стъкло/врата от вертикалата; rr — колко пада покривът назад; style '80' — плосък покрив, 'mod' — дъга
    zf, zr = L / 2, -L / 2; axf = zf - Pn; hw = W / 2; t = _m.tan
    wsb = axf - hb; Hf = H - (0.035 if style == 'mod' else 0.012); zrf = wsb - (Hf - T - 0.03) * t(_m.radians(ws))
    F = [(zf, hw * 0.9, P + 0.1, T - (0.22 if style == 'mod' else 0.12), T - (0.205 if style == 'mod' else 0.105), 0),
         (zf - 0.09, hw * 0.97, P + 0.05, T - (0.14 if style == 'mod' else 0.06), T - (0.12 if style == 'mod' else 0.045), 0),
         (axf, hw, P, T - 0.01, T + (0.0 if style == 'mod' else 0.012), 0), (wsb, hw, P, T, T + 0.03, 0)]
    if rear == 'bed':   # пикапът: каросерия, кабина (задна стена), покрив
        zcw = zrf - cab; Bk = [(zr, hw * 0.98, P + 0.1, T, T + 0.02, 0), (zr + 0.1, hw, P + 0.05, T + 0.01, T + 0.03, 0), (zcw - 0.04, hw, P, T + 0.01, T + 0.03, 0)]
        C = [(zcw, hw, P, T, H - 0.02, 1)] + [(zcw + cab * f, hw, P, T, (H if style == '80' else H - 0.03 * (1 - f) - 0.005), 1) for f in (0.5,)] + [(zrf, hw, P, T, Hf, 1)]
        return Bk + C + F[::-1]
    if rear in ('trunk', 'fast'):
        ztr = zr + tl; zrr = ztr + (H - rr - th) * t(_m.radians(rang))
        R = [(zr, hw * 0.93, P + 0.08, T - 0.07, th - 0.035, 0), (zr + 0.08, hw * 0.98, P + 0.04, T - 0.02, th - 0.01, 0), (ztr, hw, P, T, th, 0)]
    elif rear == 'vert':
        zrr = zr + 0.04 + (H - T) * t(_m.radians(rang))
        R = [(zr, hw * 0.95, P + 0.07, T - 0.03, H - 0.06 - rr, 1), (zr + 0.06, hw * 0.99, P + 0.04, T, H - 0.025 - rr, 1)]
    else:   # 'slope'
        lip = T + 0.12; zrr = zr + 0.06 + (H - rr - lip) * t(_m.radians(rang))
        R = [(zr, hw * 0.93, P + 0.08, T - 0.05, lip - 0.03, 0), (zr + 0.06, hw * 0.98, P + 0.04, T, lip, 0)]
    pk = zrf - 0.35   # покривът: 80-те — плосък; модерният — дъга с връх над предните седалки
    n = max(2, int((zrf - zrr) / 0.55)); C = []
    for i in range(n + 1):
        z = zrr + (zrf - zrr) * i / n
        if style == '80': y = H - rr * (1 - i / n) if rear != 'vert' else H - 0.01
        else: y = H - (0.04 * ((z - pk) / max(0.01, zrf - pk)) ** 2 if z > pk else (rr + 0.01) * ((pk - z) / max(0.01, pk - zrr)) ** 1.6)
        if i == n: y = Hf
        C.append((z, hw, P, T, y, 1))
    return R + C + F[::-1]
SPEC = {   # v3: по-реалистични силуети (станциите по истинските размери); (z, полуширина, дъно, рамо, покрив, купе?) от задницата към предницата
  # Логан-подобен седан 4,35 × 1,74 × 1,52: висок багажник, къс капак
  'sedan': dict(L=4.55, W=1.7, r=0.3, ax=(1.425, -1.275), rim='spici', doors=4, st=PROF(4.55, 1.70, 1.40, 0.85, 1.00, 0.86, 0.60, 0.14, 55, 0.55, 'trunk', 58, '80', th=0.92, tl=0.95)),   # v19: 80-те по пропорциите (E30/Golf 2/комби/Cherokee/пикап)
  # Голф-подобен хечбек 4,2 × 1,79 × 1,48
  'hatch': dict(L=4.0, W=1.66, r=0.285, ax=(1.2, -1.28), rim='disk', doors=4, st=PROF(4.00, 1.66, 1.41, 0.80, 0.72, 0.85, 0.57, 0.14, 55, 0.50, 'vert', 22, '80')),   # v19: 80-те по пропорциите (E30/Golf 2/комби/Cherokee/пикап)
  # Октавия-подобно комби 4,69 × 1,81 × 1,47
  'kombi': dict(L=4.75, W=1.7, r=0.3, ax=(1.525, -1.275), rim='5', doors=4, st=PROF(4.75, 1.70, 1.48, 0.85, 1.10, 0.86, 0.60, 0.14, 55, 0.55, 'vert', 12, '80')),   # v19: 80-те по пропорциите (E30/Golf 2/комби/Cherokee/пикап)
  # Дъстер-подобен SUV 4,34 × 1,82 × 1,69: високо дъно, изпъкнали калници
  'suv': dict(L=4.25, W=1.72, r=0.36, ax=(1.325, -1.255), rim='5', doors=4, st=PROF(4.25, 1.72, 1.64, 0.80, 0.87, 1.00, 0.72, 0.22, 45, 0.40, 'vert', 6, '80')),   # v19: 80-те по пропорциите (E30/Golf 2/комби/Cherokee/пикап)
  # F150-подобен пикап 5,9 × 2,03 × 1,96: висока предница, каросерия отзад
  'pikap': dict(L=4.9, W=1.75, r=0.35, ax=(1.6, -1.3), rim='5', doors=4, st=PROF(4.90, 1.75, 1.60, 0.85, 1.15, 0.95, 0.70, 0.20, 50, 0.60, 'bed', 0, '80', cab=1.0)),   # v19: 80-те по пропорциите (E30/Golf 2/комби/Cherokee/пикап)
  # Дукато/Спринтер-подобен бус 5,6 × 2,05 × 2,5: наклонен нос, кабина, висок покрив
  'bus':    dict(L=5.6, W=2.05, r=0.36, ax=(1.75, -1.75), rim='kamion', doors=2, van=True, st=[(-2.8, .95, .4, 2.06, 2.4, 0), (-2.72, 1.0, .36, 2.1, 2.48, 0), (-1.75, 1.02, .35, 2.12, 2.52, 0), (1.2, 1.02, .35, 2.12, 2.52, 0), (1.45, 1.02, .36, 1.3, 2.47, 1), (1.85, 1.01, .37, 1.22, 2.3, 1), (2.25, 1.0, .38, 1.17, 1.95, 1), (2.45, .98, .4, 1.12, 1.4, 0), (2.68, .95, .42, 1.02, 1.12, 0), (2.8, .88, .48, .92, .95, 0)]),
  # камион-фургон 7,6 × 2,32 × 3,3: кабина с наклонено стъкло и закръглени ъгли
  'kamion': dict(L=7.6, W=2.32, r=0.48, ax=(2.65, -2.25), rim='kamion', doors=2, truck=True, st=[(1.55, 1.08, .62, 1.55, 2.58, 1), (2.2, 1.12, .6, 1.52, 2.66, 1), (2.9, 1.12, .6, 1.5, 2.62, 1), (3.4, 1.1, .62, 1.45, 2.4, 1), (3.68, 1.06, .64, 1.36, 1.6, 0), (3.8, .98, .7, 1.2, 1.25, 0)]),
  'sedan_m': dict(L=4.8, W=1.84, r=0.34, ax=(1.48, -1.35), rim='spici', doors=4, st=PROF(4.80, 1.84, 1.44, 0.92, 1.05, 0.98, 0.68, 0.14, 63, 0.32, 'fast', 70, 'mod', th=1.06, tl=0.45, rr=0.03)),   # v19: модерен по пропорциите
  'hatch_m': dict(L=4.28, W=1.79, r=0.325, ax=(1.26, -1.37), rim='spici', doors=4, st=PROF(4.28, 1.79, 1.46, 0.88, 0.77, 0.97, 0.65, 0.14, 62, 0.30, 'slope', 35, 'mod', rr=0.03)),   # v19: модерен по пропорциите
  'kombi_m': dict(L=4.65, W=1.82, r=0.33, ax=(1.425, -1.365), rim='spici', doors=4, st=PROF(4.65, 1.82, 1.48, 0.90, 0.96, 0.97, 0.66, 0.14, 62, 0.30, 'slope', 25, 'mod', rr=0.06)),   # v19: модерен по пропорциите
  'suv_m': dict(L=4.6, W=1.86, r=0.37, ax=(1.38, -1.31), rim='spici', doors=4, st=PROF(4.60, 1.86, 1.68, 0.92, 0.99, 1.08, 0.74, 0.20, 58, 0.30, 'slope', 25, 'mod', rr=0.05)),   # v19: модерен по пропорциите
  'pikap_m': dict(L=5.3, W=1.86, r=0.39, ax=(1.7, -1.38), rim='spici', doors=4, st=PROF(5.30, 1.86, 1.82, 0.95, 1.27, 1.12, 0.78, 0.24, 55, 0.45, 'bed', 0, 'mod', cab=1.6)),   # v19: модерен по пропорциите
  'avtobus':dict(L=12.0, W=2.55, r=0.5, ax=(3.75, -2.65), rim='kamion', doors=2, coach=True, st=[(-6.0, 1.18, .46, 1.35, 3.0, 1), (-5.92, 1.25, .41, 1.35, 3.15, 1), (-5.5, 1.27, .4, 1.35, 3.22, 1), (5.3, 1.27, .4, 1.35, 3.22, 1), (5.75, 1.26, .41, 1.3, 3.15, 1), (5.95, 1.22, .44, 1.2, 2.95, 1), (6.0, 1.17, .5, 1.1, 2.75, 1)]),
}
COLORS = {'bql': (0.92, 0.92, 0.9), 'cheren': (0.06, 0.06, 0.07), 'siv': (0.55, 0.57, 0.6), 'cherven': (0.62, 0.06, 0.05), 'sin': (0.08, 0.2, 0.5), 'zelen': (0.1, 0.32, 0.2), 'srebro': (0.75, 0.77, 0.8), 'zhalt': (0.9, 0.7, 0.1)}
PLAN = [('sedan', 'bql'), ('sedan', 'sin'), ('sedan', 'srebro'), ('hatch', 'cherven'), ('hatch', 'siv'), ('kombi', 'zelen'), ('kombi', 'cheren'), ('suv', 'srebro'), ('suv', 'cherven'), ('pikap', 'bql'), ('bus', 'bql'), ('bus', 'siv'), ('kamion', 'bql'), ('avtobus', 'bql'), ('avtobus', 'zhalt')]
if len(sys.argv) > 1 and sys.argv[1] == 'atlas':
    from PIL import Image, ImageDraw, ImageFont
    import numpy as np
    S = 2048; SY = 3328;   # v19: + клетките на модерните профили
    img = Image.new('RGB', (S, SY), (30, 30, 32)); d = ImageDraw.Draw(img); R = {}; cx = cy = rowh = 0
    FB = '/usr/share/fonts/truetype/dejavu/DejaVuSansCondensed-Bold.ttf'
    def cell(n, w, h):
        global cx, cy, rowh
        if cx + w + 4 > S: cx, cy, rowh = 0, cy + rowh, 0
        x, y = cx + 2, cy + 2; cx += w + 4; rowh = max(rowh, h + 4); R[n] = [x, y, w, h]; return x, y, w, h
    # страните на боята (бяло × цвета): шевове на вратите, дръжки, калници (тъмна дъга над колелото), лайсна
    for k, sp in SPEC.items():
        x, y, w, h = cell('kar_' + k, 1016, 120); L = sp['L']; z0 = -L / 2; H = max(s[4] for s in sp['st'])
        a = np.zeros((h, w, 3)); a[:] = 236; a += (np.random.RandomState(1).rand(h, w)[..., None] - 0.5) * 4; img.paste(Image.fromarray(np.clip(a, 0, 255).astype('uint8')), (x, y))
        U = lambda z: x + (z - z0) / L * w; V = lambda yy: y + h - yy / H * h
        for az in sp['ax']: r = sp['r'] * (1.08 if k in ('sedan', 'hatch', 'kombi', 'suv', 'pikap') or k.endswith('_m') else 1.18); d.ellipse([U(az) - r / L * w, V(sp['r'] + r * 0.82) , U(az) + r / L * w, V(sp['r'] - r * 1.1)], fill=(150, 150, 150)); d.ellipse([U(az) - r / L * w * 0.9, V(sp['r'] + r * 0.72), U(az) + r / L * w * 0.9, V(sp['r'] - r)], fill=(40, 40, 40))
        if not sp.get('coach') and not sp.get('truck'):
            belt = sp['st'][len(sp['st']) // 2][3]
            if not k.endswith('_m') and k in ('sedan', 'hatch', 'kombi', 'suv', 'pikap'): d.rectangle([x, V(belt - 0.16), x + w, V(belt - 0.2)], fill=(52, 52, 56))   # v19: 80-те — черна лайсна
            elif not k.endswith('_m'): d.line([(x, V(belt - 0.18)), (x + w, V(belt - 0.18))], fill=(200, 200, 200), width=2)
            cab = [s[0] for s in sp['st'] if s[5]]; c0, c1 = (min(cab), max(cab)) if cab else (0, 0)
            hzA = min((s_[0] for s_ in sp['st'] if not s_[5] and s_[0] > c1), default=c1 + 0.12) - 0.05   # v10: предният ръб на предната врата — при A-колоната
            seams = [hzA - 2.05, hzA - 1.1, hzA] if sp['doors'] == 4 else [hzA - 1.2, hzA]
            if sp.get('van'): seams = [c1 - 0.15, c1 - 1.4, c1 - 2.6]   # бусът: шофьорска + плъзгаща врата
            for zs in seams: d.line([(U(zs), V(belt + 0.02)), (U(zs), V(sp['r'] * 0.9))], fill=(105, 105, 105), width=4); d.line([(U(zs) + 4, V(belt + 0.02)), (U(zs) + 4, V(sp['r'] * 0.9))], fill=(250, 250, 250), width=2)
            for zs in (sorted(seams)[:-1] if k.endswith('_m') else []): d.line([(U(zs) + 10, V(belt - 0.1)), (U(zs) + 40, V(belt - 0.1))], fill=(150, 150, 154), width=3)   # v19: вградени дръжки (тънка фуга)
            for zs in (sorted(seams)[:-1] if not k.endswith('_m') else []): d.rounded_rectangle([U(zs) + 8, V(belt - 0.1), U(zs) + 40, V(belt - 0.145)], 4, fill=(70, 70, 74)); d.line([(U(zs) + 10, V(belt - 0.1)), (U(zs) + 38, V(belt - 0.1))], fill=(210, 210, 214), width=2)   # дръжката — при задния ръб на вратата
        if sp.get('coach'): d.rectangle([x, V(1.1), x + w, V(1.0)], fill=(170, 170, 170))   # v19: надписът — отделна клетка 'napis_av' (четим от двете страни)
        if sp.get('truck'): d.rectangle([x, y, x + w, y + h], fill=(236, 236, 234)); d.line([(U(1.55), y), (U(1.55), y + h)], fill=(110, 110, 110), width=4)
    x, y, w, h = cell('napis_av', 512, 64); d.rectangle([x, y, x + w, y + h], fill=(236, 236, 236)); d.text((x + w // 2, y + h // 2), 'IMPERIA EXPRESS', font=ImageFont.truetype(FB, 46), fill=(60, 60, 60), anchor='mm')
    x, y, w, h = cell('kar_gore', 128, 128); d.rectangle([x, y, x + w, y + h], fill=(240, 240, 240))
    for k, sp in SPEC.items():   # отгоре: u — по дължината, v — по ширината; фугите на капака и багажника
        x, y, w, h = cell('gore_' + k, 1016, 64); L = sp['L']; z0 = -L / 2; d.rectangle([x, y, x + w, y + h], fill=(238, 238, 238)); U = lambda z: x + (z - z0) / L * w
        cab = [s_[0] for s_ in sp['st'] if s_[5]]
        if cab and not sp.get('coach') and not sp.get('truck'):
            c0, c1 = min(cab), max(cab); G = (140, 140, 140)
            d.line([(U(c1 + 0.04), y + 4), (U(c1 + 0.04), y + h - 4)], fill=G, width=3); d.line([(U(c1 + 0.04), y + 4), (x + w - 6, y + 6)], fill=G, width=2); d.line([(U(c1 + 0.04), y + h - 4), (x + w - 6, y + h - 6)], fill=G, width=2)   # капакът на двигателя
            if k in ('sedan', 'pikap'): d.line([(U(c0 - 0.04), y + 4), (U(c0 - 0.04), y + h - 4)], fill=G, width=3)
            hz = min((s_[0] for s_ in sp['st'] if not s_[5] and s_[0] > c1), default=c1); hwm = max(s_[1] for s_ in sp['st'])
            for sgn in (1, -1):   # v9: две линии над фаровете — плавно изчезват към стъклото
                vv = y + h * (0.5 + sgn * 0.55 * hwm * 0.86 / (2.2 * hwm)); za, zb_ = sp['L'] / 2, hz + 0.1
                for i_ in range(60):
                    t0, t1 = i_ / 60, (i_ + 1) / 60; a_ = 1 - t0; zz0, zz1 = za + (zb_ - za) * t0, za + (zb_ - za) * t1
                    a_ = a_ ** 1.6; c_d, c_l = int(238 - 20 * a_), int(238 + 8 * a_); d.line([(U(zz0), vv), (U(zz1), vv)], fill=(c_d, c_d, c_d), width=3); d.line([(U(zz0), vv - 3 * sgn), (U(zz1), vv - 3 * sgn)], fill=(c_l, c_l, c_l), width=2)   # багажникът / каросерията
    # v5: предниците/задниците в боята (бяло × цвета): бронята е част от тялото — фуга, долен въздуховод, халогени, дифузьор
    def XY(x, y, w, h): return (lambda u: x + w * u), (lambda v: y + h * (1 - v))
    G = (120, 120, 122); DK = (44, 45, 48)
    for k, kind in (('pred_kar', 'f'), ('pred_suv', 's'), ('pred_van', 'v'), ('zad_kar', 't'), ('zad_kar_h', 'h'), ('zad_van', 'd')):
        x, y, w, h = cell(k, 384, 192); X, Y = XY(x, y, w, h); d.rectangle([x, y, x + w, y + h], fill=(236, 236, 236))
        if kind in 'fsv':   # предна броня: фуга над нея, долен отвор, халогени, долна устна
            bl = 0.47 if kind != 'v' else 0.4
            d.line([(X(0.02), Y(bl + 0.02)), (X(0.2), Y(bl)), (X(0.8), Y(bl)), (X(0.98), Y(bl + 0.02))], fill=G, width=4)
            d.rounded_rectangle([X(0.27), Y(0.3), X(0.73), Y(0.1)], 14, fill=DK); [d.line([(X(0.29), Y(v)), (X(0.71), Y(v))], fill=(70, 70, 74), width=3) for v in (0.15, 0.2, 0.25)]
            for u in (0.13, 0.87): d.rounded_rectangle([X(u - 0.07), Y(0.3), X(u + 0.07), Y(0.16)], 10, fill=DK); d.ellipse([X(u - 0.04), Y(0.28), X(u + 0.04), Y(0.18)], fill=(210, 214, 220))
            d.rectangle([X(0.0), Y(0.06), X(1.0), Y(0.0)], fill=(52, 53, 56))
            if kind == 's': d.polygon([(X(0.3), Y(0.09)), (X(0.7), Y(0.09)), (X(0.64), Y(0.0)), (X(0.36), Y(0.0))], fill=(190, 192, 196))   # сребърна защита (SUV)
        elif kind in 'th':   # задна броня: фуга, рефлектори, дифузьор; капак на багажника / задна врата
            d.line([(X(0.02), Y(0.4)), (X(0.98), Y(0.4))], fill=G, width=4); d.rectangle([X(0.0), Y(0.12), X(1.0), Y(0.0)], fill=DK)
            for u in (0.08, 0.92): d.rounded_rectangle([X(u - 0.05), Y(0.24), X(u + 0.05), Y(0.18)], 4, fill=(150, 30, 26))
            if kind == 't': d.line([(X(0.1), Y(0.62)), (X(0.9), Y(0.62))], fill=G, width=3); [d.line([(X(u), Y(0.62)), (X(u), Y(1.0))], fill=G, width=3) for u in (0.1, 0.9)]
            else: d.line([(X(0.14), Y(0.45)), (X(0.86), Y(0.45))], fill=G, width=3); [d.line([(X(u), Y(0.45)), (X(u), Y(1.0))], fill=G, width=3) for u in (0.14, 0.86)]
            d.rounded_rectangle([X(0.44), Y(0.56), X(0.56), Y(0.51)], 3, fill=(60, 60, 64))   # дръжката/камерата над номера
        else:   # бусът: двукрила задна врата — фуга в средата, рамка, дръжка, панти, тъмна броня
            d.rectangle([X(0.0), Y(0.13), X(1.0), Y(0.0)], fill=DK); d.rectangle([X(0.06), Y(0.97), X(0.94), Y(0.15)], outline=G, width=4); d.line([(X(0.5), Y(0.97)), (X(0.5), Y(0.15))], fill=(90, 90, 92), width=5)
            d.rounded_rectangle([X(0.44), Y(0.5), X(0.485), Y(0.46)], 3, fill=(60, 60, 64))
            for u in (0.06, 0.94):
                for v in (0.3, 0.75): d.rectangle([X(u - 0.025), Y(v + 0.04), X(u + 0.025), Y(v - 0.04)], fill=(110, 110, 114))
    # решетки по модел (детайли): Логан — хромирана рамка + 2 хоризонтални летви; Голф — тънки хоризонтални; Октавия — вертикални ребра;
    # Дъстър — 3 широки летви и хромирани крила; F150 — огромна хромирана с 2 тежки летви; бус — черна пчелна пита
    CH, CHD, BL = (200, 202, 208), (150, 152, 158), (22, 22, 24)
    for k in ('sedan', 'hatch', 'kombi', 'suv', 'pikap', 'bus', 'pita'):
        x, y, w, h = cell('resh_' + k, 256, 96); X, Y = XY(x, y, w, h); d.rectangle([x, y, x + w, y + h], fill=BL)
        if k == 'sedan':
            for v in (0.62, 0.32): d.rectangle([X(0.02), Y(v + 0.09), X(0.98), Y(v - 0.09)], fill=CH); d.line([(X(0.02), Y(v + 0.09)), (X(0.98), Y(v + 0.09))], fill=(240, 240, 244), width=2)
        elif k == 'hatch':
            for v in (0.25, 0.5, 0.75): d.rectangle([X(0.0), Y(v + 0.04), X(1.0), Y(v - 0.04)], fill=(60, 62, 66))
            d.rectangle([X(0.0), Y(1.0), X(1.0), Y(0.88)], fill=CH)
        elif k == 'kombi':
            for u in [0.04 + i * 0.92 / 13 for i in range(14)]: d.rectangle([X(u - 0.012), Y(0.94), X(u + 0.012), Y(0.06)], fill=CHD)
        elif k == 'suv':
            for v in (0.22, 0.5, 0.78): d.rectangle([X(0.03), Y(v + 0.07), X(0.97), Y(v - 0.07)], fill=(70, 72, 76))
            d.rectangle([X(0.0), Y(0.58), X(1.0), Y(0.44)], fill=CH)
        elif k == 'pikap':
            d.rectangle([x, y, x + w, y + h], outline=CH, width=14)
            for v in (0.36, 0.66): d.rectangle([X(0.0), Y(v + 0.1), X(1.0), Y(v - 0.1)], fill=CH)
            for u in [i / 12 for i in range(1, 12)]: d.line([(X(u), Y(0.95)), (X(u), Y(0.05))], fill=(50, 50, 54), width=3)
        else:
            for yy in range(0, h, 14):
                for xx in range((yy // 14) % 2 * 9, w, 18): d.polygon([(x + xx, y + yy + 4), (x + xx + 6, y + yy), (x + xx + 12, y + yy + 4), (x + xx + 12, y + yy + 10), (x + xx + 6, y + yy + 14), (x + xx, y + yy + 10)], fill=(46, 46, 50))
            if k == 'bus': [d.rectangle([X(0.0), Y(v + 0.06), X(1.0), Y(v - 0.06)], fill=(60, 62, 66)) for v in (0.3, 0.7)]
        if k not in ('pikap', 'pita'): d.rectangle([x, y, x + w - 1, y + h - 1], outline=CH, width=6)
        if k not in ('pita',): d.ellipse([X(0.47), Y(0.62), X(0.53), Y(0.38)], fill=(225, 225, 230))   # знакът
    # фарът (u: от вътре навън, v: от долу нагоре): хромиран корпус, две лещи, светеща лента (DRL) долу/вън; страничната част — с оранжев габарит
    x, y, w, h = cell('far5', 256, 96); X, Y = XY(x, y, w, h)
    for yy in range(h): t = yy / h; d.line([(x, y + yy), (x + w, y + yy)], fill=(int(150 + 40 * t), int(156 + 40 * t), int(166 + 38 * t)))   # v9: светъл корпус
    for u0, u1 in ((0.06, 0.44), (0.5, 0.86)): d.rounded_rectangle([X(u0), Y(0.86), X(u1), Y(0.26)], 8, fill=(206, 212, 222)); d.rounded_rectangle([X(u0 + 0.05), Y(0.76), X(u1 - 0.05), Y(0.36)], 7, fill=(240, 244, 250))   # рефлекторите
    d.ellipse([X(0.25) - 5, Y(0.56) - 5, X(0.25) + 5, Y(0.56) + 5], fill=(196, 202, 212)); d.ellipse([X(0.68) - 6, Y(0.56) - 6, X(0.68) + 6, Y(0.56) + 6], fill=(190, 196, 206))   # малки лещи (не „очи“)
    d.rectangle([X(0.04), Y(0.18), X(0.96), Y(0.1)], fill=(255, 255, 255)); d.rectangle([X(0.9), Y(0.86), X(0.96), Y(0.1)], fill=(255, 255, 255))   # светещата лента
    x, y, w, h = cell('kant', 64, 64); d.rectangle([x, y, x + w, y + h], fill=(196, 200, 206))
    x, y, w, h = cell('far5_s', 128, 96); X, Y = XY(x, y, w, h); d.rectangle([x, y, x + w, y + h], fill=(196, 200, 208)); d.rectangle([x, y, x + w - 1, y + h - 1], outline=(60, 62, 66), width=5); d.rectangle([X(0.55), Y(0.8), X(0.92), Y(0.2)], fill=(236, 140, 30))
    # стопът (u: от вътре навън): червен, вътрешни сегменти, оранжев мигач, бял за заден ход; страничната част — червена
    x, y, w, h = cell('stop5', 256, 96); X, Y = XY(x, y, w, h); d.rectangle([x, y, x + w, y + h], fill=(120, 12, 10)); d.rectangle([x, y, x + w - 1, y + h - 1], outline=(40, 10, 10), width=5)
    d.rectangle([X(0.05), Y(0.9), X(0.95), Y(0.62)], fill=(205, 26, 20)); d.rectangle([X(0.05), Y(0.55), X(0.45), Y(0.1)], fill=(236, 236, 230)); d.rectangle([X(0.5), Y(0.55), X(0.95), Y(0.1)], fill=(230, 120, 20))
    x, y, w, h = cell('stop5_s', 128, 96); X, Y = XY(x, y, w, h); d.rectangle([x, y, x + w, y + h], fill=(190, 22, 18)); d.rectangle([x, y, x + w - 1, y + h - 1], outline=(40, 10, 10), width=5)
    for k in ('vetrobran', 'zadno_st'):   # стъкло с гумена рамка, черни колонки отстрани; отпред долу — решетка за въздуха при чистачките
        x, y, w, h = cell(k, 256, 128); X, Y = XY(x, y, w, h)
        for yy in range(h): t = yy / h; d.line([(x, y + yy), (x + w, y + yy)], fill=(int(96 - 56 * t), int(110 - 60 * t), int(130 - 64 * t)) if os.environ.get('STARO_STEKLO') == '1' else (int(140 - 44 * t), int(152 - 46 * t), int(170 - 48 * t)))
        sa_, sb_, tp_ = (0.02, 0.03, 0.975) if k == 'vetrobran' else (0.035, 0.05, 0.96)   # v17: колоните са в купето — тук само тънка гумена рамка   # v8: задното — тънка рамка
        d.polygon([(X(sa_), Y(0.0)), (X(0.0), Y(0.0)), (X(0.0), Y(1.0)), (X(sb_), Y(1.0))], fill=(26, 26, 28)); d.polygon([(X(1 - sa_), Y(0.0)), (X(1.0), Y(0.0)), (X(1.0), Y(1.0)), (X(1 - sb_), Y(1.0))], fill=(26, 26, 28))
        d.rectangle([X(0.0), Y(1.0), X(1.0), Y(tp_)], fill=(26, 26, 28))
        if k == 'vetrobran': d.rectangle([X(0.0), Y(0.13), X(1.0), Y(0.0)], fill=(30, 30, 32)); [d.line([(X(u), Y(0.11)), (X(u + 0.012), Y(0.02))], fill=(70, 70, 74), width=2) for u in [0.12 + i * 0.019 for i in range(40)]]
        else: d.rectangle([X(0.0), Y(0.035), X(1.0), Y(0.0)], fill=(26, 26, 28)); d.rectangle([X(0.3), Y(0.955), X(0.7), Y(0.93)], fill=(150, 22, 18))   # трети стоп
        d.line([(X(sa_), Y(0.13 if k == 'vetrobran' else 0.035)), (X(sb_), Y(tp_)), (X(1 - sb_), Y(tp_)), (X(1 - sa_), Y(0.13 if k == 'vetrobran' else 0.035))], fill=(14, 14, 16), width=2)
    x, y, w, h = cell('halogen', 64, 64); [d.ellipse([x + 32 - r_, y + 32 - r_, x + 32 + r_, y + 32 + r_], fill=(255 - (30 - r_) * 3, 255 - (30 - r_) * 3, 248 - (30 - r_) * 3)) for r_ in range(30, 0, -3)]
    x, y, w, h = cell('hrom', 64, 64); [d.line([(x, y + yy), (x + w, y + yy)], fill=(150 + yy, 152 + yy, 158 + yy)) for yy in range(h)]
    x, y, w, h = cell('staklo_t', 64, 64); [d.line([(x, y + yy), (x + w, y + yy)], fill=(70 - yy // 2, 84 - yy // 2, 100 - yy // 2)) for yy in range(h)]
    # задната врата на фургона на камиона: две крила, 4 щанги с дръжки, панти, гумена рамка
    x, y, w, h = cell('furgon_zad', 320, 320); X, Y = XY(x, y, w, h); d.rectangle([x, y, x + w, y + h], fill=(228, 228, 226)); d.rectangle([x, y, x + w - 1, y + h - 1], outline=(70, 70, 72), width=14)
    d.line([(X(0.5), Y(0.98)), (X(0.5), Y(0.02))], fill=(60, 60, 62), width=6)
    for u in (0.04, 0.96):
        for v in (0.15, 0.5, 0.85): d.rectangle([X(u - 0.03), Y(v + 0.03), X(u + 0.03), Y(v - 0.03)], fill=(110, 110, 114))
    d.text((X(0.25), Y(0.88)), 'IMPERIA', font=ImageFont.truetype(FB, 20), fill=(40, 70, 140), anchor='mm'); d.text((X(0.75), Y(0.88)), 'LOGISTIK', font=ImageFont.truetype(FB, 20), fill=(40, 70, 140), anchor='mm')
    x, y, w, h = cell('resetka', 256, 64); d.rectangle([x, y, x + w, y + h], fill=(24, 24, 26)); [d.line([(x + 6, yy), (x + w - 6, yy)], fill=(84, 84, 90), width=3) for yy in range(y + 8, y + h - 4, 9)]; d.rectangle([x, y, x + w, y + h], outline=(180, 182, 188), width=4); d.ellipse([x + w // 2 - 14, y + h // 2 - 12, x + w // 2 + 14, y + h // 2 + 12], fill=(200, 200, 206))
    x, y, w, h = cell('nomer', 192, 48); d.rectangle([x, y, x + w, y + h], fill=(246, 246, 246)); d.rectangle([x, y, x + 18, y + h], fill=(20, 60, 170)); d.text((x + 105, y + 24), 'PB 2027 KA', font=ImageFont.truetype(FB, 26), fill=(10, 10, 10), anchor='mm'); d.rectangle([x, y, x + w, y + h], outline=(30, 30, 30), width=2)
    x, y, w, h = cell('dzh_metal', 64, 64); d.rectangle([x, y, x + w, y + h], fill=(178, 180, 186)); d.line([(x, y + 20), (x + w, y + 20)], fill=(220, 222, 228), width=6)
    x, y, w, h = cell('dzh_tamno', 64, 64); d.rectangle([x, y, x + w, y + h], fill=(20, 20, 22))
    x, y, w, h = cell('furgon', 512, 192); d.rectangle([x, y, x + w, y + h], fill=(240, 240, 238)); [d.line([(x + xx, y), (x + xx, y + h)], fill=(214, 214, 212), width=3) for xx in range(0, w, 40)]
    d.text((x + w // 2, y + h // 2), 'IMPERIA LOGISTIK', font=ImageFont.truetype(FB, 36), fill=(30, 80, 160), anchor='mm')
    # стъклата: предно/задно; страничната лента с колонките (по вида)
    x, y, w, h = cell('staklo', 256, 256)
    for yy in range(h): t = yy / h; d.line([(x, y + yy), (x + w, y + yy)], fill=(int(80 - 50 * t), int(96 - 56 * t), int(116 - 60 * t)))
    pass   # v4: без диагоналния отблясък — на ветрилата от лица даваше зигзаг
    for k, sp in SPEC.items():
        x, y, w, h = cell('prozorci_' + k, 1016, 56); L = sp['L']; z0 = -L / 2; U = lambda z: x + (z - z0) / L * w
        for yy in range(h): t = yy / h; d.line([(x, y + yy), (x + w, y + yy)], fill=(int(84 - 50 * t), int(100 - 56 * t), int(120 - 60 * t)) if os.environ.get('STARO_STEKLO') == '1' else (int(132 - 36 * t), int(146 - 38 * t), int(164 - 40 * t)))
        cab = [s[0] for s in sp['st'] if s[5]]; c0, c1 = (min(cab), max(cab)) if cab else (0, 0); P = (40, 40, 44)
        if sp.get('coach'): pil = [c0 + 0.4 + i * 1.6 for i in range(8)]
        elif sp['doors'] == 4: pil = ([(c0 + c1) / 2 + 0.05] if os.environ.get('STARO_STEKLO') == '1' else [min((s_[0] for s_ in sp['st'] if not s_[5] and s_[0] > c1), default=c1 + 0.12) - 1.15]) + ([c0 + 0.35] if k in ('kombi', 'suv') else [])
        else: pil = []
        for zp in pil: d.rectangle([U(zp) - 10, y, U(zp) + 10, y + h], fill=P)   # колонка B (v12: по-тънка)
        d.rectangle([x, y, x + w, y + 5], fill=P); d.rectangle([x, y + h - 8, x + w, y + h], fill=P); d.line([(x, y + h - 9), (x + w, y + h - 9)], fill=(200, 202, 206), width=3)   # горна лайсна, долна + хромът
        if cab and not sp.get('coach'): d.rectangle([U(c1) - 18, y, U(c1) + 4, y + h], fill=P); d.rectangle([U(c0) - 4, y, U(c0) + (34 if k == 'sedan' else 12), y + h], fill=P)   # колонки A и C
        if os.environ.get('STARO_STEKLO') == '1': d.polygon([(x + w * 0.2, y + h), (x + w * 0.24, y + h), (x + w * 0.34, y), (x + w * 0.3, y)], fill=(118, 134, 152))
    # предници/задници: кола, бус, камион/автобус (без фаровете — те са отделни части)
    for k, (wd, hg) in {'pred_kamion': (384, 288), 'zad_kamion': (384, 288)}.items():
        x, y, w, h = cell(k, wd, hg); d.rectangle([x, y, x + w, y + h], fill=(236, 236, 236))   # боята (оцветява се)… не — тези са с материала на детайлите: тъмни
        d.rectangle([x, y, x + w, y + h], fill=(58, 60, 64))
        if k.startswith('pred'):
            gy = y + h * 0.6; d.rounded_rectangle([x + w * 0.28, gy - h * 0.12, x + w * 0.72, gy + h * 0.14], 12, fill=(20, 20, 22)); [d.line([(x + w * 0.3, yy), (x + w * 0.7, yy)], fill=(80, 80, 84), width=3) for yy in range(int(gy - h * 0.1), int(gy + h * 0.12), 10)]
            d.ellipse([x + w * 0.46, gy - 12, x + w * 0.54, gy + 12], fill=(190, 190, 196))
        d.rectangle([x + w * 0.38, y + h * 0.78, x + w * 0.62, y + h * 0.92], fill=(245, 245, 245)); d.rectangle([x + w * 0.38, y + h * 0.78, x + w * 0.405, y + h * 0.92], fill=(20, 60, 170))
        d.text((x + w * 0.51, y + h * 0.85), 'PB 2027 KA', font=ImageFont.truetype(FB, 18), fill=(10, 10, 10), anchor='mm')
    # фар, стоп, броня, гума (профил), джанти
    x, y, w, h = cell('far', 128, 64); d.rounded_rectangle([x, y, x + w, y + h], 14, fill=(200, 204, 210)); d.ellipse([x + 12, y + 10, x + 56, y + 54], fill=(250, 250, 244)); d.ellipse([x + 66, y + 14, x + 102, y + 50], fill=(240, 240, 232)); d.line([(x + 6, y + h - 8), (x + w - 6, y + h - 8)], fill=(255, 255, 255), width=3)
    x, y, w, h = cell('stop', 128, 64); d.rounded_rectangle([x, y, x + w, y + h], 10, fill=(150, 16, 14)); d.rectangle([x + 8, y + 8, x + 40, y + h - 8], fill=(225, 120, 20)); d.rectangle([x + 48, y + 8, x + w - 8, y + h - 8], fill=(200, 22, 18))
    x, y, w, h = cell('branik', 128, 64); d.rectangle([x, y, x + w, y + h], fill=(38, 39, 42)); d.line([(x, y + 12), (x + w, y + 12)], fill=(60, 62, 66), width=3)
    x, y, w, h = cell('protektor', 128, 64); d.rectangle([x, y, x + w, y + h], fill=(22, 22, 22)); [d.line([(x + xx, y), (x + xx + 8, y + h)], fill=(40, 40, 40), width=4) for xx in range(-8, w, 14)]
    for rk in ('spici', 'disk', '5', 'kamion'):
        x, y, w, h = cell('dzh_' + rk, 256, 256); c = (x + 128, y + 128); d.rectangle([x, y, x + w, y + h], fill=(20, 20, 20)); d.ellipse([x + 4, y + 4, x + 252, y + 252], fill=(34, 34, 34))
        for rr in range(120, 92, -4): d.ellipse([c[0] - rr, c[1] - rr, c[0] + rr, c[1] + rr], outline=(44 + (120 - rr), 44 + (120 - rr), 44 + (120 - rr)), width=2)   # профилът на гумата
        R0 = 88; d.ellipse([c[0] - R0, c[1] - R0, c[0] + R0, c[1] + R0], fill=(170, 172, 178) if rk != 'kamion' else (190, 190, 196))
        if rk == 'spici': [d.line([c, (c[0] + 80 * math.cos(a), c[1] + 80 * math.sin(a))], fill=(120, 122, 128), width=6) for a in [k * math.pi / 5 for k in range(10)]]
        elif rk == 'disk': d.ellipse([c[0] - 70, c[1] - 70, c[0] + 70, c[1] + 70], fill=(150, 152, 158)); [d.ellipse([c[0] + 50 * math.cos(a) - 9, c[1] + 50 * math.sin(a) - 9, c[0] + 50 * math.cos(a) + 9, c[1] + 50 * math.sin(a) + 9], fill=(60, 60, 64)) for a in [k * 2 * math.pi / 8 for k in range(8)]]
        elif rk == '5': [d.polygon([c, (c[0] + 84 * math.cos(a - 0.22), c[1] + 84 * math.sin(a - 0.22)), (c[0] + 84 * math.cos(a + 0.22), c[1] + 84 * math.sin(a + 0.22))], fill=(70, 72, 76)) for a in [k * 2 * math.pi / 5 + 0.6 for k in range(5)]]
        else: [d.ellipse([c[0] + 56 * math.cos(a) - 7, c[1] + 56 * math.sin(a) - 7, c[0] + 56 * math.cos(a) + 7, c[1] + 56 * math.sin(a) + 7], fill=(80, 80, 84)) for a in [k * 2 * math.pi / 10 for k in range(10)]]
        d.ellipse([c[0] - 24, c[1] - 24, c[0] + 24, c[1] + 24], fill=(90, 92, 96)); d.ellipse([c[0] - 10, c[1] - 10, c[0] + 10, c[1] + 10], fill=(200, 200, 205))
    x, y, w, h = cell('migach', 64, 64); d.rounded_rectangle([x, y, x + w, y + h], 10, fill=(214, 120, 20)); d.rectangle([x + 8, y + 8, x + w - 8, y + h - 8], fill=(240, 150, 40))
    x, y, w, h = cell('cherno', 64, 64); d.rectangle([x, y, x + w, y + h], fill=(30, 30, 32))
    x, y, w, h = cell('ogledalo', 64, 64); d.rectangle([x, y, x + w, y + h], fill=(50, 52, 56)); d.rectangle([x + 8, y + 8, x + 56, y + 56], fill=(150, 170, 190))
    x, y, w, h = cell('leshta', 64, 64); d.rectangle([x, y, x + w, y + h], fill=(235, 240, 248)); d.line([(x + 6, y + 50), (x + 50, y + 6)], fill=(255, 255, 255), width=6)
    x, y, w, h = cell('leshta_cherv', 64, 64); d.rectangle([x, y, x + w, y + h], fill=(190, 24, 20))
    x, y, w, h = cell('sjanka', 128, 128); d.rectangle([x, y, x + w, y + h], fill=(0, 0, 0))
    for k, c in (('salon', (46, 46, 50)), ('sedalka', (70, 70, 76)), ('tablo', (34, 34, 38)), ('disk_s', (58, 60, 64)), ('aparat', (150, 30, 28))):
        x, y, w, h = cell(k, 64, 64); d.rectangle([x, y, x + w, y + h], fill=c)
        if k == 'sedalka' and os.environ.get('STARO_STEKLO') == '1': [d.line([(x, y + yy), (x + w, y + yy)], fill=(54, 54, 60), width=3) for yy in range(4, h, 10)]
        if k == 'disk_s': d.ellipse([x + 8, y + 8, x + 56, y + 56], outline=(90, 92, 96), width=4)
    A = Image.new('L', img.size, 255); ad = ImageDraw.Draw(A); px = img.load()
    for k_, (x, y, w, h) in R.items():   # алфа: стъклата — полупрозрачни, рамките (тъмните) — плътни; лещи и сянка
        if k_.startswith('prozorci_') or k_ in ('vetrobran', 'zadno_st', 'staklo', 'staklo_t'):
            for yy in range(y, y + h):
                for xx in range(x, x + w):
                    r_, g_, b_ = px[xx, yy]; A.putpixel((xx, yy), 255 if r_ + g_ + b_ < 110 else (105 if os.environ.get('STARO_STEKLO') == '1' else 78))
        elif k_ == 'leshta': ad.rectangle([x, y, x + w, y + h], fill=55)
        elif k_ == 'leshta_cherv': ad.rectangle([x, y, x + w, y + h], fill=170)
        elif k_ == 'sjanka':
            for yy in range(h):
                for xx in range(w):
                    dx, dy = abs(xx - w / 2) / (w / 2), abs(yy - h / 2) / (h / 2); t = max(0.0, 1 - max(dx, dy) ** 3); A.putpixel((x + xx, y + yy), int(150 * t))
    img = img.convert('RGBA'); img.putalpha(A)
    img.save(sys.argv[2]); json.dump({'size': S, 'sy': SY, 'rects': R}, open(sys.argv[3], 'w')); print('атлас OK, до y', cy + rowh); sys.exit(0)
# ---------------------------------------------------------------- геометрията (Blender)
import bpy, bmesh
from mathutils import Vector
argv = sys.argv[sys.argv.index('--') + 1:]
A = json.load(open(argv[0])); OUT = argv[1]; os.makedirs(OUT, exist_ok=True); SZ = A['size']; SZY = A.get('sy', SZ); RR = A['rects']
T = lambda p: Vector((p[0], -p[2], p[1]))
def uvc(c, u, v):   # u, v ∈ [0, 1] в клетката (v нагоре)
    if c == 'UNIT': return (u, v)   # v18: собствена текстура (номерът)
    x, y, w, h = RR[c]; return ((x + w * u) / SZ, 1 - (y + h * (1 - v)) / SZY)
class B:
    def __init__(s): s.bm = bmesh.new(); s.uv = s.bm.loops.layers.uv.new('UVMap'); s.off = s.bm.verts.layers.float.new('off'); s.cur = 0.006
    def fs(s, pts, mat, uvs, want, offs):   # лице за прилепване: offs — отстоянието на всеки връх от тялото
        fo(s, pts, mat, uvs, want); s.bm.faces.ensure_lookup_table()
        vs = s.bm.faces[-1].verts
        for v in vs: v[s.off] = offs.get(tuple(round(c, 4) for c in v.co), 0.006)
    def f(s, pts, mat, uvs):
        vs = [s.bm.verts.new(T(p)) for p in pts]; fc = s.bm.faces.new(vs); fc.material_index = mat
        for lp, u in zip(fc.loops, uvs): lp[s.uv].uv = u
    def box(s, x0, x1, y0, y1, z0, z1, mat, cell):
        P = lambda i, j, k: ((x0, x1)[i], (y0, y1)[j], (z0, z1)[k]); uv = [uvc(cell, 0, 0), uvc(cell, 1, 0), uvc(cell, 1, 1), uvc(cell, 0, 1)]
        for q in ([P(0, 0, 1), P(1, 0, 1), P(1, 1, 1), P(0, 1, 1)], [P(1, 0, 0), P(0, 0, 0), P(0, 1, 0), P(1, 1, 0)], [P(1, 0, 1), P(1, 0, 0), P(1, 1, 0), P(1, 1, 1)],
                  [P(0, 0, 0), P(0, 0, 1), P(0, 1, 1), P(0, 1, 0)], [P(0, 1, 1), P(1, 1, 1), P(1, 1, 0), P(0, 1, 0)], [P(0, 0, 0), P(1, 0, 0), P(1, 0, 1), P(0, 0, 1)]): s.f(q, mat, uv)
    def obj(s, name, mats):
        me = bpy.data.meshes.new(name); s.bm.to_mesh(me); s.bm.free()
        for m in mats: me.materials.append(m)
        o = bpy.data.objects.new(name, me); bpy.context.scene.collection.objects.link(o); return o
MOD_RING = [False]   # v18: модерното купе — по-обли сечения (build го задава)
R80 = [False]   # v19: 80-те — остри ръбове, плоски страни, плосък покрив, големи стъкла
def ring(st):   # дясната половина: [(x, y)] от долу в средата до горе в средата (10 точки)
    z, hw, y0, yb, yr, cab = st
    if R80[0]:
        if cab: up = [(hw * 0.955, yb + 0.02), (hw * 0.9 if yr - yb > 0.3 else hw * 0.92, yr - 0.045), (hw * 0.72, yr - 0.008), (0, yr + 0.004)]
        else: up = [(hw * 0.975, yb + 0.01), (hw * 0.9, yr - 0.006), (hw * 0.5, yr), (0, yr + 0.002)]
        p5, p6 = up[0], up[1]; L56 = math.hypot(p6[0] - p5[0], p6[1] - p5[1]); f = max(0.45, 1 - 0.055 / max(L56, 1e-6))   # тънка A-колона (~5,5 см)
        up = [p5, (p5[0] + (p6[0] - p5[0]) * f, p5[1] + (p6[1] - p5[1]) * f)] + up[1:]
        return [(0, y0), (hw * 0.9, y0), (hw * 0.99, y0 + 0.06), (hw, yb - 0.08), (hw * 0.997, yb)] + up
    if MOD_RING[0]:
        if cab: up = [(hw * 0.9, yb + 0.025), (hw * 0.79 if yr - yb > 0.3 else hw * 0.86, yr - 0.075), (hw * 0.58, yr - 0.02), (0, yr + 0.012)]
        else: up = [(hw * 0.93, yb + 0.014), (hw * 0.72, yr - 0.018), (hw * 0.4, yr), (0, yr + 0.006)]
        p5, p6 = up[0], up[1]; L56 = math.hypot(p6[0] - p5[0], p6[1] - p5[1]); f = max(0.45, 1 - 0.085 / max(L56, 1e-6))
        up = [p5, (p5[0] + (p6[0] - p5[0]) * f, p5[1] + (p6[1] - p5[1]) * f)] + up[1:]
        return [(0, y0), (hw * 0.86, y0), (hw * 0.965, y0 + 0.12), (hw, (y0 + yb) * 0.5 + 0.04), (hw * 0.975, yb)] + up   # гладка страна без ръба над прага
    if cab: up = [(hw * 0.92, yb + 0.03), (hw * 0.8 if yr - yb > 0.3 else hw * 0.88, yr - 0.07), (hw * 0.6, yr - 0.018), (0, yr + 0.015)]   # v12: напречна извивка на покрива
    else: up = [(hw * 0.94, yb + 0.012), (hw * 0.78, yr - 0.01), (hw * 0.45, yr), (0, yr + 0.004)]
    p5, p6 = up[0], up[1]; L56 = math.hypot(p6[0] - p5[0], p6[1] - p5[1]); f = max(0.45, 1 - 0.085 / max(L56, 1e-6))   # v17: точката на A-колоната — лентата 6′→6 е боя в прехода към стъклото
    up = [p5, (p5[0] + (p6[0] - p5[0]) * f, p5[1] + (p6[1] - p5[1]) * f)] + up[1:]
    return [(0, y0), (hw * 0.82, y0), (hw * 0.95, y0 + 0.09), (hw, yb - 0.12), (hw * 0.982, yb)] + up   # v12: прагът — прибран, лека извивка под прозорците   # v3: 9 точки (без средната на страната) — гладкостта идва от подразделянето
SNAP = [None]   # B за увиванията/калниците: върховете се прилепват към изгладеното тяло
GLM = [1]   # материалът на стъклата: 2 ('steklo') в LOD0, 1 в LOD1
def build_body(b, kind, sp, stations, M):   # M: 0 боя, 1 детайли
    L = sp['L']; z0 = -L / 2; Hm = max(s[4] for s in sp['st']); rings = [ring(s) for s in stations]
    for a, (sa, ra), (sb, rb) in zip(range(len(stations)), zip(stations, rings), zip(stations[1:], rings[1:])):
        za, zb = sa[0], sb[0]
        for k in range(9):
            cabA, cabB = sa[5], sb[5]; pil = (round(za, 4), round(zb, 4)) in PIL_SEG
            if k == 0: continue   # дъното — не се вижда
            elif k <= 4: mat, cell = 0, 'kar_' + kind
            elif k == 5 and MOD_RING[0] and (cabA or cabB) and not (not cabA and not cabB): mat, cell = (1, 'cherno') if pil else (GLM[0], 'staklo_t')   # v18: модерното — тонирани странични стъкла и черна B-колона
            elif k == 5: mat, cell = (0, 'kar_gore') if pil else (GLM[0], 'prozorci_' + kind) if cabA and cabB else (GLM[0], ('prozorci_' + kind) if CAR_ST[0] else 'staklo') if cabA != cabB else (0, 'kar_gore')   # v17: страничното парче до A-колоната — като страничните стъкла
            elif k == 6 and sp.get('coach'): mat, cell = (1, 'cherno')   # v18: автобусът — равна тъмна рамка над прозорците (без зигзага от текстурата на покрива)
            elif k == 6: mat, cell = (0, 'kar_gore') if pil else (0, 'kar_gore') if cabA and cabB else (0, 'kar_gore') if (cabA != cabB and CAR_ST[0]) else (GLM[0], 'staklo') if cabA != cabB else (0, 'kar_gore')   # v17: A-колоната (в прехода) и рамката над страничните стъкла (в купето) — боя: колоната преминава плавно в покрива
            else: mat, cell = (0, 'kar_gore') if cabA == cabB else (GLM[0], 'staklo')
            if sp.get('van') and not cabA and cabB and cell == 'staklo': mat, cell = 0, 'kar_gore'   # v6: товарният бус — без „чело“ от стъкло
            for sx in (1, -1):
                pa0, pa1, pb0, pb1 = ra[k], ra[k + 1], rb[k], rb[k + 1]
                pts = [(sx * pa0[0], pa0[1], za), (sx * pb0[0], pb0[1], zb), (sx * pb1[0], pb1[1], zb), (sx * pa1[0], pa1[1], za)]
                if cell.startswith('kar_') and cell != 'kar_gore': uvs = [uvc(cell, (p[2] - z0) / L, p[1] / Hm) for p in pts]
                elif cell.startswith('prozorci_'): v0_, v1_ = (0, 1); uvs = [uvc(cell, (pts[0][2] - z0) / L, v0_), uvc(cell, (pts[1][2] - z0) / L, v0_), uvc(cell, (pts[2][2] - z0) / L, v1_), uvc(cell, (pts[3][2] - z0) / L, v1_)]
                elif cell == 'kar_gore': uvs = [uvc('gore_' + kind, (p[2] - z0) / L, 0.5 + p[0] / (2.2 * max(s_[1] for s_ in stations))) for p in pts]   # v4: фугите на капака/багажника
                elif cell == 'staklo' and not (sp.get('truck') or sp.get('coach')):   # v6: предното/задното стъкло — една рамка за цялото стъкло
                    hm = max(sa[1], sb[1]) * 0.985; lo_, hi_ = (sb[3], sa[4]) if cabA else (sa[3], sb[4]); cw = 'vetrobran' if cabA else 'zadno_st'
                    uvs = [uvc(cw, min(1, max(0, 0.5 + p[0] / (2 * hm))), min(1, max(0, (p[1] - lo_) / (hi_ - lo_)))) for p in pts]
                else: uvs = [uvc(cell, 0, 0), uvc(cell, 1, 0), uvc(cell, 1, 1), uvc(cell, 0, 1)]
                if sx > 0: pts = list(reversed(pts)); uvs = list(reversed(uvs))
                b.f(pts, mat, uvs)
    # капачетата: долу — предница/задница (детайли), горе — стъкло (купе) или боя
    for st, rg, front in ((stations[-1], rings[-1], True), (stations[0], rings[0], False)):
        z = st[0]; full = [(-p[0], p[1]) for p in reversed(rg)] + [(p[0], p[1]) for p in rg[1:]]
        lo = [(-p[0], p[1]) for p in reversed(rg[:5])] + [(p[0], p[1]) for p in rg[1:5]]; hi = [(-p[0], p[1]) for p in reversed(rg[4:])] + [(p[0], p[1]) for p in rg[5:]]
        tall = st[4] - st[1] > 1.4 or sp.get('truck') or sp.get('coach')
        cellL = ('pred_' if front else 'zad_') + ('kamion' if (sp.get('truck') or sp.get('coach')) else 'kola') if not sp.get('van') or not front else 'pred_bus'
        xs = [p[0] for p in lo]; ys = [p[1] for p in lo]; xr = (min(xs), max(xs)); yr = (min(ys), max(ys))
        car = not (sp.get('truck') or sp.get('coach'))
        if car: cellL = ('pred_van' if sp.get('van') else 'pred_suv' if kind.split('_')[0] in ('suv', 'pikap') else 'pred_kar') if front else ('zad_van' if sp.get('van') else 'zad_kar_h' if st[5] else 'zad_kar')
        for poly, cell, mat in ((lo, cellL, 0 if car else 1), (hi, ('kar_gore' if (sp.get('truck') and not front) else ('zadno_st' if car else 'staklo')) if st[5] else 'kar_gore', (0 if (sp.get('truck') and not front) else GLM[0]) if st[5] else 0)):   # v17: камионът — плътна задна стена на кабината (фургонът не се вижда през стъклото)
            xs = [p[0] for p in poly]; ys = [p[1] for p in poly]; X = (min(xs), max(xs) + 1e-6); Y = (min(ys), max(ys) + 1e-6)
            pts = [(x, y, z) for x, y in poly]; uvs = [uvc(cell, (x - X[0]) / (X[1] - X[0]), (y - Y[0]) / (Y[1] - Y[0])) for x, y in poly]
            if not front and poly is lo and car and not sp.get('van') and kind.split('_')[0] != 'pikap' and len(pts) > 3:   # v8: лека извивка на капака/задната врата (3,5 см навън в средата)
                cxp, cyp = (X[0] + X[1]) / 2, Y[0] + (Y[1] - Y[0]) * 0.55; cpt = (cxp, cyp, z - 0.035); cuv = uvc(cell, 0.5, 0.55)
                for i in range(len(poly)):
                    p_, q_ = poly[i], poly[(i + 1) % len(poly)]; uv_p = uvc(cell, (p_[0] - X[0]) / (X[1] - X[0]), (p_[1] - Y[0]) / (Y[1] - Y[0])); uv_q = uvc(cell, (q_[0] - X[0]) / (X[1] - X[0]), (q_[1] - Y[0]) / (Y[1] - Y[0]))
                    fo(b, [(p_[0], p_[1], z), (q_[0], q_[1], z), cpt], mat, [uv_p, uv_q, cuv], (0, 0, -1))
                continue
            if not front: pts = list(reversed(pts)); uvs = list(reversed(uvs))
            b.f(pts, mat, uvs)
def part(name, mats, fn):
    b = B(); fn(b); return b.obj(name, mats)
def fo(b, pts, mat, uvs, want):   # лице с посока: обръща реда, ако нормалата не гледа към want
    n = [0.0, 0.0, 0.0]
    for i in range(len(pts)):
        a, c = pts[i], pts[(i + 1) % len(pts)]
        n[0] += (a[1] - c[1]) * (a[2] + c[2]); n[1] += (a[2] - c[2]) * (a[0] + c[0]); n[2] += (a[0] - c[0]) * (a[1] + c[1])
    if n[0] * want[0] + n[1] * want[1] + n[2] * want[2] < 0: pts = list(reversed(pts)); uvs = list(reversed(uvs))
    b.f(pts, mat, uvs)
def plate(b, poly, z, dz, cell, side='hrom', depth=0.03, mirror=False):   # плоска част с ръб: poly (x, y) отпред; dz = +1 предница / −1 задница
    ax = [abs(p[0]) for p in poly] if mirror else [p[0] for p in poly]; ys = [p[1] for p in poly]
    X0, X1, Y0, Y1 = min(ax), max(ax) + 1e-6, min(ys), max(ys) + 1e-6
    zf_, zk = z + dz * depth, z - dz * 0.01
    uv = [uvc(cell, (lambda u: 1 - u if dz < 0 and not mirror else u)(((abs(x) if mirror else x) - X0) / (X1 - X0)), (y - Y0) / (Y1 - Y0)) for x, y in poly]   # отзад — не огледално
    fo(b, [(x, y, zf_) for x, y in poly], 1, uv, (0, 0, dz))
    cx, cy = sum(p[0] for p in poly) / len(poly), sum(p[1] for p in poly) / len(poly); S = [uvc(side, 0, 0), uvc(side, 1, 0), uvc(side, 1, 1), uvc(side, 0, 1)]
    for p, q in zip(poly, poly[1:] + poly[:1]):
        mx, my = (p[0] + q[0]) / 2 - cx, (p[1] + q[1]) / 2 - cy
        fo(b, [(p[0], p[1], zf_), (q[0], q[1], zf_), (q[0], q[1], zk), (p[0], p[1], zk)], 1, S, (mx, my, 0))
def hw_at(st, z):   # полуширината на тялото при z (по станциите)
    ss = sorted(st, key=lambda s: s[0])
    if z <= ss[0][0]: return ss[0][1]
    for a, c in zip(ss, ss[1:]):
        if a[0] <= z <= c[0]: t = (z - a[0]) / (c[0] - a[0] + 1e-9); return a[1] + (c[1] - a[1]) * t
    return ss[-1][1]
def lamp(b, st, sx, xin, xout, yi, yo, z, dz, wrap, cell, cell_s, lb=None):   # фар/стоп: лице отпред (трапец, „извит“ — вън по-високо) + увиване по страната (2 сегмента по тялото)
    zf_ = z + dz * (0.014 if dz > 0 else 0.03); zr_ = z + dz * (0.002 if dz > 0 else 0.016); zk_ = z + dz * 0.024   # v9: кантът отпред (2,4 см), лещата 1 см навътре   # v8: отзад — над извитата врата; v7: лещата почти наравно, рефлекторът — навътре зад нея; тъмна фуга около корпуса
    poly = [(sx * xin, yi[0]), (sx * xout, yo[0]), (sx * xout, yo[1]), (sx * xin, yi[1])]
    fo(b, [(x, y, zr_) for x, y in poly], 1, [uvc(cell, 0, 0), uvc(cell, 1, 0), uvc(cell, 1, 1), uvc(cell, 0, 1)], (0, 0, dz))
    lc = 'leshta_cherv' if cell.startswith('stop') else 'leshta'
    if GLM[0] == 2: fo(lb or b, [(x, y, zf_) for x, y in poly], 2, [uvc(lc, 0.2, 0.2), uvc(lc, 0.8, 0.2), uvc(lc, 0.8, 0.8), uvc(lc, 0.2, 0.8)], (0, 0, dz))
    cx_, cy_ = sum(p[0] for p in poly) / 4, sum(p[1] for p in poly) / 4; C_ = [uvc('cherno', 0, 0), uvc('cherno', 1, 0), uvc('cherno', 1, 1), uvc('cherno', 0, 1)]
    e = lambda a_, w_: (a_[0] + (w_ if a_[0] > cx_ else -w_), a_[1] + (w_ if a_[1] > cy_ else -w_))
    K_ = [uvc('kant', 0, 0), uvc('kant', 1, 0), uvc('kant', 1, 1), uvc('kant', 0, 1)]
    for p, q in zip(poly, poly[1:] + poly[:1]):
        if dz > 0:   # v9: тънък светлосив кант (1,2 см) напред + стената му навън
            fo(b, [(p[0], p[1], zk_), (q[0], q[1], zk_), (e(q, 0.012)[0], e(q, 0.012)[1], zk_), (e(p, 0.012)[0], e(p, 0.012)[1], zk_)], 1, K_, (0, 0, dz))
            fo(b, [(e(p, 0.012)[0], e(p, 0.012)[1], zk_), (e(q, 0.012)[0], e(q, 0.012)[1], zk_), (e(q, 0.012)[0], e(q, 0.012)[1], z - 0.01), (e(p, 0.012)[0], e(p, 0.012)[1], z - 0.01)], 1, K_, ((p[0] + q[0]) / 2 - cx_, (p[1] + q[1]) / 2 - cy_, 0))
            fo(b, [(p[0], p[1], zk_), (q[0], q[1], zk_), (q[0], q[1], zf_), (p[0], p[1], zf_)], 1, K_, (cx_ - (p[0] + q[0]) / 2, cy_ - (p[1] + q[1]) / 2, 0))   # вътрешният ръб към лещата
        else:   # отзад — тъмната фуга (както v8)
            fo(b, [(p[0], p[1], z + dz * 0.003), (q[0], q[1], z + dz * 0.003), (e(q, 0.012)[0], e(q, 0.012)[1], z + dz * 0.003), (e(p, 0.012)[0], e(p, 0.012)[1], z + dz * 0.003)], 1, C_, (0, 0, dz))
    for p, q in zip(poly, poly[1:] + poly[:1]):   # корпусът: стени между рефлектора и лещата
        fo(b, [(p[0], p[1], zf_), (q[0], q[1], zf_), (q[0], q[1], z - dz * 0.01), (p[0], p[1], z - dz * 0.01)], 1, K_ if dz > 0 else C_, ((p[0] + q[0]) / 2 - cx_, (p[1] + q[1]) / 2 - cy_, 0))
    if wrap > 0:
        prev = (sx * xout, zf_); dy = 0.0
        for t, k in ((0.5, 0.5), (1.0, 1.0)):
            zz = z - dz * wrap * t; xx = sx * (hw_at(st, zz) + 0.012); d1 = 0.02 * t
            q = [(prev[0], yo[0] + dy, prev[1]), (xx, yo[0] + d1, zz), (xx, yo[1] - d1, zz), (prev[0], yo[1] - dy, prev[1])]
            tgt = SNAP[0] if SNAP[0] is not None else b
            if tgt is b: fo(b, q, 1, [uvc(cell_s, k - 0.5, 0), uvc(cell_s, k, 0), uvc(cell_s, k, 1), uvc(cell_s, k - 0.5, 1)], (sx, 0, dz * 0.3))
            else: tgt.fs(q, 1, [uvc(cell_s, k - 0.5, 0), uvc(cell_s, k, 0), uvc(cell_s, k, 1), uvc(cell_s, k - 0.5, 1)], (sx, 0, dz * 0.3), {})
            prev = (xx, zz); dy = d1
# подредбата на предниците/задниците по модел: x — дял от полуширината на капачето, v — дял от височината (дъно → рамо)
FRONT = {   # решетка (клетка, многоъгълник), фар (x вътре, x вън, v вътре, v вън), увиване
  'sedan': ('resh_sedan', [(-.30, .55), (.30, .55), (.37, .72), (.35, .86), (-.35, .86), (-.37, .72)], (.41, .97, (.55, .85), (.63, .95)), .17),
  'hatch': ('resh_hatch', [(-.40, .66), (.40, .66), (.41, .84), (-.41, .84)], (.43, .97, (.62, .84), (.70, .93)), .19),
  'kombi': ('resh_kombi', [(-.25, .5), (.25, .5), (.34, .88), (-.34, .88)], (.38, .97, (.6, .88), (.72, .96)), .18),
  'suv':   ('resh_suv',   [(-.42, .5), (.42, .5), (.44, .88), (-.44, .88)], (.47, .97, (.56, .9), (.6, .93)), .15),
  'pikap': ('resh_pikap', [(-.5, .32), (.5, .32), (.52, .92), (-.52, .92)], (.55, .97, (.45, .9), (.45, .94)), .12),
  'bus':   ('resh_bus',   [(-.36, .42), (.36, .42), (.46, .76), (-.46, .76)], (.5, .97, (.55, .84), (.68, 1.0)), .3),
}
REAR = {   # стоп (x вътре, x вън, v вътре, v вън), увиване, номер v
  'sedan': ((.45, .98, (.62, .9), (.6, .95)), 0, .44),
  'hatch': ((.55, .98, (.55, .85), (.52, .95)), 0, .47),
  'kombi': ((.70, .98, (.5, .95), (.45, .98)), 0, .47),
  'suv':   ((.62, .98, (.55, .92), (.5, .95)), 0, .45),
  'pikap': ((.86, .99, (.45, .95), (.45, .95)), .05, .22),
  'bus':   ((.88, .99, (.13, .42), (.13, .42)), .06, .145),
}
STIL = ['mod']   # текущият стил (build го задава)
CAR_ST = [False]   # v17: леките коли (за страничните парчета на предното стъкло)
PIL_SEG = set()   # v17: B-колоните — отсечките между вмъкнатите сечения (боя в прозорците)
KOLONI_A = []   # A-колоните: (страна, горе, долу) в мерките на тялото — гредата се прилепва към изгладеното тяло
MOD_LAMP = {'sedan': (.40, .95, (.66, .80), (.74, .90), .2), 'hatch': (.42, .96, (.68, .80), (.76, .90), .2), 'kombi': (.37, .96, (.68, .82), (.76, .92), .2), 'suv': (.46, .97, (.66, .82), (.72, .88), .18), 'pikap': (.55, .97, (.62, .84), (.66, .88), .12), 'bus': (.5, .97, (.62, .80), (.72, .94), .3)}
def front_rear(b, kind, sp, st, objs, mats):   # v5: решетка, извити фарове с увиване, номера, стопове; бусът — стъкла на двукрилата врата
    sF, sB = st[-1], st[0]; zf, zb = sF[0], sB[0]; hf, hb = sF[1], sB[1]
    Vf = lambda v: sF[2] + (sF[3] - sF[2]) * v; Vb = lambda v: sB[2] + (sB[3] - sB[2]) * v
    S80 = STIL[0] == '80'; MOD = not S80   # v17: стилът — за всички леки коли (v15/16: само комбито)
    rc, poly, (xi, xo, vi, vo), wr = FRONT[kind]
    if MOD: xi, xo, vi, vo, wr = MOD_LAMP[kind]   # v17: по-тесни, наклонени (вън по-високо), с увиване по страната
    if S80: rc, poly, (xi, xo, vi, vo), wr = 'resh_hatch', [(-.34, .5), (.34, .5), (.34, .76), (-.34, .76)], (.36, .78, (.52, .84), (.52, .84)), 0
    gq = [(x * hf, Vf(v)) for x, v in poly]; plate(b, gq, zf, 1, rc, depth=0.002 if S80 else 0.006)   # v7: решетката навътре (кухина)
    gcx, gcy = sum(p[0] for p in gq) / len(gq), sum(p[1] for p in gq) / len(gq); HR = [uvc('hrom', 0, 0), uvc('hrom', 1, 0), uvc('hrom', 1, 1), uvc('hrom', 0, 1)]
    for p, q in (zip(gq, gq[1:] + gq[:1]) if False else ()):   # v17: без хромирана рамка (80-те и модерният) — 5 см напред, с лице и вътрешна стена
        ex, ey = p[0] - gcx, p[1] - gcy; fx, fy = q[0] - gcx, q[1] - gcy; P2 = (gcx + ex * 1.08, gcy + ey * 1.12); Q2 = (gcx + fx * 1.08, gcy + fy * 1.12)
        fo(b, [(p[0], p[1], zf + 0.02), (q[0], q[1], zf + 0.02), (Q2[0], Q2[1], zf + 0.02), (P2[0], P2[1], zf + 0.02)], 1, HR, (0, 0, 1))
        fo(b, [(p[0], p[1], zf + 0.02), (q[0], q[1], zf + 0.02), (q[0], q[1], zf), (p[0], p[1], zf)], 1, HR, (-(ex + fx), -(ey + fy), 0))
        fo(b, [(P2[0], P2[1], zf + 0.02), (Q2[0], Q2[1], zf + 0.02), (Q2[0], Q2[1], zf - 0.01), (P2[0], P2[1], zf - 0.01)], 1, HR, (ex + fx, ey + fy, 0))
    for sx in (1, -1):
        objs.append(part(f'lamp_head_{"R" if sx > 0 else "L"}', mats, lambda lb, sx=sx: lamp(b, st, sx, xi * hf, xo * hf, (Vf(vi[0]), Vf(vi[1])), (Vf(vo[0]), Vf(vo[1])), zf + (0.016 if S80 else 0), 1, wr, 'far5', 'far5_s', lb)))
    pw = 0.26; yp = Vf(0.2)
    dpf = 0.082 if S80 else 0.05; plate(b, [(-pw, yp), (pw, yp), (pw, yp + 0.11), (-pw, yp + 0.11)], zf, 1, 'nomer', side='cherno', depth=dpf)
    objs.append(part('nomer_F', mats, lambda b_, yp=yp: fo(b_, [(-pw, yp, zf + dpf + 0.0015), (pw, yp, zf + dpf + 0.0015), (pw, yp + 0.11, zf + dpf + 0.0015), (-pw, yp + 0.11, zf + dpf + 0.0015)], 4, [uvc('UNIT', 0, 0), uvc('UNIT', 1, 0), uvc('UNIT', 1, 1), uvc('UNIT', 0, 1)], (0, 0, 1))))   # v18: номерът — своя материал (играта слага различни)
    KG = [uvc('kar_gore', 0.3, 0.3), uvc('kar_gore', 0.6, 0.3), uvc('kar_gore', 0.6, 0.6), uvc('kar_gore', 0.3, 0.6)]
    if S80:
        KGs = [uvc('kar_gore', 0.3, 0.3), uvc('kar_gore', 0.6, 0.3), uvc('kar_gore', 0.6, 0.6), uvc('kar_gore', 0.3, 0.6)]; xh = 0.785 * hf
        fo(b, [(-xh, Vf(1.0), zf - 0.035), (xh, Vf(1.0), zf - 0.035), (xh, Vf(0.865), zf + 0.03), (-xh, Vf(0.865), zf + 0.03)], 0, KGs, (0, 1, 0.8))   # носът на капака — наклон към фаровете
        fo(b, [(-xh, Vf(0.845), zf + 0.03), (xh, Vf(0.845), zf + 0.03), (xh, Vf(0.865), zf + 0.03), (-xh, Vf(0.865), zf + 0.03)], 0, KGs, (0, 0, 1))
        fo(b, [(-xh, Vf(0.845), zf), (xh, Vf(0.845), zf), (xh, Vf(0.845), zf + 0.03), (-xh, Vf(0.845), zf + 0.03)], 1, [uvc('cherno', 0.5, 0.5)] * 4, (0, -1, 0))   # фугата отдолу
        xg, yg0, yg1, zp = 0.34 * hf, Vf(0.5), Vf(0.77), zf + 0.03   # v16: носът около фаровете — панел 3 см напред (в цвета на колата), решетката остава отзад в тъмен отвор
        CH = [uvc('cherno', 0.5, 0.5)] * 4
        fo(b, [(-xg, yg1, zp), (xg, yg1, zp), (xg, Vf(0.845), zp), (-xg, Vf(0.845), zp)], 0, KGs, (0, 0, 1))   # над решетката
        fo(b, [(-xh, Vf(0.47), zp), (xh, Vf(0.47), zp), (xh, yg0, zp), (-xh, yg0, zp)], 0, KGs, (0, 0, 1))   # под решетката и фаровете
        fo(b, [(-xh, Vf(0.47), zf), (xh, Vf(0.47), zf), (xh, Vf(0.47), zp), (-xh, Vf(0.47), zp)], 1, CH, (0, -1, 0))
        fo(b, [(-xg, yg1, zf), (xg, yg1, zf), (xg, yg1, zp), (-xg, yg1, zp)], 1, CH, (0, -1, 0))   # стените на отвора: горе, долу, отстрани
        fo(b, [(-xg, yg0, zf), (xg, yg0, zf), (xg, yg0, zp), (-xg, yg0, zp)], 1, CH, (0, 1, 0))
        for sx in (1, -1):
            fo(b, [(sx * xg, yg0, zf), (sx * xg, yg1, zf), (sx * xg, yg1, zp), (sx * xg, yg0, zp)], 1, CH, (-sx, 0, 0))
            fo(b, [(sx * xg, yg0, zp), (sx * 0.36 * hf, yg0, zp), (sx * 0.36 * hf, Vf(0.845), zp), (sx * xg, Vf(0.845), zp)], 0, KGs, (0, 0, 1))   # тясната ивица между решетката и фара
            fo(b, [(sx * 0.36 * hf, yg0, zp), (sx * 0.78 * hf, yg0, zp), (sx * 0.78 * hf, Vf(0.52), zp), (sx * 0.36 * hf, Vf(0.52), zp)], 0, KGs, (0, 0, 1))   # под фара
        for sx in (1, -1):   # ъгълът на калника: обхваща външния край на фара (по-напред от фара), до бронята
            xa_, xb_ = sx * 0.785 * hf, sx * 0.975 * hf; ya_, yb_ = Vf(0.47), Vf(1.0); zz_ = zf + 0.036
            fo(b, [(xa_, ya_, zz_), (xb_, ya_, zz_), (xb_, yb_ - 0.02, zz_ - 0.01), (xa_, yb_ - 0.02, zz_ - 0.01)], 0, KGs, (0, 0, 1))
            fo(b, [(xa_, yb_ - 0.02, zz_ - 0.01), (xb_, yb_ - 0.02, zz_ - 0.01), (xb_, yb_, zf - 0.035), (xa_, yb_, zf - 0.035)], 0, KGs, (0, 1, 0.6))
            fo(b, [(xa_, ya_, zf), (xa_, ya_, zz_), (xa_, yb_ - 0.02, zz_ - 0.01), (xa_, Vf(0.845), zf)], 0, KGs, (-sx, 0, 0))   # вътрешната стена към фара
            fo(b, [(xb_, ya_, zf - 0.03), (xb_, ya_, zz_), (xb_, yb_ - 0.02, zz_ - 0.01), (xb_, yb_, zf - 0.035)], 0, KGs, (sx, 0, 0))   # външната — към страната
    yl1, xl = Vf(1.0) + 0.002, hf * 0.93; ylf = yl1 - 0.022; yl0 = ylf - 0.008   # v10: тънко чело — наклон надолу към фаровете, малък скос, тънка фуга
    if not S80:   # v10: челото (не за S80)
        for q_, w_ in (([(-xl, yl1, zf - 0.02), (xl, yl1, zf - 0.02), (xl, ylf, zf + 0.026), (-xl, ylf, zf + 0.026)], (0, 1, 0.5)), ([(-xl, yl0, zf + 0.026), (xl, yl0, zf + 0.026), (xl, ylf, zf + 0.026), (-xl, ylf, zf + 0.026)], (0, 0, 1)),
                       ([(-xl, yl0, zf), (xl, yl0, zf), (xl, yl0, zf + 0.026), (-xl, yl0, zf + 0.026)], (0, -1, 0))): fo(b, q_, 0, KG, w_)
        fo(b, [(-xl * 0.98, yl0 - 0.007, zf + 0.012), (xl * 0.98, yl0 - 0.007, zf + 0.012), (xl * 0.98, yl0, zf + 0.012), (-xl * 0.98, yl0, zf + 0.012)], 1, [uvc('cherno', 0.5, 0.5)] * 4, (0, 0, 1))   # тънката фуга над решетката
        for sx in (1, -1): fo(b, [(sx * xl, yl0, zf), (sx * xl, yl0, zf + 0.026), (sx * xl, ylf, zf + 0.026), (sx * xl, yl1, zf - 0.02)], 0, KG, (sx, 0, 0))
    if S80:   # v15: отделна броня от тъмна пластмаса — 7 см напред, горният ръб скосен, долният прибран, краищата — към арките
        BR = [uvc('branik', 0, 0), uvc('branik', 1, 0), uvc('branik', 1, 1), uvc('branik', 0, 1)]; yt_, yb_, xb_ = Vf(0.46), Vf(0.05), hf * 0.9; zt_ = zf + 0.07
        for q_, w_ in (([(-xb_, yt_, zf + 0.005), (xb_, yt_, zf + 0.005), (xb_, yt_ - 0.025, zt_), (-xb_, yt_ - 0.025, zt_)], (0, 1, 0.5)), ([(-xb_, yb_ + 0.03, zt_), (xb_, yb_ + 0.03, zt_), (xb_, yt_ - 0.025, zt_), (-xb_, yt_ - 0.025, zt_)], (0, 0, 1)),
                       ([(-xb_, yb_, zf), (xb_, yb_, zf), (xb_, yb_ + 0.03, zt_), (-xb_, yb_ + 0.03, zt_)], (0, -1, 0.5))): fo(b, q_, 1, BR, w_)
        SN_ = SNAP[0]; key = lambda p: tuple(round(c, 4) for c in T(p)); zarch = sp['ax'][0] + sp['r'] * 1.25
        for sx in (1, -1):
            pts = [(sx * xb_, zt_, 0.07)] + [(sx * hw_at(st, zz), zz, of) for zz, of in ((zf - 0.05, 0.06), (zf - 0.15, 0.045), (zf - 0.27, 0.025), (zarch + 0.02, 0.008))]
            for (xa, za, oa), (xc, zc, oc) in zip(pts, pts[1:]):
                for (y0_, y1_, f0, f1, w2) in ((yb_ + 0.03, yt_ - 0.025, 1, 1, (sx, 0, 0.3)), (yt_ - 0.025, yt_, 1, 0.15, (sx, 0.6, 0.2)), (yb_, yb_ + 0.03, 0.2, 1, (sx, -0.6, 0.2))):
                    q1 = [(xa, y0_, za), (xc, y0_, zc), (xc, y1_, zc), (xa, y1_, za)]
                    if SN_ is not None: SN_.fs(q1, 1, BR, w2, {key(q1[0]): oa * f0, key(q1[1]): oc * f0, key(q1[2]): oc * f1, key(q1[3]): oa * f1})
    else:
        yb1 = Vf(0.47); yb0 = yb1 - 0.05; xb = hf * 0.86   # горният ръб на бронята — скос, хваща светлина (v10: краищата — по ъгъла, към арките)
        for q_, w_ in (([(-xb, yb1, zf + 0.004), (xb, yb1, zf + 0.004), (xb, yb1 - 0.02, zf + 0.04), (-xb, yb1 - 0.02, zf + 0.04)], (0, 1, 0.6)), ([(-xb, yb0, zf + 0.04), (xb, yb0, zf + 0.04), (xb, yb1 - 0.02, zf + 0.04), (-xb, yb1 - 0.02, zf + 0.04)], (0, 0, 1)),
                       ([(-xb, yb0, zf), (xb, yb0, zf), (xb, yb0, zf + 0.04), (-xb, yb0, zf + 0.04)], (0, -1, 0))): fo(b, q_, 0, KG, w_)
        SN_ = SNAP[0]
        if SN_ is None:
            for sx in (1, -1): fo(b, [(sx * xb, yb0, zf), (sx * xb, yb0, zf + 0.04), (sx * xb, yb1 - 0.02, zf + 0.04), (sx * xb, yb1, zf + 0.004)], 0, KG, (sx, 0, 0))
        else:
            key = lambda p: tuple(round(c, 4) for c in T(p)); zarch = sp['ax'][0] + sp['r'] * 1.25
            for sx in (1, -1):
                pts = [(sx * xb, zf + 0.04, 0.04)] + [(sx * hw_at(st, zz), zz, of) for zz, of in ((zf - 0.06, 0.036), (zf - 0.16, 0.028), (zf - 0.28, 0.018), (zarch + 0.02, 0.006))]
                for (xa, za, oa), (xc, zc, oc) in zip(pts, pts[1:]):
                    q1 = [(xa, yb0, za), (xc, yb0, zc), (xc, yb1 - 0.02, zc), (xa, yb1 - 0.02, za)]
                    SN_.fs(q1, 0, KG, (sx, 0, 0.3), {key(q1[0]): oa, key(q1[1]): oc, key(q1[2]): oc, key(q1[3]): oa})
                    q2 = [(xa, yb1 - 0.02, za), (xc, yb1 - 0.02, zc), (xc, yb1, zc), (xa, yb1, za)]
                    SN_.fs(q2, 0, KG, (sx, 0.6, 0.2), {key(q2[0]): oa, key(q2[1]): oc, key(q2[2]): oc * 0.2, key(q2[3]): oa * 0.2})
    (xi, xo, vi, vo), wr, vp = REAR[kind]
    if MOD_RING[0]: xi, vi, vo, wr = 0.3, (0.7, 0.8), (0.72, 0.83), 0.12   # v18: тесни и дълги стопове с увиване
    for sx in (1, -1):
        objs.append(part(f'lamp_tail_{"R" if sx > 0 else "L"}', mats, lambda lb, sx=sx: lamp(b, st, sx, xi * hb, xo * hb, (Vb(vi[0]), Vb(vi[1])), (Vb(vo[0]), Vb(vo[1])), zb, -1, wr, 'stop5', 'stop5_s', lb)))
    yp = Vb(vp); dpb = 0.015 if sp.get('van') or kind == 'pikap' else 0.042; plate(b, [(-pw, yp), (pw, yp), (pw, yp + 0.11), (-pw, yp + 0.11)], zb, -1, 'nomer', side='cherno', depth=dpb)
    objs.append(part('nomer_R', mats, lambda b_, yp=yp: fo(b_, [(pw, yp, zb - dpb - 0.0015), (-pw, yp, zb - dpb - 0.0015), (-pw, yp + 0.11, zb - dpb - 0.0015), (pw, yp + 0.11, zb - dpb - 0.0015)], 4, [uvc('UNIT', 0, 0), uvc('UNIT', 1, 0), uvc('UNIT', 1, 1), uvc('UNIT', 0, 1)], (0, 0, -1))))
    # v6: 3D летви/ребра на решетката, долният отвор с летви, вдлъбнати халогени
    gp = [(x * hf, Vf(v)) for x, v in poly]; gy0, gy1 = min(p[1] for p in gp), max(p[1] for p in gp)
    def wat(y):   # полуширината на решетката при височина y
        xs = []
        for p_, q_ in zip(gp, gp[1:] + gp[:1]):
            if (p_[1] - y) * (q_[1] - y) <= 0 and p_[1] != q_[1]: xs.append(abs(p_[0] + (q_[0] - p_[0]) * (y - p_[1]) / (q_[1] - p_[1])))
        return max(xs) if xs else 0
    zg0, zg1 = (zf + 0.002, zf + 0.009) if S80 else (zf + 0.006, zf + 0.016); H_ = gy1 - gy0
    GR = {'sedan': ('h', (0.32, 0.62), 0.05, 'hrom'), 'hatch': ('h', (0.25, 0.5, 0.75), 0.018, 'cherno'), 'suv': ('h', (0.22, 0.5, 0.78), 0.04, 'hrom'),
          'pikap': ('h', (0.36, 0.66), 0.07, 'hrom'), 'bus': ('h', (0.3, 0.7), 0.035, 'cherno'), 'kombi': ('v', [i / 13 for i in range(1, 13)], 0.012, 'hrom')}
    typ, pos, th, mc = GR[kind] if not S80 else ('h', (0.2, 0.4, 0.6, 0.8), 0.016, 'salon')
    if MOD and mc == 'hrom': mc = 'cherno'   # v17: без хром
    if typ == 'h':
        for v in pos:
            y = gy0 + H_ * v; w_ = wat(y) * 0.97; b.box(-w_, w_, y - th / 2, y + th / 2, zg0, zg1, 1, mc)
    else:
        W_ = wat(gy0 + H_ * 0.5)
        for u in pos:
            x = -W_ + 2 * W_ * u; b.box(x - th / 2, x + th / 2, gy0 + 0.02, gy1 - 0.02, zg0, zg1, 1, mc)
    if kind in ('sedan', 'hatch', 'kombi', 'suv', 'pikap', 'bus') and not S80:   # (S80: без долния отвор и без кръглите халогени)
        for v in (0.17, 0.24): y = Vf(v); b.box(-0.44 * hf, 0.44 * hf, y - 0.008, y + 0.008, zf - 0.005, zf + 0.012, 1, 'cherno')   # летвите на долния отвор
        rr = 0.075 * hf; yc = Vf(0.23); n_ = 10
        for sx in (1, -1):   # халогенът: хромиран пръстен (тръба) и вдлъбнато стъкло
            xc = sx * 0.74 * hf; C = lambda r_, k_, z_: (xc + r_ * math.cos(2 * math.pi * k_ / n_), yc + r_ * math.sin(2 * math.pi * k_ / n_), z_)
            for k_ in range(n_):
                fo(b, [C(rr, k_, zf + 0.016), C(rr, k_ + 1, zf + 0.016), C(rr, k_ + 1, zf - 0.01), C(rr, k_, zf - 0.01)], 1, [uvc('cherno', 0, 0), uvc('cherno', 1, 0), uvc('cherno', 1, 1), uvc('cherno', 0, 1)], (math.cos(2 * math.pi * (k_ + 0.5) / n_), math.sin(2 * math.pi * (k_ + 0.5) / n_), 0))
                fo(b, [C(rr, k_, zf + 0.016), C(rr * 0.8, k_, zf + 0.016), C(rr * 0.8, k_ + 1, zf + 0.016), C(rr, k_ + 1, zf + 0.016)], 1, [uvc('cherno', 0.5, 0.9)] * 4, (0, 0, 1))
            fo(b, [C(rr * 0.8, k_, zf + 0.004) for k_ in range(n_)], 1, [uvc('halogen', 0.5 + 0.48 * math.cos(2 * math.pi * k_ / n_), 0.5 + 0.48 * math.sin(2 * math.pi * k_ / n_)) for k_ in range(n_)], (0, 0, 1))
    if sp.get('van'):   # стъклата на двукрилата врата
        for sx in (1, -1): plate(b, [(sx * 0.06 * hb, Vb(0.6)), (sx * 0.82 * hb, Vb(0.6)), (sx * 0.82 * hb, Vb(0.92)), (sx * 0.06 * hb, Vb(0.92))], zb, -1, 'staklo_t', side='cherno', depth=0.012)
    for sd, sx in (('L', -1), ('R', 1)):   # мигачите (отделно — играта ги пали): отпред — долу вън от фара, отзад — в стопа
        rcF, polyF, (xi, xo, vi, vo), wr = FRONT[kind]; y0 = Vf(vo[0]) - 0.005
        if S80:
            def migF(b_, sx=sx):   # v16: лице на ъгъла на калника + увиване по страната (~7 см назад), леко стесняване назад
                y0_, y1_ = Vf(0.58), Vf(0.79); zfr = zf + 0.038
                plate(b_, [(sx * 0.83 * hf, y0_), (sx * 0.975 * hf, y0_), (sx * 0.975 * hf, y1_), (sx * 0.83 * hf, y1_)], zf + 0.031, 1, 'migach', side='migach', depth=0.007, mirror=True)   # v17: наравно с калника (лицето — 1 мм пред него)
                P = [(sx * 0.976 * hf, zfr, 0.0), (sx * (max(0.975 * hf, hw_at(st, zf - 0.02)) + 0.0015), zf - 0.02, 0.006), (sx * (hw_at(st, zf - 0.07) + 0.0015), zf - 0.07, 0.012)]
                for (xa, za, da), (xc, zc, dc), u0 in zip(P, P[1:], (0.0, 0.5)):
                    fo(b_, [(xa, y0_ + da, za), (xc, y0_ + dc, zc), (xc, y1_ - dc, zc), (xa, y1_ - da, za)], 1, [uvc('migach', u0, 0), uvc('migach', u0 + 0.5, 0), uvc('migach', u0 + 0.5, 1), uvc('migach', u0, 1)], (sx, 0, 0.25))
            objs.append(part(f'migach_F{sd}', mats, migF))
            (xi, xo, vi, vo), wr, vp = REAR[kind]; y1 = Vb(vo[0]) + 0.01
            objs.append(part(f'migach_R{sd}', mats, lambda b_, sx=sx, y1=y1, xo=xo: plate(b_, [(sx * (xo * hb - 0.1), y1), (sx * xo * hb, y1), (sx * xo * hb, y1 + 0.05), (sx * (xo * hb - 0.1), y1 + 0.05)], zb, -1, 'migach', side='migach', depth=0.02)))
            continue
        objs.append(part(f'migach_F{sd}', mats, lambda b_, sx=sx, y0=y0, xo=xo: plate(b_, [(sx * (xo * hf - 0.12), y0 - 0.045), (sx * xo * hf, y0 - 0.045), (sx * xo * hf, y0), (sx * (xo * hf - 0.12), y0)], zf, 1, 'migach', side='migach', depth=0.02)))
        (xi, xo, vi, vo), wr, vp = REAR[kind]; y1 = Vb(vo[0]) + 0.01
        objs.append(part(f'migach_R{sd}', mats, lambda b_, sx=sx, y1=y1, xo=xo: plate(b_, [(sx * (xo * hb - 0.1), y1), (sx * xo * hb, y1), (sx * xo * hb, y1 + 0.05), (sx * (xo * hb - 0.1), y1 + 0.05)], zb, -1, 'migach', side='migach', depth=0.02)))
def cbox(b, x0, x1, y0, y1, z0, z1, ch, cell):   # кутия със скосени горни ръбове (по x и по z)
    cx_ = min(ch, (x1 - x0) / 2.2); cz_ = min(ch, (z1 - z0) / 2.2); C = [uvc(cell, 0, 0), uvc(cell, 1, 0), uvc(cell, 1, 1), uvc(cell, 0, 1)]
    bot = [(x0, y0, z0), (x1, y0, z0), (x1, y0, z1), (x0, y0, z1)]; mid = [(x0, y1 - ch, z0), (x1, y1 - ch, z0), (x1, y1 - ch, z1), (x0, y1 - ch, z1)]
    top = [(x0 + cx_, y1, z0 + cz_), (x1 - cx_, y1, z0 + cz_), (x1 - cx_, y1, z1 - cz_), (x0 + cx_, y1, z1 - cz_)]
    fo(b, top, 1, C, (0, 1, 0)); fo(b, bot, 1, C, (0, -1, 0))
    cc = ((x0 + x1) / 2, (z0 + z1) / 2)
    for i in range(4):
        j = (i + 1) % 4; w = ((bot[i][0] + bot[j][0]) / 2 - cc[0], 0, (bot[i][2] + bot[j][2]) / 2 - cc[1])
        fo(b, [bot[i], bot[j], mid[j], mid[i]], 1, C, w); fo(b, [mid[i], mid[j], top[j], top[i]], 1, C, (w[0], 0.7 * max(abs(w[0]), abs(w[2])), w[2]))
def salon(b, kind, sp, st):   # v7: нисък салон (табло, волан, седалки с облегалки и подглавници, облицовка) — вижда се през стъклата
    cab = [s_ for s_ in st if s_[5]]
    if not cab: return
    c0, c1 = min(s_[0] for s_ in cab), max(s_[0] for s_ in cab); hz = min((s_ for s_ in st if not s_[5] and s_[0] > c1), key=lambda s_: s_[0], default=None)
    belt = cab[len(cab) // 2][3]; roof = min(s_[4] for s_ in cab if c0 + 0.2 < s_[0] < c1 - 0.05) if len(cab) > 2 else max(s_[4] for s_ in cab); fl = cab[0][2] + 0.12
    hw = min(s_[1] for s_ in cab) - 0.07; zfr = (hz[0] - 0.1) if hz else c1 + 0.3; zbk = c0 + 0.08
    IN = lambda q, w: fo(b, q, 1, [uvc('salon', 0, 0), uvc('salon', 1, 0), uvc('salon', 1, 1), uvc('salon', 0, 1)], w)
    for sx in (1, -1): IN([(sx * hw, fl, zbk), (sx * hw, fl, zfr), (sx * hw, belt + 0.02, zfr), (sx * hw, belt + 0.02, zbk)], (-sx, 0, 0))   # облицовката на вратите
    IN([(-hw, roof - 0.05, zbk), (hw, roof - 0.05, zbk), (hw, roof - 0.05, c1 - 0.08), (-hw, roof - 0.05, c1 - 0.08)], (0, -1, 0))   # таванът (до предното стъкло)
    IN([(-hw, fl, zbk), (hw, fl, zbk), (hw, fl, zfr), (-hw, fl, zfr)], (0, 1, 0))   # подът
    IN([(-hw, fl, zbk), (hw, fl, zbk), (hw, belt + 0.02, zbk), (-hw, belt + 0.02, zbk)], (0, 0, 1))   # отзад
    zd = min(zfr, c1 + 0.35); b.box(-hw, hw, belt - 0.2, belt + 0.03, zd - 0.28, zfr, 1, 'tablo')   # таблото
    b.box(-0.38 - 0.17, -0.38 + 0.17, belt - 0.16, belt + 0.12, zd - 0.36, zd - 0.32, 1, 'tablo')   # воланът (вляво)
    zs = c1 - 0.5 if not sp.get('van') else c1 - 0.25
    rows = [zs] + ([zs - 0.85] if zs - 0.85 - 0.25 > c0 and not sp.get('van') else [])
    for ri, z in enumerate(rows):
        for x in ((-0.38, 0.38) if ri == 0 else (-0.42, 0.0, 0.42)):
            w_ = 0.25 if ri == 0 else 0.2
            cbox(b, x - w_, x + w_, fl + 0.18, fl + 0.31, z - 0.05, z + 0.42, 0.05, 'sedalka')   # седалката
            cbox(b, x - w_ * 0.92, x + w_ * 0.92, fl + 0.3, belt + 0.16, z - 0.16, z - 0.04, 0.07, 'sedalka')   # облегалката (заоблен връх)
            b.box(x - 0.025, x - 0.012, belt + 0.16, belt + 0.24, z - 0.115, z - 0.095, 1, 'tablo'); b.box(x + 0.012, x + 0.025, belt + 0.16, belt + 0.24, z - 0.115, z - 0.095, 1, 'tablo')   # стойките
            cbox(b, x - 0.12, x + 0.12, belt + 0.24, belt + 0.4, z - 0.15, z - 0.06, 0.04, 'sedalka')   # подглавникът — отделен, с процеп
def furgon_zad(b):   # задната врата на фургона: две крила, 4 щанги, дръжки, панти
    z = -3.8; plate(b, [(-1.13, 0.74), (1.13, 0.74), (1.13, 3.28), (-1.13, 3.28)], z, -1, 'furgon_zad', side='cherno', depth=0.012)
    for x in (-0.82, -0.2, 0.2, 0.82):
        b.box(x - 0.018, x + 0.018, 0.82, 3.2, z - 0.06, z - 0.025, 1, 'hrom')
        for y in (0.84, 3.16): b.box(x - 0.04, x + 0.04, y - 0.03, y + 0.03, z - 0.06, z - 0.012, 1, 'hrom')
        b.box(x - 0.012 + (0.1 if x > 0 else -0.1) / 2, x + 0.012 + (0.1 if x > 0 else -0.1) / 2, 1.55, 1.6, z - 0.08, z - 0.05, 1, 'hrom')   # дръжката
    b.box(-1.05, 1.05, 0.42, 0.56, z + 0.04, z + 0.14, 1, 'cherno')   # защитната греда
def wheel(name, x, z, r, wd, rim, mats, n=14, rk=None):   # v4: истинска 3D джанта — ръб, тъмна задна плоча, спици/лъчи по модел, главина
    b = B(); so = 1 if x > 0 else -1; xo, xi = x + so * wd / 2, x - so * wd / 2; cell = 'dzh_' + rim
    P = lambda xx, rr, k: (xx, r + rr * math.cos(2 * math.pi * k / n), z + rr * math.sin(2 * math.pi * k / n))
    U = lambda rr, k: uvc(cell, 0.5 + 0.5 * rr / r * math.sin(2 * math.pi * k / n), 0.5 + 0.5 * rr / r * math.cos(2 * math.pi * k / n))
    M0, M1 = uvc('dzh_metal', 0, 0), uvc('dzh_metal', 1, 1); MU = [M0, (M1[0], M0[1]), M1, (M0[0], M1[1])]
    out = lambda q, uv: b.f(q if so > 0 else list(reversed(q)), 1, uv if so > 0 else list(reversed(uv)))
    R1 = (rk or (0.6 if rim != 'kamion' else 0.72)) * r   # v11: по-малка джанта, по-висок борд (старо комби)
    for k in range(n):
        k2 = (k + 1) % n
        sh = 0.03 if n >= 12 else 0.0; xo2, xi2 = xo - so * sh, xi + so * sh; PR = [uvc('protektor', 0, 0), uvc('protektor', 1, 0), uvc('protektor', 1, 1), uvc('protektor', 0, 1)]
        out([P(xi2, r, k), P(xi2, r, k2), P(xo2, r, k2), P(xo2, r, k)], PR)   # протекторът
        if sh:   # заобленото рамо (2 скоса) — отвън и отвътре
            for xa, xb_, ra, rb in ((xo2, xo - so * sh * 0.3, r, r - sh * 0.55), (xo - so * sh * 0.3, xo, r - sh * 0.55, r - sh)):
                out([P(xb_, rb, k), P(xb_, rb, k2), P(xa, ra, k2), P(xa, ra, k)], PR)
            out([P(xi2, r, k), P(xi2, r, k2), P(xi, r - sh, k2), P(xi, r - sh, k)], PR)   # отвътре — 1 скос
        rs = r - (0.03 if n >= 12 else 0.0); out(list(reversed([P(xo, rs, k), P(xo, R1, k), P(xo, R1, k2), P(xo, rs, k2)])), list(reversed([U(rs, k), U(R1, k), U(R1, k2), U(rs, k2)])))   # стената (профилът)
        out([P(xo, R1, k2), P(xo - so * 0.06, R1, k2), P(xo - so * 0.06, R1, k), P(xo, R1, k)], MU)   # гледа към оста   # ръбът на джантата (навътре)
    back = [P(xo - so * 0.07, R1, k) for k in range(n)]; T0 = uvc('dzh_tamno', 0.5, 0.5); out(back, [T0] * n)   # тъмната задна плоча
    if n >= 12:   # спирачният диск и апаратът (зад спиците, само LOD0)
        out([P(xo - so * 0.062, 0.5 * r, k) for k in range(0, n, 2)], [uvc('disk_s', 0.5 + 0.45 * math.sin(2 * math.pi * k / n), 0.5 + 0.45 * math.cos(2 * math.pi * k / n)) for k in range(0, n, 2)])
        ca_ = 2.3; yc_, zc_ = r + 0.4 * r * math.cos(ca_), z + 0.4 * r * math.sin(ca_); x1_, x2_ = sorted((xo - so * 0.068, xo - so * 0.04))
        b.box(x1_, x2_, yc_ - 0.05, yc_ + 0.05, zc_ - 0.07, zc_ + 0.07, 1, 'aparat')
    xs = xo - so * 0.03; cy, cz = r, z
    if rim in ('disk', 'kamion'):   # диск с отвори (рисуван) — плоско, малко навътре
        disc = [P(xs - so * 0.005, R1 * 0.98, k) for k in range(n)]; out(disc, [U(R1 * 0.98, k) for k in range(n)])
    else:
        cnt, wdt = (10, 0.022) if rim == 'spici' else (5, 0.06)
        for k in range(cnt):
            a = 2 * math.pi * k / cnt + 0.3; ca, sa = math.cos(a), math.sin(a); px, pz = -sa, ca
            r0, r1 = 0.16 * r, R1 * 0.98; w0, w1 = wdt * (1.4 if rim == '5' else 1), wdt
            q = [(xs, cy + ca * r0 + px * w0, cz + sa * r0 + pz * w0), (xs, cy + ca * r1 + px * w1, cz + sa * r1 + pz * w1), (xs, cy + ca * r1 - px * w1, cz + sa * r1 - pz * w1), (xs, cy + ca * r0 - px * w0, cz + sa * r0 - pz * w0)]
            out(list(reversed(q)), MU)
    hub = [P(xs + so * 0.012, 0.17 * r, k) for k in range(0, n, 2)]; n2 = len(hub); out(hub, [uvc('dzh_metal', 0.5, 0.3)] * n2)   # главината
    inner = [P(xi, r, k) for k in range(n)]; b.f(list(reversed(inner)) if so > 0 else inner, 1, [uvc('cherno', 0.5, 0.5)] * n)
    return b.obj(name, mats)
def build(kind, color, lod=False, stil='mod'):
    bpy.ops.wm.read_factory_settings(use_empty=True)
    SKEY = kind + '_m' if (stil == 'mod' and kind in ('sedan', 'hatch', 'kombi', 'suv', 'pikap')) else kind; sp = SPEC[SKEY]; paint = bpy.data.materials.new('boya'); paint.use_nodes = True; bsdf = paint.node_tree.nodes['Principled BSDF']
    bsdf.inputs['Base Color'].default_value = (*COLORS[color], 1); bsdf.inputs['Roughness'].default_value = 0.32; det = bpy.data.materials.new('detajli'); gl = bpy.data.materials.new('steklo'); sj = bpy.data.materials.new('sjanka'); nm_ = bpy.data.materials.new('nomer'); mats = [paint, det, gl, sj, nm_]; GLM[0] = 1 if (lod or sp.get('coach')) else 2   # v18: автобусът — плътни тъмни стъкла (без прозиране и зигзаг)
    st = sp['st']; STIL[0] = stil; KOLONI_A.clear(); PIL_SEG.clear()
    CABN = [i for i, s_ in enumerate(st) if s_[5]]
    MOD_RING[0] = stil == 'mod' and kind in ('sedan', 'hatch', 'kombi', 'suv', 'pikap'); R80[0] = stil == '80' and kind in ('sedan', 'hatch', 'kombi', 'suv', 'pikap')
    CABN = [] if MOD_RING[0] else CABN
    if MOD_RING[0] and False:   # v18 (вече не): модерното купе — от сеченията на 80-те
        axf, axr = sp['ax']; rr_ = sp['r']; ns = []; zmx, zmn = max(s_[0] for s_ in st), min(s_[0] for s_ in st)
        for z_, hw_, y0_, yb_, yr_, c_ in st:
            rise = 0.025 + 0.045 * (zmx - z_) / (zmx - zmn)   # клин: талията се вдига към задницата
            if z_ > axf + rr_: z_ = axf + rr_ + (z_ - axf - rr_) * 0.8   # по-къси надвеси
            elif z_ < axr - rr_: z_ = axr - rr_ + (z_ - axr + rr_) * 0.8
            yb2 = yb_ + rise if c_ else min(yb_ + rise, max(yr_ - 0.012, yb_))   # по-висока талия (клин)
            yr2 = max(yr_ - 0.035, yb2 + 0.3) if c_ else max(yr_, yb2 + 0.012)   # по-нисък покрив
            ns.append((z_, hw_, y0_, yb2, yr2, c_))
        st = ns; CABM = [i for i, s_ in enumerate(st) if s_[5]]
        if CABM and kind != 'pikap':
            i_ = max(CABM, key=lambda i: st[i][0]); z_ = max(st[i_][0] - 0.15, st[i_ - 1][0] + 0.06) if i_ > 0 else st[i_][0]; st = [((z_,) + s_[1:4] + (s_[4] - 0.02, s_[5])) if i == i_ else s_ for i, s_ in enumerate(st)]   # предното стъкло — по-легнало
            j_ = min(CABM, key=lambda i: st[i][0])
            if True: st = [(s_[:4] + (s_[4] - (0.07 if kind == 'hatch' else 0.04), s_[5])) if i == j_ else s_ for i, s_ in enumerate(st)]   # хечбек/комби/SUV — покривът пада назад
        CABN = []
    if stil == 'mod' and kind in ('sedan', 'hatch', 'kombi', 'suv') and CABN:   # v17: по-наклонено предно стъкло — горният ръб (предната станция на купето) 14 см назад
        i_ = max(CABN, key=lambda i: st[i][0]); z_ = max(st[i_][0] - 0.14, st[i_ - 1][0] + 0.06) if i_ > 0 else st[i_][0]; st = [((z_,) + tuple(s_[1:])) if i == i_ else s_ for i, s_ in enumerate(st)]
    if sp.get('coach') and not lod:   # v18: автобусът — сечения през ~1,2 м в дългата среда (изглаждането огъваше колонките на прозорците в зигзаг)
        ss = sorted(st, key=lambda s_: s_[0]); add = []
        for a_, b_ in zip(ss, ss[1:]):
            n_ = int((b_[0] - a_[0]) / 1.2)
            for i_ in range(1, n_ + 1): t_ = i_ / (n_ + 1); add.append(tuple(a_[j] + (b_[j] - a_[j]) * t_ for j in range(5)) + (a_[5],))
        st = sorted(st + add, key=lambda s_: s_[0])
    if sp['doors'] == 4 and not sp.get('van') and not (sp.get('truck') or sp.get('coach')) and not lod:   # v17: B-колоната (и задната при комбито/SUV) — две сечения ±3,5 см, лентата между тях в прозорците е боя (рамката на вратите)
        cabz = [s_[0] for s_ in st if s_[5]]
        zps = [min((s_[0] for s_ in sp['st'] if not s_[5] and s_[0] > max(s2[0] for s2 in sp['st'] if s2[5])), default=0) - 1.15] + ([min(cabz) + 0.35] if kind in ('kombi', 'suv') and not MOD_RING[0] else [])
        for zp in zps:
            for zz in (zp - 0.035, zp + 0.035):
                ss = sorted(st, key=lambda s_: s_[0]); a_ = max((s_ for s_ in ss if s_[0] < zz), key=lambda s_: s_[0]); b_ = min((s_ for s_ in ss if s_[0] > zz), key=lambda s_: s_[0]); t_ = (zz - a_[0]) / (b_[0] - a_[0])
                st = sorted(st + [(zz,) + tuple(a_[j] + (b_[j] - a_[j]) * t_ for j in range(1, 5)) + (1,)], key=lambda s_: s_[0])
            PIL_SEG.add((round(zp - 0.035, 4), round(zp + 0.035, 4)))   # (80-те: колоната е от двете сечения ±3,5 см)
    if lod: st = [s for i, s in enumerate(st) if i in (0, len(st) - 1) or s[5] != st[i - 1][5] or (i + 1 < len(st) and s[5] != st[i + 1][5])]
    CAR = not (sp.get('truck') or sp.get('coach'))
    if CAR:   # v5: бронята — в тялото: дъното на крайните станции слиза до ~0,65 r (без висящи плочи)
        yl = sp['r'] * 0.65; st = [(s_[0], s_[1], min(s_[2], yl) if all(abs(s_[0] - a_) > sp['r'] + 0.12 for a_ in sp['ax']) else s_[2], *s_[3:]) for s_ in st]
    objs = []; b = B(); b2 = B(); SNAP[0] = B() if (not lod and CAR) else None; CAR_ST[0] = not sp.get('coach'); build_body(b, SKEY, sp, st, (0, 1))   # v17: A-колоните в боята — и при буса и камиона
    zf, zb = st[-1][0] + (0.0 if lod else 0.01), st[0][0] - (0.0 if lod else 0.01); hwf, hwb = st[-1][1] * (1 if lod else 0.93), st[0][1] * (1 if lod else 0.93); y0f, ybf = st[-1][2], st[-1][3]; y0b, ybb = st[0][2], st[0][3]
    if sp.get('truck'):   # фургонът
        b2.box(-1.15, 1.15, 0.72, 3.3, -3.8, 1.42, 1, 'furgon'); fo(b2, [(-1.14, 0.73, 1.423), (1.14, 0.73, 1.423), (1.14, 3.29, 1.423), (-1.14, 3.29, 1.423)], 0, [uvc('kar_gore', 0.5, 0.5)] * 4, (0, 0, 1));   # v17: предната стена на фургона — в боята, без надпис (вижда се през кабината) b2.box(-1.0, 1.0, 0.5, 0.75, -3.6, 1.4, 1, 'cherno')
        zb, hwb, y0b, ybb = -3.8, 1.15, 0.72, 1.6
    if not lod:
        if not CAR: b2.box(-hwf * 0.96, hwf * 0.96, y0f - 0.02, y0f + 0.2, zf - 0.02, zf + 0.09, 1, 'branik'); b2.box(-hwb * 0.96, hwb * 0.96, y0b - 0.02, y0b + 0.2, zb - 0.09, zb + 0.02, 1, 'branik')   # бронята (камион/автобус)
        if sp.get('truck'): furgon_zad(b2)
        if CAR: front_rear(b2, kind, sp, st, objs, mats)
        if not sp.get('coach') and not sp.get('truck'):   # огледалата — при основата на предното стъкло
            hz_ = min((s for s in st if not s[5] and s[0] > max(s2[0] for s2 in st if s2[5])), key=lambda s: s[0], default=None)
            zm = (hz_[0] - 0.17) if hz_ else max(s[0] for s in st if s[5]); ym = (hz_[3] + 0.03) if hz_ else next(s[3] for s in st if s[5]) + 0.05; wb = hw_at(st, zm) * 0.985
            for sx in (1, -1):   # v17 (2.12): кутийка в цвета на колата на основа (триъгълник) върху вратата, стъкло отзад — без висящата сфера и без черния триъгълник
                X = lambda v: sx * v; KG2 = [uvc('kar_gore', 0.5, 0.5)] * 4
                S0, S1 = sorted((X(wb - 0.02), X(wb + 0.07)))
                for q_, w_ in (([(X(wb - 0.02), ym - 0.02, zm + 0.07), (X(wb + 0.07), ym + 0.02, zm + 0.03), (X(wb + 0.07), ym + 0.09, zm + 0.03), (X(wb - 0.02), ym + 0.11, zm + 0.07)], (0, 0, 1)),
                               ([(X(wb - 0.02), ym - 0.02, zm - 0.05), (X(wb + 0.07), ym + 0.02, zm - 0.01), (X(wb + 0.07), ym + 0.09, zm - 0.01), (X(wb - 0.02), ym + 0.11, zm - 0.05)], (0, 0, -1)),
                               ([(X(wb - 0.02), ym + 0.11, zm - 0.05), (X(wb + 0.07), ym + 0.09, zm - 0.01), (X(wb + 0.07), ym + 0.09, zm + 0.03), (X(wb - 0.02), ym + 0.11, zm + 0.07)], (0, 1, 0)),
                               ([(X(wb - 0.02), ym - 0.02, zm - 0.05), (X(wb + 0.07), ym + 0.02, zm - 0.01), (X(wb + 0.07), ym + 0.02, zm + 0.03), (X(wb - 0.02), ym - 0.02, zm + 0.07)], (0, -1, 0))): fo(b2, q_, 0, KG2, w_)   # основата — триъгълна плочка, излиза от вратата
                hx0, hx1, hy0, hy1, hz0, hz1 = wb + 0.05, wb + 0.17, ym + 0.01, ym + 0.095, zm - 0.03, zm + 0.035
                for q_, w_ in (([(X(hx0), hy0, hz1), (X(hx1), hy0 + 0.01, hz1 - 0.02), (X(hx1), hy1 - 0.01, hz1 - 0.02), (X(hx0), hy1, hz1)], (0, 0, 1)), ([(X(hx0), hy1, hz0), (X(hx1), hy1 - 0.01, hz0), (X(hx1), hy1 - 0.01, hz1 - 0.02), (X(hx0), hy1, hz1)], (0, 1, 0)),
                               ([(X(hx0), hy0, hz0), (X(hx1), hy0 + 0.01, hz0), (X(hx1), hy0 + 0.01, hz1 - 0.02), (X(hx0), hy0, hz1)], (0, -1, 0)), ([(X(hx1), hy0 + 0.01, hz0), (X(hx1), hy1 - 0.01, hz0), (X(hx1), hy1 - 0.01, hz1 - 0.02), (X(hx1), hy0 + 0.01, hz1 - 0.02)], (sx, 0, 0))): fo(b2, q_, 0, KG2, w_)   # корпусът — кутийка, скосена напред и навън
                fo(b2, [(X(hx0 + 0.008), hy0 + 0.01, hz0 - 0.001), (X(hx1 - 0.006), hy0 + 0.016, hz0 - 0.001), (X(hx1 - 0.006), hy1 - 0.016, hz0 - 0.001), (X(hx0 + 0.008), hy1 - 0.01, hz0 - 0.001)], 1, [uvc('ogledalo', 0.1, 0.1), uvc('ogledalo', 0.9, 0.1), uvc('ogledalo', 0.9, 0.9), uvc('ogledalo', 0.1, 0.9)], (0, 0, -1))   # стъклото — отзад
                fo(b2, [(X(hx0), hy0, hz0), (X(hx1), hy0 + 0.01, hz0), (X(hx1), hy1 - 0.01, hz0), (X(hx0), hy1, hz0)], 0, KG2, (0, 0, -1))   # гърбът на корпуса (рамка около стъклото)
    if not lod and (sp.get('truck') or sp.get('coach')):   # v17: огледала на рамо (камион, автобус): рамо от вратата, висока тъмна кутия, стъкло отзад
        cz_ = max(s_[0] for s_ in st if s_[5]) - (0.25 if sp.get('truck') else 0.35); hw_ = hw_at(st, cz_); s_ = min(st, key=lambda q: abs(q[0] - cz_)); yy_ = s_[3] + (0.45 if sp.get('truck') else 0.9)
        for sx in (1, -1):
            X = lambda v: sx * v; a0, a1 = sorted((X(hw_ - 0.02), X(hw_ + 0.26))); b2.box(a0, a1, yy_ + 0.12, yy_ + 0.16, cz_ - 0.02, cz_ + 0.02, 1, 'cherno')   # рамото
            h0, h1 = sorted((X(hw_ + 0.22), X(hw_ + 0.32))); b2.box(h0, h1, yy_ - 0.06, yy_ + 0.3, cz_ - 0.03, cz_ + 0.04, 1, 'cherno')   # кутията
            fo(b2, [(X(hw_ + 0.23), yy_ - 0.05, cz_ - 0.031), (X(hw_ + 0.31), yy_ - 0.05, cz_ - 0.031), (X(hw_ + 0.31), yy_ + 0.29, cz_ - 0.031), (X(hw_ + 0.23), yy_ + 0.29, cz_ - 0.031)], 1, [uvc('ogledalo', 0.1, 0.1), uvc('ogledalo', 0.9, 0.1), uvc('ogledalo', 0.9, 0.9), uvc('ogledalo', 0.1, 0.9)], (0, 0, -1))
    if not lod and sp.get('coach'):   # v19: надписът IMPERIA EXPRESS — от двете страни, четим (не огледален)
        for sx in (1, -1):
            xx = sx * (hw_at(st, -0.6) + 0.004); z0_, z1_ = (1.4, -2.6) if sx > 0 else (-2.6, 1.4)
            fo(b2, [(xx, 0.62, z0_), (xx, 0.62, z1_), (xx, 0.95, z1_), (xx, 0.95, z0_)], 1, [uvc('napis_av', 0, 0), uvc('napis_av', 1, 0), uvc('napis_av', 1, 1), uvc('napis_av', 0, 1)], (sx, 0, 0))
    if not lod:   # чистачки и антена
        hs_ = min((s for s in st if not s[5] and s[0] > max(s2[0] for s2 in st if s2[5])), key=lambda s: s[0], default=None); zw = (hs_[0] - 0.06) if hs_ else max(s[0] for s in st if s[5]); yw = (hs_[3] + 0.04) if hs_ else next(s[3] for s in st if s[5]) + 0.06; ww = next(s[1] for s in st if s[5])
        for sx in (-0.35, 0.25): b2.box(sx * ww - 0.28, sx * ww + 0.28, yw, yw + 0.025, zw + 0.02, zw + 0.06, 1, 'cherno')
        if not sp.get('coach') and not sp.get('truck'): yr = max(s[4] for s in st); zr = min(s[0] for s in st if s[5]) + 0.3; b2.box(-0.01, 0.01, yr, yr + 0.35, zr, zr + 0.02, 1, 'cherno')
    if not lod and CAR: objs.append(part(f'salon_{kind}', mats, lambda bs_: salon(bs_, kind, sp, st)))
    if not lod and CAR and SNAP[0] is not None:   # v17 (2.12, потребителят): колоните — видими, в боята, ~7 см, 1 см над стъклото (прилепени към изгладеното тяло)
        SNp = SNAP[0]; keyp = lambda p: tuple(round(c, 4) for c in T(p)); KGp = [uvc('kar_gore', 0.3, 0.3), uvc('kar_gore', 0.6, 0.3), uvc('kar_gore', 0.6, 0.6), uvc('kar_gore', 0.3, 0.6)]
        def kolona(p0, p1, wdt=0.07, n_=6):   # лента между (y, z) точките p0 → p1 по страната; напречно — скосени ръбове
            dy, dz = p1[0] - p0[0], p1[1] - p0[1]; ln = math.hypot(dy, dz) or 1; ny_, nz_ = -dz / ln, dy / ln; prof = [(-wdt / 2 - 0.012, 0.002), (-wdt / 2, 0.011), (wdt / 2, 0.011), (wdt / 2 + 0.012, 0.002)]
            for sx in (1, -1):
                for i in range(n_):
                    t0, t1 = i / n_, (i + 1) / n_; C = lambda t: (p0[0] + dy * t, p0[1] + dz * t)
                    for (a0, o0), (a1, o1) in zip(prof, prof[1:]):
                        P_ = lambda t, a: (lambda c: (sx * hw_at(st, c[1] + nz_ * a) * 0.9, c[0] + ny_ * a, c[1] + nz_ * a))(C(t))
                        q = [P_(t0, a0), P_(t1, a0), P_(t1, a1), P_(t0, a1)]
                        SNp.fs(q, 0, KGp, (sx, 0, 0), {keyp(q[0]): o0, keyp(q[1]): o0, keyp(q[2]): o1, keyp(q[3]): o1})
        cab_ = [s_ for s_ in st if s_[5]]
        if cab_:
            sa_ = max(cab_, key=lambda s_: s_[0]); sb_ = min((s_ for s_ in st if not s_[5] and s_[0] > sa_[0]), key=lambda s_: s_[0], default=None)
            if sb_ is not None:   # A: по ръба между предното и страничното стъкло (точка 6 на сеченията) — гредата се строи след изглаждането (KOLONI_A)
                rA, rB = ring(sa_), ring(sb_)
                pass   # v17: A-колоната вече е в купето (ring)
            yb_ = lambda z_: min(st, key=lambda s_: abs(s_[0] - z_))
            if sp['doors'] == 4:
                c0_ = min(s_[0] for s_ in cab_); zB = (sb_[0] if sb_ is not None else sa_[0] + 0.12) - 1.15
                for zp in [zB] + ([c0_ + 0.35] if kind in ('kombi', 'suv') else []):
                    pass   # v17: B-колоната вече е в купето (вмъкнатите сечения)   # B (и задната при комбито/SUV): от перваза до покрива
    SN = SNAP[0] if SNAP[0] is not None else B()
    if not lod and CAR and SKEY == 'suv_m':   # v19: модерният SUV — черни пластмасови вежди на калниците (само горната дъга, без да стърчат зад колелото)
        for az in sp['ax']:
            for sx in (1, -1):
                ra_, rb_ = sp['r'] * 1.12, sp['r'] * 1.24; N_ = 10
                for i in range(N_):
                    a0, a1 = math.pi * (0.08 + 0.84 * i / N_), math.pi * (0.08 + 0.84 * (i + 1) / N_)
                    Q = lambda rr, aa, out_: (sx * (hw_at(st, az + rr * math.cos(aa)) + out_), sp['r'] + rr * math.sin(aa), az + rr * math.cos(aa))
                    qa = [Q(ra_, a0, 0.018), Q(ra_, a1, 0.018), Q(rb_, a1, 0.004), Q(rb_, a0, 0.004)]; key = lambda p: tuple(round(c, 4) for c in T(p))
                    SN.fs(qa, 1, [uvc('cherno', 0.5, 0.5)] * 4, (sx, 0.2, 0), {key(qa[0]): 0.016, key(qa[1]): 0.016, key(qa[2]): 0.002, key(qa[3]): 0.002})
                    qb = [Q(ra_, a0, 0.018), Q(ra_, a1, 0.018), Q(ra_ * 0.97, a1, -0.03), Q(ra_ * 0.97, a0, -0.03)]
                    SN.fs(qb, 1, [uvc('cherno', 0.5, 0.5)] * 4, (0, -math.sin((a0 + a1) / 2), -math.cos((a0 + a1) / 2)), {key(qb[0]): 0.016, key(qb[1]): 0.016, key(qb[2]): -0.03, key(qb[3]): -0.03})
    hl_, wl_ = sp['L'] / 2 - 0.02, sp['W'] / 2 + 0.12   # меката сянка под колата (не по-дълга от колата — играта мери дължината по кутията)
    fo(b2, [(-wl_, 0.012, -hl_), (wl_, 0.012, -hl_), (wl_, 0.012, hl_), (-wl_, 0.012, hl_)], 3, [uvc('sjanka', 0, 0), uvc('sjanka', 1, 0), uvc('sjanka', 1, 1), uvc('sjanka', 0, 1)], (0, 1, 0))
    bmesh.ops.remove_doubles(b.bm, verts=b.bm.verts, dist=0.0005)   # тялото — свързано (иначе подразделянето прави петна)
    cl = b.bm.edges.layers.float.get('crease_edge') or b.bm.edges.layers.float.new('crease_edge')
    SH = {tuple(round(c, 4) for c in T((sx_ * ring(s_)[4][0], ring(s_)[4][1], s_[0]))) for s_ in st for sx_ in (1, -1)}
    for e in b.bm.edges:
        ys = [v.co.y for v in e.verts]
        if all(abs(y + st[-1][0]) < 1e-4 for y in ys) or all(abs(y + st[0][0]) < 1e-4 for y in ys): e[cl] = 0.75   # ръбът на предницата/задницата
        elif all(tuple(round(c, 4) for c in v.co) in SH for v in e.verts): e[cl] = 0.55   # раменната линия (капак/калник)
    body = b.obj(f'kola_{kind}', mats); objs.append(b2.obj(f'kola_{kind}_dop', mats))
    if not lod:   # гладко: подразделяне ×1 (Catmull-Clark) и гладко осветяване с остри ръбове над 38°
        md = body.modifiers.new('sub', 'SUBSURF'); md.levels = 1; md.render_levels = 1; md.uv_smooth = 'PRESERVE_BOUNDARIES'
        for p in body.data.polygons: p.use_smooth = True
        try: body.data.set_sharp_from_angle(angle=math.radians(55 if MOD_RING[0] else 28 if R80[0] else 38))   # v18: модерното — по-меко
        except Exception: pass
        wn = body.modifiers.new('wn', 'WEIGHTED_NORMAL'); wn.keep_sharp = True
        bpy.ops.object.select_all(action='DESELECT'); bpy.context.view_layer.objects.active = body; body.select_set(True)   # стъклата — отделна мрежа (същото подразделяне)
        bpy.ops.object.mode_set(mode='EDIT'); bpy.ops.mesh.select_all(action='DESELECT'); body.active_material_index = 2; bpy.ops.object.material_slot_select()
        if any(p_.material_index == 2 for p_ in body.data.polygons): bpy.ops.mesh.separate(type='SELECTED')
        else: print('KOLDBG без стъкла', kind)
        bpy.ops.object.mode_set(mode='OBJECT')
        for o in bpy.context.selected_objects:
            if o is not body: o.name = f'staklo_{kind}'; objs.append(o)
        bpy.ops.object.select_all(action='DESELECT')
        if SNAP[0] is not None and len(SNAP[0].bm.faces):   # прилепване към изгладеното тяло
            from mathutils.bvhtree import BVHTree
            dg = bpy.context.evaluated_depsgraph_get(); bvh = BVHTree.FromObject(body.evaluated_get(dg), dg); sb = SNAP[0]; hl = sp['L'] / 2
            for v in sb.bm.verts:
                c = Vector((0, max(-hl + 0.9, min(hl - 0.9, v.co.y)), v.co.z)); dv = (v.co - c); dv = dv.normalized() if dv.length > 1e-6 else Vector((1, 0, 0))
                hit = bvh.ray_cast(c + dv * 6, -dv, 12)
                if hit[0] is not None: v.co = hit[0] + dv * v[sb.off]
            KGa = [uvc('kar_gore', 0.3, 0.3), uvc('kar_gore', 0.6, 0.3), uvc('kar_gore', 0.6, 0.6), uvc('kar_gore', 0.3, 0.6)]; G_ = lambda v: (v.x, v.z, -v.y)   # обратно в мерките на тялото
            import numpy as np
            def LENTA(pts_, sx, wdt, trng, NS):   # гладка лента в боята по точките (крива 2-ра степен), продължена в краищата; почти отвесни тънки стени (без светли ивици)
                cum = [0.0]
                for a_, b_ in zip(pts_, pts_[1:]): cum.append(cum[-1] + (b_ - a_).length)
                tt = np.array(cum) / max(1e-6, cum[-1]); P = np.array([tuple(p_) for p_ in pts_]); cf = [np.polyfit(tt, P[:, j], 2) for j in range(3)]
                L_ = []
                for i in range(NS + 1):
                    t = trng[0] + (trng[1] - trng[0]) * i / NS; q = Vector(tuple(float(np.polyval(cf[j], t)) for j in range(3))); loc, nr, _, _ = bvhG.find_nearest(q)
                    if loc is None: continue
                    L_.append([q, nr])
                if len(L_) < 2: return
                nav = sum((n_ for _, n_ in L_), Vector()); nav = nav.normalized()
                if sx and nav.dot(Vector((sx, 0, 0.6))) < 0: nav = -nav
                if not sx and nav.z < 0: nav = -nav
                if os.environ.get('KOL_DBG'): print('KOLDBG lenta', sx, [tuple(round(c, 3) for c in l[0]) for l in L_][:3], '…')
                def sec(k):
                    loc = L_[k][0]; d_ = (L_[min(k + 1, len(L_) - 1)][0] - L_[max(k - 1, 0)][0]).normalized(); a_ = d_.cross(nav).normalized()
                    if sx: loc = loc + (a_ if a_.x * sx < 0 else -a_) * 0.02   # 2 см към предното стъкло — покрива назъбения тъмен ръб
                    return [loc - a_ * (wdt / 2 + 0.004) + nav * 0.003, loc - a_ * (wdt / 2) + nav * 0.012, loc + a_ * (wdt / 2) + nav * 0.012, loc + a_ * (wdt / 2 + 0.004) + nav * 0.003]
                for i in range(len(L_) - 1):
                    S0, S1 = sec(i), sec(i + 1)
                    for j in range(3): fo(sb, [G_(S0[j]), G_(S1[j]), G_(S1[j + 1]), G_(S0[j + 1])], 0, KGa, G_(nav + ((S0[j] + S0[j + 1]) * 0.5 - L_[i][0]) * 8))
            if KOLONI_A:   # v17: A-колоната — по истинския наклонен ръб между предното стъкло и страничното парче в ИЗГЛАДЕНАТА мрежа (по клетките на текстурите на двете стени)
                glo = next((o for o in objs if o.name.startswith('staklo_')), None); gle = glo.evaluated_get(dg); me_ = gle.to_mesh(); uvl = me_.uv_layers.active.data; bvhG = BVHTree.FromObject(gle, dg)   # стъклата — отделен обект (същото изглаждане)
                def inrect(c, u, v): a_, b_ = uvc(c, 0, 0), uvc(c, 1, 1); return min(a_[0], b_[0]) - 1e-4 <= u <= max(a_[0], b_[0]) + 1e-4 and min(a_[1], b_[1]) - 1e-4 <= v <= max(a_[1], b_[1]) + 1e-4
                cls = {}
                for pl in me_.polygons:
                    u = sum(uvl[li].uv[0] for li in pl.loop_indices) / pl.loop_total; v = sum(uvl[li].uv[1] for li in pl.loop_indices) / pl.loop_total
                    cls[pl.index] = 'W' if inrect('vetrobran', u, v) else 'P' if inrect('prozorci_' + kind, u, v) else None
                ef = {}
                for pl in me_.polygons:
                    for ek in pl.edge_keys: ef.setdefault(ek, []).append(pl.index)
                zA_, zB_ = KOLONI_A[0][1][2], KOLONI_A[0][2][2]
                if os.environ.get('KOL_DBG'): from collections import Counter; print('KOLDBG cls', Counter(cls.values()), len(me_.polygons), glo.name, zA_, zB_)
                for sx, A0, A1 in KOLONI_A:
                    pts_ = []
                    for ek, fl in ef.items():
                        if len(fl) == 2 and {cls[fl[0]], cls[fl[1]]} == {'W', 'P'}:
                            for vi in ek:
                                co = me_.vertices[vi].co.copy()
                                if co.x * sx > 0 and zA_ - 0.15 <= -co.y <= zB_ + 0.15: pts_.append(co)
                    if len(pts_) < 2: continue
                    pts_ = sorted({tuple(round(c, 5) for c in p_): p_ for p_ in pts_}.values(), key=lambda p_: -p_.y)   # от покрива (отзад) към капака (отпред)
                    LENTA(pts_, sx, 0.10, (-0.015, 1.04), 12)
                top_ = []   # горният ръб на предното стъкло (към покрива): ръбовете на стъклото с една стена, най-горе
                zmax = max((me_.vertices[vi].co.z for ek, fl in ef.items() if len(fl) == 1 and cls[fl[0]] == 'W' for vi in ek), default=None)
                if zmax is not None:
                    for ek, fl in ef.items():
                        if len(fl) == 1 and cls[fl[0]] == 'W':
                            for vi in ek:
                                co = me_.vertices[vi].co.copy()
                                if co.z > zmax - 0.06: top_.append(co)
                    if len(top_) >= 3: LENTA(sorted({tuple(round(c, 5) for c in p_): p_ for p_ in top_}.values(), key=lambda p_: p_.x), 0, 0.05, (-0.02, 1.02), 14)
                gle.to_mesh_clear()
            so_ = sb.obj(f'kola_{kind}_obl', mats); bpy.ops.object.select_all(action='DESELECT'); objs[0].select_set(True); so_.select_set(True); bpy.context.view_layer.objects.active = objs[0]; bpy.ops.object.join(); bpy.ops.object.select_all(action='DESELECT')
        SNAP[0] = None
        dop = objs[0]; bv = dop.modifiers.new('bv', 'BEVEL'); bv.width = 0.005; bv.segments = 2; bv.limit_method = 'ANGLE'; bv.angle_limit = math.radians(50); bv.harden_normals = False
        for p in dop.data.polygons: p.use_smooth = True
        try: dop.data.set_sharp_from_angle(angle=math.radians(40))
        except Exception: pass
    objs.append(body)
    if not lod:
        yh = y0f + (ybf - y0f) * (0.62 if not (sp.get('truck') or sp.get('coach')) else 0.35); yt = (ybb - 0.15) if not sp.get('truck') else y0b + (ybb - y0b) * 0.7   # v4: стоповете — горе, под ръба на багажника
        if False:
            gy = y0f + (ybf - y0f) * 0.4; objs.append(part('resetka', mats, lambda b: b.box(-hwf * 0.42, hwf * 0.42, gy, gy + 0.15, zf - 0.02, zf + 0.022, 1, 'resetka')))
            objs.append(part('nomer_F', mats, lambda b: b.box(-0.26, 0.26, y0f + 0.06, y0f + 0.17, zf + 0.09, zf + 0.105, 1, 'nomer')))
            objs.append(part('nomer_R', mats, lambda b: b.box(-0.26, 0.26, y0b + 0.24, y0b + 0.35, zb - 0.015, zb + 0.005, 1, 'nomer')))
        for sd, sx in ((('L', -1), ('R', 1)) if not CAR else ()):
            objs.append(part(f'lamp_head_{sd}', mats, lambda b, sx=sx: b.box(sx * hwf * 0.6 - 0.17, sx * hwf * 0.6 + 0.17, yh - 0.06, yh + 0.07, zf - 0.03, zf + 0.025, 1, 'far')))
            objs.append(part(f'lamp_tail_{sd}', mats, lambda b, sx=sx: (b.box(sx * hwb * 0.72 - 0.15, sx * hwb * 0.72 + 0.15, yt - 0.07, yt + 0.07, zb - 0.025, zb + 0.03, 1, 'stop'), b.box(min(sx * hwb * 0.86, sx * (hwb * 0.86 + 0.06)), max(sx * hwb * 0.86, sx * (hwb * 0.86 + 0.06)), yt - 0.06, yt + 0.06, zb + 0.03, zb + 0.18, 1, 'stop'))))   # увива ъгъла
            objs.append(part(f'migach_F{sd}', mats, lambda b, sx=sx: b.box(sx * hwf * 0.88 - 0.05, sx * hwf * 0.88 + 0.05, yh - 0.04, yh + 0.03, zf - 0.03, zf + 0.022, 1, 'migach')))
            objs.append(part(f'migach_R{sd}', mats, lambda b, sx=sx: b.box(sx * hwb * 0.88 - 0.04, sx * hwb * 0.88 + 0.04, yt - 0.04, yt + 0.03, zb - 0.022, zb + 0.03, 1, 'migach')))
            zs = sp['ax'][0] + sp['r'] * 1.6; hs = next((s[1] for s in sorted(st, key=lambda s: abs(s[0] - zs))), hwf)
            objs.append(part(f'migach_S{sd}', mats, lambda b, sx=sx, zs=zs, hs=hs: b.box(min(sx * hs, sx * (hs + 0.02)), max(sx * hs, sx * (hs + 0.02)), ybf - 0.2, ybf - 0.15, zs - 0.06, zs + 0.06, 1, 'migach')))
    r = sp['r']; wd = 0.22 if sp['L'] < 6.5 else 0.32; xw = sp['W'] / 2 - wd / 2 + (0.01 if (sp.get('truck') or sp.get('coach')) else -0.014); n = 6 if lod else 16   # v11: колите — 2,4 см навътре в арките
    axes = [('F', sp['ax'][0]), ('R', sp['ax'][1])] + ([('M', sp['ax'][1] - 1.35)] if sp['L'] > 8 else [])
    for a, z in axes:
        for sd, sx in (('L', -1), ('R', 1)): objs.append(wheel(f'wheel_{a}{sd}', sx * xw, z, r, wd, ('spici' if stil == 'mod' and kind in ('sedan', 'hatch', 'kombi', 'suv', 'pikap') else sp['rim']), mats, n, rk=(0.72 if MOD_RING[0] else None)))   # v18: модерните — по-големи колела, по-тънки гуми
    dg = bpy.context.evaluated_depsgraph_get(); TT = lambda o: sum(len(p.vertices) - 2 for p in o.evaluated_get(dg).data.polygons)
    tris = sum(TT(o) for o in objs); wt = sum(TT(o) for o in objs if o.name.startswith('wheel_'))
    for o in objs: o.select_set(True)
    fn = os.path.join(OUT, f'np_kola19_{kind}_{color}' + (f'_{stil}' if kind in STILOVE else '') + ('_lod1' if lod else '') + '.glb')
    bpy.ops.export_scene.gltf(filepath=fn, export_format='GLB', use_selection=True, export_yup=True, export_apply=True, export_materials='EXPORT', export_image_format='NONE')
    return [tris - wt, wt]
ONLY = os.environ.get('KOLI_SAMO'); STILOVE = ('sedan', 'hatch', 'kombi', 'suv', 'pikap')   # v17: двата стила (бусът, камионът и автобусът — един)
info = {f'{k}_{c}_{s_}': dict(lod0=build(k, c, False, s_), lod1=build(k, c, True, s_)) for k, c in PLAN for s_ in (('80', 'mod') if k in STILOVE else ('mod',)) if not ONLY or f'{k}_{c}' in ONLY.split(',')}
json.dump(info, open(os.path.join(OUT, 'koli19.json'), 'w'), indent=0); print('OK', {k: v['lod0'] + v['lod1'] for k, v in info.items()})
