// nashilib.js — 🏛️ nashi_lib (14.12, трета вълна; потребителят: „да“ — по подразбиране, ?nashi_lib=0 връща свалените): СГРАДИТЕ И ДЕКОРЪТ, за които
// вече имаме НАШИ модели (в играта или в Темида библиотеката ~/3D_biblioteka/nashi), вместо свалените (Kenney/Sketchfab) — docs/CHUZHDI_MODELI_1412.md:
//   В1 небостъргачите commercial(2)/building-skyscraper-a…e → sgradi/neboster;  В15 commercial/building-a…h → нашите магазини/офиси (tyrg2, ofisi),
//   houses/building-type-a/b → нашите къщи;  В4 modular/building-sample-* → тесните градски къщи (sgradi/gradski), kashti;  Д9 holiday/bench → dg_pejka_parkova;
//   Д10 holiday/tree → смърч;  Д11 holiday/lantern → lamp_istoricheski;  Д13 nature/rock_* → priroda/kamani;  Д14 detail-parasol → dekor/plazh/chadar;
//   Е2 nature/tree_palm*, tree_pineTallA, tree_default_fall → palma_*, darvo_bor, darvo_dab. (В3 хотелите — nashigrad.js LIB_ZA; В2 — nlPick по-долу.)
// Подмяната е при ЗАРЕЖДАНЕТО (game.js load, online3d.js): играта иска сваления файл и получава нашия модел, вписан в КУТИЯТА на сваления
// (същото място, посока +z, основа долу, еднакъв мащаб) — model(n, s), fitScale, realScaleK… смятат както досега. Ключовете в A и записите — същите.
import * as THREE from 'three';
import { GLTFLoader } from 'three/addons/loaders/GLTFLoader.js';
import { MeshoptDecoder } from 'three/addons/libs/meshopt_decoder.module.js';
import { ngLoadNamed } from './nashigrad.js';
import { loadOfis, loadTyrg2 } from './nashityrg.js';
import { kashtiMat } from './nashikashti.js';
import { dress as dkDress } from './dekornashi.js';
import { dnDress } from './darvetanashi.js';

export const NL_ON = new URLSearchParams(location.search).get('nashi_lib') !== '0';
// небостъргачите: етажите на нашите са в атласа (neboster.json floors) — в играта ръстът е етажите × 3,5 м (до границата на квартала, game.js nlSkyH);
// ПО ПОДРАЗБИРАНЕ (избор на потребителя 14.12): ръстът на старите (realH: 30–90 м по поръчката, гъсти етажи); ?nl_sky=1 — истински етажи ×3,5 м с таван по квартал
export const NL_SKY = NL_ON && new URLSearchParams(location.search).get('nl_sky') === '1';
const NEB_FL = { neb_zlato: 38, neb_toplo: 52, neb_violet: 52, neb_srebro: 52, neb_sin: 48 };
const N = 'assets/nashi/';
const GL = new GLTFLoader(); GL.setMeshoptDecoder(MeshoptDecoder);
const load0 = url => GL.loadAsync(url);
// кутиите на свалените (Blender/GLB min–max, единиците на модела): [w, h, d, minX, minY, minZ]
const OLD = {
  'commercial/building-skyscraper-a': [1.24, 3.378, 1.24, -0.62, 0, -0.62], 'commercial/building-skyscraper-b': [1.24, 3.586, 1.24, -0.62, 0, -0.62],
  'commercial/building-skyscraper-c': [1.24, 6.209, 1.24, -0.62, 0, -0.62], 'commercial2/building-skyscraper-d': [1.24, 2.213, 1.181, -0.62, 0, -0.59],
  'commercial2/building-skyscraper-e': [0.853, 2.559, 1.24, -0.426, 0, -0.62],
  'commercial/building-a': [2, 0.793, 0.598, -1, 0, -0.299], 'commercial/building-b': [2, 1.485, 1.961, -1, 0, -0.98], 'commercial/building-c': [1.988, 1.984, 2, -0.994, 0, -1],
  'commercial/building-d': [2, 2.207, 1.885, -1, 0, -0.943], 'commercial/building-e': [2, 0.775, 1.021, -1, 0, -0.511], 'commercial/building-f': [2, 0.892, 1.728, -1, 0, -0.864],
  'commercial/building-g': [0.722, 0.534, 2, -0.361, 0, -1], 'commercial/building-h': [2, 0.566, 1.081, -1, 0, -0.54],
  'houses/building-type-a': [1.703, 1.126, 2, -0.851, 0, -1], 'houses/building-type-b': [2, 0.84, 1.123, -1, 0, -0.562],
  'modular/building-sample-tower-a': [1.1, 1.547, 1.701, -0.55, 0, -1.151], 'modular/building-sample-tower-c': [1.1, 2.314, 2.357, -0.55, 0, -1.807],
  'modular/building-sample-tower-d': [1.1, 2.314, 2.252, -0.55, 0, -1.702], 'modular/building-sample-house-c': [2, 1.188, 1.516, -1, 0, -0.758],
  'commercial2/detail-parasol-a': [0.346, 0.29, 0.4, -0.173, 0, -0.2], 'commercial2/detail-parasol-b': [0.346, 0.29, 0.4, -0.173, 0, -0.2],   // h 0,45 → 0,29: resortview ги слага ×9 — нашият чадър ~2,6 м (сваленият ставаше 4 м)
  'nature/tree_palm': [0.935, 1.515, 1.013, -0.468, -0.05, -0.506], 'nature/tree_palmBend': [0.935, 1.38, 1.013, -0.468, -0.05, -0.506],
  'nature/tree_palmTall': [1.034, 1.356, 1.034, -0.517, -0.05, -0.515], 'nature/tree_palmDetailedTall': [1.463, 1.423, 1.463, -0.731, -0.05, -0.729],
  'nature/tree_pineTallA': [0.386, 1.53, 0.392, -0.179, -0.05, -0.194], 'nature/tree_default_fall': [0.755, 1.708, 0.654, -0.378, -0.05, -0.327],
  'nature/rock_largeA': [0.785, 0.45, 1.015, -0.392, -0.05, -0.508], 'nature/rock_smallA': [0.361, 0.3, 0.361, -0.18, -0.05, -0.18],   // h 0,26/0,19 → 0,45/0,3: нашият валун е по-обел — в кутията (box) е ~1 м висок, не 1,4 м
  'holiday/tree': [1.19, 1.92, 1.19, -0.595, 0, -0.595], 'holiday/bench': [1.12, 0.504, 0.405, -0.56, 0, -0.202], 'holiday/lantern': [0.335, 2.3, 0.151, -0.278, 0, -0.076],
};
// стар файл → [вид, наш модел, как се вписва]: box — изцяло в кутията (по най-тясната ос), h — по височината, w — по най-широката хоризонтална мярка;
// at0 — в началото на координатите на сваления (лампата: стълбът е в 0, рамото — встрани)
const ZA = {
  'commercial/building-skyscraper-a': ['ng', 'neboster/neb_zlato', 'box'], 'commercial/building-skyscraper-b': ['ng', 'neboster/neb_toplo', 'box'],
  'commercial/building-skyscraper-c': ['ng', 'neboster/neb_violet', 'box'], 'commercial2/building-skyscraper-d': ['ng', 'neboster/neb_srebro', 'box'],
  'commercial2/building-skyscraper-e': ['ng', 'neboster/neb_sin', 'box'],
  'commercial/building-a': ['tyrg2', 'magazin_0', 'box'], 'commercial/building-b': ['ofis', 'ofis_0', 'box'], 'commercial/building-c': ['ofis', 'ofis_5', 'box'],
  'commercial/building-d': ['ofis', 'ofis_9', 'box'], 'commercial/building-e': ['tyrg2', 'magazin_1', 'box'], 'commercial/building-f': ['tyrg2', 'magazin_2', 'box'],
  'commercial/building-g': ['tyrg2', 'magazin_3', 'box'], 'commercial/building-h': ['tyrg2', 'magazin_4', 'box'],
  'houses/building-type-a': ['kashta', 'kashta_iztochnoevr_02', 'box'], 'houses/building-type-b': ['kashta', 'kashta_iztochnoevr_01', 'box'],
  // курортът без избран хотел (resortview: редица от 5 „кули“ ×7,2 през 7,9 м): тесните градски къщи — при ×7,2 излизат в истински ръст (×0,8–1,0)
  'modular/building-sample-tower-a': ['ng', 'gradski/gradska_kashta_us_01', 'box'], 'modular/building-sample-tower-c': ['ng', 'gradski/gradska_kashta_eu_02', 'box'],
  'modular/building-sample-tower-d': ['ng', 'gradski/gradska_kashta_us_02', 'box'], 'modular/building-sample-house-c': ['kashta', 'kashta_sredizemnomorski_01', 'box'],
  'commercial2/detail-parasol-a': ['vc', 'plazh/chadar_0', 'h'], 'commercial2/detail-parasol-b': ['vc', 'plazh/chadar_1', 'h'],
  'nature/tree_palm': ['vc', 'darveta/palma_1', 'h'], 'nature/tree_palmBend': ['vc', 'darveta/palma_2', 'h'], 'nature/tree_palmTall': ['vc', 'darveta/palma_3', 'h'],
  'nature/tree_palmDetailedTall': ['vc', 'darveta/palma_4', 'h'], 'nature/tree_pineTallA': ['darvo', 'darvo_bor_0', 'h'], 'nature/tree_default_fall': ['darvo', 'darvo_dab_0', 'h'],
  'nature/rock_largeA': ['kamak', 'kamak_valchest_granit_lod1', 'box'], 'nature/rock_smallA': ['kamak', 'kamak_valchest_granit_lod1', 'box'],
  'holiday/tree': ['darvo', 'darvo_smarch_0', 'h'], 'holiday/bench': ['dekor', 'dg_pejka_parkova', 'w'], 'holiday/lantern': ['lampa', 'lamp_istoricheski_00', 'h', 'at0'],
};
const rel = url => { const m = /assets\/((?:commercial2?|houses|modular|nature|holiday)\/[^/]+)\.glb$/.exec(url || ''); return m ? m[1] : null; };
export const nlHas = url => NL_ON && !!ZA[rel(url)];
export const nlKeys = () => Object.keys(ZA);   // за проверка (__dbg)
let KAM = null; const kamMat = () => { if (KAM) return KAM; const t = new THREE.TextureLoader().load(N + 'kamani/kamani_base_1k.webp'); t.flipY = false; t.colorSpace = THREE.SRGBColorSpace; t.anisotropy = 4;
  return (KAM = new THREE.MeshStandardMaterial({ name: 'nash_kamani', map: t, roughness: 0.95, metalness: 0 })); };   // атласът 4096 → 1024 (камъните са дребни; без normal/orm)
let LAMPI = null;
const meshes = (sc, f) => { sc.traverse(m => { if (m.isMesh) f(m); }); return sc; };
// нашият модел в метри (основа ~0, лице +z) — Promise<Object3D>
function ours(kind, n) {
  if (kind === 'ng') { const [g, nm] = n.split('/'); return ngLoadNamed(g, nm, load0); }   // нашите сгради: LOD0/LOD1, материалът на групата (нощна карта, гасне с часа)
  if (kind === 'ofis') return loadOfis(load0, n).then(g => g.scene);
  if (kind === 'tyrg2') return loadTyrg2(load0, n).then(g => g.scene);
  if (kind === 'kashta') return Promise.all([load0(N + 'kashti/' + n + '.glb'), load0(N + 'kashti/' + n + '_lod1.glb').catch(() => null)]).then(([g, g1]) => {
    const mat = kashtiMat(); meshes(g.scene, m => { m.material = mat; m.castShadow = m.receiveShadow = true; });
    const l0 = g.scene.getObjectByName('LOD0'), l1 = g1 && (g1.scene.getObjectByName('LOD1') || g1.scene);
    if (l0 && l1) { meshes(l1, m => { m.material = mat; m.castShadow = false; m.receiveShadow = true; }); const lod = new THREE.LOD(); l0.removeFromParent(); l1.removeFromParent(); lod.addLevel(l0, 0); lod.addLevel(l1, 180); lod.userData.keep = true; g.scene.add(lod); }
    return g.scene; });
  if (kind === 'darvo') return load0(N + 'darveta/' + n + '.glb').then(g => meshes(dnDress(g.scene), m => { m.castShadow = true; m.receiveShadow = true; }));
  if (kind === 'dekor') return load0(N + 'dekor/' + n + '.glb').then(g => dkDress(g.scene));
  if (kind === 'kamak') return load0(N + 'kamani/' + n + '.glb').then(g => meshes(g.scene, m => { m.material = kamMat(); m.castShadow = m.receiveShadow = true; }));
  if (kind === 'lampa') return (LAMPI ||= Promise.all([load0(N + 'nashi_lampi.glb'), import('./streetreal.js')])).then(([g, sr]) => {
    const o = g.scene.getObjectByName(n); if (!o) throw new Error('няма ' + n); const c = o.clone(true); c.position.set(0, 0, 0);
    meshes(c, m => { const lit = /light/i.test(m.material?.name || ''); m.material = lit ? (sr.lampMats()[1] || m.material) : sr.nashiUlicaAtlas(); m.castShadow = !lit; }); return c; });   // абажурът — топлата лампа на улиците (свети нощем)
  return load0(N + n + '.glb').then(g => meshes(g.scene, m => { m.castShadow = true; m.receiveShadow = true; }));   // vc — цвят по върховете / вградени материали
}
// вписва нашия в кутията на сваления: еднакъв мащаб, центърът (или началото — at0) и основата като при сваления
function fitOld(src, ob, how, at0) {
  const inner = new THREE.Group(); inner.add(src); inner.updateMatrixWorld(true);
  const b = new THREE.Box3().setFromObject(inner), s = b.getSize(new THREE.Vector3()), c = b.getCenter(new THREE.Vector3());
  const [w, h, d, x0, y0, z0] = ob, kh = h / Math.max(1e-6, s.y), kw = Math.max(w, d) / Math.max(1e-6, s.x, s.z);
  const k = how === 'h' ? kh : how === 'w' ? kw : Math.min(kh, w / Math.max(1e-6, s.x), d / Math.max(1e-6, s.z));
  inner.scale.setScalar(k);
  inner.position.set((at0 ? 0 : x0 + w / 2) - c.x * k, y0 - b.min.y * k, (at0 ? 0 : z0 + d / 2) - c.z * k);
  const root = new THREE.Group(); root.add(inner); return root;
}
const CACHE = new Map();
const DBG = globalThis.__nashiLib = { on: NL_ON, loaded: {}, picks: {}, gradski: () => Object.keys(GRS) };   // проверка в конзолата: кои свалени са подменени, кои избори на nlPick
// url на сваления → Promise<{ scene }> (gltf-подобен); scene.userData.nashiLib — нашият модел (game.js: без нощните „кърпежи“ и без tall.js)
export function nlLoad(url) {
  const r = rel(url); if (CACHE.has(r)) return CACHE.get(r);
  const [kind, n, how, opt] = ZA[r];
  const p = ours(kind, n).then(src => {
    const root = fitOld(src, OLD[r], how, opt === 'at0');
    DBG.loaded[r] = n; root.userData = { url, nashiLib: n, ...(NEB_FL[n.split('/')[1]] ? { nlFloors: NEB_FL[n.split('/')[1]] } : {}), ...(kind === 'ng' ? { nashiGrad: n.split('/')[0] } : {}) };
    return { scene: root, animations: [] };
  });
  CACHE.set(r, p); return p;
}

// ---- В2: nashiPick за всички градове — нашите градски сгради (sgradi/gradski) вместо свалените жилищни Building_* (Kenney/без запис) и панелните
// блокове извън Източна Европа (там панелките са на nashisgradi.js). Регионално: eu — Европа (вкл. Изтока за Building_*), us — САЩ/Канада/Океания,
// all — Азия, Африка, Латинска Америка, Близкия изток (модерните: средни, високи, офиси, ъглови). В България — както досега (nashiPick → панелките).
const GR = {
  eu: { s: ['gradska_kashta_eu_01', 'gradska_kashta_eu_02', 'aglova_eu_01'], m: ['zhilishtna_eu_01', 'zhilishtna_eu_02', 'aglova_eu_01'], l: ['sredna_01', 'sredna_02', 'visoka_01'] },
  us: { s: ['gradska_kashta_us_01', 'gradska_kashta_us_02', 'brownstone_01', 'brownstone_02'], m: ['walkup_us_01', 'zhilishtna_us_01', 'aglova_us_01'], l: ['visoka_02', 'sredna_02', 'visoka_01'] },
  all: { s: ['aglova_eu_01', 'ofis_01'], m: ['sredna_01', 'ofis_01', 'ofis_02'], l: ['sredna_02', 'visoka_01', 'visoka_02'] },
};
const SZ = { Building_Small_1: 's', Building_Medium_2_001: 'm', Building_Large_2: 'l', 'sf-blk-soviet': 'm', 'sf-blk-panel12': 'l' };
const GRS = {};   // name → { w, d, h } (gradski.json)
const hash = s => { let h = 2166136261; for (let i = 0; i < s.length; i++) { h ^= s.charCodeAt(i); h = Math.imul(h, 16777619); } return h >>> 0; };
// game.js: зарежда нашите градски сгради в A['nl-<име>'] (веднъж, при старта)
export async function nlLoadGradski(A, load) {
  if (!NL_ON) return;
  const list = await fetch(N + 'gradski/gradski.json', { cache: 'no-store' }).then(r => r.json()).catch(() => []);
  const need = new Set(Object.values(GR).flatMap(o => Object.values(o).flat()));
  await Promise.all(list.filter(b => need.has(b.name)).map(b => ngLoadNamed('gradski', b.name, load || load0).then(sc => { GRS[b.name] = { w: b.w, d: b.d, h: b.h }; A['nl-' + b.name] = { scene: sc }; }).catch(e => console.warn('nashi_lib', b.name, e && e.message))));
}
// → [ключ в A, мащаб] или null. reg: 'eu' | 'us' | 'all'; tilt — panelTilt на града (1 — България: не пипаме; 0,5 — Изток: само Building_*)
export function nlPick(n, lotId, maxW, reg, tilt) {
  if (!NL_ON || tilt >= 1 || !SZ[n]) return null;
  if (tilt > 0 && (n === 'sf-blk-soviet' || n === 'sf-blk-panel12')) return null;   // Източна Европа: панелните — nashisgradi (PANEL_IZ)
  const all = (GR[reg] || GR.all)[SZ[n]].filter(k => GRS[k]); if (!all.length) return null;
  const fit = all.filter(k => Math.max(GRS[k].w, GRS[k].d) <= maxW * 1.08), L = fit.length ? fit : all;
  const k = L[hash('nl:' + lotId + ':' + n) % L.length]; DBG.picks[n + '→' + k] = (DBG.picks[n + '→' + k] || 0) + 1;
  return ['nl-' + k, Math.min(1, maxW / Math.max(GRS[k].w, GRS[k].d))];
}
