// nashisgradi.js — 🏢 nashi-sgradi (одобрено 1.12; по подразбиране, ?nashi_sgradi=0 връща старото): НАШИТЕ панелни блокове
// (blender/nash_panelki.py + атлас blender/nash_atlas_imperia.py, по ~/Documents/Games/shared/3D_STANDART.md) вместо свалените модели
// в българските градове: всички блокове — ЕДИН материал (общ атлас), 174–1 730 △ на блок. Нощем — прозорците от нощната карта на атласа.
// Записът пази старото име на модела → без флага всичко е както преди.
import * as THREE from 'three';

export const NASHI_ON = new URLSearchParams(location.search).get('nashi_sgradi') !== '0';
// 🏢 panelki_iztok (13.12, ТОП ★ — по подразбиране, ?panelki_iztok=0 — свалените): извън БГ (Източна Европа, Русия — panelTilt 0,5) свалените панелни блокове
// (sf-blk-soviet, sf-blk-panel12) → нашите панелки; другите сгради там не се пипат (cityOk = 'panel')
// 🏢 panelki2 (13.12, ТОП ★ — по подразбиране, ?panelki2=0 — v1; корекция от Дъската 202532_q): v2 от blender/nash_panelki2.py — калканите на единичните секции
// и кулите с прозорци и истински тераси, на дългите — колона прозорци; отзад — истински тераси. Папка assets/nashi/panelki2 (v1 — panelki, непокътната)
const PDIR = new URLSearchParams(location.search).get('panelki2') === '0' ? 'panelki/' : 'panelki2/';   // ТОП ★ 13.12 (211701_q) — v2 по подразбиране; ?panelki2=0 — v1
export const PANEL_IZ = NASHI_ON && new URLSearchParams(location.search).get('panelki_iztok') !== '0';   // ТОП ★ 13.12 (заедно с v2) — по подразбиране; ?panelki_iztok=0 — свалените
const BASE = 'assets/nashi/';   // генераторите: blender/nash_atlas_imperia.py, blender/nash_panelki.py (изходът им се копира тук)
export const NASHI = [];   // [{ name, kind, w, d, h, tris }]
let MAT = null; const LOD_D = 230;
export function nashiMat() {
  if (MAT) return MAT;
  const tl = new THREE.TextureLoader(), map = tl.load(BASE + 'atlas_imperia.webp'), em = tl.load(BASE + 'atlas_imperia_nosht.webp');
  for (const t of [map, em]) { t.flipY = false; t.colorSpace = THREE.SRGBColorSpace; t.anisotropy = 4; }
  MAT = new THREE.MeshStandardMaterial({ name: 'nash_panel', map, emissiveMap: em, emissive: 0xffffff, emissiveIntensity: 0, roughness: 0.92, metalness: 0 });
  MAT.userData.winK = 0.95;   // dayNight: нощем emissiveIntensity = winK × нощта
  return MAT;
}
// load(url) → Promise<gltf> (зареждачът на играта); A — моделите на играта
export async function loadNashi(load, A) {
  const list = await (await fetch(BASE + PDIR + 'panelki.json', { cache: 'no-store' })).json(), mat = nashiMat();
  await Promise.all(list.map(b => load(BASE + PDIR + b.name + '.glb').then(g => {
    g.scene.traverse(m => { if (m.isMesh) { m.material = mat; m.castShadow = m.receiveShadow = true; } });
    const l0 = g.scene.getObjectByName('LOD0'), l1 = g.scene.getObjectByName('LOD1');   // LOD1: без терасите и входовете — отдалеч (> LOD_D м)
    if (l0 && l1) { const lod = new THREE.LOD(); l0.removeFromParent(); l1.removeFromParent(); l1.castShadow = false; lod.addLevel(l0, 0); lod.addLevel(l1, LOD_D); lod.userData.keep = true; g.scene.add(lod); }   // keep: citycull не ги слива (иначе двете нива се рисуват заедно)
    A['np-' + b.name] = g; NASHI.push({ ...b, name: 'np-' + b.name });
  }).catch(e => console.warn('nashi', b.name, e))));
  NASHI.sort((a, b) => a.name < b.name ? -1 : 1);
}
// кои свалени модели се подменят (панелните и обикновените жилищни блокове)
const SWAP = new Set(['sf-blk-soviet', 'sf-blk-panel12', 'sf-blk-oldbld', 'Building_Small_1', 'Building_Medium_2_001', 'Building_Large_2']);
const hash = s => { let h = 2166136261; for (let i = 0; i < s.length; i++) { h ^= s.charCodeAt(i); h = Math.imul(h, 16777619); } return h >>> 0; };
// → [име, мащаб] или null: блок, който се побира на парцела (maxW м), по хеш на парцела
export function nashiPick(n, lotId, maxW, cityOk) {
  if (!NASHI_ON || !cityOk || !NASHI.length || !(SWAP.has(n) || n.startsWith('np-'))) return null;
  if (cityOk === 'panel' && n !== 'sf-blk-soviet' && n !== 'sf-blk-panel12' && !n.startsWith('np-')) return null;   // panelki_iztok: само панелните
  if (n.startsWith('np-')) { const b = NASHI.find(q => q.name === n); return b ? [n, Math.min(1, maxW / Math.max(b.w, b.d))] : null; }
  const fit = NASHI.filter(b => Math.max(b.w, b.d) <= maxW * 1.08), L = fit.length ? fit : NASHI.filter(b => Math.max(b.w, b.d) <= 18);
  const b = L[hash('np:' + lotId + ':' + n) % L.length];
  return [b.name, Math.min(1, maxW / Math.max(b.w, b.d))];
}
