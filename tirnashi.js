// tirnashi.js — 🚛 nashi_tir (14.12, ПО ПОДРАЗБИРАНЕ; ?nashi_tir=0 — старите Scania R / Volvo FH от Sketchfab): НАШИТЕ съвременни ТИР-ове
// от Темида библиотеката (~/3D_biblioteka/nashi/prevozni/kamioni, само четене; копията — assets/nashi/tir/).
//   ЕС: magistrala26 (сив, хладилно), balkan25 (завесно синьо), trakia24 (цистерна гориво)
//   САЩ: preria26 (дълъг капак, 53′ фургон), strela27 (аеро, хладилно), kanyon25 (плоско с дървен материал)
// Моделите: метри, Y нагоре, предницата към +Z, земя y = 0, началото — средата на дължината; възли: sedlo (шкворенът) → remarke
// (цялото полуремарке, върти се около вертикалата на седлото), wheel_* (главината — пивот), kormilo_1L/1D, светлини lampa_* / r_lampa_*.
//   A['sf-trk-0|1'] — само влекачът (<име>_vlekach_web.glb): дължина 1 по z, центриран (договорът на trucks.js);
//                     userData.trkL — истинската дължина в метри (trucks.js мащабира по нея и казва на агента дължината на кабината)
//   A['sf-semi-0|1'] — целият ТИР (<име>_lod2.glb / _lod1.glb — SEMI_F) в метри (магистралите, hwtraffic.js): ремаркето — възел „semi-trailer“ на шкворена,
//                     userData.semi = { zk, za, zf, zr } (както semiRig в vehmodels.js), колелата — userData.wheelR
// И двата ключа носят variants с userData.polReg — game.js model() избира по региона на града (ЕС/BG/RU — европейските, Америка — американските,
// останалият свят — всички).
// ⚡ Сливане: цветът на материала → в цвета на върховете; материалите → 4 общи (боя/матово/метал/стъкло с алфа във върховете) + светлините
// по страни (lamp_head_L/R, lamp_tail_L/R, lamp_ind_L/R — vehmodels.js realLamps); ремаркето и колелата — кости на SkinnedMesh
// (един скелет) → ~10 рисувания на ТИР вместо ~60.
import * as THREE from 'three';
import { clone as skClone } from 'three/addons/utils/SkeletonUtils.js';
import { mergeGeometries } from 'three/addons/utils/BufferGeometryUtils.js';

export const TIR_ON = new URLSearchParams(location.search).get('nashi_tir') !== '0';
const DIR = 'assets/nashi/tir/';
const EU = ['bg', 'eu', 'ru', 'xx'], AM = ['am', 'xx'];
export const TIR_REG = { magistrala26: EU, balkan25: EU, trakia24: EU, preria26: AM, strela27: AM, kanyon25: AM };
// файлът на целия ТИР за магистралата: LOD2 (~9 000 △); при хладилните/фургоните LOD2 е развалил тялото на ремаркето (rem_boya — 1 триъгълник),
// при kanyon25 — дървения товар (drvo1 — 13 △) → LOD1 (~25 000 △)
const SEMI_F = { magistrala26: '_lod1', preria26: '_lod1', strela27: '_lod1', kanyon25: '_lod1' };
export const tirStat = {};   // за проверка: { име: { trk: рисувания, semi: рисувания } }

// материалите на модела → вид светлина (останалите светещи — габарити, заден ход — като обикновена боя, без светене денем)
const LAMP = { light_far: 'head', light_stop: 'tail', light_zadni: 'tail', light_migach: 'ind' };
const BUCKET = {};
const bucketMat = k => BUCKET[k] || (BUCKET[k] = k === 'P' ? new THREE.MeshStandardMaterial({ name: 'tir_boya', vertexColors: true, roughness: 0.3, metalness: 0.1 })
  : k === 'D' ? new THREE.MeshStandardMaterial({ name: 'tir_mat', vertexColors: true, roughness: 0.78, metalness: 0 })
  : k === 'M' ? new THREE.MeshStandardMaterial({ name: 'tir_metal', vertexColors: true, roughness: 0.32, metalness: 0.75 })
  : new THREE.MeshStandardMaterial({ name: 'tir_steklo', vertexColors: true, roughness: 0.05, metalness: 0.1, transparent: true, depthWrite: false }));
const LAMP_MAT = {};
function lampMat(k, m) {   // светлината: цветът на модела; излъчването — изключено (vehmodels.js realLamps пали фаровете/стоповете нощем и при спиране)
  if (LAMP_MAT[k]) return LAMP_MAT[k];
  const c = new THREE.MeshStandardMaterial({ name: 'tir_' + k, color: m.color.clone(), roughness: 0.25, metalness: 0 });
  c.emissive = (m.emissive || new THREE.Color(0)).clone(); c.emissiveIntensity = 0;
  return (LAMP_MAT[k] = c);
}

// копие на геометрията в пространството на корена: position, normal, color (RGB или RGBA), skinIndex/skinWeight; tri — само тези триъгълници
function plainGeo(src, M, col, alpha, bi, tri = null) {
  const P = src.attributes.position, N = src.attributes.normal, n = P.count, g = new THREE.BufferGeometry(), cs = alpha == null ? 3 : 4;
  const p = new Float32Array(n * 3), q = new Float32Array(n * 3), c = new Float32Array(n * cs);
  for (let i = 0; i < n; i++) { p[i * 3] = P.getX(i); p[i * 3 + 1] = P.getY(i); p[i * 3 + 2] = P.getZ(i); if (N) { q[i * 3] = N.getX(i); q[i * 3 + 1] = N.getY(i); q[i * 3 + 2] = N.getZ(i); }
    c[i * cs] = col.r; c[i * cs + 1] = col.g; c[i * cs + 2] = col.b; if (cs === 4) c[i * 4 + 3] = alpha; }
  g.setAttribute('position', new THREE.BufferAttribute(p, 3)); g.setAttribute('normal', new THREE.BufferAttribute(q, 3)); g.setAttribute('color', new THREE.BufferAttribute(c, cs));
  if (bi >= 0) { const si = new Uint16Array(n * 4), sw = new Float32Array(n * 4); for (let i = 0; i < n; i++) { si[i * 4] = bi; sw[i * 4] = 1; } g.setAttribute('skinIndex', new THREE.BufferAttribute(si, 4)); g.setAttribute('skinWeight', new THREE.BufferAttribute(sw, 4)); }
  const I = src.index, ic = I ? I.count : n, ix = []; for (let i = 0; i < ic; i += 3) if (!tri || tri[i / 3]) for (let j = 0; j < 3; j++) ix.push(I ? I.getX(i + j) : i + j);
  g.setIndex(new THREE.BufferAttribute(new Uint32Array(ix), 1));
  g.applyMatrix4(M); if (!N) g.computeVertexNormals();
  return g;
}
// страната на всеки триъгълник (x в корена: +x — лявата, както addTruckLamps)
function sides(src, M) {
  const P = src.attributes.position, I = src.index, ic = I ? I.count : P.count, L = [], v = new THREE.Vector3(), c = new THREE.Vector3();
  for (let i = 0; i < ic; i += 3) { c.set(0, 0, 0); for (let j = 0; j < 3; j++) c.add(v.fromBufferAttribute(P, I ? I.getX(i + j) : i + j).applyMatrix4(M)); L.push(c.x >= 0); }
  return L;
}

// root — сцената на GLB (без родител); skin — ремаркето (remarke → „semi-trailer“) и колелата остават подвижни (кости)
function tirBake(root, skin) {
  root.updateMatrixWorld(true);
  const bones = [root];
  if (skin) { const t = root.getObjectByName('remarke'); if (t) bones.push(t); root.traverse(n => { if (/^wheel_/.test(n.name) && !/^wheel_/.test(n.parent?.name || '')) bones.push(n); }); }
  const bIdx = new Map(bones.map((b, i) => [b, i])), inv = new THREE.Matrix4().copy(root.matrixWorld).invert(), M = new THREE.Matrix4();
  const meshes = []; root.traverse(m => { if (m.isMesh && m.geometry && m.material && !Array.isArray(m.material)) meshes.push(m); });
  const groups = new Map(), put = (k, mat, g) => (groups.get(k) || groups.set(k, { mat, list: [] }).get(k)).list.push(g);
  for (const m of meshes) {
    let a = m; while (a && !bIdx.has(a)) a = a.parent; const bi = skin ? bIdx.get(a || root) : -1;
    const mat = m.material, lk = LAMP[mat.name]; M.multiplyMatrices(inv, m.matrixWorld);
    if (lk) { const S = sides(m.geometry, M); for (const [sd, want] of [['L', true], ['R', false]]) { const tri = S.map(s => s === want); if (tri.some(Boolean)) put('E:' + lk + ':' + sd, mat, plainGeo(m.geometry, M, mat.color, null, bi, tri)); } continue; }
    const k = mat.transparent ? 'T' : mat.metalness >= 0.5 ? 'M' : mat.roughness <= 0.36 ? 'P' : 'D';
    put(k, mat, plainGeo(m.geometry, M, mat.color, k === 'T' ? mat.opacity : null, bi));
  }
  // старите части вън; костите и възлите с деца остават като празни Object3D (имената — за колелата и шарнира)
  for (const m of meshes) {
    if (!bIdx.has(m) && !m.children.length) { m.parent.remove(m); continue; }
    const e = new THREE.Object3D(); e.name = m.name; e.position.copy(m.position); e.quaternion.copy(m.quaternion); e.scale.copy(m.scale); e.userData = m.userData;
    const par = m.parent, i = par.children.indexOf(m); for (const ch of [...m.children]) e.add(ch); par.children[i] = e; e.parent = par; m.parent = null;
    if (bIdx.has(m)) { bones[bIdx.get(m)] = e; bIdx.set(e, bIdx.get(m)); }
  }
  root.updateMatrixWorld(true);
  const skel = skin ? new THREE.Skeleton(bones) : null; let draws = 0;
  const body = new THREE.Group(); body.name = 'tir_body'; root.add(body);   // слетите — в отделна група: vehmodels.js lampsAt маха преките деца с userData.lamp (кръгчетата), а realLamps слага lamp = 'rear' и на истинските стопове
  for (const [k, { mat, list }] of groups) {
    const geo = mergeGeometries(list, false); for (const g of list) g.dispose(); if (!geo) continue;
    const [, lk, sd] = k.split(':'), material = lk ? lampMat(lk + sd, mat) : bucketMat(k);
    const mesh = skin ? new THREE.SkinnedMesh(geo, material) : new THREE.Mesh(geo, material);
    mesh.name = lk ? 'lamp_' + lk + '_' + sd : 'tir_' + k; mesh.castShadow = false; mesh.receiveShadow = true; if (k === 'T') mesh.renderOrder = 2;
    body.add(mesh); draws++;
    if (skin) { geo.computeBoundingBox(); geo.computeBoundingSphere(); mesh.bind(skel, new THREE.Matrix4()); mesh.boundingBox = geo.boundingBox.clone(); mesh.boundingSphere = geo.boundingSphere.clone(); mesh.boundingSphere.radius *= 1.6; }   // ремаркето излиза от позата в покой при завой
  }
  return draws;
}
// клонинг на модел с кости: SkeletonUtils (иначе копията се движат с костите на шаблона) — model() вика .clone(true)
function skinClone(w) { const f = function () { delete this.clone; try { const c = skClone(this); c.clone = f; return c; } finally { this.clone = f; } }; w.clone = f; return w; }
const wz = (o, n) => { const v = new THREE.Vector3(); return o.getObjectByName(n)?.getWorldPosition(v); };

// load(url) → Promise<gltf>; A — моделите; V — { wrap, addTruckLamps, lampsFix, lampsReal } от vehmodels.js (без кръгов импорт)
export function loadNashiTir(load, A, V) {
  const names = Object.keys(TIR_REG), trk = {}, semi = {};
  const jobs = names.map(nm => Promise.all([
    load(DIR + nm + '_vlekach_web.glb').then(g => {   // влекачът за trucks.js (ремаркето с товара е на фирмата)
      const sc = g.scene; sc.traverse(m => { if (m.isMesh) m.castShadow = false; });
      const d = tirBake(sc, false); V.lampsReal(sc);
      const L = new THREE.Box3().setFromObject(sc).getSize(new THREE.Vector3()).z, w = V.wrap(sc, 0, null);
      w.userData.trkL = L; w.userData.polReg = TIR_REG[nm]; w.userData.tir = nm; trk[nm] = w; (tirStat[nm] = tirStat[nm] || {}).trk = d;
    }),
    load(DIR + nm + (SEMI_F[nm] || '_lod2') + '.glb').then(g => {   // целият ТИР за магистралата
      const o = g.scene; o.traverse(m => { if (m.isMesh) m.castShadow = false; });
      const d = tirBake(o, true); o.updateMatrixWorld(true);
      const T = o.getObjectByName('remarke'), W = []; o.traverse(n => { if (/^wheel_/.test(n.name) && !/^wheel_/.test(n.parent?.name || '')) W.push(n); });
      const P = new THREE.Vector3(), zs = re => { const a = W.filter(n => re.test(n.name)).map(n => n.getWorldPosition(P).z); return a.length ? a.reduce((s, z) => s + z, 0) / a.length : null; };
      for (const n of W) n.userData.wheelR = Math.max(0.3, n.getWorldPosition(P).y);   // главината е на височината на радиуса
      const zk = (wz(o, 'sedlo') || new THREE.Vector3()).z, za = zs(/^wheel_r/), zf = zs(/^wheel_1/), zr = zs(/^wheel_[23]/);
      if (T) T.name = 'semi-trailer';
      o.userData.semi = { zk, za: (za ?? zk - 7.7) - zk, zf: zf ?? zk + 3, zr: zr ?? zk };
      // фаровете/стоповете — истинските (realLamps); кръгчетата на addTruckLamps — само мигачите; задните — на ремаркето (завиват с него)
      const B = new THREE.Box3(); o.traverse(m => { if (m.isMesh && !(m.material && m.material.transparent)) B.expandByObject(m); });
      V.addTruckLamps(o, 0, 2.5, 0.9, B.min.z);
      for (const c of o.children) if (c.geometry?.type === 'PlaneGeometry' && c.position.z > 0) c.position.z = B.max.z + 0.05;
      const R = V.lampsFix(o);
      // нощем истинските фарове са малки (стъклото на LOD-а) → и меко ореолче отпред/отзад (както кръгчетата на старите, но по-малко)
      if (R && V.truckLamps) { const LM = V.truckLamps(), c = new THREE.Vector3();
        for (const [k, sx] of [['head', 1], ['head', -1], ['tail', 1], ['tail', -1]]) { const b = R.box(k, sx); if (!b) continue; b.getCenter(c);
          const h = new THREE.Mesh(new THREE.PlaneGeometry(0.7, 0.7), k === 'head' ? LM.front : LM.rear); h.position.set(c.x, c.y, k === 'head' ? b.max.z + 0.06 : b.min.z - 0.06); if (k === 'tail') h.rotation.y = Math.PI; h.scale.setScalar(k === 'head' ? 1 : 0.6); h.userData.halo = k; o.add(h); } }
      if (T) for (const c of [...o.children]) if ((c.userData.lamp || c.userData.halo) && c.position.z < zk) T.attach(c);
      o.userData.polReg = TIR_REG[nm]; o.userData.tir = nm; semi[nm] = skinClone(o); (tirStat[nm] = tirStat[nm] || {}).semi = d;
    }),
  ]).catch(e => console.warn('nashi_tir', nm, e)));
  return Promise.all(jobs).then(() => {
    const vt = names.map(n => trk[n]).filter(Boolean), vs = names.map(n => semi[n]).filter(Boolean);
    for (const i of [0, 1]) {   // два ключа както досега (hwtraffic.js ги тегли поравно с другите тежки); вариантите — по региона (game.js model); във втория — обратен ред (model.k е общ брояч → иначе някой модел може да не излезе)
      if (vt.length) A['sf-trk-' + i] = { scene: vt[i % vt.length], variants: i ? [...vt].reverse() : vt };
      if (vs.length) A['sf-semi-' + i] = { scene: vs[i % vs.length], variants: i ? [...vs].reverse() : vs };
    }
  });
}

// ─────────────────────────────────────────────────────────────────────────────────────────────────────────────────────────────
// 🚚 nashi_tir (14.12, същият флаг): СРЕДНИТЕ КАМИОНИ и ПОЛУРЕМАРКЕТАТА от Темида библиотеката (копията — assets/nashi/kamioni/, LOD2)
//   A['sf-car-BoxTruck'] — вместо белия фургон от Meshy (магистралата, truck-box): kurier26 (ЕС, двукрила врата) / pioner26 (САЩ, ролетка);
//                          variants с userData.polReg (game.js model — по региона, както ТИР-овете); колелата — кости (hwtraffic.js ги върти)
//   REM[име] — полуремаркетата за камиона на фирмата (trucks.js): kamenar26 (самосвал), betonovoz26, gorski26 (трупи), kristal26 (стъкло),
//              stomana26 (платформа/арматура), balkan25 (завесното ремарке на ТИР-а — мебели). Началото на групата е ШКВОРЕНЪТ (x = z = 0, земя y = 0);
//              userData.rem = { nm, F (шкворен → челото), L (шкворен → задния край), ax (шкворен → средата на осите) }
// Сливане без скелет: всяка подвижна част (коритото, капакът, буталото по секции, барабанът, товарът) — свой възел със слетите си
// мешове (по материал в 4 общи + светлините по страни), всичко останало — в корена.
const KDIR = 'assets/nashi/kamioni/';
export const KAM_REG = { kurier26: EU, pioner26: AM };
export const REM = {};
const REM_F = { kamenar26: KDIR + 'kamenar26_lod2.glb', betonovoz26: KDIR + 'betonovoz26_lod2.glb', gorski26: KDIR + 'gorski26_lod2.glb', kristal26: KDIR + 'kristal26_lod2.glb', stomana26: KDIR + 'stomana26_lod2.glb', balkan25: DIR + 'balkan25_lod2.glb' };
const PART_RX = /^(korito|korito_kapak|cilindar|cilindar_\d|baraban|tovar_\w+)$/;
function bakeParts(root) {
  root.updateMatrixWorld(true);
  const parts = new Set([root]); root.traverse(n => { if (n !== root && PART_RX.test(n.name)) parts.add(n); });
  const meshes = []; root.traverse(m => { if (m.isMesh && m.geometry && m.material && !Array.isArray(m.material)) meshes.push(m); });
  const groups = new Map(), inv = new THREE.Matrix4().copy(root.matrixWorld).invert(), MR = new THREE.Matrix4(), M = new THREE.Matrix4(), IP = new Map();
  const put = (p, k, mat, g) => { const key = p.uuid + '|' + k; (groups.get(key) || groups.set(key, { p, k, mat, list: [] }).get(key)).list.push(g); };
  for (const m of meshes) {
    let p = m; while (p && !parts.has(p)) p = p.parent; p = p || root;
    let ip = IP.get(p); if (!ip) IP.set(p, ip = new THREE.Matrix4().copy(p.matrixWorld).invert());
    const mat = m.material, lk = LAMP[mat.name]; M.multiplyMatrices(ip, m.matrixWorld); MR.multiplyMatrices(inv, m.matrixWorld);
    if (lk) { const S = sides(m.geometry, MR); for (const [sd, want] of [['L', true], ['R', false]]) { const tri = S.map(s => s === want); if (tri.some(Boolean)) put(p, 'E:' + lk + ':' + sd, mat, plainGeo(m.geometry, M, mat.color, null, -1, tri)); } continue; }
    const k = mat.transparent ? 'T' : mat.metalness >= 0.5 ? 'M' : mat.roughness <= 0.36 ? 'P' : 'D';
    put(p, k, mat, plainGeo(m.geometry, M, mat.color, k === 'T' ? mat.opacity : null, -1));
  }
  const rep = new Map();   // мешовете — вън; частите-мешове и мешовете с деца → празни Object3D със същата трансформация
  for (const m of meshes) {
    if (!parts.has(m) && !m.children.length) { m.parent.remove(m); continue; }
    const e = new THREE.Object3D(); e.name = m.name; e.position.copy(m.position); e.quaternion.copy(m.quaternion); e.scale.copy(m.scale); e.userData = m.userData;
    const par = m.parent, i = par.children.indexOf(m); for (const ch of [...m.children]) e.add(ch); par.children[i] = e; e.parent = par; m.parent = null; rep.set(m, e);
  }
  let draws = 0;
  for (const { p, k, mat, list } of groups.values()) {
    const geo = mergeGeometries(list, false); for (const g of list) g.dispose(); if (!geo) continue;
    const [, lk, sd] = k.split(':'), mesh = new THREE.Mesh(geo, lk ? lampMat(lk + sd, mat) : bucketMat(k));
    mesh.name = lk ? 'lamp_' + lk + '_' + sd : 'tir_' + k; mesh.castShadow = false; mesh.receiveShadow = true; if (k === 'T') mesh.renderOrder = 2;
    (rep.get(p) || p).add(mesh); draws++;
  }
  root.updateMatrixWorld(true);
  return draws;
}
// фаровете/стоповете на камион без ремарке (както ТИР-а за магистралата): мигачите — кръгчетата на addTruckLamps, нощем — ореолчета
function rigLamps(o, V) {
  const B = new THREE.Box3(); o.traverse(m => { if (m.isMesh && !(m.material && m.material.transparent)) B.expandByObject(m); });
  V.addTruckLamps(o, 0, 2.4, 0.9, B.min.z);
  for (const c of o.children) if (c.geometry?.type === 'PlaneGeometry' && c.position.z > 0) c.position.z = B.max.z + 0.05;
  const R = V.lampsFix(o);
  if (R && V.truckLamps) { const LM = V.truckLamps(), c = new THREE.Vector3();
    for (const [k, sx] of [['head', 1], ['head', -1], ['tail', 1], ['tail', -1]]) { const b = R.box(k, sx); if (!b) continue; b.getCenter(c);
      const h = new THREE.Mesh(new THREE.PlaneGeometry(0.6, 0.6), k === 'head' ? LM.front : LM.rear); h.position.set(c.x, c.y, k === 'head' ? b.max.z + 0.06 : b.min.z - 0.06); if (k === 'tail') h.rotation.y = Math.PI; h.scale.setScalar(k === 'head' ? 1 : 0.6); h.userData.halo = k; o.add(h); } }
}
export const kamStat = {};   // за проверка: { име: рисувания }
// load(url) → Promise<gltf>; box — и средните камиони (truck-box); → Promise<bool> (има ли A['sf-car-BoxTruck'])
export function loadNashiKamioni(load, A, V, box = true) {
  const vb = [];
  const jobs = (box ? Object.keys(KAM_REG) : []).map(nm => load(KDIR + nm + '_lod2.glb').then(g => {
    const o = g.scene; o.traverse(m => { if (m.isMesh) m.castShadow = false; });
    const d = tirBake(o, true); o.updateMatrixWorld(true);   // колелата — кости (wheel_1L/1D под kormilo_*, wheel_2L/2D)
    const P = new THREE.Vector3(); o.traverse(n => { if (/^wheel_/.test(n.name) && !/^wheel_/.test(n.parent?.name || '')) n.userData.wheelR = Math.max(0.3, n.getWorldPosition(P).y); });
    rigLamps(o, V);
    o.userData.polReg = KAM_REG[nm]; o.userData.kam = nm; vb.push(skinClone(o)); kamStat[nm] = d;
  }).catch(e => console.warn('nashi_tir kamion', nm, e)));
  for (const [nm, f] of Object.entries(REM_F)) jobs.push(load(f).then(g => {
    const o = g.scene, T = o.getObjectByName('remarke'); if (!T) return;
    o.updateMatrixWorld(true);
    { const drop = []; o.traverse(m => { if (m.isMesh) { let a = m; while (a && a !== T) a = a.parent; if (!a) drop.push(m); } }); for (const m of drop) m.parent.remove(m); }   // balkan25: само ремаркето (без влекача)
    o.traverse(m => { if (m.isMesh) m.castShadow = false; });
    const kp = T.getWorldPosition(new THREE.Vector3()), P = new THREE.Vector3(), W = [];
    o.traverse(n => { if (/^wheel_r/.test(n.name)) W.push(n.getWorldPosition(P).z); });
    const d = bakeParts(o); V.lampsReal(o);
    const B = new THREE.Box3(); o.traverse(m => { if (m.isMesh) B.expandByObject(m); });
    const gr = new THREE.Group(); gr.name = 'rem_' + nm; o.position.set(-kp.x, 0, -kp.z); gr.add(o); gr.updateMatrixWorld(true);
    gr.userData.rem = { nm, F: B.max.z - kp.z, L: kp.z - B.min.z, ax: W.length ? kp.z - W.reduce((s, z) => s + z, 0) / W.length : 7.7 };
    for (const n of ['cilindar_1', 'cilindar_2', 'cilindar_3', 'cilindar_4', 'cilindar_5', 'cilindar_6', 'cilindar_7']) { const c = gr.getObjectByName(n); if (c) c.userData.y0 = c.position.y; }
    REM[nm] = gr; kamStat[nm] = d;
  }).catch(e => console.warn('nashi_tir remarke', nm, e)));
  return Promise.all(jobs).then(() => {
    if (!vb.length) return false;
    A['sf-car-BoxTruck'] = { scene: vb[0], variants: vb };
    return true;
  });
}
// копие на ремаркето + управлението на подвижните части; null — няма такова
const _v = new THREE.Vector3();
export function remClone(nm) {
  const t = REM[nm]; if (!t) return null;
  const g = t.clone(true), q = n => g.getObjectByName(n);
  const r = { g, ...g.userData.rem, korito: q('korito'), kapak: q('korito_kapak'), cil: q('cilindar'), cel: q('cilindar_cel'), baraban: q('baraban'),
    cils: [1, 2, 3, 4, 5, 6, 7].map(k => q('cilindar_' + k)).filter(Boolean), tovar: null };
  g.traverse(n => { if (!r.tovar && /^tovar_/.test(n.name)) r.tovar = n; });
  // кипване: f = 0…1 → 0…45° (формулите от kamenar26.json): коритото около шарнира, капакът виси отвесно, буталото гледа към cilindar_cel и се разтяга
  r.tip = f => {
    if (!r.korito) return; const th = Math.max(0, Math.min(1, f)) * Math.PI / 4;
    r.korito.rotation.x = -th; if (r.kapak) r.kapak.rotation.x = th;
    if (!r.cil || !r.cel) return;
    _v.copy(r.cel.position).applyQuaternion(r.korito.quaternion).add(r.korito.position).sub(r.cil.position);   // T − B в рамката на remarke
    r.cil.rotation.set(Math.atan2(_v.z, _v.y), 0, 0);
    const L = _v.length(), n = r.cils.length; r.cils.forEach((c, i) => { c.position.y = (c.userData.y0 || 0) + (L - 2.15) * i / Math.max(1, n - 1); });
  };
  return r;
}
