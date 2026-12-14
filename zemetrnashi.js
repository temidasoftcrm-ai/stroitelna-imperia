// zemetrnashi.js — 🌍 quake: РЕЧНИКЪТ с пътищата на моделите за земетресението (на ЕДНО място — quake.js в града и opsquake.js в 3D картата).
// Нашите копия — assets/nashi/zemetr/ (от ~/3D_biblioteka/nashi, библиотеката е само за четене):
//   bager22_web.glb      ← prevozni/tehnika/bager22 (Кремик 22, 10,15 м; стрелата към +Z; клипове dig, work, cikal, kofa, kupe_360, hod_napred/nazad, zavoi_na_myasto)
//   avtokran24_web.glb   ← prevozni/tehnika/avtokran24 (Титан 50, 12,81 м; предницата към +Z; клипове raise, work, opori, kolela)
//   kuche_ovcharka.glb   ← zhivotni/kucheta/kuche_ovcharka (холка 0,63 м; LOD0 + LOD1 в един файл — kuche_LOD1 се скрива; 13 клипа A_kuche_skelet_*)
//   zemetr_panelen / zemetr_kooperacia / zemetr_kashta _web.glb ← dekor/zemetresenie (ТОП 14.12): срутените — възли ostatak (стоящата част) и kup
//     (купчината + праховият налеп); началото — в средата на ОТПЕЧАТЪКА (footprint_m), предницата +Z; купчината прелива извън него → мащабът е по FOOT, не по bbox
//   zemetr_razvalini_web.glb — след разчистването (ниски стени + сплескан куп); zemetr_pukn / zemetr_pukn_razkl — пукнатината (по X, мащаб 1; zatapka — тъмното дъно)
//   Един материал zemetr_atlas × COLOR_0 (AO) — при подмяна пази vertexColors: true; без емисия (нощем няма ток); прахът е в атласа (без zmDust).
// ТОП 14.12 (nashi_zemetr): bager22_chuk / bager22_shtipka / kamion_manipulator26 / kuche_ovcharka_spas _web.glb ← shared/zemetresenie/tehnika;
//   assets/nashi/hora_si/: spasitel_m_36 / spasitel_z_31 _web.glb, klipove_spas_v1_web.glb, nosilka_web.glb ← shared/hora_si. Още чакаме: LIGHT_TOWER, RESCUE_TRUCK.
import { D5_RUIN } from './dekor5nashi.js';
const Z = 'assets/nashi/zemetr/', HS = 'assets/nashi/hora_si/';
// 🚜🦺 nashi_zemetr (ТОП 14.12, по подразбиране; ?nashi_zemetr=0 — старото): техниката (bager22_chuk / _shtipka, kamion_manipulator26), кучето-спасител,
// спасителите spasitel_m_36 / spasitel_z_31 (челникът lampa_chelna), klipove_spas_v1 (kopae_raztsi, nosi_nosilka_pred / _zad, signal) и носилката
export const ZM_ON = new URLSearchParams(location.search).get('nashi_zemetr') !== '0';
const on = v => ZM_ON ? v : null;
export const ZM = {
  // руините в града (quake.js) и в картата (opsquake.js): ключът — по височината на падналата сграда (ruinKind от firesim.js: tower ≥ 12 м, frame — малка, wood — останалите)
  RUIN: { tower: D5_RUIN.tower, wood: D5_RUIN.wood, frame: D5_RUIN.frame },
  RUIN_NASHI: { panel: Z + 'zemetr_panelen_web.glb', coop: Z + 'zemetr_kooperacia_web.glb', house: Z + 'zemetr_kashta_web.glb' },   // ТОП 14.12 (null → временните изгорели)
  FOOT: { panel: [36, 12, 27.8], coop: [14, 11, 15.3], house: [9, 8, 7.94], rubble: [14, 12, 2.67] },   // footprint_m x, z и височината на ostatak (от json-ите)
  TEMP_RUIN: false,  // true — изгорелите (когато няма наши) се „прашасват“ с шейдъра; за нашите — не (прахът е в атласа)
  RUBBLE: Z + 'zemetr_razvalini_web.glb',   // след разчистването (ostatak — ниските стени, kup — сплесканата купчина)
  CRACK: Z + 'zemetr_pukn_web.glb', CRACK2: Z + 'zemetr_pukn_razkl_web.glb',   // пукнатините (y = 0,03 върху пътя; само receiveShadow)
  BAGER: Z + 'bager22_web.glb', BAGER_LEN: 10.15, BAGER_CLIP: 'dig',
  BAGER_CHUK: on(Z + 'bager22_chuk_web.glb'), BAGER_CHUK_LEN: 9.529, BAGER_CHUK_CLIP: 'chuka',   // хидравличният чук: chuka (8 s, LoopRepeat) — 4 удара/с в 2–6 s, върхът — chuk_shilo (dig/work с чука копаят във въздуха)
  CHUK_HIT: [2, 6, 4], CHUK_TIP: 0.62,   // [от, до, удара в секунда]; върхът — на 0,62 м от възела chuk_shilo по оста му
  SHTIPKA: on(Z + 'bager22_shtipka_web.glb'), SHTIPKA_LEN: 9.653, SHTIPKA_CLIP: 'hvashta', SHTIPKA_HOLD: [2.8, 5.9], SHTIPKA_GRIP: 1.05,   // щипката: отломката — към възела shtipka в 2,8–5,9 s (≈1,05 м от шарнира)
  MANIP: on(Z + 'kamion_manipulator26_web.glb'), MANIP_LEN: 7.872,   // вместо автокрана (само в мисията): razgavane → rabota → sgavane; плочата към kran_kuka в 3,0–8,5 s (−1,3 м), на платформата 8,5–9,5 s
  MANIP_PLOCHA: [3.0, 8.5], MANIP_VAZHE: 1.3,
  KRAN: Z + 'avtokran24_web.glb', KRAN_LEN: 12.81, KRAN_CLIP: 'work',
  DOG: Z + 'kuche_ovcharka.glb', DOG_SPAS: on(Z + 'kuche_ovcharka_spas_web.glb'),   // кучето-спасител (жилетка; същите 13 клипа, 3,2 MB — веднъж, в кеша)
  DOG_CLIPS: { walk: 'walk', sniff: 'sniff_ground', bark: 'bark', sit: 'sit', idle: 'idle_breathe' },
  RESCUER: ZM_ON ? { m: HS + 'spasitel_m_36_web.glb', z: HS + 'spasitel_z_31_web.glb' } : null, RESCUER_H: { m: 1.87, z: 1.729 },   // 8 общи клипа вградени (idle, walk, …); lampa_chelna — под mixamorigHead (+Z напред)
  CLIPS_SPAS: on(HS + 'klipove_spas_v1_web.glb'), STRETCHER: on(HS + 'nosilka_web.glb'),
  NOS: { t: [0, 0.89521, -1.00123], s: 0.98159, zad: -2.12, v: 0.55 },   // носилката — дете на корена на предния (родителя на mixamorigHips); задният — (0, 0, −2,12) в осите на предния; ~0,55 м/с при timeScale 1
  HEADLAMP: { col: 0xfff2d0, i: 2, d: 8, a: 0.35, pen: 0.5, n: 2 },   // челникът нощем: SpotLight само за n спасители, без сенки
  // 💡 прожекторите (поръчани): LIGHT_TOWER — мобилна осветителна кула (възли masta_1 / masta_2 — телескопът, ramka, prozhektor_1..4);
  // RESCUE_TRUCK — спасителен камион с прожектори (prozhektor_*, lampa_sinya_* — мигат). Докато са null — временна мачта (цилиндър + рамка + 4 кутийки, zmMast).
  // ТОП 14.12: osvet_kula26 (4,05 × 1,96 м; 2,49 свита / 7,92 вдигната; клипове razgavane / sgavane) и spas_kamion26 (8,04 м; vdigane / spuskane / shkafove; буркани lampa_sinya_1..6: A = 1, 4, 5 / B = 2, 3, 6)
  LIGHT_TOWER: on(Z + 'osvet_kula26_web.glb'), LIGHT_TOWER_H: ZM_ON ? 7.92 : 9, RESCUE_TRUCK: on(Z + 'spas_kamion26_web.glb'), RESCUE_TRUCK_LEN: 8.04,
  LIGHT_TILT: 0.6,   // наклонът на прожекторите надолу (rad, ~34°) — руините са на ~15 м (клипът дава 20–25° → светлината пада на 15–17 м)
  SPOT: { d: 35, a: 0.5, pen: 0.4 },   // истинските SpotLight-ове (до 3 общо, без сенки)
  BEACON_A: [1, 4, 5], BEACON_B: [2, 3, 6],
  LIGHT_COL: ZM_ON ? 0xfff1d6 : 0xffe6c4,   // топло бяло
};
// руината за ключа на сградата: нашите срутени, щом ги има (panel ← tower, coop ← wood, house ← frame), иначе временните
const RN = k => ({ tower: 'panel', wood: 'coop', frame: 'house' }[k] || 'coop');
export const zmRuin = k => ZM.RUIN_NASHI[RN(k)] || ZM.RUIN[k] || ZM.RUIN.wood;
export const zmNashi = k => !!ZM.RUIN_NASHI[RN(k)];
export const zmFoot = k => zmNashi(k) ? ZM.FOOT[RN(k)] : null;
export const zmTemp = k => !zmNashi(k) && ZM.TEMP_RUIN;
// „прашасване“ на временните руини: изгорелите v2 носят саждите във върховите цветове → смесваме с праховосиво (не тъмнеят)
export function zmDust(root, THREE) {
  root.traverse(o => { if (!o.isMesh || !o.material) return;
    o.material = [].concat(o.material).map(m0 => { const m = m0.clone(); m.userData.qzDust = 1;
      m.onBeforeCompile = sh => { sh.fragmentShader = sh.fragmentShader.replace('#include <color_fragment>', '#include <color_fragment>\n  diffuseColor.rgb = mix(diffuseColor.rgb, vec3(0.60, 0.58, 0.54), 0.58) + vec3(0.03);'); };
      m.customProgramCacheKey = () => 'qz-dust'; if (m.emissive) { m.emissive.setRGB(0, 0, 0); m.emissiveIntensity = 0; } return m; });
    if (o.material.length === 1) o.material = o.material[0]; });
  return root;
}

// ---- нашите срутени: мащаб по отпечатъка и етапите по възлите ostatak / kup ----
// W = { wid (по локалната X), half (по Z), h, ctr: { x, z } }, rot — завъртането; foot = [fx, fz, fh]. XZ — по отпечатъка (до ±25% неравномерно), Y — по височината
// на сградата (в граници). Купчината остава да прелива извън парцела. Връща група (мащаб 1 отвън) с userData { s: 1, h, parts }.
export function zmFit(src, W, rot, foot, THREE) {
  const [fx, fz, fh] = foot, cl = (v, a, b) => Math.max(a, Math.min(b, v)), ax = W.wid * 0.95 / fx, az = W.half * 0.95 / fz, s = Math.sqrt(ax * az);
  const sx = cl(ax, s * 0.8, s * 1.25), sz = cl(az, s * 0.8, s * 1.25), sy = cl((W.h || fh) * 1.05 / fh, s * 0.7, s * 1.3);
  const inner = src.clone(true), r = new THREE.Group(); inner.position.set(0, 0, 0); inner.scale.set(sx, sy, sz); r.add(inner);
  r.rotation.y = rot || 0; r.position.set(W.ctr.x, 0, W.ctr.z); r.userData.s = 1; r.userData.h = fh * sy; r.userData.parts = zmParts(inner, THREE); return r;
}
// възлите и началото им: купът се мащабира по Y около земята си (minY), не около средата на мрежата
export function zmParts(root, THREE) {
  const kup = root.getObjectByName('kup'), ost = root.getObjectByName('ostatak'); if (!kup) return null; const rub = /razvalini/.test(root.name || '') || !!root.getObjectByName('zemetr_razvalini');
  const base = o => { if (!o.geometry.boundingBox) o.geometry.computeBoundingBox(); return { y0: o.position.y, s0: o.scale.y, minY: o.geometry.boundingBox.min.y * o.scale.y + o.position.y }; };
  kup.userData.qz = base(kup); kup.castShadow = rub; kup.receiveShadow = true; if (ost) { ost.castShadow = ost.receiveShadow = true; }
  return { kup, ost };
}
// k — колко е висок купът (0,2 при труса → 1 → 0,3 при разчистването)
export function zmKup(P, k) { if (!P || !P.kup) return; const b = P.kup.userData.qz; P.kup.scale.y = b.s0 * k; P.kup.position.y = b.minY + (b.y0 - b.minY) * k; }

// ---- 💡 прожекторите: временна мачта, фалшив конус светлина (адитивен, с градиент), ярко петно (sprite). Общи геометрии/материали (кеш).
const LK = {};
const cv = (w, h, draw) => { const c = document.createElement('canvas'); c.width = w; c.height = h; draw(c.getContext('2d'), w, h); return c; };
function lk(THREE) {
  if (LK.ok) return LK; LK.ok = 1; const col = new THREE.Color(ZM.LIGHT_COL);
  const coneT = new THREE.CanvasTexture(cv(4, 128, (g, w, h) => { const gr = g.createLinearGradient(0, 0, 0, h); gr.addColorStop(0, 'rgba(255,255,255,0.95)'); gr.addColorStop(0.35, 'rgba(255,255,255,0.35)'); gr.addColorStop(1, 'rgba(255,255,255,0)'); g.fillStyle = gr; g.fillRect(0, 0, w, h); }));
  const glowT = new THREE.CanvasTexture(cv(64, 64, (g, w) => { const r = g.createRadialGradient(32, 32, 1, 32, 32, 31); r.addColorStop(0, 'rgba(255,255,255,1)'); r.addColorStop(0.25, 'rgba(255,240,210,0.8)'); r.addColorStop(1, 'rgba(255,220,170,0)'); g.fillStyle = r; g.fillRect(0, 0, w, w); }));
  LK.coneM = new THREE.MeshBasicMaterial({ map: coneT, color: col, transparent: true, opacity: 0.16, blending: THREE.AdditiveBlending, depthWrite: false, side: THREE.DoubleSide, fog: false });
  LK.glowM = new THREE.SpriteMaterial({ map: glowT, color: col, transparent: true, blending: THREE.AdditiveBlending, depthWrite: false, fog: false });
  LK.coneG = new THREE.ConeGeometry(1, 1, 24, 1, true).translate(0, -0.5, 0).rotateX(-Math.PI / 2);   // върхът — в началото, основата — по +Z (lookAt насочва +Z)
  LK.poleG = new THREE.CylinderGeometry(0.09, 0.13, 1, 8).translate(0, 0.5, 0); LK.boxG = new THREE.BoxGeometry(1, 1, 1);
  LK.steelM = new THREE.MeshStandardMaterial({ color: 0x8a9096, metalness: 0.6, roughness: 0.45 }); LK.yelM = new THREE.MeshStandardMaterial({ color: 0xf2b705, roughness: 0.6 });
  LK.lampM = new THREE.MeshStandardMaterial({ color: 0x333333, emissive: col, emissiveIntensity: 0 });
  return LK;
}
// временната мачта (до LIGHT_TOWER): ремарке, телескоп, рамка, 4 прожектора; heads — точките, от които излиза светлината
export function zmMast(THREE, h = ZM.LIGHT_TOWER_H) {
  const L = lk(THREE), g = new THREE.Group(), add = (G, M, sx, sy, sz, x, y, z, par = g) => { const o = new THREE.Mesh(G, M); o.scale.set(sx, sy, sz); o.position.set(x, y, z); o.castShadow = true; par.add(o); return o; };
  add(L.boxG, L.yelM, 2.2, 0.8, 1.3, 0, 0.7, 0); add(L.poleG, L.steelM, 1, h, 1, 0, 1.1, 0).name = 'masta_1';
  const top = new THREE.Group(); top.name = 'ramka'; top.position.set(0, h + 1.1, 0); g.add(top); add(L.boxG, L.steelM, 2.4, 0.12, 0.12, 0, 0, 0, top);
  const heads = []; for (const [i, x] of [-0.9, -0.3, 0.3, 0.9].entries()) { const b = add(L.boxG, L.lampM, 0.5, 0.38, 0.22, x, 0.3, 0.1, top); b.name = 'prozhektor_' + (i + 1); heads.push(b); }
  g.userData.heads = heads; g.userData.lamps = [L.lampM]; return g;
}
// конусът: от точка a към b, радиус в края rad
export function zmCone(THREE) { const L = lk(THREE), m = new THREE.Mesh(L.coneG, L.coneM); m.renderOrder = 5; m.frustumCulled = false; m.visible = false; return m; }
export function zmAim(cone, a, b, rad) { const d = a.distanceTo(b); cone.position.copy(a); cone.scale.set(rad, rad, d); cone.lookAt(b); }
export function zmGlow(THREE) { const s = new THREE.Sprite(lk(THREE).glowM); s.renderOrder = 6; s.visible = false; return s; }
export const zmLampOn = (THREE, k) => { lk(THREE).lampM.emissiveIntensity = 2.5 * k; };
// нашата кула (LIGHT_TOWER), щом дойде: точките — възлите prozhektor_1..4 (иначе рамката)
export const zmHeads = root => { const H = []; root.traverse(o => { if (/^prozhektor_\d/.test(o.name)) H.push(o); }); return H.length ? H : [root.getObjectByName('ramka') || root]; };
