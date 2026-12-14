# Атлас за НАШИЯ курорт „Big Top“ (по Circus Circus, без имена, клоун и лога): розово-бели ивици на шатрата, бели кули с розови ленти, табела с НАШЕТО измислено име.
#   python3 nash_atlas_circus_circus.py
from uni_vegas2 import *
A, rnd, K = vegas2('circus_circus', 1968, (236, 232, 236), .5, (236, 110, 160), dict(shatra='e1', shatra2='e2', tabela='e3', rozovo='w1', bial2='w2', fas_r='e4'))
ivici(A, 'shatra', ((236, 100, 150), (248, 244, 240)), 8, True, .55); ivici(A, 'shatra2', ((236, 100, 150), (248, 244, 240)), 8, True, .55)
w, h, d, g, dd, dg, _ = A.cell('shatra2'); [dd.rectangle((i * w / 8, 0, (i + 1) * w / 8, h), fill=((236, 100, 150), (248, 244, 240))[i % 2]) for i in range(8)]
for i in range(8): dd.ellipse((i * w / 8 - 2, h - 60, (i + 1) * w / 8 + 2, h + 60), fill=(20, 22, 26)) if False else dd.pieslice((i * w / 8, h - 70, (i + 1) * w / 8, h + 70), 0, 180, fill=(240, 200, 60))
[dg.rectangle((i * w / 8, 0, (i + 1) * w / 8, h), fill=t3(((236, 100, 150), (248, 244, 240))[i % 2], .5)) for i in range(8)]; A.put('shatra2', d, g)
tabela(A, 'tabela', [('BIG TOP', 'book', .58, (255, 90, 150), (255, 90, 160)), ('HOTEL · CASINO · CIRCUS', 'goth', .22, (255, 220, 120), (255, 220, 120))], (30, 20, 50))
edno(A, 'rozovo', (236, 110, 160), (255, 80, 160)); edno(A, 'bial2', (246, 244, 240), None)
fasada(A, 'fas_r', (240, 200, 216), .5, (236, 110, 160), 16, 4, 12)
A.zapishi(); webp('circus_circus')
