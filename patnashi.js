// patnashi.js — 🛣️ nashi_pat=1 (14.12, зад флаг): свалените пътни модели → НАШИТЕ от Темида библиотеката (pat_i_ulica):
//   • Kenney (assets/roads, assets/highway): construction-cone → konus, construction-barrier → bariera_plastmasa_2,
//     construction-light → remarke_strelka (ремарке с LED стрелка), light-square → lamp_gradski_00, light-curved-double → lamp_magistrala_04 (двойна),
//     sign-highway-wide → hw_stranichna_zelen (nashi_znaci.glb)
//   • магистралата (highways.js): бетонният разделител (кутии по 10 м) → razdelitel_beton_4 (InstancedMesh), мантинелите на аутобана → mantinela_w_4,
//     пластмасовите бариери пред строежа (signs.glb barrier/barrier2) → bariera_plastmasa_2
//   • ops3d.js: светофарът (heavy/signs/tlight.glb) → tl_stalb (nashi_svetofari.glb) + лещи с имената на стария (Red_/Green_Emissive)
// Подмяната е при ЗАРЕЖДАНЕТО: A[ключ] остава със същото име и в „единиците на Kenney“ (височината на стария модел), така че
// model(n, мащаб) / clone(A, n, мащаб) по старите места дават същия ръст. Без флага (или ?nashi_pat=0) — точно старото.
// Моделите: assets/nashi/pat_infra/ (копие от библиотеката pat_i_ulica/pat_infra — само четене там); лампите/знаците/светофарите — вече в assets/nashi/.
import * as THREE from 'three';
import { mergeGeometries } from 'three/addons/utils/BufferGeometryUtils.js';
import { nashiUlicaAtlas } from './streetreal.js';

export const PN = new URLSearchParams(location.search).get('nashi_pat') !== '0';   // ТОП 14.12 (080515_q)
const D = 'assets/nashi/pat_infra/', N = 'assets/nashi/';
// ключ → { url, node (възел в общ GLB), h — височината на стария модел (в неговите единици; 0 — без мащаб, метри), m — фиксиран множител,
//          ry — завъртане (лицето/рамото като на стария), atlas — материалът е атласът на улицата (nashiUlicaAtlas), vc — плътните цветове в 1 материал }
const MAP = {
  'construction-cone': { url: D + 'konus_lod1.glb', h: 0.09, vc: true },                  // Kenney 0,09 → ×6 = 0,54 м (в играта); нашият 0,75 м
  'construction-barrier': { url: D + 'bariera_plastmasa_2.glb', h: 0.13, vc: true },      // дългата ос — по z, както на Kenney
  'construction-light': { url: D + 'remarke_strelka.glb', m: 1 / 6, vc: true },                     // highways.js: clone(…, 6) → истински ръст 3,5 м; таблото към +z
  'light-square': { url: N + 'nashi_lampi.glb', node: 'lamp_gradski_00', h: 0.6, ry: Math.PI, atlas: true, one: true },   // рамото на Kenney — към −z, на нашата — към +z
  'light-curved-double': { url: N + 'nashi_lampi.glb', node: 'lamp_magistrala_04', h: 0.67, atlas: true, one: true },     // двете рамена по z (±2,78 м) — като на Kenney
  'sign-highway-wide': { url: N + 'nashi_znaci.glb', node: 'hw_stranichna_zelen', h: 0.71, ry: Math.PI / 2, atlas: true },   // таблото на Kenney е в равнината zy
  // само при флага (HW_PN по-долу → HW_MODELS.highway): модулите за облицовката на магистралата, в метри
  'pn-razdelitel': { url: D + 'razdelitel_beton_4.glb', raw: true, vc: true },
  'pn-mantinela': { url: D + 'mantinela_w_4.glb', raw: true, vc: true, noShadow: true },   // сянката на гредата е под 1 px — без нея (−рисувания в сенките)
  'pn-bariera': { url: D + 'bariera_plastmasa_2.glb', raw: true, vc: true },
};
export const HW_PN = PN ? ['pn-razdelitel', 'pn-mantinela', 'pn-bariera'] : [];
export const pnPath = n => PN && MAP[n] ? MAP[n].url : null;

const toF = g => { const o = g.index ? g.toNonIndexed() : g.clone(); for (const k of Object.keys(o.attributes)) if (!['position', 'normal', 'uv', 'color'].includes(k)) o.deleteAttribute(k); return o; };
// всички мешове на обекта → [[геометрия в координатите на обекта, материал]] — по един на материал (vc: плътните цветове → цвят по върховете, 1 материал)
function flatten(root, vc) {
  root.updateMatrixWorld(true); const inv = new THREE.Matrix4().copy(root.matrixWorld).invert(), by = new Map(), m4 = new THREE.Matrix4();
  root.traverse(o => { if (!o.isMesh) return; const mt = Array.isArray(o.material) ? o.material[0] : o.material, g = toF(o.geometry).applyMatrix4(m4.multiplyMatrices(inv, o.matrixWorld));
    const solid = vc && !mt.map && !(mt.emissive && mt.emissive.getHex()) && !mt.transparent;
    if (solid) { const n = g.attributes.position.count, c = new Float32Array(n * 3); for (let i = 0; i < n; i++) c.set([mt.color.r, mt.color.g, mt.color.b], i * 3); g.setAttribute('color', new THREE.BufferAttribute(c, 3)); g.deleteAttribute('uv'); }
    else g.deleteAttribute('color');
    const key = solid ? '#vc' : mt.uuid; if (!by.has(key)) by.set(key, { mt, gs: [] }); by.get(key).gs.push(g); });
  const out = [];
  for (const [key, { mt, gs }] of by) { const hasUv = gs.some(g => g.attributes.uv); for (const g of gs) { if (hasUv && !g.attributes.uv) g.setAttribute('uv', new THREE.BufferAttribute(new Float32Array(g.attributes.position.count * 2), 2)); if (!hasUv && g.attributes.uv) g.deleteAttribute('uv'); }
    const geo = gs.length > 1 ? mergeGeometries(gs) : gs[0]; if (!geo) continue; geo.computeBoundingSphere(); geo.computeBoundingBox();
    out.push([geo, key === '#vc' ? (VC || (VC = new THREE.MeshStandardMaterial({ name: 'pn_vc', vertexColors: true, roughness: 0.6 }))) : mt]); }
  return out;
}
let VC = null, LIGHT = null;
const lightMat = () => LIGHT || (LIGHT = new THREE.MeshStandardMaterial({ name: 'pn_lampa', color: 0xfff4d6, emissive: 0xffe2a8, emissiveIntensity: 0.35 }));

// след зареждането: g.scene → обвивка (корен с мащаб 1 — model()/clone() пишат мащаба там) → вътрешна група (центрирана, основата на y = 0,
// завъртяна и смалена до ръста на стария модел). true — моделът е наш (старите поправки на материала да не се прилагат)
export function pnFix(n, g) {
  const s = PN && MAP[n]; if (!s || !g || !g.scene) return false;
  let src = s.node ? g.scene.getObjectByName(s.node) : g.scene; if (!src) return false;
  if (s.node) { src = src.clone(true); src.position.set(0, 0, 0); src.rotation.set(0, 0, 0); src.scale.set(1, 1, 1); }
  let parts = flatten(src, s.vc);
  if (s.one && parts.length > 1) { const gs = parts.map(([geo]) => { const q = geo.clone(); q.deleteAttribute('color'); if (!q.attributes.uv) q.setAttribute('uv', new THREE.BufferAttribute(new Float32Array(q.attributes.position.count * 2), 2)); return q; });   // лампите: абажурът — също от атласа → 1 рисуване (както Kenney)
    const geo = mergeGeometries(gs); if (geo) { geo.computeBoundingSphere(); geo.computeBoundingBox(); parts = [[geo, { name: 'atlas' }]]; } }
  const inner = new THREE.Group(), root = new THREE.Group(); root.name = 'pn_' + n; root.userData.nashiPat = true;
  for (const [geo, mt] of parts) { const mat = s.atlas ? (/light/i.test(mt.name || '') ? lightMat() : nashiUlicaAtlas()) : mt; const m = new THREE.Mesh(geo, mat); m.castShadow = true; m.receiveShadow = true; inner.add(m); }
  const b = new THREE.Box3().setFromObject(inner), c = b.getCenter(new THREE.Vector3());
  if (!s.raw) for (const m of inner.children) m.geometry.translate(s.node ? 0 : -c.x, -b.min.y, s.node ? 0 : -c.z);   // опората — долу в средата (както на Kenney); лампите/табелите — стълбът остава в 0
  inner.rotation.y = s.ry || 0;
  inner.scale.setScalar(s.m || (s.h ? s.h / Math.max(0.01, b.max.y - b.min.y) : 1));
  root.add(inner); g.scene = root; g.scene.userData.nashiGrad = true;   // нощните „кърпежи“ (prepNightFloors и др.) — не за нашите
  return true;
}

// облицовката: модул с дължина L по −z (от библиотеката: z = 0 … −L) → редица InstancedMesh-и (по един на материал).
// list — [[x, y, z, ry, pitch]] (pitch — наклон около световната x) (z — началото на модула); zs — сортирани z (за reveal по фронта на строежа: count = колко са зад фронта)
const _m = new THREE.Matrix4(), _q = new THREE.Quaternion(), _v = new THREE.Vector3(), _s = new THREE.Vector3(1, 1, 1), _Y = new THREE.Vector3(0, 1, 0), _X = new THREE.Vector3(1, 0, 0), _q2 = new THREE.Quaternion();
export function pnRow(A, key, list, sc) {
  const a = A[key]; if (!a || !a.scene || !list.length) return null;
  const order = list.map((p, i) => [p[2], i]).sort((x, y) => x[0] - y[0]).map(q => list[q[1]]), G = new THREE.Group(); G.name = 'pnRow_' + key;
  a.scene.updateMatrixWorld(true);
  for (const m of a.scene.children[0].children) { const im = new THREE.InstancedMesh(m.geometry, m.material, order.length);
    order.forEach(([x, y, z, ry, pitch], i) => im.setMatrixAt(i, _m.compose(_v.set(x, y, z), _q.setFromAxisAngle(_X, pitch || 0).multiply(_q2.setFromAxisAngle(_Y, ry || 0)), sc ? _s.set(sc[0], sc[1], sc[2]) : _s.set(1, 1, 1))));
    im.castShadow = !MAP[key]?.noShadow; im.receiveShadow = true; im.computeBoundingSphere(); G.add(im); }
  G.userData.zs = order.map(p => p[2]); return G;
}
// reveal за редицата: видими само модулите до фронта
export function pnReveal(G, front) { const zs = G.userData.zs; let n = 0; while (n < zs.length && zs[n] <= front) n++; for (const m of G.children) m.count = n; G.visible = n > 0; }

// ops3d.js: нашият светофар на стълб (tl_stalb, 3,4 м) — лещите (сфери) с имената на стария модел, за да ги пали същият код
export function pnTlight(root) {
  const o = root && root.getObjectByName('tl_stalb'); if (!o) return null;
  const src = o.clone(true); src.position.set(0, 0, 0); src.rotation.set(0, 0, 0);
  const g = new THREE.Group(); for (const [geo] of flatten(src)) { const m = new THREE.Mesh(geo, nashiUlicaAtlas()); m.castShadow = true; g.add(m); }
  const L = [[0.31, 3.05, 0.35, 0xff3030, 'Red_Emissive'], [0.31, 2.6, 0.35, 0xffc400, 'Yellow_Emissive'], [0.31, 2.15, 0.35, 0x30ff60, 'Green_Emissive']];   // svetofari.json → tl_stalb (лицето към +x)
  const sg = new THREE.SphereGeometry(0.13, 10, 8);
  for (const [x, y, z, c, nm] of L) { const m = new THREE.Mesh(sg, new THREE.MeshBasicMaterial({ color: c })); m.name = nm; m.position.set(x, y, z); m.scale.x = 0.4; g.add(m); }
  return g;
}
