// zpnashi.js — 🛤️ nashi_zp (?nashi_zp=1, по подразбиране ИЗКЛЮЧЕНО): НАШАТА ЖП инфраструктура от Темида библиотеката
// (~/3D_biblioteka/nashi/pat_i_ulica/zheleznica, ТОП ★ 09.12) вместо процедурните/свалените части на линията в града:
//   • релсовият път — prava_5_beton (главната линия, гаровите коловози, стрелковите диагонали, минаващите) и prava_5_darvo (депото):
//     подменя „парчето“ 'track' (track-tile 1 × 0,75 → × 4) в instanced() на game.js — влаковете, маршрутите и кривите (trackpath.js) не се пипат;
//   • контактната мрежа — проводниците kn_zhici_20 (стълбът kn_stalb_beton вече е наш — zh_nashi);
//   • буферите в края на коловозите — stoper; пероните — peron_10 (без лампата: гарата има свои фенери); стрелковият механизъм — strelochna_rachka.
// Мащаб: нашите са 1:1 в метри, колея 1435 мм; влаковете на играта са сведени до ширина 2,8 м (trainmodels.js W — нашите вагони са 3,1–3,4 м)
// → релсите също × K = 0,88 (колелата стъпват върху главите); главата на релсата — на RAIL_Y (влаковете стоят на y = 0,3).
// Всичко — InstancedMesh; при зареждането частите на всеки модел се сливат по материал: текстурираните/светещите — поотделно,
// останалите (боя, стомана, гума) — в един материал с цвят по върха → релсите са 3 рисувания на извикване вместо 5.
import * as THREE from 'three';
import { GLTFLoader } from 'three/addons/loaders/GLTFLoader.js';
import { mergeGeometries } from 'three/addons/utils/BufferGeometryUtils.js';

export const NASHI_ZP = typeof location !== 'undefined' && new URLSearchParams(location.search).get('nashi_zp') !== '0';   // ТОП 14.12 (075714_2q)
const DIR = 'assets/nashi/zheleznica/';
export const ZP_K = 0.88, ZP_RAIL_Y = 0.32;   // мащаб на коловоза (колеята на влаковете в играта); височината на главата на релсата
export const ZP = {};   // готовите прототипи: tileB, tileD (за instanced('track')), wires, stoper, peron, rachka — Group от слети мешове (единична матрица)

// сливане по материал: геометриите — в координатите на сцената (+ доп. матрица pre); пропуска възлите, за които skip(name) е вярно
function mergeScene(scene, pre, skip) {
  scene.updateMatrixWorld(true);
  const own = new Map(), plain = [], M = new THREE.Matrix4();
  scene.traverse(o => {
    if (!o.isMesh || (skip && skip(o.name, o))) return;
    const mt = o.material, g0 = o.geometry; let g = new THREE.BufferGeometry();
    for (const a of ['position', 'normal', 'uv']) if (g0.attributes[a]) g.setAttribute(a, g0.attributes[a].clone());
    if (g0.index) { g.setIndex(g0.index.clone()); g = g.toNonIndexed(); }   // всички — без индекс (mergeGeometries иска еднакво)
    if (!g.attributes.uv) g.setAttribute('uv', new THREE.Float32BufferAttribute(new Float32Array(g.attributes.position.count * 2), 2));
    if (!g.attributes.normal) g.computeVertexNormals();
    g.applyMatrix4(M.multiplyMatrices(pre, o.matrixWorld));
    const lit = mt.emissive && mt.emissive.getHex() !== 0;
    if (mt.map || lit) { const k = mt; if (!own.has(k)) own.set(k, []); own.get(k).push(g); return; }
    const c = mt.color || new THREE.Color(1, 1, 1), n = g.attributes.position.count, col = new Float32Array(n * 3);
    for (let i = 0; i < n; i++) { col[i * 3] = c.r; col[i * 3 + 1] = c.g; col[i * 3 + 2] = c.b; }
    g.setAttribute('color', new THREE.BufferAttribute(col, 3)); plain.push(g);
  });
  const out = new THREE.Group();
  for (const [mt, gs] of own) { const m = new THREE.Mesh(gs.length > 1 ? mergeGeometries(gs) : gs[0], mt); m.name = 'zp_' + mt.name; out.add(m); }
  if (plain.length) { const m = new THREE.Mesh(mergeGeometries(plain), new THREE.MeshStandardMaterial({ name: 'zp_boya', vertexColors: true, roughness: 0.6, metalness: 0.15 })); m.name = 'zp_boya'; out.add(m); }   // без огледална среда металът излиза черен → 0,15
  out.traverse(m => { if (m.isMesh) { m.castShadow = true; m.receiveShadow = true; } });
  return out;
}
const tag = (k, g) => { if (g) g.traverse(m => { if (m.isMesh) m.geometry.userData.zp = k; }); return g; };   // за проверката (__zp)
const loader = new GLTFLoader(), get = f => new Promise((ok, no) => loader.load(DIR + f, g => ok(g.scene), undefined, no));
const S = (x, y, z) => new THREE.Matrix4().makeScale(x, y, z), T = (x, y, z) => new THREE.Matrix4().makeTranslation(x, y, z);
const mul = (...ms) => ms.reduce((a, b) => a.multiply(b), new THREE.Matrix4());
let loading = null;
export function zpLoad() {
  if (loading) return loading;
  const lamp = n => /^lampa/.test(n), pads = (n, o) => /^(guma|stomana)$/.test(o.material.name);   // релсите: без подложките/скрепките (192 от 372 △ на модул — от камерата на играта не се виждат) → 180 △ на 4 м
  // парчето на играта: 1 единица по z (центрирано), × 4 в матриците на instanced() → нашият модул 5 м (от 0 до −5 по z) свит до 4 м, × K напречно и по височина
  const tile = mul(S(1 / 4, 1 / 4, 1 / 4), T(0, ZP_RAIL_Y, 0), S(ZP_K, ZP_K, 0.8), T(0, 0, 2.5));
  loading = Promise.all([
    get('prava_5_beton_lod1.glb').then(sc => { ZP.tileB = tag('tileB', mergeScene(sc, tile, pads)); }),
    get('prava_5_darvo_lod1.glb').then(sc => { ZP.tileD = tag('tileD', mergeScene(sc, tile, pads)); }),
    get('kn_zhici_20_lod1.glb').then(sc => { ZP.wires = mergeScene(sc, new THREE.Matrix4()); }),   // 1:1 — стълбът (kn_stalb_beton) е 1:1 и на y = 0: проводникът 5,52 м, носещото въже 6,90 м
    get('stoper_lod1.glb').then(sc => { ZP.stoper = mergeScene(sc, mul(T(0, ZP_RAIL_Y, 0), S(ZP_K, ZP_K, ZP_K)), (n, o) => /^(chakal|darvo)$/.test(o.material.name)); }),   // без баласта и траверсите — стои върху края на коловоза (иначе — трептене)
    get('peron_10_lod1.glb').then(sc => { ZP.peron = mergeScene(sc, T(0, ZP_RAIL_Y, 0), lamp); }),   // перонът — 0,55 м над главата → горе на ~0,87 (процедурният — 0,8); мащабът по x — при поставянето
    get('strelochna_rachka_lod1.glb').then(sc => { ZP.rachka = mergeScene(sc, mul(T(0, ZP_RAIL_Y, 0), S(ZP_K, ZP_K, ZP_K))); }),
  ].map(p => p.catch(e => console.warn('nashi_zp', e)))).then(() => { for (const k of ['wires', 'stoper', 'peron', 'rachka']) tag(k, ZP[k]); return ZP; });
  return loading;
}
// инстанции на прототип (ZP[key]) с матриците mats → Group от InstancedMesh (по едно на материал); null — ако прототипът липсва
export function zpInst(key, mats, shadow = true) {
  const src = ZP[key]; if (!src || !mats.length) return null;
  const g = new THREE.Group(); g.name = 'zp_' + key;
  for (const o of src.children) { const im = new THREE.InstancedMesh(o.geometry, o.material, mats.length); mats.forEach((m, i) => im.setMatrixAt(i, m)); im.castShadow = shadow; im.receiveShadow = true; im.computeBoundingSphere(); g.add(im); }
  if (ZP_SEEN.size > 64) for (const x of ZP_SEEN) if (!x.parent) ZP_SEEN.delete(x);   // старите (премахнати при престрояване)
  ZP_SEEN.add(g); return g;
}
// проверка в конзолата: window.__zp() → по модел: брой инстанции, InstancedMesh-и (= рисувания), триъгълници; търси в сцената от някой наш обект нагоре
const ZP_SEEN = new Set();
if (typeof window !== 'undefined') window.__zp = () => {
  let root = null; for (const g of ZP_SEEN) { let r = g; while (r.parent) r = r.parent; if (r.isScene) { root = r; break; } }
  if (!root) return { on: NASHI_ZP, loaded: Object.keys(ZP), scene: false };
  const out = {}; root.traverse(o => { const k = o.isInstancedMesh && o.geometry.userData.zp; if (!k || !o.visible) return; const r = out[k] || (out[k] = { inst: 0, meshes: 0, tris: 0 }); r.meshes++; r.tris += o.count * o.geometry.attributes.position.count / 3; if (o.geometry === ZP[k]?.children[0]?.geometry) r.inst += o.count; });
  return { on: NASHI_ZP, ...out };
};
const UP = new THREE.Vector3(0, 1, 0), _q = new THREE.Quaternion(), _v = new THREE.Vector3(), _s = new THREE.Vector3();
// матрица: позиция (x, y, z), посока yaw (накъдето сочи +Z на модела), мащаб (sx, sy, sz)
export const zpM = (x, y, z, yaw, sx = 1, sy = 1, sz = 1) => new THREE.Matrix4().compose(_v.set(x, y, z), _q.setFromAxisAngle(UP, yaw), _s.set(sx, sy, sz));
// модул, който тръгва от A (0,0,0) по −Z: от точка a до b (хордата) — посоката и дължината (sz = |ab| / L)
export const zpSpan = (a, b, L, y = 0, sx = 1) => { const dx = b.x - a.x, dz = b.z - a.z, d = Math.hypot(dx, dz); return zpM(a.x, y, a.z, Math.atan2(dx, dz) + Math.PI, sx, 1, d / L); };
// перон по оста на коловоза x, от z0 до z1, от страната side (+1 — към +x, −1 — към −x); ширината w — от ръба (1,6 м от оста при мащаб 1) навън
export function zpPeronMats(x, z0, z1, side, w, edge = 1.6, out = []) {
  const n = Math.max(1, Math.round((z1 - z0) / 10)), L = (z1 - z0) / n, sx = w / 4.05;   // модулът: x 1,6…5,65 (4,05 м), 10 м по −z
  for (let i = 0; i < n; i++) { const za = z0 + i * L;   // без огледални матрици (обърнатите триъгълници в InstancedMesh): side +1 — yaw 0, A в za + L (модулът върви към −z); side −1 — yaw π, A в za
    if (side > 0) out.push(new THREE.Matrix4().compose(_v.set(x + edge - 1.6 * sx, 0, za + L), _q.setFromAxisAngle(UP, 0), _s.set(sx, 1, L / 10)));
    else out.push(new THREE.Matrix4().compose(_v.set(x - edge + 1.6 * sx, 0, za), _q.setFromAxisAngle(UP, Math.PI), _s.set(sx, 1, L / 10)));
  }
  return out;
}
// буфер (stoper) на коловоза x: гредата — на zBeam, dir — накъдето е буферът спрямо коловоза по z (+1 / −1); гредата в модела е на 3,96 м от A
export const zpStoperM = (x, zBeam, dir, y = 0.006) => zpM(x, y, zBeam - dir * 3.96 * ZP_K, dir > 0 ? Math.PI : 0);
// стрелкова ръчка до коловоза x при z: side — от коя страна (+1 / −1), прътът — към коловоза (в модела към −Z, на 2,35 м от оста)
export const zpRachkaM = (x, z, side) => zpM(x + side * 2.35 * ZP_K, 0, z, side > 0 ? Math.PI / 2 : -Math.PI / 2);
