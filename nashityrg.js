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
