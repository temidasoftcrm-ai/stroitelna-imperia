// prevozninashi.js — 🚕🚐🛵🚲 третата вълна (14.12, потребителят: „да“ — ПО ПОДРАЗБИРАНЕ): превозните средства, за които ИМАМЕ наши модели
// в Темида библиотеката (~/3D_biblioteka/nashi/prevozni, само четене; копията — assets/nashi/{sluzhebni,savremenni,vanove,motori,kolela}).
// Всяко — със свой флаг; =0 връща старото (свалените от Sketchfab/Meshy):
//   ?nashi_taksi=0   — A2: таксито (car-taxi) → taksi_city_cab · пикапът (car-hilux) → chukar22 (vehmodels.js REAL_CARS; ops картите)
//   ?nashi_van=0     — A3: бусовете sf-car-Van / sf-van-* и бусът на бригадата (vanlogo.js): sprinter → van_tovaren25, ducato → van_mikrobus25,
//                          mb207 → van78 (ретро), transit → van_gradski22 (без клипове за вратите — vanDoors() връща null, както при буса без анимация)
//   ?nashi_motori=0  — A6: моторите в трафика (motos.js): moto-scooter → motor_skuter_v1, moto-bobber → motor_roker_v1;
//                          A13: падналият мотор при инцидент → motor_enduro_v1 (nashiind.js NI_MOTO_ON)
//   ?nashi_kolela=0  — Б6: колелото на колоездачите (bikes.js): bicycle.glb → kolelo_gradsko_v1 (човекът — koloezdach_v2: близките скелетни, далечните — 4 изпечени пози; cyclist.glb — само с =0)
// Пожарните (A5), строежите (A11) — nashiind.js (NI_FIRE / NI_STROEZH); леките коли (A1) — game.js (nashi_koli / savremenni).
// Нашите са в метри, Y нагоре, носът към +Z, земя y = 0 — wrap()/crewVan() ги центрират и мащабират както старите.
import * as THREE from 'three';
import { bake } from './tehnikanashi.js';

const Q = new URLSearchParams(location.search), on = k => Q.get(k) !== '0';
export const PN_TAXI = on('nashi_taksi'), PN_VAN = on('nashi_van'), PN_MOTO = on('nashi_motori'), PN_KOLELO = on('nashi_kolela');
// 🚗 nashi_koli2 (П3, ТОП 14.12; ?nashi_koli2=0 — старите): лимузината (car-limo), камиончето с фургон (car-truck), миниванът (cv-sienna), влекачът САЩ (cv-kenworth, със седлото, без ремарке)
// — LOD2 (8–10 хил. △, meshopt) в assets/nashi/koli2; в метри, носът +Z; pnCarPrep() ги слива (стоповете lamp_tail_L/R + третият lamp_brake_C — материалът light_rear → lamp_tail_L/R)
export const PN_KOLI2 = on('nashi_koli2');
const D = 'assets/nashi/';
const K2 = D + 'koli2/';
export const PN_CV = PN_KOLI2 ? { sienna: K2 + 'minivan26_v2_lod2.glb' /* 5,1 м */, kenworth: K2 + 'vlekach_us26_v2_lod2.glb' /* 3 оси */,
  uaz: K2 + 'teren_vis26_v2_lod2.glb' /* висок теренен 4,11 м, 8 хил. △ (ТОП 14.12) */, wrangler: K2 + 'teren_otkrit26_v2_lod2.glb' /* открит теренен с рол-бар (ТОП 14.12) */ } : {};   // vehmodels.js CAR_POOL (loadMoreCars)
// vehmodels.js REAL_CARS: име → файл (в метри — wrap(…, M_PER), не len × M_PER)
export const PN_REAL = { ...(PN_TAXI ? { Taxi: D + 'sluzhebni/taksi_city_cab_lod1.glb' /* 5,14 м, LOD1 18,9 хил. △ */, Pickup: D + 'savremenni/chukar22_lod1.glb' /* 5,31 м, 25,9 хил. △ */ } : {}),
  ...(PN_KOLI2 ? { Limousine: K2 + 'limuzina26_v2_lod2.glb' /* 7,6 м */, Truck: K2 + 'kamionche_furgon26_v2_lod2.glb' /* 6,54 м */ } : {}) };
// vanlogo.js VANS: ключ → файл. v2 (ТОП 14.12): вратите на панти + клиповете vrati_vsichki / vrati_predni / vrata_plazgashta (vrati_strana) / vrati_zadni;
// LOD2 — за трафика (7,8–12,8 хил. △). ?nashi_van=0 — свалените
export const PN_VANS = { sprinter: D + 'vanove/van_tovaren25_v2_lod2.glb', ducato: D + 'vanove/van_mikrobus25_v2_lod2.glb', mb207: D + 'vanove/van78_v2_lod2.glb', transit: D + 'vanove/van_gradski22_v2_lod2.glb' };
// motos.js: game.js зарежда A['moto-' + k]
export const PN_MOTOS = { scooter: D + 'motori/motor_skuter_v1_lod1.glb' /* 2,05 м, 9,5 хил. △ */, bobber: D + 'motori/motor_roker_v1_lod1.glb' /* 2,42 м, 18,1 хил. △ */ };
export const pnMotoUrl = k => PN_MOTO && PN_MOTOS[k] ? PN_MOTOS[k] : `assets/heavy/cars/moto-${k}.glb`;
export const PN_KOLOEZDACH_URL = D + 'kolela/koloezdach_v2_lod1.glb';   // 🚲 v2 (ТОП 14.12): колоездачът на колелото — скелет adam, клипове pedal_cycle (1 s = 1 оборот) и bike_idle; LOD1 12,4 хил. △ — само близките (bikes.js)
export const PN_KOLOEZDACH_FAR_URL = D + 'kolela/koloezdach_v2_lod2.glb';   // далечните (инстанциите, bikes.js kzPhases): LOD2 — тялото 3,2 хил. △
export const PN_TROTINETIST_URL = D + 'kolela/trotinetist26_lod1.glb';   // 🛴 ТОП 14.12: тротинетка + изпечен човек (без meshopt — bikes.js чете геометрията)
export const PN_KOLELO_URL = D + 'kolela/kolelo_gradsko_v1_lod1.glb';   // 1,87 м, LOD1 4,7 хил. △ (без meshopt — bikes.js чете геометрията направо)
// ops картите (opsrebuild / opsflood / opsaid): стар файл → наш (opskit place() ги мащабира по len)
const OPS = { 'car-hilux': PN_TAXI && D + 'savremenni/chukar22_lod1.glb', 'car-taxi': PN_TAXI && D + 'sluzhebni/taksi_city_cab_lod1.glb', 'van-transit': PN_VAN && PN_VANS.transit,
  'bus-citaro': Q.get('avtobusi_nashi') !== '0' && D + 'avtobusi/niskopodov_12.glb', 'car-truck': PN_KOLI2 && K2 + 'kamionche_furgon26_v2_lod1.glb' /* картите — отблизо, LOD1 */, dump: Q.get('nashi_stroezh') !== '0' && D + 'tehnika/samosval24_l2.glb' };
export const pnOps = url => { const k = (/([\w-]+)\.glb$/.exec(url) || [])[1]; return (k && OPS[k]) || url; };

// широчината на каросерията (без огледалата) — за логото на буса (vanlogo.js addVanLogo: s.w / 2 + 0,02 от оста)
function bodyW(sc) { const k = sc.getObjectByName('karoseria'); if (!k) return null; sc.updateMatrixWorld(true); const s = new THREE.Box3().setFromObject(k).getSize(new THREE.Vector3()); return s.x || null; }
// слят фар/стоп (двете страни в един меш) → lamp_X_L (x > 0) и lamp_X_R (x < 0); центърът на кутията им е встрани — vehmodels.js R.box(k, ±1) ги намира
function splitLR(m) {
  const g = m.geometry, I = g.index, P = g.attributes.position; if (!I) return; const L = [], R = [];
  for (let t = 0; t < I.count; t += 3) { const a = I.getX(t), b = I.getX(t + 1), c = I.getX(t + 2); ((P.getX(a) + P.getX(b) + P.getX(c)) > 0 ? L : R).push(a, b, c); }
  if (!L.length || !R.length) return;
  const base = m.name.replace(/_C$/, '');
  for (const [s, ix] of [['L', L], ['R', R]]) { const q = new THREE.BufferGeometry(); for (const [n, at] of Object.entries(g.attributes)) q.setAttribute(n, at); q.setIndex(ix); const k = m.isSkinnedMesh ? new THREE.SkinnedMesh(q, m.material) : new THREE.Mesh(q, m.material); if (m.isSkinnedMesh) { k.bind(m.skeleton, m.bindMatrix); k.boundingSphere = m.boundingSphere && m.boundingSphere.clone(); k.boundingBox = m.boundingBox && m.boundingBox.clone(); } k.name = base + '_' + s; k.position.copy(m.position); k.quaternion.copy(m.quaternion); k.scale.copy(m.scale); m.parent.add(k); }
  m.removeFromParent();
}
// кола/бус за трафика: слива се по вида на материала (tehnikanashi.js bake — ~5–9 рисувания вместо 30–60); фаровете/стоповете (light_front /
// light_rear) остават отделни → lamp_head_C / lamp_tail_C (vehmodels.js realLamps ги пали нощем); мигачите/заден ход денем не светят
// clips — клиповете на вратите (бусовете v2): възлите им стават кости (SkinnedMesh; копията — SkeletonUtils, vanlogo.js)
export function pnCarPrep(sc, clips = []) {
  if (sc.userData.pnBaked) return sc;
  const w = bodyW(sc);
  sc.traverse(o => { if (!o.isMesh) return; for (const m of [].concat(o.material)) if (m && /^(light_amber|light_reverse|screen)$/.test(m.name) && m.emissive) m.emissiveIntensity = 0; });
  bake(sc, clips, {});
  for (const o of [...sc.children]) if (o.isMesh && /^lamp_(head|tail)_C/.test(o.name)) splitLR(o);   // по страни — realLamps махне процедурните кръгчета и сложи мигачите отстрани
  sc.traverse(o => { if (o.isMesh) { o.castShadow = false; if (/^lamp_(head|tail)_[LRC]/.test(o.name) && o.material.emissive) o.material.emissiveIntensity = 0; } });   // фаровете/стоповете — изгасени (нощем и при спиране — lampSet на vehmodels.js)
  sc.userData.pnBaked = 1; if (w) sc.userData.bodyW = w; return sc;
}
// мотор (motos.js): колелата kolelo_predno / kolelo_zadno → въртящи се възли wheel_F / wheel_R (център в главината, ос X); тялото и всяко колело —
// слети поотделно (bake); фарът/стопът (материали far / stop) → мешове „head“ / „tail“ (motos.js LK ги пали нощем). Веднъж на шаблона.
export function pnMotoPrep(sc) {
  if (sc.userData.pnBaked) return sc;
  sc.updateMatrixWorld(true);
  sc.traverse(o => { if (!o.isMesh) return; for (const m of [].concat(o.material)) { if (!m) continue; const k = m.name === 'far' ? 'light_front' : m.name === 'stop' ? 'light_rear' : null;
    if (k) { m.name = k; if (m.emissive && !(m.emissive.r + m.emissive.g + m.emissive.b)) m.emissive.set(k === 'light_front' ? 0xfff1d0 : 0xff2a1a); m.emissiveIntensity = Math.max(m.emissiveIntensity || 0, 0.5); }
    else if (m.emissive) m.emissiveIntensity = 0; } });   // само фарът и стопът светят (ciferblat, migach — не)
  const W = []; sc.traverse(o => { if (/^kolelo_(predno|zadno)/.test(o.name) && !/^kolelo_/.test(o.parent?.name || '')) W.push(o); });
  const hubs = W.map(w => { const P = new THREE.Group(); P.name = /predno/.test(w.name) ? 'wheel_F' : 'wheel_R'; w.getWorldPosition(P.position); P.updateMatrixWorld(true); P.attach(w); P.updateMatrixWorld(true); bake(P, [], {}); return P; });   // P — без родител: bake в собствената му рамка
  bake(sc, [], {});
  for (const P of hubs) sc.add(P);
  sc.traverse(o => { if (!o.isMesh) return; o.castShadow = true; if (/^lamp_head_C/.test(o.name)) o.name = 'head'; else if (/^lamp_tail_C/.test(o.name)) o.name = 'tail'; });
  sc.updateMatrixWorld(true); sc.userData.pnBaked = 1; return sc;
}
