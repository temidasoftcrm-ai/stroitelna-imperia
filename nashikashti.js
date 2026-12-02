// nashikashti.js — 🏡 nashi-kashti (2.12; по подразбиране, ?nashi_kashti=0 връща свалените от assets/_svaleni/houses2|houses3): НАШИТЕ къщи
// (blender/nashi_kashti.py + атлас blender/nash_atlas_kashti.py, по ~/Documents/Games/shared/3D_STANDART.md) вместо свалените (houses2/houses3):
// три стила — източноевропейски (iztochnoevr), американски (amerikanski), средиземноморски (sredizemnomorski); всяка къща е цял парцел
// (къща + двор + ограда), 1 материал (общ атлас), нощем прозорците светят от нощната карта (dayNight.winMats, winK).
// Записът пази старото име на модела → без флага всичко е както преди.
import * as THREE from 'three';

export const NK_ON = new URLSearchParams(location.search).get('nashi_kashti') !== '0';
const BASE = 'assets/nashi/kashti/';
export const NK = [];   // [{ name ('nk-…'), stil, w, d, h, lot: [w, d], tris }]
let MAT = null; const LOD_D = 180;
export function kashtiMat() {
  if (MAT) return MAT;
  const tl = new THREE.TextureLoader(), map = tl.load(BASE + 'atlas_kashti.webp'), em = tl.load(BASE + 'atlas_kashti_nosht.webp');
  for (const t of [map, em]) { t.flipY = false; t.colorSpace = THREE.SRGBColorSpace; t.anisotropy = 4; }
  MAT = new THREE.MeshStandardMaterial({ name: 'nash_kashti', map, emissiveMap: em, emissive: 0xffffff, emissiveIntensity: 0, roughness: 0.85, metalness: 0 });
  MAT.userData.winK = 1.4;   // dayNight: нощем emissiveIntensity = winK × нощта
  return MAT;
}
// load(url) → Promise<gltf>; A — моделите на играта
export async function loadKashti(load, A) {
  const list = await (await fetch(BASE + 'kashti.json', { cache: 'no-store' })).json(), mat = kashtiMat();
  await Promise.all(list.map(b => load(BASE + b.name + '.glb').then(g => {
    g.scene.traverse(m => { if (m.isMesh) { m.material = mat; m.castShadow = m.receiveShadow = true; } });
    const l0 = g.scene.getObjectByName('LOD0');
    return load(BASE + b.name + '_lod1.glb').then(g1 => {   // LOD1 — отдалеч
      const l1 = g1.scene.getObjectByName('LOD1') || g1.scene; l1.traverse(m => { if (m.isMesh) { m.material = mat; m.castShadow = false; m.receiveShadow = true; } });
      if (l0) { const lod = new THREE.LOD(); l0.removeFromParent(); l1.removeFromParent(); lod.addLevel(l0, 0); lod.addLevel(l1, LOD_D); lod.userData.keep = true; g.scene.add(lod); }
    }).catch(() => {}).then(() => { A['nk-' + b.name] = g; NK.push({ ...b, name: 'nk-' + b.name, stil: b.stil || 'iztochnoevr' }); });
  }).catch(e => console.warn('nashi-kashti', b.name, e))));
  NK.sort((a, b) => a.name < b.name ? -1 : 1);
}
const hash = s => { let h = 2166136261; for (let i = 0; i < s.length; i++) { h ^= s.charCodeAt(i); h = Math.imul(h, 16777619); } return h >>> 0; };
// стилът по държавата: САЩ/Канада/Океания — американски; Средиземно море, Латинска Америка, арабските страни, Африка — средиземноморски; иначе — източноевропейски
export const kashtaStil = (cc, sets) => sets.us.has(cc) ? 'amerikanski' : sets.med.has(cc) ? 'sredizemnomorski' : 'iztochnoevr';
// → [име, мащаб] (в метри; смалена само ако парцелът е по-малък) или null
export function kashtaPick(lotId, maxW, stil) {
  if (!NK_ON || !NK.length) return null;
  let L = NK.filter(b => b.stil === stil); if (!L.length) L = NK.filter(b => b.stil === 'iztochnoevr'); if (!L.length) L = NK;
  const fit = L.filter(b => Math.max(b.lot[0], b.lot[1]) <= maxW * 1.12), P = fit.length ? fit : L;
  const b = P[hash('nk:' + lotId) % P.length];
  return [b.name, Math.min(1, maxW / Math.max(b.lot[0], b.lot[1]))];
}
