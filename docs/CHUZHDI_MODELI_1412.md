# Чужди 3D модели, които играта още ползва — 14.12.2026

Одит само за четене (статичен анализ на кода, без браузър). Проверено при **настройките по подразбиране** (без URL флагове):
флаговете `?xxx_nashi`, `NG_*`, `TW_NASHI`, `TN_ON`, `NK_ON`, `LN_ON`, `NH_ON`, `NNY`, `NASHI_ZP`, `PN`, `DK_ON`, `DN_ON`, `AB_ON`, `TIR_ON`, `NI_KRAN`, `NI_AMB`, `LM_NASHI` и др.
Флаговете от Лабораторията — по `lab/approved.js` (753 одобрени; почти всички функции, които зареждат модели, са ВКЛ.).
`assets/_svaleni/**` не се зарежда по подразбиране (само с `?nashi_*=0`) — не е в списъка.

Числата за △ са от GLB файла (LOD0). Размерите — по кода (дължини в `vehmodels.js`, `SPEC`, `fit`) или приблизителни.

Приоритет: **1** — вижда се постоянно (трафик, всеки град, всеки строеж); **2** — често (определени градове/зони, инциденти, курорти); **3** — рядко/специални сцени (оперативни карти, зали, събития).

---

## 1) ЗА ИЗРАБОТКА

### А. Превозни средства

| # | Файл(ове) | Какво е, размер, △ | Къде се ползва | Произход | Изисквания към нашия | Пр. | Библиотека |
|---|---|---|---|---|---|---|---|
| A1 | `heavy/cars/cv-golf2, cv-clio2, cv-corsab, cv-felicia, cv-duster, cv-tesla3, cv-wagon, cv-sienna, cv-wrangler, cv-f150, cv-kenworth, cv-vaz2104, cv-niva, cv-uaz` (14) | Градски коли по региони, 3,7–8,5 м; 1,5–21,6 хил. △ | `vehmodels.js` CAR_POOL (cars-more) → трафикът във всички градове, паркингите | Sketchfab CC-BY (14 автора) | Метри, нос +Z, колела на y=0; `wheel_*`; `lamp_head_L/R`, `lamp_tail_L/R`, `migach_L/R`; материали `boya / detajli / steklo / sjanka` (конвейерът k17Prep); ≤ 10 хил. △ | **1** | **ИМА**: `prevozni/koli/savremenni/` (lira19, orbita22, kremen22, iskra20, vega22, chukar22, prostor21, zora24, strela23) и `klasika/` (starline60, stallion67, brawler70, charlotte67, thunderhawk77); в играта вече са `assets/nashi/koli19` (зад `?nashi_koli=1`) и `assets/nashi/savremenni` (зад `?savremenni=1`) — трябва само одобрение/включване по подразбиране |
| A2 | `heavy/cars/car-polo, car-p206, car-renegade, car-hilux, car-taxi, car-accord, car-corolla, car-limo, car-truck` (9) | „Пакетните“ коли Sedan/Hatchback/SUV/Pickup/Taxi/Muscle/Limousine/Truck; 3,8–7,6 м; 2–7,8 хил. △ | `vehmodels.js` REAL_CARS (cars-real) → трафик, магистрали (autobahn AB_MODELS), ops карти | Sketchfab CC-BY | Като A1; таксито — табела/лампа на покрива | **1** | **ИМА**: такси `prevozni/sluzhebni/taksi_city_cab`; пикап `chukar22`, `pikapi/pikap53/64`; лимузина — няма; камионче (car-truck, Hyundai Mighty 6,5 м) — няма |
| A3 | `heavy/vans/van-sprinter, van-ducato, van-mb207, van-transit` (4) | Бусове 5,2–5,9 м; 8–39 хил. △ | `vanlogo.js` → `sf-car-Van` в трафика и **бусът на бригадата на играча** (с логото) | Sketchfab CC-BY | Клипове за вратите (`VAN_CLIPS`, `vanDoors`, van-shut), място за логото отстрани, `lamp_*` | **1** | **ИМА**: `prevozni/koli/van_tovaren25`, `van_mikrobus25`, `van_gradski22`, `klasika/van78` (+ `van78_rabota`) |
| A4 | `heavy/cars/sirens/pol-charger, pol-nypd, pol-suburban, pol-belasco, pol-logan, pol-duster, pol-vaz, car-polsuv` (8; копията в `cars/` — за ops) | Полицейски коли 4,1–6 м; 4–33 хил. △ | `vehmodels.js` EMERG (pol-new) → трафик по региони; `services3d.js` SVC_CARS → паркингът пред всеки участък; ops карти | Sketchfab CC-BY; suburban/belasco — Meshy | `siren_L / siren_R` (+ `siren_L1/R1`, `siren_C`), `lamp_head/tail_*`, лента/надпис по региона (BG/EU „ПОЛИЦИЯ“, RU „ДПС“, US) | **1** | Частично: `sluzhebni/patrul66`, `sheriff62` (ретро US), `motori/motor_policia_v1`; модерна EU/BG патрулка — няма (може от orbita22/kremen22 + ливрея) |
| A5 | `heavy/cars/sirens/fire-us2, fire-titan, fire-cyber, fire-airport` + в участъците `fire-brigade, fire-man` | Пожарни 8,6–11 м; 15–52 хил. △ | Трафик: US (titan), мегаполиси (cyber), „други“ (us2), летище (airport — A['sf-car-FireAirport']); `services3d.js` — пред пожарната (там не се сменят без `?nashi_ind=1`) | Sketchfab CC-BY (us2, man), Meshy (titan, cyber, brigade, airport) | `siren_*`, `wheel_*`, стълба `Ladder` (firesim.js) | **2** | **ИМА**: `sluzhebni/pozharna24` (вече в `assets/nashi/tehnika`, ползва се за EU), `sluzhebni/pozharna` (US ретро), `pozharna_letishte` (в `assets/nashi/ind`) — нужно е само NI_SVC/fire по подразбиране и US/кибер вариант |
| A6 | `heavy/cars/moto-scooter, moto-bobber` | Скутер и мотор ~2 м; 9 хил. △ | `motos.js` (motos) — трафик | Meshy (собствен) | `lamp_head_C / lamp_tail_C` | **2** | **ИМА**: `prevozni/motori/motor_skuter_v1`, `motor_roker_v1` |
| A7 | `heavy/cars/bus-schoolvan` | Училищен микробус (Hyundai Solati) ~6 м; 3 хил. △ | `vehmodels.js` school-bus → извън САЩ (BG/EU/RU с надписи) | Sketchfab CC-BY | Плоскост за надписа отпред/отзад, `lamp_*` | **2** | Частично: `van_mikrobus25` |
| A8 | `heavy/cars/bus-citaro` | Градски автобус 12 м; 4 хил. △ | `services3d.js` (3 автобуса пред автобусното депо/гарата), ops карти | Sketchfab CC-BY | — | **3** | **ИМА**: `avtobusi/niskopodov_12` (вече в `assets/nashi/avtobusi`) — само смяна на пътя |
| A9 | `heavy/trucks/box-truck` | Камион-фургон ~8 м; **68 хил. △** | magistrali (`truck-box`) | (без запис) | `wheel_*`, `lamp_*` | **2** | Частично: `kamioni/*` (6 ТИР-а) / `hauler65_remarke` — фургон няма |
| A10 | `heavy/gear/mats-box, mats-flat` | Влекач с фургон / платформа (материали) ~16 м; 25 хил. △ | `trucks.js` build2 (mats-truck2) — всяка втора доставка на материали | Meshy (собствен) | Възли `cab` и `trailer`, `wheel_*`, `head_*/tail_*` | **1** | **ИМА** частично: ТИР-овете `kamioni/magistrala26, balkan25, trakia24…` (вече в `assets/nashi/tir`) — трябват ремаркета фургон + платформа |
| A11 | `heavy/gear/dump.glb` (`truck-dump-red/green`), `heavy/construct/sf-mixer.glb` (`truck-concrete-red`) | Самосвал 7 м (24,5 хил. △), бетоновоз 7,2 м (44 хил. △) | `construct.js` (строежите), `hwtraffic.js` TRUCKS (магистралите), `autobahn.js`, `servicesplace.js`, курортите; `mine3d.js` (минният самосвал) | Sketchfab CC-BY | като старите ключове (кутия 3,1×3,2×7 м) | **1** | **ИМА**: `tehnika/samosval24_l2`, `betonovoz24_lod2` — вече вързани в `NI_CONSTRUCT`, но само с `?nashi_ind=1` |
| A12 | `heavy/vans/garbage` | Сметосъбирач ~9 м; 46,5 хил. △ | `garbage.js` (garbage-truck) — обиколки в града | Meshy (собствен) | Възли `Body`, `Lift`, `beacon_*`, `lamp_*` | **2** | Няма |
| A13 | `heavy/inc/towtruck, tow-heavy, tow-light` + `heavy/inc/moto` | Пътна помощ (3 вида) 7–10 м, 21–40 хил. △; паднал мотор 12 хил. △ | `incidents2.js` (tow-trucks) — катастрофи в града | Sketchfab CC-BY (towtruck, moto); tow-heavy/light — без запис | `boom`, `body`, `beacon*`, `lamp*`, `wheel_*` | **2** | Мотор: **ИМА** `motori/motor_enduro_v1` (NI_MOTO, само с `?nashi_ind=1`); пътна помощ — няма |
| A14 | `heavy/ind/forklift` | Мотокар ~3 м; 25 хил. △ | индустриалната зона (forklift-real + ind-workers) | Meshy (собствен) | Възел `forks` (вдига палета), `lamp_*` | **2** | Няма |
| A15 | `heavy/marina/motoryacht, sportyacht, superyacht` | Яхти 15–60 м; 2,5–26 хил. △ | `portreal.js` (пристанището), `resortview.js` (морските курорти) — NK_MAP изрично ги пропуска | Sketchfab CC-BY | Водолиния; `sink` | **2** | Частично: `korabi/motorna_lodka` |
| A16 | `watercraft/boat-row-small` | Лодка с гребла ~3 м; 168 △ | `resortview.js`, `seaside.js` | Kenney CC0 | — | **3** | Няма |

### Б. Хора, униформи, анимации

| # | Файл(ове) | Какво е, △ | Къде | Произход | Изисквания | Пр. | Библиотека |
|---|---|---|---|---|---|---|---|
| Б1 | `heavy/people/peds/ped-adam, brian, steve, elizabeth, kate, louise` + `peds-anims.glb` | 6 минувачи ~1,75 м, 9 хил. △; клипове (телефон, говор, пушене, махане) | `game.js` peds-real — по тротоарите; `incidents2.js`, `opskit.js` | Mixamo | Кости Mixamo (`mixamorig*`) или нов набор клипове; ped-merge (по материал) | **1** | **ИМА**: `hora/avatari/` (56 аватара) + `hora/animacii/` (74) — **в процес** (агентът слага наши аватари) |
| Б2 | `heavy/people/people.glb` | Пакет хора (split → `sf-person-0…5`); 9 хил. △ | Групички на тротоарите, площади, плажове, мостове, ops, зали | Sketchfab CC-BY (Loïc Norgeot) | Няколко отделни фигури в един GLB (splitTrees, plain) | **1** | **ИМА**: `hora/avatari/` (неподвижни пози) |
| Б3 | `heavy/directors/clips.glb` | Само анимации (Sit_Breathing, Sit_Table_Idle…) | минувачите на пейки, директорите, работниците, `vehmerge`, `tehnikanashi`… | Mixamo | Имената на клиповете | **1** | `hora/animacii/` — провери дали има седене |
| Б4 | `heavy/people/worker-build, worker-hivis` | Работници (каска, светлоотразителна жилетка) ~1,8 м; 5 хил. △ | индустриалната зона (ind-zone2), `factory.js` | Meshy (собствен) | Скелет + клип `walk` | **2** | Няма (аватар + униформа) |
| Б5 | `heavy/inc/paramedic`, `heavy/ops/firefighter`, `heavy/riot/riot-cop` | Парамедик (9 хил. △), пожарникар (35,6 хил. △), полицай с щит (28 хил. △) | `incidents2.js` (инцидентите в града), `opskit.js` | Sketchfab CC-BY | Скелет Mixamo (ползват peds-anims) | **2** | Няма униформи |
| Б6 | `people/cyclist` + `vehicles/bicycle` | Колоездач (3,5 хил. △) и колело (4,3 хил. △) | `bikes.js` (bikes-real) — велоалеите | Sketchfab CC-BY | — | **2** | **ИМА**: `prevozni/kolela/kolelo_gradsko_v1`, `koloezdach_v1` |
| Б7 | `heavy/beach/beach_kneel, beach_lie_m1, beach_lie_w1, beach_sit, beach_swim, beach_walk_m1, beach_walk_w2` + `beach_umbrella, beach_umbrella2` | 7 пози 10–15 хил. △; 2 чадъра 5 хил. △ | `beachpeople.js` — плажовете на морските градове и курортите | Meshy (собствен) | Пози в един кадър; чадър ~2,5 м | **2** | Чадъри: **ИМА** `dekor/plazh/chadar_0…2`, шезлонги; хора — `hora/avatari` (нужни пози) |
| Б8 | `heavy/directors/ivaylo, nadya, maria, stefan, elena, vera, boris, georgi, mayor, glob` (10) | Директорите на борда, кметът, „глобалният“; 32 хил. △, ~2 MB всеки | `directors3d.js` (бордът), `boardholo.js`/`globdir.js` (холограмата — често), `halloffame.js`, `imperial.js` | Meshy + Mixamo (без запис в CREDITS) | Скелет за `clips.glb` (Sit_Table_Idle) | **2** | Няма (аватари + лица) |
| Б9 | `people/worker_male, worker_male_alt, farmer` | Работник/фермер ~5 хил. △ | резерва за минувачите, докато peds се заредят; `firesim.js`; работниците на строежа (game.js 4331) | без запис (Quaternius/Kenney стил) | скинирани | **3** | `hora/avatari` |
| Б10 | `heavy/people/detective` | Детективът (Лондон, мъгла) 12 хил. △ | `sherlock.js` | без запис (вероятно Meshy) | Възли `LegL`, `LegR` | **3** | Няма |

### В. Сгради

| # | Файл(ове) | Какво е, △ | Къде | Произход | Изисквания | Пр. | Библиотека |
|---|---|---|---|---|---|---|---|
| В1 | `commercial/building-skyscraper-a, -b, -c`, `commercial2/building-skyscraper-d, -e` | Стъклени небостъргачи; 1,5–26 хил. △ | Центърът на градовете (`game.js` 2171: 60 % от централните парцели), поръчките за кули (4113–4118); `tall.js` SKY_BANDS (нощните ленти) | Sketchfab CC-BY (US Bank, Singapore Office, Bank of China, Northwestern Mutual…) | Секции по етажи (`blkSections`), нощни ленти y1/y2 | **1** | **ИМА**: `sgradi/neboster/` (20) — вече в `assets/nashi/neboster` и вързани за `sky/*`, но НЕ за `commercial*` |
| В2 | `heavy/blocks/soviet, panel12`; `city/Building_Small_1, Building_Medium_2_001, Building_Large_2` | Панелни блокове (10,4 / 3,4 хил. △) и жилищни сгради (4,6–13,5 хил. △) | Подменят се с наши САМО в България (nashiPick) и панелните в Източна Европа (PANEL_IZ). Навсякъде другаде (Западна Европа, САЩ, Азия) — свалените | Sketchfab CC-BY; Building_* — без запис | — | **1** | **ИМА**: `sgradi/panelki/` (28), `sgradi/gradski/` (38) — нужно е само `nashiPick` за всички градове |
| В3 | `heavy/people/hotel-skihotel, hotel-villa, hotel-marina, hotel-miami, hotel-hirise` | Хотелите на курортите; 3,5–28 хил. △ | `resortview.js` (sf-hotel-*) — ски и морски курорти | Sketchfab CC-BY (Rosa Khutor, Marina, Miami condo…) | височина 22–46 м | **2** | **ИМА**: `sgradi/hoteli/` (morski_hotel, hotel_kula, grand_hotel, shale, bungalo, hotel_kazino) — NG_T5 мапва `resort/*`, но не `people/hotel-*` |
| В4 | `modular/building-sample-tower-a, -c, -d, building-sample-house-c` | Фонови кули/къща на курорта; 0,5–2,7 хил. △ | `resortview.js` RESORT_MODELS | Kenney CC0 | — | **3** | `sgradi/hoteli`, `sgradi/gradski` |
| В5 | `heavy/rome/it-sf-medkit` | Средна италианска сграда; 14 хил. △ | mid-bld — в средните градове навсякъде | Sketchfab CC-BY | — | **2** | `sgradi/gradski` |
| В6 | `heavy/rome/it-sf-hotel, it-sf-palazzo3, it-sf-store, it-corner-shop, it-palazzo-big, it-palazzo-small, it-townhouse-terracotta` | Римски сгради; 2–13 хил. △ | `romenear.js` (rome-bld) — Рим около Колизеума | Sketchfab CC-BY / Quaternius CC0 / Poly Pizza CC-BY 3.0 | — | **3** | Няма средиземноморски градски |
| В7 | `heavy/asia/jp-home1, jp-home2, jp-home3, jp-modern, jp-narrow, jp-trad, jp-neon` | Японски къщи; до 9,3 хил. △ | tokyo-look / dubai-look / sg-look — Токио, Дубай, Сингапур | Sketchfab CC-BY | — | **3** | Няма |
| В8 | `heavy/houses/dream-villa` | Луксозна вила ~20 м; 14 хил. △ | luxury-villa (VILLA) | Meshy (собствен) | Нощни прозорци (emissiveMap) | **3** | `sgradi/kashti` (американски стил) |
| В9 | `heavy/mines/quarry, refinery, tanks` + `heavy/gear/pumpjack` | Кариера (11,6 хил.), рафинерия (60 хил.), резервоари (10 хил.), нефтена помпа (60 хил. △) | `mine3d.js` — мините/нефтът на играча | Sketchfab CC-BY; помпата — Meshy | Помпата: възли `beam`, `crank`, `pitman` | **2** | Няма |
| В10 | `heavy/markets/stall-a, stall-b` | Пазарни сергии; 18 хил. △ | `markets.js` — площадите (Балканите) | Sketchfab CC-BY | — | **2** | Частично: `dekor/selo/dekor_sergia` |
| В11 | `heavy/stadium/campnou, olympia`; `heavy/stadium2/sf-bernabeu, sf-stadefrance, sf-maracana, sf-bombonera, sf-azteca` | Известни стадиони; 2–163 хил. △, до 18 MB | `tender3d.js`, `stadiums.js` (st-*), `worldevents.js` — в техните градове | Sketchfab CC-BY | — | **3** | Частично: `sgradi/stadioni/stadion_golyam` (общ) |
| В12 | `heavy/metro/entrance` | Вход на метро; 6 хил. △ | `tender3d.js` buildMetro | Sketchfab CC-BY | — | **3** | Няма |
| В13 | `heavy/civic/bridge` (Manhattan Bridge, **57 хил. △**), `heavy/bridge/stone` (3,5 хил.), `heavy/bridge/rail` (14 хил. △) | Мостове | `civic3d.js`, bridges-real (Париж, Лондон, Москва, НЙ, Вашингтон), `mtn.js` (планинските пътища), ops | Sketchfab CC-BY | дължина по оста | **2** | **ИМА** частично: `pat_i_ulica/zheleznica/liniya/most_kamak_20`, `most_ferma_40`, `pat_i_ulica/mostove/*` (Route 66) |
| В14 | `heavy/resort/dubrovnik, grebeni` | Фонов стар град и фар на остров; 30 / 86 хил. △ | `resortview.js` (морски курорт) | Sketchfab CC-BY | — | **3** | Няма |
| В15 | `commercial/building-a … building-h`, `houses/building-type-a, -b` | Офиси/магазини (1,4–5 хил. △), къщи (1,9–2 хил. △) | В града вече се рисуват нашите (ofisSwap/tyrgSwap/nashi_kashti); остават в Империал Сити (`impstyle.js`), онлайн режима (`online3d.js`), курортите (`resortview.js`) и резервите | Sketchfab CC-BY | — | **3** | **ИМА**: `sgradi/ofisi`, `sgradi/magazini`, `sgradi/kashti` — само за тези модули |

### Г. Забележителности (без наш вързан модел)

Всички са в `heavy/lm/` (GLB_LM в `landmarks.js`), виждат се в своя град. Приоритет **2** (основните градове), **3** — останалите.

| # | Град | Файлове (△) | Произход | Пр. | Библиотека |
|---|---|---|---|---|---|
| Г1 | Ню Йорк | `manhattan` (5 хил.), `fourts2` (22 хил.), `whitehall`, `nyannex`, `fifth500`, `park605` (ny-dense), `liberty2` (островът, 140 хил.), `rockefeller…` вече наши | Sketchfab / Meshy | 2 | Няма (`NNY` даде 15 други) |
| Г2 | Лас Вегас | `lvstrip-hotels.glb` (**343 хил. △, 13,5 MB**; всички хотели без MGM), `luxor` (38 хил.) | Sketchfab CC-BY (скан) / Meshy | 2 | **ИМА**: `sgradi/unikalni/luxor_nash, wynn, venetian, paris, stratosphere, nyny, excalibur, mandalay_bay, flamingo, mirage, treasure_island, circus_circus, cosmopolitan, aria, linq, sphere` — не са копирани в `assets/nashi/unikalni` |
| Г3 | Чикаго / Шанхай | `willis` (21 хил.), `shtower` (24 хил.) | Sketchfab CC-BY | 2 | **ИМА**: `willis_nash` (и `board_of_trade_nash`); Шанхай — няма |
| Г4 | Токио / Сингапур / Дубай | `skytree` (120 хил.), `mbs3` (45 хил.), `hotel5-mbs` (mbs2), `supertrees`, `hotel5-burj` (burjarab) | Meshy / Sketchfab | 2 | **ИМА** `skytree_nash`, `mbs_nash` — нужна версия само на сградата (нашите носят квартал) |
| Г5 | Лондон | `westminster3` (108 хил.), `parliament2` (200 хил.) | Meshy | 2 | Няма (нашият bigben е само кулата) |
| Г6 | Париж | `lazare2` (гара Сен Лазар, 160 хил.) | Meshy | 3 | Няма |
| Г7 | Истанбул | `galata` (galata2, 85 хил.), `suleymaniye2`, `mosque`, `maiden2`, `haydarpasa2`, `bosphorus-wide` (мостът, 150 хил.) | Meshy | 2 | **ИМА** `galata_nash` (с квартал — нужна само кулата) |
| Г8 | Москва | `kremlin-parts` (151 хил.), `kremlin-spasskaya` (72 хил.), `kremlin-wall`, `kremlin-inner`, `mgu` (+ kotel) | Meshy (собствен) | 2 | **ИМА**: `spasska_nash` (Спасската кула) |
| Г9 | Рим | `vittoriano2` | Meshy | 3 | Няма |
| Г10 | Будапеща / Берлин | `parliament`, `ststephen`; `reichstag2`, `fernsehturm2` | Meshy | 3 | Няма |
| Г11 | Други | `cityhall` (Филаделфия, 167 хил.), `romanstadium` (Пловдив), `dracula-castle` (`dracula.js`) | Meshy | 3 | Няма |

### Д. Декор и улица

| # | Файл(ове) | Какво е, △ | Къде | Произход | Изисквания | Пр. | Библиотека |
|---|---|---|---|---|---|---|---|
| Д1 | `heavy/construct/sf-towercrane, sf-toilet, sf-sitepack, sf-bricks, sf-skip, sf-drums` | Кулокран (32 хил. △, 5,5 MB), химическа тоалетна, дъски, тухли на палет, контейнер за отпадъци, варели | `construct.js` — **всеки строеж** (ключовете crane-tower, toilet-portable, planks-wood-a, box-stack-brown, container-rubble-red, barrel); `resortview.js` real-crane; ops | Sketchfab CC-BY | Кулокранът — въртяща се стрела (real-crane); кутиите като в `construct.js` FIT | **1** | Няма (кулокран, тоалетна, скип, варели — да се направят) |
| Д2 | `heavy/street/fence-wood, fence-iron, fence-cement, fence-modern`; `play-swings, play-tower, play-small` | Огради (1,9–14,6 хил. △) и детски площадки (0,8–8,8 хил. △) | yards-real — дворовете на блоковете, `districts.js` | Sketchfab CC-BY | Истински размер, равномерен мащаб | **1** | Няма (вече отбелязано в `dekornashi.js`); селски огради `dekor/selo/dekor_ograda_*` не стават за града |
| Д3 | `heavy/plants/bush-0, bush-1, bush-2, flowers` | Храсти (0,6–1 хил. △), цветя | plants-real — празните парцели (decorLot), дворове | Sketchfab CC-BY | Нормализирани: най-широката страна 1, основа 0 | **1** | Частично: `priroda/hrasti/` (32 — горски); градски чимшир/цветя — няма |
| Д4 | `heavy/plants/fountain` | Фонтан ~5 м; 6 хил. △ | кръговите, парковете, гарите (`roundabout.js`, `services3d.js`, `stationarea.js`, `cityplan*`) + вода (`fountainwater.js`) | Sketchfab CC-BY | Басейн за fwPrepGLB (водна повърхност) | **1** | Няма |
| Д5 | `heavy/signs/tlight.glb` | Светофар 6,5 м; 3,4 хил. △ | `roadsigns.js` loadTL — светофарите по кръстовищата (buildSignals) | Sketchfab CC-BY | Лещите на TL_LENS (червена/жълта/зелена), пешеходен сигнал | **1** | **ИМА**: `nashi_svetofari.glb` (вече в играта за streetreal) — смени и в `roadsigns.js` |
| Д6 | `heavy/signs/signs.glb` | Пакет знаци/бариери/парапети; 7,6 хил. △ | `roadsigns.js` (road-signs) — знаците по пресечките (EU/US вече наши — `nashi_znaci`), бариерите и парапетите на магистралата | Sketchfab CC-BY | Деца с имената `barrier`, `barrier2`… | **2** | **ИМА**: `nashi_znaci.glb`, `pat_infra/bariera_plastmasa_2`, `mantinela_w_4` |
| Д7 | `heavy/billboards/bb-small, bb-medium, bb-large, bb-mega, bb-rotating` | Билбордове; 0,2–11 хил. △ (rotating 1,5 MB) | `billboards3d.js` (billboards) — по булевардите, с марката на играча | Sketchfab CC-BY | Плоскост за рекламата | **2** | Частично: `selski_pat/bilbord_star_*` (ретро, крайпътни) |
| Д8 | `heavy/logos/atlas, custom, horizon, imperial, industrial, titan` | 3D емблемите на марките; 40 хил. △ всяко | brand-logo3d — над офиса на играча, `online.js`, `group.js`, `imperial.js` | Meshy (собствен) | emissiveMap (logo-glow) | **2** | Няма |
| Д9 | `holiday/bench` | Пейка; 4,8 хил. △ | `citybus.js`, `blockdeco.js`, `lmplaza.js`, `districts.js`, `services3d.js`, `stationarea.js` (DK замени само пейката в дворовете и навеса на спирките) | Sketchfab CC-BY | — | **2** | **ИМА**: `dekor/grad/dg_pejka_parkova` (вече в `assets/nashi/dekor`), `dg_pejka_betonna`, `dg_pejka_savremenna` |
| Д10 | `holiday/tree` | Коледна елха/бор; 234 △ | `xmas.js`, `civic3d.js`, `districts.js`, `blockdeco.js`, `services3d.js`, `incidents.js`, ops | Kenney CC0 | — | **2** | **ИМА**: `priroda/darveta/darvo_bor_*`, `darvo_smarch_*` |
| Д11 | `holiday/lantern` | Улична лампа; 7,8 хил. △ | `game.js` 12526 (декор) | Sketchfab CC-BY | — | **3** | **ИМА**: `nashi_lampi.glb` (`lamp_istoricheski_*`) |
| Д12 | `heavy/whmat/mat-bricks, mat-cement, mat-wood, mat-steel, mat-sand, mat-box` | Палети с материали; 0,1–4 хил. △ | `whmats.js` (wh-mats) — дворовете на складовете | Sketchfab CC-BY | — | **2** | Няма |
| Д13 | `nature/rock_largeA, rock_smallA` | Камъни; 16–80 △ | decorLot, курортите | Kenney CC0 | — | **2** | **ИМА**: `priroda/kamani/` (33) |
| Д14 | `commercial2/detail-parasol-a, -b` | Плажни чадъри | `resortview.js` | Kenney CC0 | — | **3** | **ИМА**: `dekor/plazh/chadar_0…2` |
| Д15 | `heavy/statues/fn-brno, fn-wallace, fn-artemis, fn-observatoire, st-napoleon, st-ernst, st-masaryk, st-strauss` | 4 фонтана и 4 паметника (сканове); 10–51 хил. △ | `statues.js` — парковете и булевардите (Европа) | Sketchfab CC-BY (не са Meshy) | h по SPEC; басейн за Артемида; възел `Uplight` (нощ) | **2** | Няма (подходът „тяло от Ева + запичане“) |
| Д16 | `heavy/presroom/curtain-tied, fireplace, flag-ru`; `heavy/plants/paradise`; `heavy/chairs/sf-ch-renend, tsawodi, tufted, grey, baroque, throne` | Завеса, камина, знаме, саксия; 6 стола (2–457 хил. △, baroque 13,5 MB) | `presrooms.js`, `directors3d.js` (залите, hall-chairs), `coopsummit.js` | Sketchfab CC-BY | — | **3** | **ИМА**: `dekor/zavesi/` (10), `dekor/mebeli/kamina_kamak_trapec`, `stol_09_ofis_na_kolelca`, `hol_06/08` (фотьойли) |
| Д17 | `heavy/money/money-bundle, gold-bar, money-stacks` | Пачки, кюлче, купчини | `money3d.js` — трезорът (vault), борда | Sketchfab CC-BY | — | **3** | Няма |
| Д18 | `heavy/awards/award-*` (10) | Статуетки на директорите; **50 хил. △ всяка** | `awards3d.js` — стената с наградите | без запис (Meshy) | — | **3** | Няма |
| Д19 | `heavy/lift/lift.glb` | Седалков лифт; 40 хил. △, **8,5 MB** | `liftmodel.js` → `resortview.js` (ски курортите) | Sketchfab CC-BY | — | **3** | Няма |

### Е. Природа

| # | Файл(ове) | Какво е, △ | Къде | Произход | Пр. | Библиотека |
|---|---|---|---|---|---|---|
| Е1 | `heavy/mtn/peak, far1, far2` | Планини (връх 13 хил., далечни 5 хил. △) | `mtn.js` (планинските пътища, курортите), `scenery.js`, `autobahn.js`, `mtnbg.js` (mtn-backdrop — фонът) | Sketchfab CC-BY | **2** | Няма (`priroda/skali_kanyon` — само скали) |
| Е2 | `nature/tree_palm, tree_palmBend, tree_palmTall, tree_palmDetailedTall, tree_pineTallA, tree_default_fall` | Детски дървета; 80–340 △ | `resortview.js` (курортите) — darveta_nashi не ги покрива | Kenney CC0 | **2** | **ИМА**: `priroda/darveta/palma_1…6`, `darvo_bor_*`, `darvo_dab_*` (вече в `assets/nashi/darveta`) |

### Ж. Животни и същества

| # | Файл | Какво е, △ | Къде | Произход | Изисквания | Пр. | Библиотека |
|---|---|---|---|---|---|---|---|
| Ж1 | `heavy/gorilla/gorilla.glb` | Гигантска горила; 40 хил. △ | `gorilla.js` (kongo) — Емпайър Стейт, Ню Йорк | Meshy (собствен) | Скелет `GorillaRig` + клипове | **3** | Няма |
| Ж2 | `heavy/nessie/nessie.glb` | Лох Нес; 24 хил. △ | `nessie.js` — северните крайморски градове | Meshy (собствен) | — | **3** | Няма |

### З. Ефекти, останки, събития

| # | Файл(ове) | Какво е, △ | Къде | Произход | Пр. | Библиотека |
|---|---|---|---|---|---|---|
| З1 | `heavy/burned/burned-tower, burned-wood, burned-frame` | Изгорели сгради; 1,5–81 хил. △ | `firesim.js` (fire-ruins) — след пожар в града | Sketchfab CC-BY | **2** | Няма (`povredeni` са само коли) |
| З2 | `heavy/ind/crane-swan` | Корабостроителен кран; 21 хил. △ | `seaside.js` (crane-swan) — пристанищните градове | Meshy (собствен) | **2** | Частично: `sgradi/pristanishte/kran_sts`, `kran_kozlov` |
| З3 | `heavy/ufo/ufo.glb` | НЛО Ø ~31 м; 20 хил. △ | `ufo.js` (ufo-vegas) | Meshy | **3** | Няма |
| З4 | `heavy/gh/gh-base, gh-car` | Пожарната на ловците на духове, колата им; 25 хил. △ | `ghosthunt.js` (Ню Йорк) | без запис | **3** | Няма |
| З5 | `heavy/xmas/xmas-truck, xmas-truck2` | Коледни камиони; 30 хил. △ | `xmasconvoy.js` (25.12), `xmasshow.js` (xmas-plovdiv) | Meshy | **3** | Частично: ТИР-овете от `kamioni/` + украса |
| З6 | Оперативни карти: `heavy/riot/burnt-car-a, burnt-car-b, burnt-police, dumpster, riot-van, shield, trash-pile`; `heavy/ops/ladder-truck, rescue-boat`; `heavy/cars/amb-eu, amb-us` (без sirens/); дървета `trees/forest, palms` | Безредици, стълба, спасителна лодка, линейки | `ops3d.js`, `opsfire.js`, `opsflood.js`, `opshormuz.js`, `opsaid.js`, `opsrebuild.js` | Sketchfab CC-BY / Meshy | **3** | Изгорели коли: **ИМА** `prevozni/povredeni/*_izgoryala` (32); линейки: `lineika23`; кофа: `dg_koshche_*` |

---

## 2) Обобщение „ИМА В БИБЛИОТЕКАТА“ (замяна без нова изработка)

Само вързване (моделът вече е в `assets/nashi/` или има готов ключ в кода):
- **A1 леки коли** — `assets/nashi/koli19` (`?nashi_koli=1`) и `assets/nashi/savremenni` (`?savremenni=1`): нужно е одобрение → по подразбиране.
- **A5 пожарни** — `pozharna24`, `pozharna_letishte` (вече в играта; в services3d само с `?nashi_ind=1`).
- **A8 bus-citaro** — `assets/nashi/avtobusi/niskopodov_12`.
- **A11 самосвал/бетоновоз** — `NI_CONSTRUCT` (samosval24_l2, betonovoz24_lod2), сега само с `?nashi_ind=1`.
- **A13 мотор при инцидент** — `NI_MOTO` (motor_enduro_v1), сега само с `?nashi_ind=1`.
- **В1 небостъргачи** — `assets/nashi/neboster` (20) за `building-skyscraper-*`.
- **В2 блокове извън БГ** — `nashiPick` да важи за всички градове (панелки + gradski).
- **В15** — ofis/tyrg/kashti и за Империал Сити, онлайн, курортите.
- **Д5 светофар** — `nashi_svetofari.glb`. **Д6 знаци/бариери** — `nashi_znaci.glb`, `pat_infra`.
- **Д9 пейка** — `assets/nashi/dekor/dg_pejka_parkova`.
- **Е2 / Д10 / Д14** — `assets/nashi/darveta` (палми, борове), `dekor/plazh/chadar_*`.

От библиотеката, нужно е копиране в играта:
- **A2** `taksi_city_cab`, `chukar22`/`pikap53`; **A3** `van_tovaren25`, `van_mikrobus25`, `van_gradski22`, `van78`; **A6** `motor_skuter_v1`, `motor_roker_v1`; **A4** `patrul66`, `sheriff62`, `motor_policia_v1` (само за САЩ).
- **Б1/Б2/Б9** `hora/avatari` + `hora/animacii` (в процес); **Б6** `kolelo_gradsko_v1`, `koloezdach_v1`; **Б7** чадърите `dekor/plazh`.
- **В3** `sgradi/hoteli/*`; **В13** `zheleznica/liniya/most_kamak_20`, `most_ferma_40`.
- **Г2** 16 хотела от Вегас Стрип + `luxor_nash`; **Г3** `willis_nash`; **Г8** `spasska_nash`; **Г4/Г7** `skytree`, `mbs`, `galata` — нужна версия само на сградата.
- **Д11** `nashi_lampi` (исторически); **Д13** `priroda/kamani`; **Д16** `dekor/zavesi`, `kamina_kamak_trapec`, `stol_09_ofis_na_kolelca`; **З6** `povredeni/*_izgoryala`, `lineika23`.

---

## 3) Вече заменени по подразбиране

- **Сгради**: blocks2/sky/ny/office/wh2/industry/port/civic/civic2/hospital/hotels5 (без burj/mbs)/resort (aframe, хижи)/stadium/air/station → `nashigrad.js` (NG_ON, т.3–5, фирма, гари); `blocks/richmond, dbrick, brick, oldbld, gamecity, modoffice, asian, jade` + `mid/*` (NG_BLK); `shops/cafe-*` + `blocks/stalin` (NG_KAF); `towers/urban-tower, ru-blocks` (TW_NASHI); houses2/houses3 (NK_ON); магазини/офиси/бензиностанции/мол (NASHI_TYRG/OFIS/SGR2); building-a…h в града (ofisSwap/tyrgSwap); `ind/crane-yellow` (NI_KRAN).
- **Забележителности**: 34 по LM_MAP (LM_NASHI) + Ню Йорк 15, Таймс Скуеър, Гранд Сентрал, ГУМ, Гиза (пирамида, Сфинкс), Голдън Гейт, Сизърс, MGM, табелата на Вегас (NNY).
- **Превозни средства**: автобусите и междуградските (AB_ON), ТИР-овете Scania/Volvo (TIR_ON — в процес), строителната техника и ригове (TN_ON; вкл. bulldozer, grader, roller, mcrane, excavator, backhoe, mixer-rig), линейките в трафика и пред болниците (NI_AMB), пожарната MAN/цистерната в Европа (TN), самолетите (LN_ON; wizz-a320 вече не се зарежда), хеликоптерите (NH_ON), корабите и лодките (NK_ON, без 3-те яхти), влаковете (vlakove_nashi), трамваят (TRAM_NASHI), седаните Logan/Octavia/Лада/Москвич (SEDANI).
- **Инфраструктура**: пътища, бариери, конуси, лампи, табели на Kenney (patnashi PN), ЖП: стълб, депо, релси (ZH_NASHI, NASHI_ZP), улични лампи/светофари в streetreal (NASHI_UL), порталът на магистралата, контейнерът (nash_kontejner).
- **Дървета**: всички `sf-tree/pine/pinesnow/palm/cypress` (DN_ON).
- **Декор**: пейката в дворовете, навесите на спирките (DK_ON).

⚠️ **Заменени, но още се изтеглят** (излишен трафик/памет — може да се махне зареждането): `heavy/trees/*` (palms, snowpines, pine, forest, meshy-*×8, sf-cypress — DN ги подменя след зареждане), `heavy/gear/*-rig` и `excavator/grader/roller/mcrane/backhoe2/dump2-rig` (TN подменя след зареждане), `heavy/rail/track-tile` (rail-real; рисува се zp-track), `trains/train-carriage-*` (Kenney, само резерва), `heavy/bulldozer-a` (резерва в VEH_MODEL), `heavy/crane-c` (зарежда се, никъде не се ползва).

---

## 4) Статуи Meshy (Z-Axis) — изключени

`heavy/statues/m-angel-colossal, m-angel-grieving, m-angel-winged, m-lucifer, m-orpheus, m-venus, m-aquarius, m-city-shoulder` (8 × ~32 хил. △), `pegasus-fountain`, `myths-fountain` (~40 хил. △), `angel-hq` (ангелът пред централата, ниво 8+). Ползват се от `statues.js` (statues-meshy) и `game.js` hqAngel.
(Внимание: `fn-*` и `st-*` в същата папка са Sketchfab сканове, не Meshy — те са в Д15.)

---

## 5) Мъртви файлове (не се зареждат по подразбиране)

- `vehicles/sedan, suv, taxi, truck, truck-flat, van, tractor, tractor-shovel` — детските коли на Kenney (`MODELS.vehicles = []`); остават само имена в `scale.js`/`hwtraffic.js` и `_highway.html` (Лабораторията).
- `highway/construction-barrier, construction-light, light-curved-double, sign-highway-wide`, `roads/construction-barrier, construction-cone, light-square` — само с `?nashi_pat=0` (изключение: `online3d.js` още зарежда roads/ директно — онлайн режимът).
- `heavy/air/a320, cargo, regional, wide, wizz-a320` — само с `?nashi_letishte=0`.
- `heavy/ops/heli, heli-med, heli-pol` — само с `?nashi_heli=0`.
- `heavy/towers/*`, `heavy/trams/tram-silver`, `heavy/rail/catenary-mast, depot-shed`, `heavy/trucks/scania-r, volvo`, `heavy/trains/*` (32), `heavy/ships/*`, `heavy/boats/*` — само със съответния `=0` флаг.
- `heavy/lm/`: `fourts.glb` (ползва се fourts2), `bosphorus.glb` (bos-wide ВКЛ.), `caesars`, `gum`, `goldengate`, `timessq`, `grandcentral2`, `pyramid-giza`, `sphinx`, `vegassign`, `burj-lights`, `brandenburg3`, `empire3`, `chrysler3`, `colosseo3/4`, `opera2` и всички 34 от LM_MAP — само с `?lm_nashi=0` / `?nashi_ny=0`.
- `heavy/cars/fire-brigade.glb`, `fire-airport.glb`, `pol-*` в `cars/` (без `sirens/`) — sirens-real е ВКЛ., затова се теглят копията от `cars/sirens/` (изключение: ops картите ползват `cars/pol-charger, pol-belasco, amb-eu, amb-us, car-*` директно).
- `heavy/cars/amb-box, amb-van, amb-gaz` — заменени (NI_AMB) навсякъде освен в ops.

---

### Метод и ограничения
Статичен анализ: всички 526 GLB извън `assets/nashi` и `assets/_svaleni` → търсене на името в 299 JS модула → проверка на условията (feature флагове в `lab/approved.js`, URL флаговете на `*nashi*.js`, картата на подмените в `nashigrad.js` от `assets/nashi/*/*.json`). Без пускане на играта. Видимостта зависи и от града/зоната — приоритетът е преценка. Препоръка за проверка: мрежовият лог на играта (`assets/heavy/` заявки) в 3–4 града (Пловдив, Париж, Ню Йорк, курорт).
