// dekor2nashi.js — 🏗️ nashi_dekor2 (14.12, ТОП ★ — по подразбиране; ?nashi_dekor2=0 — старите): НАШИТЕ модели от Темида библиотеката вместо свалените (Sketchfab)
//   Д1 строежите (construct.js): кулокран, химическа тоалетна, скип, 3 варела, палет тухли, купчина дъски   ← dekor/stroitelstvo
//   Д4 фонтанът pl-fountain (decorLot, плана, гарата, парковете в services3d.js) + водата (fountainwater.js KNOWN['nash-fontan']) ← dekor/grad/fontani
//   Д2 дворовете (yards-real: огради, стълбове, портичка, детски площадки) ← dekor/grad/ogradi, ploshtadki
//   Д3 храстите и лехите (plants-real: pl-bush-0/1/2, pl-flowers) ← dekor/grad/hrasti
// Файловете: assets/nashi/dekor2/ (най-лекото прилично LOD; без meshopt — зареждат се и от GLTFLoader-и без декодер).
// Д2/Д3 са без вградени текстури — общият атлас atlas_dekor_grad (dress() от dekornashi.js); Д1/Д4 — със свои материали.
// Всички — Y нагоре, лицето към +Z, метри, основата y = 0.
import * as THREE from 'three';
import { mergeGeometries } from 'three/addons/utils/BufferGeometryUtils.js';
import { feature } from './lab/feature.js';
import { dress } from './dekornashi.js';
import { fwPrepGLB } from './fountainwater.js';

export const DK2_ON = new URLSearchParams(location.search).get('nashi_dekor2') !== '0';   // ТОП ★ 14.12 — по подразбиране; ?nashi_dekor2=0 — старите
const DIR = 'assets/nashi/dekor2/';
const shadows = sc => { sc.traverse(m => { if (m.isMesh) { m.castShadow = true; m.receiveShadow = true; } }); return sc; };

// ---------------- Д1 строежите (construct.js) ----------------
// ключ в играта → файл (construct.js зарежда `assets/${f}.glb`); варелите — 3 отделни модела (вариантите на 'barrel' — редуват се в model())
export const DK2_CONSTRUCT = {
  'crane-tower': 'nashi/dekor2/kulokran_lod1', 'toilet-portable': 'nashi/dekor2/toaletna_himicheska_lod1', 'planks-wood-a': 'nashi/dekor2/kupchina_daski_lod1',
  'box-stack-brown': 'nashi/dekor2/palet_tuhli_lod1', 'container-rubble-red': 'nashi/dekor2/kontejner_skip_lod1', barrel: 'nashi/dekor2/varel_metal_200l_lod1',
};
export const DK2_BARRELS = ['nashi/dekor2/varel_metal_200l_lod1', 'nashi/dekor2/varel_plast_220l_lod1', 'nashi/dekor2/varel_otvoren_kapak_lod1'];
const MAST = [6, -10.75];   // мачтата на стария (Sketchfab) кулокран в кутията на детския — game.js/resortview.js/servicesplace.js я връщат в оста на въртене
export const DK2_CRANE_TOP = 48.25;   // нашият кулокран — 48,25 м при мащаб 1 (без ×1,12 към кутията 54,08 на стария)

// по-малко рисувания: в рамките на една подвижна част (root, без поддърветата skip) едноцветните непрозрачни материали (без текстура/сияние) → цвят на върховете
// и ЕДИН общ материал, всичко се слива в един меш; прозрачните (стъкло, вода) и светещите (лампите) — по материал. Кранът 23 → 7 рисувания, тоалетната 7 → 2, скипът 4 → 2.
let VC = null;
const vcMat = () => VC || (VC = new THREE.MeshStandardMaterial({ name: 'dekor2_vc', vertexColors: true, roughness: 0.6, metalness: 0.15, side: THREE.DoubleSide }));
const plain = m => m && m.isMeshStandardMaterial && !m.map && !m.transparent && !(m.emissive && m.emissive.getHex() && m.emissiveIntensity > 0);
function bake(root, skip = []) {
  root.updateMatrixWorld(true); const inv = new THREE.Matrix4().copy(root.matrixWorld).invert(), by = new Map(), all = [];
  root.traverse(m => { if (!m.isMesh || m === root || Array.isArray(m.material)) return; for (let q = m; q && q !== root; q = q.parent) if (skip.includes(q)) return; all.push(m); const k = plain(m.material) ? vcMat() : m.material; (by.get(k) || by.set(k, []).get(k)).push(m); });
  if (all.length < 2) return;
  for (const [mat, list] of by) {
    if (list.length < 2 && mat !== vcMat()) continue;
    const geos = list.map(m => { const g = m.geometry.clone(); for (const n of Object.keys(g.attributes)) if (n !== 'position' && n !== 'normal') g.deleteAttribute(n);
      if (mat === vcMat()) { const c = m.material.color, n = g.attributes.position.count, f = new Float32Array(n * 3); for (let i = 0; i < n; i++) f.set([c.r, c.g, c.b], i * 3); g.setAttribute('color', new THREE.BufferAttribute(f, 3)); }
      return g.applyMatrix4(new THREE.Matrix4().multiplyMatrices(inv, m.matrixWorld)); });
    let mg = null; try { mg = mergeGeometries(geos, false); } catch (e) { mg = null; } geos.forEach(g => g.dispose());
    if (!mg) continue;
    list.forEach(m => m.removeFromParent()); const o = new THREE.Mesh(mg, mat); o.name = (root.name || 'dk2') + '_' + (mat.name || 'm'); o.castShadow = o.receiveShadow = true; root.add(o);
  }
}
// кулокранът: пази възлите (vartene → strela…, kolichka → vaje, kuka); стрелата — към −Z (като на стария след construct.js fitTo), мачтата — в MAST
function craneWrap(sc) {
  shadows(sc);
  const v = sc.getObjectByName('vartene'), kol = sc.getObjectByName('kolichka'), kuka = sc.getObjectByName('kuka');
  const vaje = sc.getObjectByName('vaje');
  if (kuka) bake(kuka); if (kol) bake(kol, [vaje, kuka].filter(Boolean)); if (v) { v.userData.keep = true; bake(v, [kol].filter(Boolean)); } bake(sc, [v].filter(Boolean));   // keep — site-merge (mergeKids) не слива въртящото се
  if (kuka) { sc.updateMatrixWorld(true); const b = new THREE.Box3().setFromObject(kuka), p = new THREE.Vector3().setFromMatrixPosition(kuka.matrixWorld); kuka.userData.len = Math.max(0.5, p.y - b.min.y); }   // колко виси куката под началото си
  sc.rotation.y = Math.PI; sc.position.set(MAST[0], 0, MAST[1]);
  const w = new THREE.Group(); w.name = 'kulokran'; w.add(sc); w.userData.dk2Top = DK2_CRANE_TOP; return w;
}
// подготовката на модела за construct.js (вместо partOf): кранът — горе; другите пазят подвижните възли (vrata — в пантата, otpadaci — скриваеми)
export function dk2ConstructPrep(n, sc) {
  if (n === 'crane-tower') return craneWrap(sc);
  shadows(sc); const mv = ['vrata', 'otpadaci'].map(k => sc.getObjectByName(k)).filter(Boolean);
  for (const o of mv) { o.userData.keep = true; bake(o); }   // keep — site-merge не ги слива с тялото
  bake(sc, mv); return sc;   // палетът/дъските (с текстури) — само по материал
}
// въртенето / количката / куката на нашия кран (клонинга от model('crane-tower', k)); null — старият модел
export function dk2CraneRig(root) {
  const v = root && root.getObjectByName('vartene'); if (!v) return null;
  const kol = v.getObjectByName('kolichka'), vaje = kol && kol.getObjectByName('vaje'), kuka = kol && kol.getObjectByName('kuka');
  const y0 = vaje ? vaje.position.y : -0.62, L0 = 18, hook = (kuka && kuka.userData.len) || 1.6, top = v.position.y + (kol ? kol.position.y : 0.68);   // top — количката над земята (в метрите на модела)
  const rig = {
    turn(a) { v.rotation.y = a; },   // същият ъгъл, с който кодът досега въртеше целия кран (pivot.rotation.y)
    reach(z) { if (kol) kol.position.z = Math.max(3, Math.min(44, z)); },
    rope(L) { if (!vaje || !kuka) return; vaje.scale.y = Math.max(0.05, L) / L0; kuka.position.y = y0 - L; },
    // site-anim: вместо craneLift (sitework.js) — палет тухли на нашата кука; количката се движи по стрелата, куката се спуска и вдига
    lift() {
      if (!kuka) return null; const k = root.scale.x || 1, pal = new THREE.Group(), M = c => new THREE.MeshStandardMaterial({ color: c, roughness: 0.9 });
      const wood = new THREE.Mesh(new THREE.BoxGeometry(1.2, 0.15, 1.2), M(0x9a7a4a)), br = new THREE.Mesh(new THREE.BoxGeometry(1.1, 0.9, 1.1), M(0xa8553a)); wood.position.y = -1.13; br.position.y = -0.6;
      pal.add(wood, br); pal.traverse(m => { if (m.isMesh) m.castShadow = true; }); pal.scale.setScalar(1 / k); pal.position.y = -hook - 0.1; kuka.add(pal);   // палетът — в метри на света
      const Lmax = Math.max(4, top + y0 - hook - 0.2 - 1.3 / k - 0.4 / k);
      return { update(t) { const u = (Math.sin(t * 0.4) + 1) / 2; rig.rope(3 + u * (Lmax - 3)); rig.reach(18 + Math.sin(t * 0.17) * 8); } };
    },
  };
  return rig;
}

// ---------------- Д2/Д3/Д4: дворовете, храстите, фонтанът ----------------
const P = {};   // заредените прототипи (име на файла → сцена)
// фонтанът: водата (възел voda) — нашата полупрозрачна; при fountain-water — скрита, водата/струите/пръските са от fountainwater.js (KNOWN['nash-fontan'], в метри)
export function dk2FwPrep(sc) {
  if (!sc || sc.userData.fwDone) return sc; const voda = sc.getObjectByName('voda');
  if (voda) voda.visible = false; return fwPrepGLB(sc, 'nash-fontan');
}
export const DK2_FOUNTAIN = DIR + 'fontan_gradski_lod1.glb';   // services3d.js (парковете) — зарежда го сам, мащабира го по рамката
const W_FONTAN = 5.16;
function fountainProto(sc, fw) {
  shadows(sc); const voda = sc.getObjectByName('voda'); bake(sc, [voda].filter(Boolean));   // басейнът, чашите, дюзите — 1 рисуване if (voda) voda.traverse(m => { if (m.isMesh) { m.castShadow = false; m.renderOrder = 1; } });
  if (fw) dk2FwPrep(sc);
  sc.scale.setScalar(1 / W_FONTAN);   // като стария pl-fountain: нормиран (най-широката страна 1, основа 0) — кодът го мащабира (decorLot ×3,2, плана ×3,4, кръговите по рамката); model() пише мащаба на обвивката, не тук
  const w = new THREE.Group(); w.name = 'fontan_gradski'; w.add(sc); w.userData.fwDone = 1; return w;
}
// обвивка с вътрешен мащаб (model() презаписва мащаба на обвивката — вътрешният остава)
const wrapK = (sc, k) => { const w = new THREE.Group(), c = sc.clone(true); c.scale.multiplyScalar(k); w.add(c); return w; };

const YARD = ['ograda_darvena', 'ograda_darvena_bqla', 'ograda_darvena_siva', 'vratichka_darvena', 'stalb_darven', 'ograda_kovana_lod1', 'stalb_kovana', 'ograda_betonna', 'stalb_betonen',
  'ograda_moderna', 'stalb_moderen', 'stalb_moderen_poshta', 'ploshtadka_lyulki', 'ploshtadka_kula_lod1', 'ploshtadka_malka_lod1'];
const PLANTS = ['chimshir_topka_lod1', 'chimshir_plet_lod1', 'chimshir_konus', 'leha_kragla_lod1', 'leha_pravoagalna_lod1', 'leha_niska_lod1'];

// зарежда според флаговете на играта (plants-real, yards-real, fountain-water) и записва в A старите ключове pl-*
export async function loadDekor2(load, A) {
  const plants = feature('plants-real'), yards = feature('yards-real'), fw = feature('fountain-water');
  const one = (f, prep) => load(DIR + f + '.glb').then(g => { P[f] = prep(g.scene); }).catch(e => console.warn('nashi_dekor2', f, e && e.message));
  await Promise.all([...(plants ? [...PLANTS.map(f => one(f, dress)), one('fontan_gradski_lod1', sc => fountainProto(sc, fw))] : []), ...(yards ? YARD.map(f => one(f, dress)) : [])]);
  if (!plants) return;
  // храстите — нормирани (най-широката страна 1, основа 0), както старите: кодът ги мащабира (вж. DK2_REAL, dk2PlantProtos — препоръчаните размери от .json)
  if (P.chimshir_topka_lod1) A['pl-bush-0'] = { scene: P.chimshir_topka_lod1 };   // топка, препоръчан 0,8 м
  if (P.chimshir_plet_lod1) A['pl-bush-1'] = { scene: P.chimshir_plet_lod1 };     // плет, 2,0 м
  if (P.chimshir_konus) A['pl-bush-2'] = { scene: P.chimshir_konus };             // конус, 0,65 м (висок 2,28 × ширината)
  const lehi = [['leha_kragla_lod1', 1], ['leha_pravoagalna_lod1', 1.8 / 1.9], ['leha_niska_lod1', 2.1 / 1.9]].filter(([f]) => P[f]).map(([f, k]) => wrapK(P[f], k));   // при ×1,9: 1,9 / 1,8 / 2,1 м
  if (lehi.length) A['pl-flowers'] = { scene: lehi[0], variants: lehi };
  if (P.fontan_gradski_lod1) A['pl-fountain'] = { scene: P.fontan_gradski_lod1 };
}
// decorLot (game.js): [ключ, размер в м] вместо старото REAL (×2,2–3,2 на нормираните — нашите щяха да са огромни)
export const DK2_REAL = { plant_bush: ['pl-bush-0', 0.8], plant_bushLarge: ['pl-bush-1', 2.0], plant_bushDetailed: ['pl-bush-2', 0.65], flower_redA: ['pl-flowers', 1.9], flower_yellowA: ['pl-flowers', 1.9], flower_purpleA: ['pl-flowers', 1.9] };
// cityplan3d.js (plantProtos): двата храста ×2,4·k (k 0,8–1,2) и „ниските“ ×1,5 — обвивки с вътрешен мащаб до препоръчаните размери
export function dk2PlantProtos(A) {
  const s = k => A[k] && A[k].scene, out = [];
  if (s('pl-bush-0')) out.push(wrapK(s('pl-bush-0'), 0.9 / 2.4)); if (s('pl-bush-1')) out.push(wrapK(s('pl-bush-1'), 2.0 / 2.4)); if (P.leha_kragla_lod1) out.push(wrapK(P.leha_kragla_lod1, 1.9 / 1.5));
  return out;
}
// yardReal (game.js): нашите огради/площадки в същия вид — norm(o, k, ry, len) на играта (основата в 0, центърът в 0, дължината по x, лицето към +z)
// модулите на оградите — по X, с ПОЛОВИН стълб в краищата (len = дължината на модула); fp-* — стълбът за края на реда (districts.js fenceRun)
export function dk2Yard(norm) {
  const R = {}, p = (k, f, len = 0) => { if (P[f]) R[k] = norm(P[f], 1, 0, len); };
  p('f-wood0', 'ograda_darvena', 2.0); p('f-wood1', 'ograda_darvena_bqla', 2.0); p('f-wood2', 'ograda_darvena_siva', 2.0); p('f-wgate', 'vratichka_darvena'); p('f-wpost', 'stalb_darven');
  p('f-iron', 'ograda_kovana_lod1', 2.5); p('fp-iron', 'stalb_kovana');
  p('f-cement', 'ograda_betonna', 2.0); p('fp-cement', 'stalb_betonen');
  p('f-modern', 'ograda_moderna', 2.5); p('fp-modern', 'stalb_moderen'); p('f-mpost', 'stalb_moderen_poshta');
  p('play-swings', 'ploshtadka_lyulki'); p('play-tower', 'ploshtadka_kula_lod1'); p('play-small', 'ploshtadka_malka_lod1');   // в метри — без старите мащаби (4/3742 и т.н.)
  return R;
}
