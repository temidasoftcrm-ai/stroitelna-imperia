// dekor5nashi.js — 🗿 nashi_dekor5 (14.12, ТОП — по подразбиране; ?nashi_dekor5=0 — свалените): НАШИЯТ градски декор v2 (Темида библиотеката
// dekor/grad/{pametnici,parkovi_fontani,izgoreli}/<име>_v2_web.glb → assets/nashi/dekor5/) вместо сканираните от Sketchfab:
//   statues.js — 4-те фонтана (fn-*) и 4-те паметника (st-*) в парковете/по булевардите; firesim.js / fireruins.js — изгорелите сгради (heavy/burned/*).
// Нашите са в метри, Y нагоре, лицето +Z, основата y = 0 в средата; възлите — като v1 (Uplight — осветителите, voda — водата отделно); bbox ≈ старите → fitRuin мащабира както досега.
// Паметниците и фонтаните носят СВОЙ постамент/басейн — statues.js ги мащабира до целия им ръст (h), без добавения пиедестал/басейн на старите.
const P = new URLSearchParams(location.search);
export const D5 = P.get('nashi_dekor5') !== '0';
const BASE = 'assets/nashi/dekor5/';
// ключът в statues.js → [наш модел, ръстът му (м, с постамента/басейна)]
const ST = { 'fn-brno': ['fontan_park_stapalen_v2', 3.6], 'fn-wallace': ['fontan_park_polukrag_v2', 2.77], 'fn-artemis': ['fontan_park_figura_v2', 4.91], 'fn-observatoire': ['fontan_park_moderen_v2', 8.5],
  'st-napoleon': ['pametnik_konnik_v2', 7.39], 'st-ernst': ['pametnik_obelisk_v2', 8.5], 'st-masaryk': ['pametnik_byust_v2', 2.89], 'st-strauss': ['pametnik_figura_v2', 6.49] };
// statues.js SPEC: нашите — само ръстът (постаментът и басейнът са в модела)
export function d5Spec(SPEC) { if (!D5) return; for (const k in ST) SPEC[k] = { h: ST[k][1] }; }
// game.js (statNear): пълният път на нашия модел за ключа (иначе null — старият път)
export const d5StatueUrl = k => D5 && ST[k] ? BASE + ST[k][0] + '.glb' : null;
// firesim.js RUIN: висока → кулата, ниска → къщата, малка/разчистване → скелетът
export const D5_RUIN = { tower: BASE + 'izgoryala_kula_v2.glb', wood: BASE + 'izgoryala_kashta_v2.glb', frame: BASE + 'izgoryal_skelet_v2.glb' };
export const D5_FILES = [...Object.values(ST).map(([n]) => n), 'izgoryala_kula_v2', 'izgoryala_kashta_v2', 'izgoryal_skelet_v2'];
