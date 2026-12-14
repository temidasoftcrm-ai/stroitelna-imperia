// sluzh2nashi.js — 🚚🚌 nashi_sluzh2 (ТОП ★ 14.12, ПО ПОДРАЗБИРАНЕ; ?nashi_sluzh2=0 — старите):
// пътната помощ и училищният микробус → НАШИТЕ от Темида библиотеката (~/3D_biblioteka/nashi/prevozni, само четене; копията — assets/nashi/sluzh2/, LOD2)
//   • pp_platforma26 — лека платформа (вместо heavy/inc/tow-light) · pp_kran26 — тежка с кран (вместо tow-heavy, магистралата)
//     pp_kuka26 — класическа с кука (вместо towtruck; в града се редува с платформата) — incidents2.js tow() / towAnim()
//   • uchilishten_mikrobus25 — училищният микробус извън САЩ (вместо heavy/cars/bus-schoolvan) — vehmodels.js loadSchoolBuses
// Възлите (виж .json до всеки модел): wheel_* (колелата), body (един материал — onBeforeRender в towAnim), boom (стрелата / подемникът),
// kuka (отвес: rotation.x = −boom), platforma + platforma_plaz (наклон −0,407 рад и плъзгане 1,6 м назад), beacon_* (бурканите),
// lamp_head/tail/ind_* (vehmodels.js LAMP_RX). Мешовете са „m_<възел>“ — regex-ите /^wheel_/, /^beacon/ хващат само възлите.
// Микробусът: табелите nadpis_pred / nadpis_zad (UV 0..1 на лицето, v = 0 горе в glTF) + геометричният текст nadpis_*_tekst („УЧИЛИЩЕН“).
import * as THREE from 'three';
import { canvasTex } from './texdata.js';
export const NS2_ON = new URLSearchParams(location.search).get('nashi_sluzh2') !== '0';
const D = 'assets/nashi/sluzh2/';
export const NS2_TOW = { light: D + 'pp_platforma26_lod2.glb', heavy: D + 'pp_kran26_lod2.glb', hook: D + 'pp_kuka26_lod2.glb' };
export const NS2_SCHOOL = D + 'uchilishten_mikrobus25_lod2.glb';

// платформата (pp_platforma26): k = 0 (в покой) … 1 (наклонена и плъзната назад до земята) — първо се накланя, после се плъзга
const PLAT_TILT = -0.407, PLAT_SLIDE = 1.6;
// root — обвивката на влекача (wrapTo, още в покой); rig(tg) — една стъпка към tg; rig.deck(d) — котвата d (дете на root) → върху пода на платформата
export function ns2PlatRig(root) {
  let plat = null, plaz = null; root.traverse(o => { if (o.name === 'platforma') plat = o; else if (o.name === 'platforma_plaz') plaz = o; });
  if (!plat) return null; let k = 0;
  root.updateMatrixWorld(true); const inv = new THREE.Matrix4().copy(root.matrixWorld).invert(), deck = new THREE.Box3();
  plat.traverse(m => { if (m.isMesh && [].concat(m.material).some(q => q && q.name === 'rifel')) deck.expandByObject(m); });   // подът — рифеленият лист
  if (deck.isEmpty()) deck.setFromObject(plat); deck.applyMatrix4(inv);
  const rig = tg => { k += (tg - k) * 0.04; if (Math.abs(tg - k) < 1e-3) k = tg;
    plat.rotation.x = PLAT_TILT * Math.min(1, k * 1.6); if (plaz) plaz.position.z = -PLAT_SLIDE * Math.max(0, k * 1.6 - 0.6); return k; };
  // останките — на платформата (не теглени отзад): котвата на incidents.js / hwincidents.js / hwchase.js се мести върху пода, без наклон
  rig.deck = d => { if (d.userData.ns2Deck) return; d.userData.ns2Deck = 1; d.position.set((deck.min.x + deck.max.x) / 2, deck.max.y + 0.03, (deck.min.z + deck.max.z) / 2); d.rotation.set(0, 0, 0); d.updateMatrixWorld(true); };
  return rig;
}

// табелата за нашия микробус: платното в пропорциите на табелата (1,22 × 0,27 м ≈ 4,5 : 1), едър текст — без рамка (рамката е на модела)
export function ns2SignMat(txt) {
  const c = document.createElement('canvas'); c.width = 288; c.height = 64; const x = c.getContext('2d');
  x.fillStyle = '#f7c600'; x.fillRect(0, 0, 288, 64); x.strokeStyle = '#111'; x.lineWidth = 5; x.strokeRect(2.5, 2.5, 283, 59);
  x.fillStyle = '#111'; x.font = 'bold 48px sans-serif'; x.textAlign = 'center'; x.textBaseline = 'middle'; x.fillText(txt, 144, 35, 270);
  const t = canvasTex(c); t.colorSpace = THREE.SRGBColorSpace; return new THREE.MeshStandardMaterial({ map: t, roughness: 0.6 });
}
// училищният микробус: табелата по региона (материалът — canvas текстура) вместо вградения „УЧИЛИЩЕН“; mat = null — остава вграденият (bg)
export function ns2SchoolSign(sc, mat) {
  if (!mat) return sc; if (mat.map) { mat.map.flipY = false; mat.map.needsUpdate = true; }   // glTF UV: v = 0 — горният ред на платното
  const drop = []; sc.traverse(o => { if (/^nadpis_(pred|zad)$/.test(o.name)) o.traverse(m => { if (m.isMesh) m.material = mat; }); else if (/^nadpis_(pred|zad)_tekst$/.test(o.name)) drop.push(o); });
  for (const o of drop) o.removeFromParent();   // махнат (не скрит) — сливането на колите (veh-merge) не гледа visible
  return sc;
}
// светлините, които не са фар/стоп/мигач: третият стоп и заден ход — денем и нощем изгасени (собствено копие: материалът им е общ с фаровете/стоповете)
export function ns2SchoolLamps(sc) {
  sc.traverse(o => { if (o.isMesh && /^lampa_(stop3|zaden_hod)/.test(o.name)) o.material = [].concat(o.material).map(m => { const c = m.clone(); if (c.emissive) c.emissiveIntensity = 0; return c; })[0]; });
  return sc;
}

// 🏛️ nashi_sredizem (ТОП ★ 14.12, ПО ПОДРАЗБИРАНЕ; ?nashi_sredizem=0 — старият rome/it-sf-medkit, Sketchfab):
// средиземноморските сгради А (5 ет., охра, 20,3 м) и Б (6 ет., тераса, 22,4 м) — ~/3D_biblioteka/nashi/sgradi/sredizemni (само четене), копията — assets/nashi/sredizemni/ (_web, meshopt)
// ключове: it-sf-medkit (А) и it-sf-medkit-b (Б) — game.js mid-bld (midSouth, oldEu, regionTilt) и romenear.js (Рим / Италия). Свои цветове — без охрата на romePrep;
// стъклата — материал window_size_staklo (nightfloors „mk-medkit“). Балконите/тентите изместват рамката 0,26 м към +Z — placeBuilding центрира по рамката.
export const NSR_ON = new URLSearchParams(location.search).get('nashi_sredizem') !== '0';
export const NSR_FILES = { 'it-sf-medkit': 'assets/nashi/sredizemni/sgrada_sredizemna_a_web.glb', 'it-sf-medkit-b': 'assets/nashi/sredizemni/sgrada_sredizemna_b_web.glb' };
export const NSR_H10 = { 'it-sf-medkit': 20.3, 'it-sf-medkit-b': 22.4 };
export const nsrOurs = k => NSR_ON && !!NSR_FILES[k];
