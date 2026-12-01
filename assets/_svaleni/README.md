# assets/_svaleni — свалените модели, заменени с наши (извън зареждането по подразбиране)

Решение на потребителя (1.12.2026): когато наш заместник е одобрен, той става по подразбиране, а сваленият тежък GLB се мести тук
(НЕ се трие — окончателното махане е „накрая“, с потребителя). Играта ги зарежда оттук само с флага за старото.

| файл | заменен с | връщане за проба | одобрено |
|---|---|---|---|
| street/lamps-pack.glb (8 лампи, 6 807 △) | 51 наши лампи — blender/nash_lampi.py | `?nashi_ulica=0` | 1.12.2026 |
| street/lamp-classic.glb (3 986 △) | наши исторически лампи — nash_lampi.py | `?nashi_ulica=0` | 1.12.2026 |
| street/tlight.glb (2 455 △) | 10 наши светофара + 3 пешеходни — nash_svetofari.py | `?nashi_ulica=0` | 1.12.2026 |
| roads/road-straight, road-bend, road-intersection, road-crossroad (Kenney, 44–260 △) | наши пътни парчета — nash_pat.py | `?nashi_pat=0` | 1.12.2026 |
| highway/road-straight-barrier, bridge-pillar-wide, road-bridge (Kenney) | платно с мантинели, колона, мост (надлезите) — nash_pat.py | `?nashi_pat=0` | 1.12.2026 |
| boats/sf-container.glb (11 098 △) | наш контейнер 20' — nash_kontejner.py (пристанище + фургон на строежа) | `?nashi_bryag=0` | 1.12.2026 |
| highway/hw-gantry.glb | наш портал — nash_znaci.py (hw_portal) | `?nashi_ulica=0` | 1.12.2026 |
| gas/gas-big.glb (12 999 △), gas/gas-green.glb (11 916 △), gas/gas-lowpoly.glb (3 498 △) | наши бензиностанции IMPERIA/SOKOL PETROL, варианти 0, 2, 3 — nash_benzinostancia.py (+ атлас nash_atlas_tyrg.py) | `?nashi_sgradi2=0` | 1.12.2026 |
| gas/gas-hw2.glb (60 354 △) | наша магистрална бензиностанция, вариант 4 (навес и паркинг за камиони) — nash_benzinostancia.py | `?nashi_sgradi2=0` | 1.12.2026 |
| shops/shop-petrol.glb (5 537 △) | наша малка бензиностанция, вариант 1 — nash_benzinostancia.py | `?nashi_sgradi2=0` | 1.12.2026 |
| shops/shop-24.glb (≈40 000 △) | наш НОН-СТОП 24/7 (magazin 4) — nash_tyrg_sgradi.py (+ атлас nash_atlas_tyrg2.py) | `?nashi_tyrg=0` | 1.12.2026 |
| shops/shop-corner.glb | наши квартални магазини „ЗОРА“ / „ЛИПА“ / „РОЗА“ (magazin 0–2) — nash_tyrg_sgradi.py | `?nashi_tyrg=0` | 1.12.2026 |
| shops/shop-pharmacy.glb | наша аптека „ЗДРАВЕ“ (magazin 3) — nash_tyrg_sgradi.py | `?nashi_tyrg=0` | 1.12.2026 |
| shops/shop-super.glb | наши супермаркети ЖИТО / НОВА / ПАЗАР 365 (super 0–2; на малък парцел — квартален магазин) — nash_tyrg_sgradi.py | `?nashi_tyrg=0` | 1.12.2026 |

Да се върне за постоянно: `git mv assets/_svaleni/<път> assets/heavy/<път>` и пътят в streetreal.js / game.js / highways.js / lab/gantry.html.
Остават (още се ползват): assets/heavy/signs/signs.glb (бариерите и парапетите на магистралата), assets/heavy/signs/tlight.glb (real-tlights в мрежовите градове),
sf-blk-soviet/panel12/oldbld и Building_* (офиси/магазини извън българските градове, Империал Сити).

Текстурите на Kenney (roads/Textures, highway/Textures) са КОПИРАНИ тук — останалите плочки в assets/roads и assets/highway още ги ползват.

## Чака одобрение (зад изключен флаг — по подразбиране НЕ е в играта)
| какво | флаг | състояние (1.12.2026) |
|---|---|---|
| нашите коли: всички леки/бусове/камион/автобуси — v7 (assets/nashi/koli7, blender/nash_koli7.py); зеленото комби — v15, нос от 80-те (koli15, nash_koli15.py); боята koliboya.js; мигачите на магистралата | `?nashi_koli=1` | комбито — база, избрана от потребителя; остава: решетката малко навътре, мигачите по ъглите на калниците, A/B на една позиция; после пренасяне на всички коли. Свалените коли остават в assets/heavy (не са махнати) |
| офиси (ofis_0 — еталонът „IMPERIA BUSINESS CENTER“, одобрен като еталон) | — (още не е вързан) | част 2: офиси 4/5/6 етажа + търговски център — не са започнати; моделът е в assets/nashi/tyrg2/np_ofis_0.glb |
