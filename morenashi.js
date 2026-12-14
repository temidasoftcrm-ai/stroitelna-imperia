// morenashi.js — 🌊 nashi_more (ТОП ★ 14.12 — по подразбиране; ?nashi_more=0 — старите): НАШИТЕ мостове v2, яхти v2 и кран „лебед“ v2
// от Темида библиотеката (~/3D_biblioteka/nashi — само за четене; копията са в assets/nashi/more/ и assets/nashi/korabi/).
//  • мостовете (bridges-real): каменен с 3 арки (модул 56 м, повтаря се) вместо heavy/bridge/stone; висящ „Железен пролив“ —
//    компактният (530 м) за по-късите проливи, големият (1230 м) за дългите — вместо heavy/civic/bridge (bridges.js; civic3d.js — компактният)
//  • яхтите (marina/motoryacht, sportyacht, superyacht) → yahta_*_v2_lod1 (korabinashi.js NK_MAP; portreal.js, resortview.js, river-boats)
//  • кранът „лебед“ (crane-swan, seaside.js): Body → Slew → kran_strela → kran_kuka; Slew се върти, стрелата бавно се вдига/спуска,
//    куката виси отвесно (kuka.rotation.x = −strela.rotation.x)
import * as THREE from 'three';
import { NG_U } from './nashigrad.js';

export const MN_ON = new URLSearchParams(location.search).get('nashi_more') !== '0';
const DIR = 'assets/nashi/more/';
// каменният — _lod1 (4,4 хил. △ на модул; модулите са много — Париж, Москва), висящите — _web (meshopt, LOD0)
export const MN_BR = { stone: DIR + 'most_kamenen_3arki_v2_lod1.glb', susp: DIR + 'most_visyasht_proliv_v2_web.glb', suspS: DIR + 'most_visyasht_proliv_kompakt_v2_web.glb' };
export const MN_CRANE = DIR + 'kran_lebed_v2_web.glb';
// яхтите (спрямо assets/heavy/) → наш файл в assets/nashi/korabi/ (_lod1: 7,6–9,4 хил. △)
export const MN_YACHT = { 'marina/motoryacht': 'yahta_motorna_v2_lod1', 'marina/sportyacht': 'yahta_sportna_v2_lod1', 'marina/superyacht': 'yahta_super_v2_lod1' };

// ---- светлините (лампи по мостовете, червените на крана): слабо денем, силно нощем (NG_U.n — нощта на играта)
const LIT = new Map();
export function mnLightMat(src, a = 0.15, b = 1.4) {
  if (LIT.has(src)) return LIT.get(src);
  const m = src.clone(); m.name = 'mn_' + src.name; m.userData = { ...m.userData, flood: 1, nashiMore: 1 };
  m.onBeforeCompile = sh => { sh.uniforms.mnN = NG_U.n; sh.fragmentShader = 'uniform float mnN;\n' + sh.fragmentShader.replace('#include <emissivemap_fragment>', '#include <emissivemap_fragment>\n totalEmissiveRadiance *= ' + a.toFixed(2) + ' + ' + b.toFixed(2) + ' * mnN;'); };
  m.customProgramCacheKey = () => 'mn_' + src.name;
  LIT.set(src, m); return m;
}
const isLit = mt => mt && /^(lampa|light_)/.test(mt.name || '');

// ---- кранът „лебед“ v2. Пивотите (glTF, метри): Slew 0;11,1;0 · шарнир на стрелата 0;21;1,3 · макарата/куката 0;37,25;34,25.
// В _web (meshopt + квантизация) възелът kran_kuka е с отместен произход → слагаме празна група-пивот в макарата и куката в нея.
const KUKA_PIV = new THREE.Vector3(0, 37.25, 34.25);
// веднъж на заредената сцена (преди клонирането): пивотът на куката, нощните светлини
export function mnCranePrep(scene) {
  if (scene.userData.mnCrane) return scene;
  scene.updateMatrixWorld(true);
  const st = scene.getObjectByName('kran_strela'), ku = scene.getObjectByName('kran_kuka');
  if (st && ku) { const pv = new THREE.Group(); pv.name = 'kran_kuka_piv'; pv.position.copy(st.worldToLocal(KUKA_PIV.clone())); st.add(pv); pv.updateMatrixWorld(true); pv.attach(ku); }
  scene.traverse(m => { if (!m.isMesh) return; m.castShadow = m.receiveShadow = true; if (isLit(m.material)) { m.material = mnLightMat(m.material, 0.3, 2); m.castShadow = false; } });
  scene.userData.mnCrane = true; scene.userData.nashiMore = 1;
  return scene;
}
// копието на сцената → { sl, st, pv } за анимацията
export function mnCraneRig(o) {
  return { sl: o.getObjectByName('Slew'), st: o.getObjectByName('kran_strela'), pv: o.getObjectByName('kran_kuka_piv') };
}
// стрелата: rotation.x < 0 вдига (−0,45 ≈ почти отвесна), > 0 спуска (до ~+0,15); куката — отвесно
export function mnCraneTick(rig, t, ph = 0) {
  if (!rig.st) return;
  rig.st.rotation.x = -0.18 + Math.sin(t * 0.05 + ph * 1.7) * 0.17;   // −0,35 … −0,01
  if (rig.pv) rig.pv.rotation.x = -rig.st.rotation.x;
}
