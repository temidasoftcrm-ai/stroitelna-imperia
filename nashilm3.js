// nashilm3.js — 🏛️ nashi_lm3 (14.12, ТОП — по подразбиране; ?nashi_lm3=0 — старите): още НАШИ уникални сгради (Темида библиотеката sgradi/unikalni →
// assets/nashi/unikalni/<име>.glb, _web — meshopt, атласът и нощната карта са вградени) вместо Meshy/Sketchfab/скана:
//   Ню Йорк — 4 Таймс Скуеър, Уайтхол, анексът, 500 Пето авеню, 605 Парк авеню, силуетът на Манхатън (възлите — със старите имена), островът Либърти (liberty2);
//   Лас Вегас — „Старлайт“ (Планет Холивуд), „Вента“ (Вдара), Парис, Космополитън, Ария, Ню Йорк-Ню Йорк, MGM (lvHotel — без lvstrip-hotels.glb и lvNight2), Луксор;
//   Азия — Шанхайската кула, Скайтри, Марина Бей Сандс, Супердърветата, „Платното“ (Бурж ал Араб — със своя остров);
//   Европа — Галата, Синята джамия, Парламентът и „Св. Стефан“ (Будапеща), Райхстагът и телевизионната кула (Берлин), Витториано, Сен Лазар (изгледът, plan2),
//   кметството на Филаделфия, античният стадион (Пловдив); Чикаго — Уилис тауър. Дракула — dracula.js (D3_DRAKULA).
// Механизмът — като nashi_lm2 / lm_nashi (landmarks.js lmNash/lmNm/LM_ASP): пътят на нашите (glbLm) мащабира по основата (fit), ръстът = fit × LM_ASP.
// Тук: ръстът в мярката на модела остава СТАРИЯТ (C.h × sy) — fit = h / LM_ASP; така всички места, които мащабират групата с готови числа
// (SPECIAL_LM f·H/15, sgBay 195/20 и ×2,2, LM_SEC_SCALE, LM_MAIN_SCALE), дават същия ръст както досега, а основата е по истинските пропорции.
// Нощ — нощната карта (emissiveMap → flood), без старите нощни „кърпежи“ (onLoad: berlinLights, cityhallNight, stadiumWall, nyTowerLights, superLights,
// skyParkLights, willisLights, luxorBeam; nightfloors: manhattan, lazare2, galata2, ststephen…).
import * as THREE from 'three';
import { GLTFLoader } from 'three/addons/loaders/GLTFLoader.js';
import { MeshoptDecoder } from 'three/addons/libs/meshopt_decoder.module.js';

export const NLM3 = new URLSearchParams(location.search).get('nashi_lm3') !== '0';
const BASE = 'assets/nashi/unikalni/', cache = {};
export const nlm3Load = n => cache[n] || (cache[n] = new GLTFLoader().setMeshoptDecoder(MeshoptDecoder).loadAsync(BASE + n + '.glb')
  .then(gl => { gl.scene.userData.nlm3 = n; gl.scene.userData.nashiGrad = 'unikalni'; return gl.scene; }).catch(e => { console.warn('nashi_lm3', n, e && e.message); return null; }));

// landmarks.js: вид → наш модел (отделен речник, LM_MAP не се пипа)
export const NLM3_LM = {
  fourts: 'fourts_nash', whitehall: 'whitehall_nash', nyannex: 'nyannex_nash', fifth500: 'fifth500_nash', park605: 'park605_nash', manhattan: 'manhattan_silueta_nash', liberty2: 'liberty',
  luxor: 'luxor_nash',
  shtower: 'shanghai_kula_nash', skytree: 'skytree_kula_nash', mbs3: 'mbs_sgrada_nash', supertrees: 'supertrees_nash', burjarab: 'platno_hotel_nash',
  galata2: 'galata_kula_nash', mosque: 'dzhamiya_nash', parliament: 'parlament_bud_nash', ststephen: 'ststefan_nash', reichstag2: 'rayhstag_nash', fernsehturm2: 'fernsehturm_nash',
  vittoriano2: 'vittoriano_nash', cityhall: 'kmetstvo_fil_nash', romanstadium: 'stadion_plovdiv_nash', willis: 'willis_nash',
};
// височина / по-голямата страна на основата — измерено от GLB (14.12); Луксор — без лъча (luxor_luch до 407 м), пирамидата 109,5 м върху площад 480 м;
// fourts — с мачтата (351 м; тялото 247), Платното — със своя остров (R 76 м)
const ASP = { fourts_nash: 5.2077, whitehall_nash: 1.6204, nyannex_nash: 1.8987, fifth500_nash: 4.7571, park605_nash: 1.2974, liberty: 0.545, luxor_nash: 109.9 / 480,
  shanghai_kula_nash: 3.3351, skytree_kula_nash: 5.777, mbs_sgrada_nash: 0.5218, supertrees_nash: 0.255, platno_hotel_nash: 2.0571,
  galata_kula_nash: 3.3432, dzhamiya_nash: 0.5715, parlament_bud_nash: 0.3581, ststefan_nash: 0.9412, rayhstag_nash: 0.3236, fernsehturm_nash: 9.6829,
  vittoriano_nash: 0.4867, kmetstvo_fil_nash: 1.0376, stadion_plovdiv_nash: 0.1088, willis_nash: 4.1247 };
const SPEC15 = new Set(['parliament', 'ststephen', 'reichstag2', 'fernsehturm2', 'romanstadium']);   // game.js SPECIAL_LM: мащаб f·H/15 → ръстът на модела = 15
const GND = { burjarab: 4 };
// Шанхайската кула: моделът носи площад 190 м — по ръста (LM_BYH), основата за площада на града — старата (fit 14 на тялото), иначе lm-fit-sq я смаляваше
const BYH = { shtower: 14 };
// Супердърветата: моделът носи поляна 200 × 160 м — с h 25 (×2,2 в sgBay) излизаше 216 м, по-широка от поляната на насипа (168 м); h 19 → ~165 м, дърветата ~50 м
const HK = { supertrees: 19 };
const FLOOD = { fourts: 0.9, whitehall: 0.8, nyannex: 0.8, fifth500: 0.9, park605: 0.8 };   // нощем: нощната карта на НЙ кулите е гъста (почти всички прозорци) — по-меко от 1,4, колкото съседите   // м на модела под земята: бреговата стена на острова (до −4 м) — горе y = 0 стъпва на острова на играта

// landmarks.js (до nlm2GlbLm): пропорциите, ръстът (старият), основата, gnd; liberty2 — по ръста (LM_BYH); манхатън — решетката (gridOf) с h/fit както досега
export function nlm3GlbLm(GLB_LM, LM_ASP, LM_BYH) {
  Object.assign(LM_ASP, ASP); LM_BYH.add('liberty2');
  for (const [k, n] of Object.entries(NLM3_LM)) { const C = GLB_LM[k]; if (!C || k === 'manhattan' || k === 'liberty2') continue;
    const h = SPEC15.has(k) ? 15 : HK[k] || C.h * (C.sy || 1), E = { ...C, h, fit: BYH[k] || h / ASP[n] }; if (BYH[k]) LM_BYH.add(k); delete E.sy; delete E.file; E.floodK = FLOOD[k] || Math.min(C.floodK || 1.4, 0.85);   /* нощната карта носи осветената фасада — с 1,3–1,4 фасадите излизаха бели (14.12 в играта) */ if (GND[k]) E.gnd = GND[k]; else delete E.gnd; GLB_LM[k] = E; }
  if (GLB_LM.luxor) GLB_LM.luxor.nashLoad = luxorNight;
  if (GLB_LM.liberty2) GLB_LM.liberty2.nashLoad = libertyNash;
}
// Луксор: лъчът (възел luxor_luch) — само нощем; надписът — над пирамидата, не над лъча
function luxorNight(w, g) {
  const beam = w.getObjectByName('luxor_luch'), body = w.getObjectByName('luxor'); if (!beam) return; beam.visible = false;
  if (body && g.userData.sign) { g.updateMatrixWorld(true); const b = new THREE.Box3().setFromObject(body).applyMatrix4(new THREE.Matrix4().copy(g.matrixWorld).invert()); g.userData.sign.position.y = b.max.y + 4; }
  const prev = g.userData.sparkle; g.userData.sparkle = (t, night) => { prev && prev(t, night); beam.visible = night > 0.05; };
}
// островът Либърти: нашият модел носи острова (земята до ~4 м, звездата на Форт Ууд, пиедестала, статуята — 93,3 м) в един меш.
// osm-edge (Ню Йорк, LM_SPOT … top): на истинския остров — земята на модела се маха (триъгълниците под 4,2 м), моделът стъпва с y = 4,2 на top;
// иначе — основата на водата на картата (seaY −1,2, както стария)
const ISLE_Y = 4.2;
function libertyNash(w, g) {
  const base = w.position.y, sk = w.scale.y; let cut = false, sy = 0, py = NaN, it;
  const sit = () => { const top = g.userData.isleTop; if (g.scale.y === sy && g.position.y === py && top === it) return; sy = g.scale.y; py = g.position.y; it = top;
    if (top != null && !cut) { cut = true; w.updateMatrixWorld(true); const inv = new THREE.Matrix4().copy(w.matrixWorld).invert();
      w.traverse(o => { if (!o.isMesh) return; const M = new THREE.Matrix4().multiplyMatrices(inv, o.matrixWorld), m = M.elements, p = o.geometry.attributes.position, Y = i => m[1] * p.getX(i) + m[5] * p.getY(i) + m[9] * p.getZ(i) + m[13];
        const idx = o.geometry.index ? o.geometry.index.array : null, n3 = idx ? idx.length : p.count, keep = [], yb = ISLE_Y;   // в рамката на w (м на модела, основата y = 0)
        for (let t = 0; t < n3; t += 3) { const a = idx ? idx[t] : t, b = idx ? idx[t + 1] : t + 1, c = idx ? idx[t + 2] : t + 2; if (Y(a) < yb && Y(b) < yb && Y(c) < yb) continue; keep.push(a, b, c); }
        const g2 = o.geometry.clone(); g2.setIndex(keep); o.geometry = g2; }); }
    // y на модела (м) × sk — в групата; групата е ×sy и на py: точката y = ISLE_Y (или основата) → top (или водата)
    const lift = top != null ? ISLE_Y * sk : 0, sea = top != null ? top : -1.2; w.position.y = base - lift + (sea - py) / (sy || 1); };
  const prev = g.userData.sparkle; g.userData.sparkle = (t, night) => { prev && prev(t, night); sit(); };
  sit();
}

// game.js (след ny-lm-heights): истинският ръст по нашите модели; без общия прожектор (LM_FLOOD) на 4 Таймс Скуеър и 500 Пето
export function nlm3GameCfg({ LM_REAL_H, LM_FLOOD, LM_TURN, nyHeights }) {
  if (LM_TURN) delete LM_TURN.vittoriano2;   // нашият Витториано: стълбите са +z — без старото π (14.12 в играта с π се виждаше гърбът)
  // 4 Таймс Скуеър: 247 м до покрива, с мачтата 351 (моделът е с мачтата) → ръстът на модела; ny-lm-heights — целта 170 м до покрива
  Object.assign(LM_REAL_H, { fourts: nyHeights ? 170 * 351 / 247 : 351, fifth500: nyHeights ? 175 : 214, whitehall: 91, nyannex: 130, park605: 63.6, galata2: 67, liberty2: 93.3, luxor: 109.5 });
  if (LM_FLOOD) { delete LM_FLOOD.fourts; delete LM_FLOOD.fifth500; }
}
// game.js SPECIAL_LM: античният стадион — [ръст, дължина, ширина] по нашия модел (84,5 × 81,4 × 9,2 м), ръстът — колкото стария (7,7 м)
export function nlm3Special(SP) {
  const r = SP.plovdiv; if (Array.isArray(r) && r[0] === 'romanstadium') { const q = 7.7 / 9.2; r[1] = 7.7; r[2] = 84.5 * q; r[3] = 81.4 * q; }
}

// ---- Лас Вегас (landmarks.js lvHotel): хотелите — наши вместо възлите от скана (lvstrip-hotels.glb не се тегли); групата в играта е ×0,4 / ×0,7
// [модел, мащаб, завъртане, y-поправка]: Старлайт и Вента — в координатите на скана (север −z), мащаб 1; другите — ~0,6 и лицето (+z) към Стрипа
// Парис/Космополитън/Ария/НЙ-НЙ: напреки ×0,6 (моделите носят площади/подиуми 400–460 м), на височина ×1 — истинският ръст като скана (14.12 в играта: ×0,6 навсякъде излизаха наполовина по-ниски от скана)
// (Парис и MGM са на източната страна → −π/2, на запад; Космополитън, Ария, Ню Йорк-Ню Йорк — на западната → +π/2); MGM — както nashi_ny (lvNashMgm)
const LV = { planethollywood: ['starlight_nash', 1, 0], vdara: ['venta_nash', 1, 0], paris: ['paris_nash', 0.6, -Math.PI / 2, 1 / 0.6], cosmopolitan: ['cosmopolitan_nash', 0.6, Math.PI / 2, 1 / 0.6],
  aria: ['aria_nash', 0.6, Math.PI / 2, 1 / 0.6], nyny: ['nyny_nash', 0.6, Math.PI / 2, 1 / 0.6], mgmgrand: ['mgm', 0.9, -Math.PI / 2, 0.4 / 0.7] };
export const nlm3LvHas = nm => NLM3 && !!LV[nm];
export function nlm3LvHotel(nm, g, flood) {
  const [n, s, r, ky = 1] = LV[nm];
  nlm3Load(n).then(src => { if (!src) return; const m = src.clone(true); m.scale.set(s, s * ky, s); m.rotation.y = r;
    m.traverse(o => { if (!o.isMesh) return; o.castShadow = o.receiveShadow = true; for (const mt of [].concat(o.material)) if (mt && mt.emissiveMap && !flood.includes(mt)) { mt.emissive = new THREE.Color(0xffffff); mt.emissiveIntensity = 0; mt.userData.floodK = 1.4; flood.push(mt); } });
    g.add(m); if (g.userData.sign) g.userData.sign.position.y = new THREE.Box3().setFromObject(m).max.y + 6; });
}

// ---- силуетът на Манхатън (landmarks.js manhattanTowers): частите нощем — нощната карта (winMats: нощ × winK), без prepNightFloors('manhattan')
const seenM = new Set();
export function nlm3NightPart(part, winK = 1.2) {
  part.traverse(o => { if (!o.isMesh) return; for (const m of [].concat(o.material)) { if (!m || seenM.has(m) || !m.emissiveMap) continue; seenM.add(m);
    m.emissive = new THREE.Color(0xffffff); m.emissiveIntensity = 0; m.userData.winK = winK; if (window.__lmNight) window.__lmNight(m); } });
}

// ---- изгледът на града (plan2): Сен Лазар — нашият вместо lm/lazare2.glb (без nightfloors 'lazare2')
const PLAN2 = { paris: { 'lm-lazare2': 'lazar_nash' } }, STRIP = {};
export function nlm3Plan2Strip(PM) { for (const id in PLAN2) for (const k in PLAN2[id]) if (PM[id] && PM[id][k]) { delete PM[id][k]; (STRIP[id] ||= []).push(k); } }
export async function nlm3Plan2Load(id, models, onMat) {
  await Promise.all((STRIP[id] || []).map(async k => { if (models[k]) return; const src = await nlm3Load(PLAN2[id][k]); if (!src) return;
    if (!src.userData.nlm3Night) { src.userData.nlm3Night = 1; const seen = new Set(); src.traverse(o => { if (!o.isMesh) return; o.castShadow = o.receiveShadow = true;
      for (const m of [].concat(o.material)) { if (!m || seen.has(m) || !m.emissiveMap) continue; seen.add(m); m.emissive = new THREE.Color(0xffffff); m.emissiveIntensity = 0; m.userData.winK = 0.7; if (onMat) onMat(m);   /* 14.12: с 1,2 цялата гара светеше бяла */ } }); }
    // terminiView: квадратният модел се завърта на π/2, ако x > z (130 × 126) — лицето с часовника (+z) щеше да гледа встрани; z × 1,05 → x < z, без завъртане
    const w = new THREE.Group(); w.add(src); src.scale.z = 1.05; w.userData = { ...src.userData }; models[k] = w; }));
}
