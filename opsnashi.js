// opsnashi.js — 🚨 nashi_ops (ТОП 14.12 — по подразбиране; ?nashi_ops=0 — старите): НАШИТЕ предмети в оперативните 3D карти
// (ops3d.js площадът/безредиците, opsfire.js пожарът, opsflood.js наводнението, opsrebuild.js, opsaid.js) и в гонката hwchase.js.
// Копията — assets/nashi/ops/ (от ~/3D_biblioteka/nashi: dekor/ops_si, prevozni/sluzhebni/ops_si, prevozni/povredeni/ops_si и /orbita22, /kremen22):
//   riot/dumpster → kontejner_smet (2,44 м), riot/trash-pile → boklak_kup, riot/burnt-police → policia_izgoryala (4,75 м),
//   riot/burnt-car-a/-b → orbita22_izgoryala / kremen22_izgoryala, riot/shield → shtit_bunt (лицето към +Z), ops/rescue-boat → spasitelna_lodka (носът към +Z),
//   ops/ladder-truck → pozharna_stalba (8,2 м; кабината към +Z; стълбата е възелът Ladder — opsfire.js я върти към балкона).
// Линейките amb-eu / amb-us → lineika23_eu / lineika23_us (_lod2, вече в assets/nashi/ind; 6,01 м; името към emergCar — не 'amb-eu', иначе CAR_FLIP я обръща).
// Дърветата trees/forest → нашите (assets/nashi/darveta, _lod2 + материалите от darvetanashi.js); trees/palms → palma_1..6 (под 1 хил. △).
// Бусът на силите на реда riot/riot-van → bus_bunt (v2, ТОП 14.12; 6,05 м, предницата към +Z; fitTo len 6 остава); сините лампи — възлите lampa_sinya_1/2 (onBeacons).
import { dnDress } from './darvetanashi.js';
export const ON_ON = new URLSearchParams(location.search).get('nashi_ops') !== '0';
const D = 'assets/nashi/ops/', DV = 'assets/nashi/darveta/', DI = 'assets/nashi/ind/';
const MAP = {
  'assets/heavy/riot/dumpster.glb': D + 'kontejner_smet_web.glb',
  'assets/heavy/riot/trash-pile.glb': D + 'boklak_kup_web.glb',
  'assets/heavy/riot/burnt-police.glb': D + 'policia_izgoryala_lod1.glb',
  'assets/heavy/riot/burnt-car-a.glb': D + 'orbita22_izgoryala_lod1.glb',
  'assets/heavy/riot/burnt-car-b.glb': D + 'kremen22_izgoryala_lod1.glb',
  'assets/heavy/riot/shield.glb': D + 'shtit_bunt_web.glb',
  'assets/heavy/ops/rescue-boat.glb': D + 'spasitelna_lodka_web.glb',
  'assets/heavy/ops/ladder-truck.glb': D + 'pozharna_stalba_lod1.glb',
  'assets/heavy/riot/riot-van.glb': D + 'bus_bunt_web.glb',
};
// старият път → нашият (без флага — същият)
export const onUrl = u => ON_ON && MAP[u] || u;
// истинските дължини (len за fitTo) — само където се различават от старите
const LEN = { dumpster: 2.44, 'burnt-police': 4.75, 'ladder-truck': 8.2 };
export const onLen = (k, len) => ON_ON && LEN[k] || len;
// изгорелите: нищо не свети (лентата на патрулката остана в модела — led_sin)
// 🚓 бусът bus_bunt: сините лампи на покрива (lampa_sinya_1/2) мигат вместо добавените топчета — всяка със свое копие на материала (own — освобождава се при затваряне);
// връща „лампи“ с visible (ops3d.js placeVehicles: B.forEach(s => s.visible = …)) — вкл. = силно светене, изкл. = почти угаснала (куполът остава видим)
export function onBeacons(v, own = x => x) {
  if (!ON_ON) return null; const L = [];
  for (const nm of ['lampa_sinya_1', 'lampa_sinya_2']) { const n = v.getObjectByName(nm); if (!n) continue;
    n.traverse(o => { if (!o.isMesh || !o.material || o.material.userData.onBeacon) return; const m = own(o.material.clone()); m.userData.onBeacon = 1; o.material = m;
      const k0 = m.emissiveIntensity || 1; L.push({ set visible(on) { m.emissiveIntensity = on ? k0 * 4 : k0 * 0.08; }, get visible() { return m.emissiveIntensity > k0; } }); }); }
  return L.length ? L : null;
}
export const onBurnt = sc => { if (!ON_ON) return sc; sc.traverse(o => { for (const m of o.material ? [].concat(o.material) : []) if (m.emissive) { m.emissive.setRGB(0, 0, 0); m.emissiveIntensity = 0; } }); return sc; };
// линейките: { model, len, name } — name за emergCar (CAR_FLIP)
const AMB = { eu: ['amb-eu', 7.2, 'lineika23_eu'], us: ['amb-us', 7.5, 'lineika23_us'] };
export const onAmb = reg => { const [old, len, nm] = AMB[reg]; return ON_ON ? { model: DI + nm + '_lod2.glb', len: 6.01, name: nm } : { model: 'assets/heavy/cars/' + old + '.glb', len, name: old }; };
// дърветата: шаблони (по едно дърво на файл) през load-а на картата; материалите — общите от darvetanashi.js
const FOREST = ['darvo_dab_0', 'darvo_buk_1', 'darvo_breza_2', 'darvo_dab_4', 'darvo_varba_0'], PALMS = ['palma_1', 'palma_2', 'palma_3', 'palma_4', 'palma_5', 'palma_6'];
const tpl = (load, L) => Promise.all(L.map(f => load(DV + f + '.glb'))).then(gs => gs.filter(Boolean).map(g => dnDress(g.scene)));
export const onForest = load => tpl(load, FOREST);
export const onPalms = load => tpl(load, PALMS);
// 🪜 автостълбата на pozharna_stalba: възелът Ladder (пивот в шарнира) към точка to (свят); u — колко е разгъната (0…1).
// stalba_2 се изтегля по локалната +Z (до ~6 м); ако и това не стига — Ladder се разтяга по Z (кошът — не).
const R0 = 7.3, EXT = 6.0;   // дължината в покой до края на коша и най-голямото изтегляне (мерки от модела)
export function onLadder(L, to, u, THREE) {
  const s2 = L.userData.s2 || (L.userData.s2 = L.getObjectByName('stalba_2')), kosh = L.userData.kosh || (L.userData.kosh = L.getObjectByName('kosh'));
  if (L.userData.z2 === undefined) L.userData.z2 = s2 ? s2.position.z : 0;
  const par = L.parent; par.updateMatrixWorld(true); const t = par.worldToLocal(to.clone()).sub(L.position), hz = Math.hypot(t.x, t.z);
  L.rotation.order = 'YXZ'; L.rotation.y = Math.atan2(t.x, t.z); L.rotation.x = -Math.atan2(t.y, hz) * Math.min(1, u * 2);
  const need = t.length() * u, ext = Math.max(0, Math.min(EXT, need - R0)), sz = Math.max(1, (need - ext) / R0);
  if (s2) s2.position.z = L.userData.z2 + ext / sz; L.scale.z = sz; if (kosh) { kosh.scale.z = 1 / sz; kosh.rotation.x = -L.rotation.x; }   // кошът — хоризонтален
}
export function onLadderRest(L) { L.rotation.set(0, 0, 0); L.scale.z = 1; const s2 = L.userData.s2, k = L.userData.kosh; if (s2 && L.userData.z2 !== undefined) s2.position.z = L.userData.z2; if (k) { k.scale.z = 1; k.rotation.x = 0; } }
