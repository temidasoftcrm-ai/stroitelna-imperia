// nashilm2.js — 🏛️ nashi_lm2 (14.12, ТОП — по подразбиране; ?nashi_lm2=0 — старите): още НАШИ уникални сгради (Темида библиотеката
// sgradi/unikalni/{london,istanbul,moskva} → assets/nashi/unikalni/<име>.glb, _web — meshopt, атласът и нощната карта са вградени) вместо Meshy:
//   Лондон — Уестминстърският дворец (westminster3 / parliament2) + нашият Биг Бен отделно на (−139, 31) спрямо двореца;
//   Истанбул — Сюлеймание, Кулата на девойката, гара Хайдарпаша (GLB_LM), Босфорският мост (изгледът на града, plan2);
//   Москва — МГУ (GLB_LM mgu; kotel остава на стария файл — crop не работи по наш път), Кремъл (kremlin2.js: стени и кули, дворецът, катедралите — възлите със същите имена).
// Механизмът — като lm_nashi / nashi_ny (landmarks.js lmNash/lmNm/LM_ASP): мащабът по основата (fit), ръстът = fit × LM_ASP, нощта — нощната карта (emissiveMap),
// без старите нощни „кърпежи“ (nightfloors maiden/westm, haydarpasaNight, lmNight kremlin/bosphorus, kr3_*).
import * as THREE from 'three';
import { GLTFLoader } from 'three/addons/loaders/GLTFLoader.js';
import { MeshoptDecoder } from 'three/addons/libs/meshopt_decoder.module.js';

export const NLM2 = new URLSearchParams(location.search).get('nashi_lm2') !== '0';
const BASE = 'assets/nashi/unikalni/', cache = {};
const load = n => cache[n] || (cache[n] = new GLTFLoader().setMeshoptDecoder(MeshoptDecoder).loadAsync(BASE + n + '.glb')
  .then(gl => { gl.scene.userData.nlm2 = n; gl.scene.userData.nashiGrad = 'unikalni'; return gl.scene; }).catch(e => { console.warn('nashi_lm2', n, e && e.message); return null; }));

// landmarks.js: вид → наш модел (отделен речник, LM_MAP не се пипа)
export const NLM2_LM = { westminster3: 'westminster_nash', parliament2: 'westminster_nash', suleymaniye2: 'suleymaniye_nash', maiden2: 'kula_devoyka_nash', haydarpasa2: 'haydarpasa_nash', mgu: 'mgu_nash' };
// размерите (x, z, височина над земята, колко е под земята — м на модела), измерени от GLB (14.12); Уестминстър — заедно с Биг Бен (x −152…130)
const SIZE = { westminster_nash: [282, 130.3, 106, 1], suleymaniye_nash: [150, 88, 76, 1.2], kula_devoyka_nash: [54.4, 30.8, 26.5], haydarpasa_nash: [68, 118, 41.6, 1], mgu_nash: [344, 180, 240.2, 0.6] };
const BIGBEN = [-139, 31];
const FLOOD_K = { mgu_nash: 0.75 };   // нощем: МГУ — нощната карта осветява цялата фасада, при 1,4 излизаше бяло петно (14.12, в играта)
const WIN_K = { kreml_katedrali_nash: 0.8, kreml_dvorec_nash: 0.9 };   // Кремъл: Сенатът и дворецът — по-слабо (бяха прегорели), стената и кулите — 1,2
const BOS_WIDE = 2.2;   // Босфорският мост: × напреки (z) — старият bos-wide беше 2,9× (14.12: проверено в играта — 1× се губи отдалеч)   // westminster_nash.json bigben_mesto: центърът на кулата спрямо двореца (основата y = 0)

// landmarks.js (до nnyGlbLm): пропорциите (lmH преди зареждането) и колко е под земята; старите onLoad/crop не се ползват по нашия път
export function nlm2GlbLm(GLB_LM, LM_ASP) {
  for (const [k, n] of Object.entries(NLM2_LM)) { const [x, z, h, gnd] = SIZE[n]; LM_ASP[n] = h / Math.max(x, z); if (!GLB_LM[k]) continue;
    GLB_LM[k] = { ...GLB_LM[k], h: 15 * LM_ASP[n], fit: 15, ...(FLOOD_K[n] ? { floodK: FLOOD_K[n] } : {}) }; if (gnd) GLB_LM[k].gnd = gnd; else delete GLB_LM[k].gnd; }
}
// landmarks.js loadLm: сцената на модела; Уестминстър — дворецът + Биг Бен (общ корен; glbLm го центрира по общата кутия)
export function nlm2Load(n) {
  if (n !== 'westminster_nash') return load(n);
  return cache.__westm || (cache.__westm = Promise.all([load(n), load('bigben')]).then(([pal, bb]) => { if (!pal) return null;
    const g = new THREE.Group(); g.add(pal.clone(true)); if (bb) { const b = bb.clone(true); b.position.set(BIGBEN[0], 0, BIGBEN[1]); g.add(b); }
    g.userData = { nlm2: n, nashiGrad: 'unikalni' }; return g; }));
}

// game.js (след nnyGameCfg): истинският ръст — по нашите модели
export function nlm2GameCfg({ LM_REAL_H }) {
  Object.assign(LM_REAL_H, { suleymaniye2: 76, haydarpasa2: 41.6, maiden: 23, westminster3: 106, parliament2: 106 });   // Уестминстър: кулата Виктория 106 м с пилона (Биг Бен — 98) → истински мащаб × K
}

// ---- изгледът на града (plan2): Кремъл и Босфорският мост — нашите вместо файловете от PLAN2_MODELS
const PLAN2 = { moscow: { 'kr-parts': 'kreml_dvorec_nash', 'kr-spass': 'kreml_steni_nash', 'kr-wall': 'kreml_steni_nash', 'kr-inner': 'kreml_katedrali_nash' }, istanbul: { 'lm-bosphorus': 'bosfor_most_nash' } }, STRIP = {};
export function nlm2Plan2Strip(PM) { for (const id in PLAN2) for (const k in PLAN2[id]) if (PM[id] && PM[id][k]) { delete PM[id][k]; (STRIP[id] ||= []).push(k); } }   // само каквото и досега се теглеше (lm-kremlin2/3)
// нощната карта → светва нощем (winMats → night × winK); маркерът lmNight — lmNight() (cityplan2-3d, мостът) прескача сцената; materialът носи nny → kremlin2.js прескача lmNightInst
function night(root, onMat, winK) {
  const seen = new Set(); root.userData.lmNight = 1; root.traverse(o => { if (!o.isMesh) return; o.castShadow = o.receiveShadow = true;
    for (const m of [].concat(o.material)) { if (!m || seen.has(m) || !m.emissiveMap) continue; seen.add(m); m.emissive = new THREE.Color(0xffffff); m.emissiveIntensity = 0; m.userData.winK = winK; m.userData.nny = 1; if (onMat) onMat(m); } });
}
export async function nlm2Plan2Load(id, models, onMat) {
  await Promise.all((STRIP[id] || []).map(async k => { if (models[k]) return; const n = PLAN2[id][k], src = await load(n); if (!src) return; if (!src.userData.nlm2Night) { src.userData.nlm2Night = 1; night(src, onMat, WIN_K[n] || 1.2); }
    if (k === 'lm-bosphorus') { src.traverse(o => { if (o.isMesh) for (const m of [].concat(o.material)) if (m) m.fog = false; });   // bos-visible: мостът е на 1,3–1,9 км (мъглата свършва ~0,5 км) — без мъгла, без потъмняването (атласът е наш)
      const w = new THREE.Group(); w.add(src); src.scale.z = BOS_WIDE; w.userData = { ...src.userData, bosVis: 1, lmNight: 1 }; models[k] = w; return; }   // като bos-wide: напреки по-широк (отдалеч платното и кулите бяха тънка линия); дължината (x) — от бряг до бряг в cityplan2-3d
    models[k] = src; }));   // kr-spass и kr-wall — една и съща сцена (kremlin2.js взима възлите по име)
}
