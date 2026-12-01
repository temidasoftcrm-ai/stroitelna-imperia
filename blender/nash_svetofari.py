# Наш генератор: 10 вида светофари (+ пешеходни) за „Строителна империя“ — по ~/Documents/Games/shared/3D_STANDART.md, атлас nash_atlas_ulica.py.
# Осите — като в streetreal.js: стълбът в (0, 0) на бордюра, конзолата към +Z над платното, лещите гледат към +X; мерки ÷ 1,4 (играта ×1,4).
# Всеки вид пише в svetofari.json позициите на трите светещи лещи (червена, жълта, зелена) — играта слага там светлините на фазите.
# Допълнителните глави (портал, двоен, стрелка, таймер, трамваен, мигаща) — тъмни лещи от атласа (нощем таймерът/стрелката светят от нощната карта).
#   blender -b --python nash_svetofari.py -- <atlas.json> <изход.glb> <svetofari.json>
import bpy, sys, json, math, os
argv = sys.argv[sys.argv.index('--') + 1:]
A = json.load(open(argv[0])); OUT, OUTJ = argv[1], argv[2]
bpy.ops.wm.read_factory_settings(use_empty=True)
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import ulica_geo; ulica_geo.setup(A); from ulica_geo import L, uvr

def fbox(b, x0, x1, y0, y1, z0, z1, side='boya_cheren', front=None, back=None):   # кутия с лице към +X (front) и гръб към −X (back)
    P = lambda i, j, k: ((x0, x1)[i], (y0, y1)[j], (z0, z1)[k])
    def q(pts, cell):
        U0, U1, V0, V1 = uvr(cell); b.face(pts, [(U0, V0), (U1, V0), (U1, V1), (U0, V1)])
    q([P(1, 0, 1), P(1, 0, 0), P(1, 1, 0), P(1, 1, 1)], front or side)     # +X: гледано отвън, „надясно“ е −z
    q([P(0, 0, 0), P(0, 0, 1), P(0, 1, 1), P(0, 1, 0)], back or side)      # −X
    q([P(0, 0, 1), P(1, 0, 1), P(1, 1, 1), P(0, 1, 1)], side); q([P(1, 0, 0), P(0, 0, 0), P(0, 1, 0), P(1, 1, 0)], side)
    q([P(0, 1, 1), P(1, 1, 1), P(1, 1, 0), P(0, 1, 0)], side); q([P(0, 0, 0), P(1, 0, 0), P(1, 0, 1), P(0, 0, 1)], side)
def glava_h(b, z0, z1, y0=2.98, y1=3.47, back=True):   # хоризонтална глава (лещите по z): лицето → +X на x = 0,28
    fbox(b, 0.06, 0.28, y0, y1, z0, z1, 'tl_kutia', 'tl_lice_h', 'tl_gryb' if back else None)
    for zc in [z0 + (z1 - z0) * (k + 0.5) / 3 for k in range(3)]: b.box(0.28, 0.4, y1 - 0.04, y1 - 0.01, zc - 0.22, zc + 0.22, 'tl_kutia')   # козирките
def glava_v(b, x, y0, z, h=1.35, cell='tl_lice_v', w=0.42):   # вертикална глава (лещите по y), лице → +X
    fbox(b, x - 0.2, x, y0, y0 + h, z - w / 2, z + w / 2, 'tl_kutia', cell, 'tl_gryb')
    for k in range(3): yc = y0 + h * (k + 0.5) / 3; b.box(x, x + 0.12, yc + 0.17, yc + 0.2, z - 0.18, z + 0.18, 'tl_kutia')
def stalb(b, H=3.9, paint='antracit'):
    b.cyl(0, 0, 0, 0.11, 0.09, 0.3, 8, 'osnova_antracit'); b.tube([(0, 0.3, 0), (0, 1.2, 0), (0, H, 0)], [0.07, 0.068, 0.058], 8, 'boya_' + paint, cells=['kapak_antracit', 'boya_' + paint])
def konzola(b, L_=3.85, y=3.62, paint='antracit'):
    b.tube([(0, y, 0), (0, y, L_)], [0.045, 0.035], 6, 'boya_' + paint); b.tube([(0, y - 0.55, 0), (0, y - 0.02, 0.9)], [0.025] * 2, 4, 'boya_' + paint)
    b.box(-0.01, 0.03, 3.47, y, 1.6, 1.7, 'boya_' + paint); b.box(-0.01, 0.03, 3.47, y, 3.3, 3.4, 'boya_' + paint)
LENS_H = [[0.29, 3.225, 3.2], [0.29, 3.225, 2.5], [0.29, 3.225, 1.8]]   # стандартните (като стария модел)
TL = []
def add(name, lens, fn, ped=False):
    b = L(); fn(b); o = b.obj('tl_' + name); TL.append(dict(name=o.name, lens=lens, tris=sum(len(p.vertices) - 2 for p in o.data.polygons)))
def ped_model(name, buton=None):
    b = L(); b.cyl(0, 0, 0, 0.06, 0.05, 2.0, 6, 'boya_antracit')
    fbox(b, -0.04, 0.25, 1.9, 2.82, -0.17, 0.17, 'tl_kutia', 'tl_peshe', 'tl_gryb')
    if buton: fbox(b, -0.06, 0.08, 0.95, 1.25, -0.08, 0.08, 'tl_kutia', buton)
    o = b.obj('Pedestrian_' + name); TL.append(dict(name=o.name, ped=True, tris=sum(len(p.vertices) - 2 for p in o.data.polygons)))
# 1) конзола, хоризонтална глава (стандарт)
add('konzola', LENS_H, lambda b: (stalb(b), konzola(b), glava_h(b, 1.38, 3.62)))
# 2) конзола с висяща вертикална глава
LV = [[0.29, 3.2, 3.4], [0.29, 2.75, 3.4], [0.29, 2.3, 3.4]]
add('konzola_vis', LV, lambda b: (stalb(b), konzola(b, 3.7), b.box(-0.02, 0.02, 3.42, 3.62, 3.35, 3.45, 'boya_antracit'), glava_v(b, 0.29, 2.08, 3.4, 1.35)))
# 3) на стълба (глава до стълба, към платното)
LP = [[0.29, 3.05, 0.35], [0.29, 2.6, 0.35], [0.29, 2.15, 0.35]]
add('stalb', LP, lambda b: (stalb(b, 3.4), b.box(-0.05, 0.05, 2.7, 2.8, 0.05, 0.25, 'boya_antracit'), glava_v(b, 0.29, 1.93, 0.35, 1.35)))
# 4) двоен: на стълба + на конзолата (светят горните)
add('dvoen', LENS_H, lambda b: (stalb(b), konzola(b), glava_h(b, 1.38, 3.62), glava_v(b, 0.29, 1.5, 0.35, 1.2)))
# 5) портален над няколко ленти: две колони + греда, 3 глави (свети първата)
def portal(b):
    stalb(b, 4.1); b.cyl(0, 0, 9.4, 0.11, 0.09, 0.3, 8, 'osnova_antracit'); b.tube([(0, 0.3, 9.4), (0, 4.1, 9.4)], [0.07, 0.058], 8, 'boya_antracit')
    b.box(-0.08, 0.08, 3.6, 3.9, -0.1, 9.5, 'reshetka'); [glava_h(b, z0, z0 + 2.24) for z0 in (1.38, 4.2, 6.9)]
add('portal', LENS_H, portal)
# 6) с таймер (отброяване) до главата
add('taimer', LENS_H, lambda b: (stalb(b), konzola(b), glava_h(b, 1.38, 3.62), fbox(b, 0.06, 0.28, 3.0, 3.45, 0.75, 1.25, 'tl_kutia', 'tl_taimer')))
# 7) с допълнителна стрелка (секция под главата)
add('strelka', LENS_H, lambda b: (stalb(b), konzola(b), glava_h(b, 1.38, 3.62), fbox(b, 0.06, 0.28, 2.5, 2.96, 1.38, 1.9, 'tl_kutia', 'tl_strelka')))
# 8) с жълта мигаща (отделна леща на стълба)
add('migasht', LENS_H, lambda b: (stalb(b), konzola(b), glava_h(b, 1.38, 3.62), fbox(b, 0.08, 0.3, 2.2, 2.66, 0.12, 0.58, 'tl_kutia', 'tl_migasht', 'tl_gryb')))
# 9) трамваен сигнал (бели черти) до главата
add('tramvai', LENS_H, lambda b: (stalb(b), konzola(b, 4.3), glava_h(b, 1.38, 3.62), glava_v(b, 0.29, 2.0, 4.05, 1.35, 'tl_tramvai')))
# 10) извита конзола (модерна), хоризонтална глава
add('kriva', LENS_H, lambda b: (stalb(b, 3.5, 'pocink'), b.tube([(0, 3.2, 0), (0, 3.6, 0.6), (0, 3.65, 1.6), (0, 3.62, 3.85)], [0.05, 0.045, 0.04, 0.035], 6, 'boya_pocink'), b.box(-0.01, 0.03, 3.47, 3.62, 1.6, 1.7, 'boya_pocink'), b.box(-0.01, 0.03, 3.47, 3.62, 3.3, 3.4, 'boya_pocink'), glava_h(b, 1.38, 3.62)))
ped_model('obiknoven'); ped_model('buton', 'tl_buton'); ped_model('buton_us', 'tl_buton_us')
for o in bpy.context.scene.objects: o.select_set(True)
bpy.ops.export_scene.gltf(filepath=OUT, export_format='GLB', export_yup=True, export_apply=True, export_materials='EXPORT', export_image_format='NONE')
json.dump(TL, open(OUTJ, 'w'), ensure_ascii=False, indent=0)
print('OK', [(t['name'], t['tris']) for t in TL])
