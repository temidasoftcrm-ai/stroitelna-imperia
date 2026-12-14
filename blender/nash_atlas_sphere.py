# Атлас за НАШАТА LED сфера „The Orb“ (по Sphere, без имена и лога): равноъгълна LED картина с НАШ рисунък (небе, планета с пръстен, луна, вълни, надпис „THE ORB“),
#   тъмни LED панели, бетон. python3 nash_atlas_sphere.py
from uni_vegas2 import *
A, rnd, K = vegas2('sphere', 2023, (60, 64, 72), .3, (120, 124, 130), dict(led='y', beton='e1', panel='e2', tabela='e3'))
led_kartina(A, 'led', .8)
w, h, d, g, dd, dg, _ = A.cell('beton'); A.shum(d, np.array((200, 200, 196)), 20, 40, 3, 2, .96); A.svetni(d, g, (0, 1), (.4, .3), ((.8, .9, 1),) * 2); A.put('beton', d, g)
stuklo(A, 'panel', (40, 44, 52), 12, 3, (80, 84, 92), .6, ((90, 160, 255), (255, 120, 200), (120, 255, 200)))
tabela(A, 'tabela', [('THE ORB', 'goth', .6, (255, 255, 255), (130, 200, 255)), ('LIVE · IMMERSIVE', 'sans', .2, (200, 220, 255), (200, 220, 255))], (20, 24, 40))
A.zapishi(); webp('sphere')
