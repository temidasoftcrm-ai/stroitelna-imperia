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
