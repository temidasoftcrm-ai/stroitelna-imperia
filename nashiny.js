// nashiny.js — 🗽 nashi_ny (14.12, САМО с ?nashi_ny=1; без флага — старото): НАШИТЕ уникални сгради (Темида библиотеката sgradi/unikalni → assets/nashi/unikalni)
// вместо свалените/Meshy и за забележителностите, които досега нямаха наш модел вързан:
//   Ню Йорк — 15-те нови сгради по истинските им места (lat/lon → картата, като One WTC/4 Times Square в game.js lmNy2Points), Таймс Скуеър (сглобката),
//             Гранд Сентрал (гарата в изгледа), Нюйоркската библиотека и ООН (запазените им парцели nypl / un), Бруклинският мост (между истинските кули);
//   Москва — ГУМ + Историческият музей (в една обвивка — cityplan2-3d.js я слага на мястото на ГУМ); Гиза — пирамидите и Сфинксът (giza.js);
//   Сан Франциско — Голдън Гейт (game.js ggPlace); Лас Вегас — Сизърс, MGM, табелата (landmarks.js).
// Нашите са в метри, Y нагоре, лицето към +Z; нощем — нощната карта (emissiveTexture) по часа (winK / floodK), без старите нощни „кърпежи“.
import * as THREE from 'three';
import { GLTFLoader } from 'three/addons/loaders/GLTFLoader.js';
import { MeshoptDecoder } from 'three/addons/libs/meshopt_decoder.module.js';   // нашите _web.glb са с meshopt

export const NNY = new URLSearchParams(location.search).get('nashi_ny') !== '0';   // ТОП 14.12 (075248_q, _2q) — по подразбиране
const BASE = 'assets/nashi/unikalni/', cache = {};
export const nnyLoad = n => cache[n] || (cache[n] = new GLTFLoader().setMeshoptDecoder(MeshoptDecoder).loadAsync(BASE + n + '.glb')
  .then(gl => { gl.scene.userData.nny = n; gl.scene.userData.nashiGrad = 'unikalni'; return nnyPrep(n, gl.scene); }).catch(e => { console.warn('nashi_ny', n, e && e.message); return null; }));
// нощната карта → светва нощем: emissive бяло, сила 0 (играта я вдига: winMats → night × winK); сенките
export function nnyNight(root, onMat, winK = 1.2) {
  const seen = new Set(); root.traverse(o => { if (!o.isMesh) return; o.castShadow = o.receiveShadow = true;
    for (const m of [].concat(o.material)) { if (!m || seen.has(m) || !m.emissiveMap) continue; seen.add(m); m.emissive = new THREE.Color(0xffffff); m.emissiveIntensity = 0; m.userData.winK = winK; m.userData.nny = 1; if (onMat) onMat(m); } });
  return [...seen];
}

// мостовете носят вода и брегове (плоскост на y ≈ 0…1 м по цялата дължина) — върху морето на играта се виждаха като тъмен правоъгълник: махат се
// триъгълниците, на които и трите върха са под yMax (м на модела); остават кулите, платното, кабелите и подходите
const LOW = { bruklin_most: 1.6, goldengate: 1.6, welcome_znak: 0.35 };   // табелата: без асфалтовата площадка 60 × 40 м (иначе табелата излиза мъничка в средата ѝ)
export function nnyPrep(n, root) {
  const yMax = LOW[n]; if (yMax == null || root.userData.nnyLow) return root; root.userData.nnyLow = 1; root.updateMatrixWorld(true);
  root.traverse(o => { if (!o.isMesh) return; const g = o.geometry, p = g.attributes.position, M = o.matrixWorld.elements, Y = i => M[1] * p.getX(i) + M[5] * p.getY(i) + M[9] * p.getZ(i) + M[13];
    const idx = g.index ? g.index.array : null, n3 = idx ? idx.length : p.count, keep = [];
    for (let t = 0; t < n3; t += 3) { const a = idx ? idx[t] : t, b = idx ? idx[t + 1] : t + 1, c = idx ? idx[t + 2] : t + 2; if (Y(a) < yMax && Y(b) < yMax && Y(c) < yMax) continue; keep.push(a, b, c); }
    g.setIndex(keep); const g2 = g.toNonIndexed(); g2.computeBoundingBox(); g2.computeBoundingSphere(); o.geometry = g2; });   // без индекс — кутията е само от останалите върхове
  return root;
}

// ---- Ню Йорк: новите забележителности (landmarkPlan2 ги строи като другите GLB_LM; размерите — от моделите, м)
// [ключ, наш модел, lat, lon, завъртане спрямо решетката на Манхатън (+z на модела = лицето; 0 — към даунтаун), кула (истински ръст като Емпайър — LM_PROP/LM_TALL),
//  мащаб × картата (4/3 → 0,6 от истинския: при ×0,45 ниските бяха „играчки“ до фона; по подразбиране 1)]
export const NNY_NY = [
  ['nyn_flatiron', 'flatiron', 40.74111, -73.98972, Math.PI, 1, 4 / 3],        // върхът (+z) — на север към Медисън Скуеър
  ['nyn_woolworth', 'woolworth', 40.71238, -74.00824, Math.PI / 2, 1],  // лицето — на изток към Бродуей / Сити Хол парк
  ['nyn_seagram', 'seagram', 40.75835, -73.97213, -Math.PI / 2, 1],     // площадът — на запад към Парк авеню
  ['nyn_citigroup', 'citigroup', 40.75856, -73.97028, 0, 1],
  ['nyn_park432', 'park432', 40.76168, -73.97195, Math.PI / 2, 1],      // към Парк авеню (изток)
  ['nyn_guggenheim', 'guggenheim', 40.78298, -73.95899, -Math.PI / 2, 0, 4 / 3],  // към Пето авеню (запад)
  ['nyn_met', 'met_muzei', 40.77942, -73.96323, -Math.PI / 2, 0, 4 / 3],        // стъпалата — към Пето авеню (запад)
  ['nyn_vessel', 'vessel', 40.75381, -74.00217, 0, 0, 4 / 3],
  ['nyn_sentral', 'sentral_park', 40.77402, -73.97085, 0, 0],            // парчето около терасата Бетезда (в зеленината на парка)
  ['nyn_arka', 'arka_vashington', 40.73116, -73.99717, Math.PI, 0, 4 / 3],      // арката гледа на север по Пето авеню
  ['nyn_pozharna', 'pozharna_ny', 40.71956, -74.00657, 0, 0, 4 / 3],
];
// запазените парцели от OSM (досега празни): библиотеката (5-о авеню/42-ра) и ООН — по ключа на точката
export const NNY_LOTS = { nypl: ['biblioteka_ny', Math.PI / 2, 0.42], un: ['oon', Math.PI / 2, 0.46] };   // [модел, завъртане, мащаб — колкото влиза напреки в парцела (51 / 85 м)]   // лицето — към 5-о авеню (изток) / към Ийст Ривър
export const NNY_BRIDGE = ['nyn_bruklin', 'bruklin_most'];
// отпечатъкът на модела в запазения парцел (за nnyLotsClear): по мащаба му, завъртян на π/2 — съседните служби по края не се броят
export const nnyFoot = at => { const L = NNY_LOTS[at.k]; if (!L) return [at.w, at.d]; const [sx, sz] = NNY_SIZE[L[0]], sw = Math.abs(Math.sin(L[1])) > 0.5, w = (sw ? sz : sx) * L[2], d = (sw ? sx : sz) * L[2]; return [w, d]; };
// размерите на моделите (x, z, височина, колко е под земята) — измерени от GLB (14.12)
export const NNY_SIZE = { flatiron: [37.3, 63, 91.3], woolworth: [54.4, 68, 242.2], seagram: [92, 109, 161.9, 0.4], citigroup: [150, 81, 283.5, 4.5], park432: [80, 126, 427.1],
  guggenheim: [76, 70, 39.4], met_muzei: [148, 154, 30.9], vessel: [70.8, 70.8, 47.7], sentral_park: [300.2, 250.5, 26.4, 0.96], arka_vashington: [89.5, 99.7, 23.5],
  pozharna_ny: [12.5, 29, 20.4], biblioteka_ny: [132, 116, 33.2], oon: [280, 152, 159.1], bruklin_most: [280, 1904, 87.9], welcome_znak: [60, 40, 9.7] };
const NNY_NM = { nyn_flatiron: 'Флатайрън', nyn_woolworth: 'Уулуърт Билдинг', nyn_seagram: 'Сийграм Билдинг', nyn_citigroup: 'Ситигруп Сентър', nyn_park432: '432 Парк авеню',
  nyn_guggenheim: 'Музеят Гугенхайм', nyn_met: 'Метрополитън музей', nyn_vessel: 'The Vessel', nyn_sentral: 'Сентрал парк — Бетезда', nyn_arka: 'Арката на Вашингтон Скуеър',
  nyn_pozharna: 'Пожарната Hook & Ladder 8', nyn_bruklin: 'Бруклинският мост', nypl: 'Нюйоркската обществена библиотека', un: 'Седалището на ООН' };
// landmarks.js: кой ключ → кой наш модел (отделен речник, LM_MAP не се пипа)
export const NNY_LM = { ...Object.fromEntries(NNY_NY.map(([k, n]) => [k, n])), nypl: 'biblioteka_ny', un: 'oon', nyn_bruklin: 'bruklin_most', vegassign: 'welcome_znak' };
export const NNY_KEYS = new Set([...NNY_NY.map(r => r[0]), 'nypl', 'un', 'nyn_bruklin']);

// game.js (lmNy2Points): точките на картата. add(k, x, z, fp) — като другите (решетката 0,506), xz(lat, lon) — с ny-south-compact; K — мащабът на картата
export function nnyNyPoints(P, add, xz, K) {
  for (const [k, n, la, lo, turn, , m = 1] of NNY_NY) { const [sx, sz] = NNY_SIZE[n], sw = Math.abs(Math.sin(turn)) > 0.5, [x, z] = xz(la, lo), q = K * m; add(k, x, z, sw ? [sz * q, sx * q] : [sx * q, sz * q]); }
  // Бруклинският мост: по линията между истинските кули (Манхатън / Бруклин; южно от плана — сгъстено), разстоянието между кулите на модела — 480 м
  const a = xz(40.70727, -73.99896), b = xz(40.70366, -73.99375), dx = b[0] - a[0], dz = b[1] - a[1], D = Math.hypot(dx, dz), k = D / 480, r = Math.atan2(dx, dz);
  const [bx, bz] = NNY_SIZE.bruklin_most; add(NNY_BRIDGE[0], (a[0] + b[0]) / 2, (a[1] + b[1]) / 2, [bx * k / 0.95, bz * k / 0.95]);   // landmarkPlan2: дългата страна × 0,95
  const L = P.landmarks.find(q => q.k === NNY_BRIDGE[0]); if (L) { L.rot = L.vrot = r; if (L.moved) { L.x -= L.moved[0]; L.z -= L.moved[1]; delete L.moved; } }   // по линията на кулите (не отместван от lm-no-overlap)
}
// game.js (след LM_CHRYSLER2): кои са извън списъка на града, ръстът (LM_REAL_H — моделът ограничава мащаба до този на картата), кулите — в истински ръст, завъртането
export function nnyGameCfg({ LM_EXTRA, LM_REAL_H, LM_PROP, LM_TALL, LM_TURN, LANDMARK_NM }) {
  for (const [k, n, , , turn, tall, m = 1] of NNY_NY) { LM_EXTRA.newyork.add(k); LM_REAL_H[k] = NNY_SIZE[n][2]; if (turn) LM_TURN[k] = turn; if (tall) { LM_PROP[k] = 1; LM_TALL.add(k); } else if (m !== 1) LM_PROP[k] = 0.45 * m; }
  for (const [k, [n, turn, m]] of Object.entries(NNY_LOTS)) { LM_EXTRA.newyork.add(k); LM_REAL_H[k] = NNY_SIZE[n][2]; LM_TURN[k] = turn; LM_PROP[k] = m; }   // библиотеката и ООН — колкото влизат в парцела
  LM_EXTRA.newyork.add(NNY_BRIDGE[0]);   // мостът — без ръст: мащабът е по дължината (fp)
  Object.assign(LANDMARK_NM, NNY_NM);
}
// landmarks.js: записите в GLB_LM (fit 15 — моделът се вписва по основата, h — пропорциите; gnd — колко е под земята, м на модела)
export function nnyGlbLm(GLB_LM, LM_ASP) {
  for (const [k, n] of Object.entries(NNY_LM)) { const [x, z, h, gnd] = NNY_SIZE[n]; LM_ASP[n] = h / Math.max(x, z); if (k === 'vegassign') continue;   // табелата — старият запис (мястото и размера)
    GLB_LM[k] = { h: 15 * LM_ASP[n], fit: 15, plate: 0x8a8580, floodK: 1.4, ...(gnd ? { gnd } : {}) }; }
}

// ---- изгледът на града (plan2): моделите, които се теглеха с плана — нашите вместо тях
const PLAN2 = { newyork: { 'lm-gc2': 'grand', 'lm-timessq': 'taim_skuear' }, moscow: { 'lm-gum': 'gum' } }, STRIP = {};
export function nnyPlan2Strip(PM) { for (const id in PLAN2) for (const k in PLAN2[id]) if (PM[id] && PM[id][k]) { delete PM[id][k]; (STRIP[id] ||= []).push(k); } }   // само каквото и досега се теглеше (флаговете на играта)
const wrap = (sc, f) => { const w = new THREE.Group(); w.add(sc); f(sc, w); w.userData = { ...sc.userData }; return w; };
export async function nnyPlan2Load(id, models, onMat) {
  await Promise.all((STRIP[id] || []).map(async k => { const n = PLAN2[id][k], src = await nnyLoad(n); if (!src) return; nnyNight(src, onMat, 1.2);
    if (k === 'lm-gc2') models[k] = wrap(src, sc => { sc.rotation.y = Math.PI; });   // terminiView върти NY гарата с π (лицето на Meshy е −z) — нашето е +z: предварително π
    else if (k === 'lm-gum') { const ist = await nnyLoad('istoricheski'); if (ist) nnyNight(ist, onMat, 1.2);   // cityplan2-3d: обвивката × K, завъртяна 0,82, лицето на стария — −x
      models[k] = wrap(src, (sc, w) => { sc.rotation.y = -Math.PI / 2; if (ist) { const c = ist.clone(true); c.position.set(-40.4, 0, -212.3); w.add(c); } }); }   // музеят: 55.7553 / 37.6178 спрямо ГУМ (55.7547 / 37.6215), в метри по рамката на обвивката, + ~70 м на СИ (иначе легна върху стената на Кремъл — тя е отдръпната от улиците); лицето — към Червения площад
    else { src.userData.nnyK = 0.45; models[k] = src; } }));
}
// cityplan2-3d.js: Таймс Скуеър — една сглобка по дългата ос на площада (вместо 4 копия на ъгловата сграда), × мащаба на картата; високата кула (−z) — на юг (даунтаун)
export function nnyTimesSq(L0, model, WIN) {
  const L = L0.vrot != null ? { ...L0, rot: L0.vrot } : L0, g = new THREE.Group(), o = model.clone(true); o.userData.extShared = 1;
  const w = new THREE.Group(); w.add(o); w.scale.setScalar(model.userData.nnyK || 0.45); w.rotation.y = L.rot + (L.d >= L.w ? Math.PI : Math.PI / 2); w.position.set(L.x, 0.02, L.z); g.add(w);
  model.traverse(m => { if (m.isMesh) for (const mt of [].concat(m.material)) if (mt && mt.userData.nny && WIN && !WIN.includes(mt)) WIN.push(mt); });
  return g;
}
// game.js ggPlace: Голдън Гейт — нашият (кулите на ±400 м, с двата бряга); от брега навътре в откритата вода, както стария
export function nnyGoldenGate(g, best, K0, alive, onMat) {
  nnyLoad('goldengate').then(src => { if (!src || !alive()) return; nnyNight(src, onMat, 1.3);
    const m = src.clone(true), b = new THREE.Box3().setFromObject(m), L = b.max.z - b.min.z, k = Math.min(K0, (best.w - 60) / (L - 60)), dx = Math.sin(best.t), dz = Math.cos(best.t);
    m.position.set(-(b.min.x + b.max.x) / 2, 0.05, -(b.min.z + b.max.z) / 2); const w = new THREE.Group(); w.add(m); w.scale.setScalar(k); w.rotation.y = best.t;   // водата на модела е на y = 0 — малко над морето
    w.position.set(best.sx + dx * (L * k / 2 - 40), 0, best.sz + dz * (L * k / 2 - 40)); g.add(w); g.userData.len = Math.round(L * k); g.userData.nny = 1; });
}
