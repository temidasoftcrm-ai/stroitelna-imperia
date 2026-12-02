// nashityrg.js — ⛽ nashi-sgradi2 (одобрено 1.12, по подразбиране; ?nashi_sgradi2=0 — свалените от assets/_svaleni): НАШИТЕ търговски сгради — първо бензиностанциите
// (blender/nash_benzinostancia.py, варианти 0–4; атлас blender/nash_atlas_tyrg.py; марките IMPERIA PETROL и SOKOL PETROL — измислени).
// Един материал (общ атлас); нощем — нощната карта на атласа (emissiveIntensity = winK × нощта; играта — dayNight.winMats, магистралата — NF_MATS).
import * as THREE from 'three';
export const NASHI_SGR2 = new URLSearchParams(location.search).get('nashi_sgradi2') !== '0';
export const BENZ_VAR = { 'gas-big': 0, 'gas-green': 2, 'gas-lowpoly': 3, 'shop-petrol': 1, 'gas-hw2': 4 };   // кой вариант заменя кой свален модел
export const BENZ_SZ = { 0: [28, 24], 1: [24, 26], 2: [30, 24], 3: [26, 22], 4: [40, 32] };   // ширина × дълбочина (м)
let MAT = null;
export function tyrgMat() {
  if (MAT) return MAT;
  const tl = new THREE.TextureLoader(), map = tl.load('assets/nashi/atlas_tyrg.webp'), em = tl.load('assets/nashi/atlas_tyrg_nosht.webp');
  for (const t of [map, em]) { t.flipY = false; t.colorSpace = THREE.SRGBColorSpace; t.anisotropy = 4; }
  MAT = new THREE.MeshStandardMaterial({ name: 'nash_tyrg', map, emissiveMap: em, emissive: 0xffffff, emissiveIntensity: 0, roughness: 0.85, metalness: 0 });
  MAT.userData.winK = 1.6; MAT.userData.nfK = 1.6; return MAT;
}
// load(url) → Promise<gltf>; връща gltf с THREE.LOD (LOD0 отблизо, LOD1 > 230 м), всички мешове — с общия материал
export function loadBenz(load, v) {
  return load(`assets/nashi/tyrg/np_benz_${v}.glb`).then(g => {
    const mt = tyrgMat(); g.scene.traverse(o => { if (o.isMesh) { o.material = mt; o.castShadow = o.receiveShadow = true; } });
    const l0 = g.scene.getObjectByName('LOD0'), l1 = g.scene.getObjectByName('LOD1');
    if (l0 && l1) { const lod = new THREE.LOD(); l0.removeFromParent(); l1.removeFromParent(); l1.castShadow = false; lod.addLevel(l0, 0); lod.addLevel(l1, 230); lod.userData.keep = true; g.scene.add(lod); }
    return g;
  });
}

// 🏪 nashi-tyrg (одобрено 1.12, по подразбиране; ?nashi_tyrg=0 — свалените от assets/_svaleni/shops): квартални магазини (blender/nash_tyrg_sgradi.py — magazin 0–4: „ЗОРА“, „ЛИПА“ с жилищен етаж,
// „РОЗА“ с ъглов вход и реклама, аптека „ЗДРАВЕ“, НОН-СТОП) и супермаркети (super 0–2: ЖИТО, НОВА, ПАЗАР 365) — атлас №2 (nash_atlas_tyrg2.py)
export const NASHI_TYRG = new URLSearchParams(location.search).get('nashi_tyrg') !== '0';
export const TYRG2 = [...[0, 1, 2, 3, 4].map(k => ['np-mag-' + k, 'magazin_' + k]), ...[0, 1, 2].map(k => ['np-sup-' + k, 'super_' + k])];
let MAT2 = null;
export function tyrg2Mat() {
  if (MAT2) return MAT2;
  const tl = new THREE.TextureLoader(), map = tl.load('assets/nashi/atlas_tyrg2.webp'), em = tl.load('assets/nashi/atlas_tyrg2_nosht.webp');
  for (const t of [map, em]) { t.flipY = false; t.colorSpace = THREE.SRGBColorSpace; t.anisotropy = 4; }
  MAT2 = new THREE.MeshStandardMaterial({ name: 'nash_tyrg2', map, emissiveMap: em, emissive: 0xffffff, emissiveIntensity: 0, roughness: 0.85, metalness: 0 });
  MAT2.userData.winK = 1.4; MAT2.userData.nfK = 1.4; return MAT2;
}
export function loadTyrg2(load, name) {
  return load(`assets/nashi/tyrg2/np_${name}.glb`).then(g => {
    const mt = tyrg2Mat(); g.scene.traverse(o => { if (o.isMesh) { o.material = mt; o.castShadow = o.receiveShadow = true; } });
    const l0 = g.scene.getObjectByName('LOD0'), l1 = g.scene.getObjectByName('LOD1');
    if (l0 && l1) { const lod = new THREE.LOD(); l0.removeFromParent(); l1.removeFromParent(); l1.castShadow = false; lod.addLevel(l0, 0); lod.addLevel(l1, 230); lod.userData.keep = true; g.scene.add(lod); }
    return g;
  });
}
const hs = s => { let h = 2166136261; for (let i = 0; i < s.length; i++) { h ^= s.charCodeAt(i); h = Math.imul(h, 16777619); } return h >>> 0; };
// свалените магазини → нашите (по хеш на парцела); building-a…h — всеки трети става магазин (останалите — офисите, част 2)
export function tyrgSwap(A, lot, n) {
  if (!NASHI_TYRG || !lot) return n; const h = hs('ty:' + lot.id), ok = k => A[k] ? k : n;
  if (n === 'shop-corner') return ok('np-mag-' + [0, 1, 2][h % 3]);
  if (n === 'shop-24') return ok('np-mag-4');
  if (n === 'shop-pharmacy') return ok('np-mag-3');
  if (n === 'shop-super') return lot.plan && Math.min(lot.w, lot.d) >= 30 ? ok('np-sup-' + (h % 3)) : ok('np-mag-' + [0, 2][h % 2]);   // супермаркетът с паркинга е ~36 × 40 м — на малък парцел става квартален магазин (иначе се смалява)
  if (/^building-[a-h]$/.test(n) && h % 3 === 0) return ok('np-mag-' + (h >>> 3) % 5);
  return n;
}

// 🏢 nashi-ofis (одобрено 2.12, по подразбиране; ?nashi_ofis=0 — старите от assets/_svaleni): нашите офиси (blender/nash_tyrg_sgradi.py ofis 0–12: еталонът + 4 облика × 4/5/6 етажа)
// и търговски центрове (tc 0–2: МОЛ ИМПЕРИЯ, ОРБИТА, ЛАЗУР) — атлас №3 (nash_atlas_ofis.py). Замяната е само при рисуването (записът пази старото име).
export const NASHI_OFIS = new URLSearchParams(location.search).get('nashi_ofis') !== '0';
// свалените офиси (blocks2) и молът — в assets/_svaleni; с флага не се зареждат, а ключовете им сочат нашите (за избора на парцелите)
export const OF_SVALENI = new Set(['office2', 'office5', 'office6', 'pp-office']);
export const OF_ZA = { 'b2-office2': 'np-of-6', 'b2-office5': 'np-of-5', 'b2-office6': 'np-of-9', 'b2-pp-office': 'np-of-0', 'shop-mall': 'np-tc-0' };
export const OF_FL = { 4: [0, 1, 2, 3, 4], 5: [5, 6, 7, 8], 6: [9, 10, 11, 12] };
export const OFISI = [...Array.from({ length: 13 }, (_, k) => ['np-of-' + k, 'ofis_' + k]), ...[0, 1, 2].map(k => ['np-tc-' + k, 'tc_' + k])];
let MAT3 = null;
export function ofisMat() {
  if (MAT3) return MAT3;
  const tl = new THREE.TextureLoader(), map = tl.load('assets/nashi/atlas_ofis.webp'), em = tl.load('assets/nashi/atlas_ofis_nosht.webp');
  for (const t of [map, em]) { t.flipY = false; t.colorSpace = THREE.SRGBColorSpace; t.anisotropy = 4; }
  MAT3 = new THREE.MeshStandardMaterial({ name: 'nash_ofis', map, emissiveMap: em, emissive: 0xffffff, emissiveIntensity: 0, roughness: 0.8, metalness: 0 });
  MAT3.userData.winK = 1.4; MAT3.userData.nfK = 1.4; return MAT3;
}
export function loadOfis(load, name) {
  return load(`assets/nashi/ofisi/np_${name}.glb`).then(g => {
    const mt = ofisMat(); g.scene.traverse(o => { if (o.isMesh) { o.material = mt; o.castShadow = o.receiveShadow = true; } });
    const l0 = g.scene.getObjectByName('LOD0'), l1 = g.scene.getObjectByName('LOD1');
    if (l0 && l1) { const lod = new THREE.LOD(); l0.removeFromParent(); l1.removeFromParent(); l1.castShadow = false; lod.addLevel(l0, 0); lod.addLevel(l1, 230); lod.userData.keep = true; g.scene.add(lod); }
    return g;
  });
}
// старите офиси (blocks2, Sketchfab/poly.pizza) → нашите по височина; building-a…h, които не станаха магазини (tyrgSwap взема всеки трети) — всички стават офиси
// (4 етажа; в центъра/бизнес зоната — 5–6); молът → търговски център (само ако се побира — mallOk)
const OF_OLD = { 'b2-pp-office': 4, 'b2-office5': 5, 'b2-office2': 5, 'b2-office3': 6, 'b2-office6': 6 };
export function ofisSwap(A, lot, n, mallOk) {
  if (!NASHI_OFIS || !lot) return n; const h = hs('of:' + lot.id), ok = k => A[k] ? k : n, pick = fl => ok('np-of-' + OF_FL[fl][(h >>> 4) % OF_FL[fl].length]);
  if (n === 'shop-mall') return mallOk ? ok('np-tc-' + h % 3) : n;
  if (OF_OLD[n]) return pick(OF_OLD[n]);
  if (/^building-[a-h]$/.test(n)) return pick((lot.zone === 'center' || lot.zone === 'business') ? 5 + (h >>> 9) % 2 : 4);
  return n;
}
