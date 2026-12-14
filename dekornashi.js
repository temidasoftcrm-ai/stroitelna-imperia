// dekornashi.js — 🪑 dekor_nashi (13.12, ТОП ★ — по подразбиране; ?dekor_nashi=0 — старите): НАШИЯТ градски декор (Темида библиотеката dekor/grad, „декор град“)
// вместо свалените/процедурните: пейката в дворовете (yards-real: беше Sketchfab bench) и навесът на автобусните спирки (citybus.js: беше от кутии).
// GLB-тата са без вградени текстури: всички части ползват общия атлас atlas_dekor_grad.webp (2048 px, flipY = false) + normal — зарежда се тук.
// Спирката: модерна (dg_spirka_navess) на Запад/в големите градове, соц „пеперуда“ (dg_spirka_soc_peperuda) — на Изток (setShelterKind).
// Липсват в библиотеката (трябват нови модели): детски площадки (люлки, кула, малка), огради — желязна, бетонна ажурна, модерна.
import * as THREE from 'three';
export const DK_ON = new URLSearchParams(location.search).get('dekor_nashi') !== '0';   // ТОП ★ 13.12 — по подразбиране; ?dekor_nashi=0 — старите
const DIR = 'assets/nashi/dekor/';
let MAT = null;
function atlasMat() {
  if (MAT) return MAT; const L = new THREE.TextureLoader(), t = f => { const x = L.load(DIR + f); x.flipY = false; return x; };
  const map = t('atlas_dekor_grad.webp'); map.colorSpace = THREE.SRGBColorSpace;
  return (MAT = new THREE.MeshStandardMaterial({ name: 'dekor_grad', map, normalMap: t('atlas_dekor_grad_normal.webp'), roughness: 0.75, metalness: 0.05 }));
}
export const dress = sc => { sc.traverse(m => { if (m.isMesh) { const old = m.material; m.material = old && old.transparent ? Object.assign(atlasMat().clone(), { transparent: true, opacity: old.opacity ?? 0.4, depthWrite: false }) : atlasMat(); m.castShadow = true; m.receiveShadow = true; } }); return sc; };
export const DK = {};   // pejka, spirka, spirkaSoc → THREE.Object3D (основата в 0, лицето към +z)
export function loadDekorNashi(load) {
  const one = (k, f) => load(DIR + f + '.glb').then(g => { DK[k] = dress(g.scene); }).catch(e => console.warn('dekor_nashi', f, e && e.message));
  return Promise.all([one('pejka', 'dg_pejka_parkova'), one('spirka', 'dg_spirka_navess'), one('spirkaSoc', 'dg_spirka_soc_peperuda')]);
}
