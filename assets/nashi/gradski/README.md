# Нашите сгради в града — nashigrad.js (одобрени 2.12.2026, по подразбиране; `?nashi_grad=0` — свалените от assets/_svaleni)
- gradski/ — 20 градски сгради (blender/nash_gradski.py + nash_atlas_gradski.py) вместо blocks2/
- neboster/ — 12 модерни небостъргача (blender/nash_neboster.py + nash_atlas_neboster.py) вместо sky/
- artdeko/ — 8 арт деко за Ню Йорк (blender/nash_artdeko.py + nash_atlas_artdeko.py) вместо sky/nydeco, decomall, brickgoth и ny/tenement-*
Подмяната е при зареждането: играта иска сваления файл → получава наша сграда със същото име (размерите и изборът — както досега).
Нощ: alpha на нощната карта = група (прозорецът свети, докато alpha ≥ 1 − k; k — по часа, nashigrad.js ngTick); 1 = винаги (корони, лоби, неон);
светенето идва от шейдъра (uniform ngN = нощта), за да светят и копията на материала в сливанията на играта; avia_* мигат; стъклото на
небостъргачите (orm карта) отразява небето (skyEnvTex), нощем отражението затихва.
