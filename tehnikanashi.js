// tehnikanashi.js — 🚜 НАШАТА строителна техника (одобрена 8.12, ~/3D_biblioteka/nashi/prevozni/tehnika) — ПО ПОДРАЗБИРАНЕ (одобрено 8.12); ?tehnika_nashi=0 — старите модели.
// Копията — assets/nashi/tehnika (blender/nash_tehnika.sh): <име>.glb (_web, lod1) — раздвижените на строежа; <име>_l2.glb (lod2) — неподвижните копия.
// Заместват в A речника същите ключове като старите (sitework.js loadSiteRigs / vehmodels.js GEAR) — останалият код не знае разликата:
//   bager22 → sf-excavator(-rig) „work“ · avtokran24 → sf-mcrane(-rig) „raise“ (+ „work“ за крана на обекта) · samosval24 → sf-dump / sf-dump2(-rig) „tip“ (= „dump“)
//   valyak23 → sf-roller(-rig) „roll“ · greider23 → sf-grader(-rig) „grade“ · betonovoz24 → sf-mixer-rig „spin“ · bagertovarach23 → sf-backhoe(-rig)
//   нови: buldozer23 → sf-bulldozer(-rig) „butane“ · tovarach23 → sf-tovarach(-rig) „cikal“ (тракторът на обекта) · avtovoz24 → sf-avtovoz (магистралите) · pozharna24 → vehmodels.js (пожарната в Европа)
// Адаптерът: възлите вече са кръстени като в старите ригове (slew/luff/tele/hook, drumF/drumB, bed, drumPivot/drum, drawbar/circle, loader/boom/dipper);
// различните клипове — псевдоними (самосвалът „dump“ = „tip“); колелата kolelo_* → wheel_* (wheelspin.js); фаровете → lamp_head/tail_C (vehmodels.js realLamps);
// сините лампи на пожарната → siren_L / siren_R (realSirens).
// ⚡ Рисуванията: моделите са 50–130 части при 12–24 материала (самосвал: 92 рисувания). bake() слива всичко веднъж върху шаблона:
// цветът на материала → в цвета на върховете, материалите → 4 общи (боя/матово/метал/стъкло) + светлините; подвижните възли на ползваните клипове
// стават кости на един SkinnedMesh на материал → ~5–7 рисувания на машина, клипът си върви както преди. Клонинг — SkeletonUtils (scene.clone е подменен).
import * as THREE from 'three';
import { clone as skClone } from 'three/addons/utils/SkeletonUtils.js';
import { mergeGeometries } from 'three/addons/utils/BufferGeometryUtils.js';
import { lampsReal } from './vehmodels.js';
import { SITE } from './scale.js';

export const TN_ON = new URLSearchParams(location.search).get('tehnika_nashi') !== '0';   // одобрено 8.12 — по подразбиране; ?tehnika_nashi=0 — старите (за сравнение)
const DIR = 'assets/nashi/tehnika/';

// машина → [ключ на раздвижения, ключ(ове) на неподвижния, ползвани клипове, псевдоними, колела като кости]
const RIGS = {
  bager22: { rig: ['sf-excavator-rig'], st: ['sf-excavator'], clips: ['work', 'dig'] },
  avtokran24: { rig: ['sf-mcrane-rig'], st: ['sf-mcrane'], clips: ['raise', 'work'] },
  samosval24: { rig: ['sf-dump-rig', 'sf-dump2-rig'], st: ['sf-dump', 'sf-dump2'], clips: ['tip'], alias: { dump: 'tip' }, wheels: true },
  valyak23: { rig: ['sf-roller-rig'], st: ['sf-roller'], clips: ['roll'], by: 'h' },
  greider23: { rig: ['sf-grader-rig'], st: ['sf-grader'], clips: ['grade'] },
  betonovoz24: { rig: ['sf-mixer-rig'], st: [], clips: ['spin'], mixer: true },
  bagertovarach23: { rig: ['sf-backhoe-rig'], st: ['sf-backhoe'], clips: ['work', 'kopae'] },
  buldozer23: { rig: ['sf-bulldozer-rig'], st: ['sf-bulldozer'], clips: ['butane'] },
  tovarach23: { rig: ['sf-tovarach-rig'], st: ['sf-tovarach'], clips: ['cikal'] },
  avtovoz24: { rig: [], st: ['sf-avtovoz'], clips: [], meters: true },   // в метри (като sf-semi-*, hwtraffic.js)
};
// 15.12: в avtovoz24_lod1 (оттам и _l2) на библиотеката задното ляво колело (kolelo_r1L, x 4,68 вместо 0,8) и дясната рампа (rampa_d, x −4,5)
// са изнесени встрани от ремаркето — в играта колелото „висеше“ отделно до/под ремаркето. Позициите — от LOD0 (avtovoz24_web.glb); библиотеката е заключена.
const POSE_FIX = { avtovoz24: { kolelo_r1L: [0.8, -0.64, -10.4], rampa_d: [0, -0.2, -11.88] } };
export const TN_LEN = {};   // истинската дължина (м) по ключ — за SF_LEN / SITE

// ---- сливането
const MATS = {};
const bucketMat = k => MATS[k] || (MATS[k] = k === 'P' ? new THREE.MeshStandardMaterial({ name: 'tn_boya', vertexColors: true, roughness: 0.3, metalness: 0.05 })
  : k === 'D' ? new THREE.MeshStandardMaterial({ name: 'tn_mat', vertexColors: true, roughness: 0.78, metalness: 0 })
  : k === 'M' ? new THREE.MeshStandardMaterial({ name: 'tn_metal', vertexColors: true, roughness: 0.32, metalness: 0.8 })
  : new THREE.MeshStandardMaterial({ name: 'tn_steklo', vertexColors: true, roughness: 0.05, metalness: 0.1, transparent: true, opacity: 0.45, depthWrite: false }));
const LAMP_NM = { light_front: 'lamp_head_C', light_rear: 'lamp_tail_C', light_amber: 'lamp_ind_C' };
const isLit = m => m.emissive && (m.emissive.r + m.emissive.g + m.emissive.b) > 0 && m.emissiveIntensity > 0;
function plainGeo(src, M, col, bi) {   // копие в пространството на корена: position, normal, color (+ skinIndex/skinWeight), с индекс
  const P = src.attributes.position, N = src.attributes.normal, n = P.count, g = new THREE.BufferGeometry();
  const p = new Float32Array(n * 3), q = new Float32Array(n * 3), c = new Float32Array(n * 3), C = src.attributes.color;
  for (let i = 0; i < n; i++) { p[i * 3] = P.getX(i); p[i * 3 + 1] = P.getY(i); p[i * 3 + 2] = P.getZ(i); if (N) { q[i * 3] = N.getX(i); q[i * 3 + 1] = N.getY(i); q[i * 3 + 2] = N.getZ(i); }
    c[i * 3] = col.r * (C ? C.getX(i) : 1); c[i * 3 + 1] = col.g * (C ? C.getY(i) : 1); c[i * 3 + 2] = col.b * (C ? C.getZ(i) : 1); }
  g.setAttribute('position', new THREE.BufferAttribute(p, 3)); g.setAttribute('normal', new THREE.BufferAttribute(q, 3)); g.setAttribute('color', new THREE.BufferAttribute(c, 3));
  if (bi >= 0) { const si = new Uint16Array(n * 4), sw = new Float32Array(n * 4); for (let i = 0; i < n; i++) { si[i * 4] = bi; sw[i * 4] = 1; } g.setAttribute('skinIndex', new THREE.BufferAttribute(si, 4)); g.setAttribute('skinWeight', new THREE.BufferAttribute(sw, 4)); }
  if (src.index) { const I = src.index, ix = new Uint32Array(I.count); for (let i = 0; i < I.count; i++) ix[i] = I.getX(i); g.setIndex(new THREE.BufferAttribute(ix, 1)); }
  else { const ix = new Uint32Array(n); for (let i = 0; i < n; i++) ix[i] = i; g.setIndex(new THREE.BufferAttribute(ix, 1)); }
  if (!N) { g.applyMatrix4(M); g.computeVertexNormals(); } else g.applyMatrix4(M);
  return g;
}
// root — сцената на GLB (в началото, без родител); clips — само ползваните; wheels — kolelo_* остават подвижни (→ wheel_*)
// възлите-кости — всички, които клиповете движат; останалото се слива в корена. Без клипове и колела — обикновени Mesh-ове.
export function bake(root, clips = [], o = {}) {
  root.updateMatrixWorld(true);
  const want = new Set(); for (const c of clips) for (const t of c.tracks) want.add(THREE.PropertyBinding.parseTrackName(t.name).nodeName);
  const isBone = n => want.has(n.name) || (o.wheels && /^(kolelo|wheel)_/.test(n.name) && !/^(kolelo|wheel)_/.test(n.parent?.name || ''));   // колелото — само горният възел (главината)
  let bones = [root]; root.traverse(n => { if (n !== root && isBone(n)) bones.push(n); });
  const skin = bones.length > 1, bIdx = new Map(bones.map((b, i) => [b, i])), inv = new THREE.Matrix4().copy(root.matrixWorld).invert();
  const meshes = []; root.traverse(m => { if (m.isMesh && m.geometry && m.material && !Array.isArray(m.material)) meshes.push(m); });
  const groups = new Map(), M = new THREE.Matrix4();
  for (const m of meshes) {
    let a = m; while (a && !bIdx.has(a)) a = a.parent;   // най-близкият подвижен възел (или коренът)
    const mat = m.material; let side = null; for (let p = m; p && p !== root; p = p.parent) { const s = /^lampa_sinya_(\d)/.exec(p.name); if (s) { side = s[1] === '1' ? 'L' : 'R'; break; } }
    const k = side && o.sirens ? 'S' + side : isLit(mat) ? 'E:' + mat.name : mat.transparent ? 'T' : mat.metalness >= 0.5 ? 'M' : mat.roughness <= 0.36 ? 'P' : 'D';
    const col = k[0] === 'E' || k[0] === 'S' ? new THREE.Color(1, 1, 1) : mat.color.clone();
    M.multiplyMatrices(inv, m.matrixWorld);
    (groups.get(k) || groups.set(k, { mat, list: [] }).get(k)).list.push(plainGeo(m.geometry, M, col, skin ? bIdx.get(a) : -1));
  }
  // старите части вън; подвижните възли и родителите на възли остават като празни Object3D (имената — за клиповете)
  for (const m of meshes) {
    if (!bIdx.has(m) && !m.children.length) { m.parent.remove(m); continue; }
    const e = new THREE.Object3D(); e.name = m.name; e.position.copy(m.position); e.quaternion.copy(m.quaternion); e.scale.copy(m.scale); e.userData = m.userData;
    const par = m.parent, i = par.children.indexOf(m); for (const ch of [...m.children]) e.add(ch); par.children[i] = e; e.parent = par; m.parent = null;
    if (bIdx.has(m)) { bones[bIdx.get(m)] = e; bIdx.set(e, bIdx.get(m)); }
  }
  if (o.wheels) for (const b of bones) if (/^kolelo_/.test(b.name)) b.name = 'wheel_' + b.name.slice(7);   // wheelspin.js
  root.updateMatrixWorld(true);
  const skel = skin ? new THREE.Skeleton(bones) : null, out = [];
  for (const [k, { mat, list }] of groups) {
    const geo = mergeGeometries(list, false); for (const g of list) g.dispose(); if (!geo) continue;
    const material = k[0] === 'E' ? mat : k[0] === 'S' ? Object.assign(mat.clone(), { vertexColors: false }) : bucketMat(k);
    const mesh = skin ? new THREE.SkinnedMesh(geo, material) : new THREE.Mesh(geo, material);
    mesh.name = k[0] === 'S' ? 'siren_' + k[1] : k[0] === 'E' ? (LAMP_NM[mat.name] || 'lampa_' + mat.name) : 'tn_' + k;
    mesh.castShadow = k !== 'T' && k[0] !== 'E' && k[0] !== 'S'; mesh.receiveShadow = true; if (k === 'T') mesh.renderOrder = 2;
    root.add(mesh);
    if (skin) { geo.computeBoundingBox(); geo.computeBoundingSphere(); mesh.bind(skel, new THREE.Matrix4());
      mesh.boundingBox = geo.boundingBox.clone(); mesh.boundingSphere = geo.boundingSphere.clone(); mesh.boundingSphere.radius *= 1.6; }   // стрелата излиза от позата в покой
    out.push(mesh);
  }
  return { draws: out.length, bones: bones.length };
}
// клонинг на раздвижен модел: SkeletonUtils (иначе копията се движат с костите на шаблона)
function skinClone(w) { const f = function () { delete this.clone; try { const c = skClone(this); c.clone = f; return c; } finally { this.clone = f; } }; w.clone = f; return w; }

// обвивката като sitework.js loadSiteRigs / vehmodels.js wrap: дължина 1 по z (или k), център в началото, колелата на y = 0
function wrap(obj, k = null) {
  const w = new THREE.Group(), inner = new THREE.Group(); inner.add(obj); w.add(inner); w.updateMatrixWorld(true);
  let b = new THREE.Box3().setFromObject(w); const s = b.getSize(new THREE.Vector3()), L = s.z;
  inner.scale.setScalar(k ? k / L : 1 / L); w.updateMatrixWorld(true); b = new THREE.Box3().setFromObject(w); const c = b.getCenter(new THREE.Vector3());
  inner.position.set(-c.x, -b.min.y, -c.z); w.userData.realL = L; w.userData.realH = s.y; return w;
}

export const tnStat = {};   // за пробите: { ключ: [рисувания, кости] }
// load(url) → Promise<gltf>; A — моделите на играта. Вика се след loadSiteRigs (замества ключовете им)
export function loadTehnika(load, A) {
  if (!TN_ON) return Promise.resolve();
  const jobs = [];
  for (const [nm, R] of Object.entries(RIGS)) {
    if (R.rig.length) jobs.push(load(DIR + nm + '.glb').then(g => {
      let clips = R.clips.map(c => g.animations.find(a => a.name === c)).filter(Boolean);
      for (const [al, src] of Object.entries(R.alias || {})) { const c = clips.find(x => x.name === src); if (c) { const d = c.clone(); d.name = al; clips.push(d); } }
      if (R.wheels) for (const c of clips) for (const t of c.tracks) t.name = t.name.replace(/^kolelo_/, 'wheel_');
      const st = bake(g.scene, clips, R); lampsReal(g.scene);
      // бетоновозът: строежът (game.js) го мащабира като стария — дължина 1 → 8,47 м (truck-concrete-red × 1,18); тук — дължина L/8,47, за да излезе истинската
      const L0 = R.mixer ? new THREE.Box3().setFromObject(g.scene).getSize(new THREE.Vector3()).z : 0, w = skinClone(wrap(g.scene, R.mixer ? L0 / 8.47 : null));
      for (const k of R.rig) { A[k] = { scene: w, clips, tn: nm }; tnStat[k] = [st.draws, st.bones]; TN_LEN[k] = w.userData.realL; }
    }).catch(e => console.warn('tehnika', nm, e)));
    if (R.st.length) jobs.push(load(DIR + nm + '_l2.glb').then(g => {
      for (const [n, v] of Object.entries(POSE_FIX[nm] || {})) { const o = g.scene.getObjectByName(n); if (o) o.position.set(...v); }   // 15.12: изместените възли в lod1/lod2 на библиотеката — на мястото им от LOD0 (_web)
      const st = bake(g.scene, [], {}); lampsReal(g.scene); const w = wrap(g.scene, R.meters ? new THREE.Box3().setFromObject(g.scene).getSize(new THREE.Vector3()).z : null);
      for (const k of R.st) { A[k] = { scene: w, tn: nm }; tnStat[k] = [st.draws, 1]; TN_LEN[k] = w.userData.realL;
        if (SITE[k]) SITE[k].m = R.by === 'h' ? w.userData.realH : w.userData.realL; }   // scale.js siteK: истинските метри на нашия модел
    }).catch(e => console.warn('tehnika', nm, e)));
  }
  return Promise.all(jobs).then(() => { window.__tehnika = tnStat; window.__tehnikaA = A; });
}

// ---- машините на играча (game.js spawnUnit): кой модел и клип за всеки вид; вика се преди всяка нова машина (SF_VEH е по-долу в game.js)
let unitsDone = false;
export function tnUnits(A, SF_VEH, SF_LEN, SITE_RIG) {
  if (!TN_ON || unitsDone || !A['sf-excavator-rig']?.tn) return; unitsDone = true;
  const L = k => TN_LEN[k + '-rig'] || TN_LEN[k];
  if (A['sf-bulldozer']) { SF_VEH.bulldozer = 'sf-bulldozer'; SITE_RIG.bulldozer = ['sf-bulldozer-rig', 'butane', 0, 'move']; }
  if (A['sf-tovarach']) { SF_VEH.tractor = 'sf-tovarach'; SITE_RIG.tractor = ['sf-tovarach-rig', 'cikal', 0, 'move']; }   // „Трактор“ — подравняване: челният товарач
  if (A['sf-mcrane-rig']?.tn) SITE_RIG.crane = ['sf-mcrane-rig', 'raise', 0, 'crane'];   // кранът на обекта: опорите, стрелата горе, после работният цикъл
  if (A['sf-roller-rig']?.tn) SITE_RIG.roller = ['sf-roller-rig', 'roll', 0, 'move'];   // валякът минава напред-назад, барабаните — според посоката
  if (A['sf-dump2-rig']?.tn) { SF_VEH.truck = 'sf-dump2'; SITE_RIG.truck = ['sf-dump2-rig', 'dump', 14]; }
  for (const [t, k] of Object.entries(SF_VEH)) if (typeof k === 'string' && A[k]?.tn && L(k)) SF_LEN[t] = L(k);   // истинските дължини
}
// след swapRig (game.js spawnUnit): движението за 'move' и двата клипа на крана
export function tnRig(rig, A, key, mode) {
  if (!rig || !mode) return rig;
  if (mode === 'move') rig.move = 1;
  if (mode === 'crane') {   // raise (веднъж, остава горе) → work (в кръг); stop() — двата (машината тръгва, обратно в покой)
    const c = A[key].clips.find(x => x.name === 'work'); if (!c) return rig;
    const raise = rig.action, work = rig.mixer.clipAction(c); raise.setLoop(THREE.LoopOnce, 1); raise.clampWhenFinished = true;
    rig.mixer.addEventListener('finished', e => { if (e.action === raise) { work.reset().play(); raise.stop(); } });
    rig.action = { stop() { raise.stop(); work.stop(); return this; }, reset() { work.stop(); raise.reset(); return this; }, play() { raise.play(); return this; }, isRunning: () => raise.isRunning() || work.isRunning() };
  }
  return rig;
}

// ---- пробата (от конзолата/headless): всички раздвижени машини в редица до точка (x, z) в сцената на играта, клиповете вървят
//   __tehnikaShow(__dbg.scene(), x, z) → [[ключ, x, z], …]; __tehnikaShow(null) — маха ги
let showG = null;
if (TN_ON) window.__tehnikaShow = (scene, x = 0, z = 0, gap = 14, at = null) => {   // at — [[x, z, yaw], …] място за всяка машина (вместо редицата)
  if (showG) { showG.parent?.remove(showG); showG.userData.stop = 1; showG = null; } if (!scene) return null;
  const A = window.__tehnikaA; if (!A) return null; showG = new THREE.Group(); scene.add(showG); const out = [], mix = [];
  const keys = ['sf-excavator-rig', 'sf-mcrane-rig', 'sf-dump-rig', 'sf-mixer-rig', 'sf-roller-rig', 'sf-grader-rig', 'sf-bulldozer-rig', 'sf-tovarach-rig', 'sf-backhoe-rig'];
  const clip = { 'sf-excavator-rig': 'work', 'sf-mcrane-rig': 'raise', 'sf-dump-rig': 'tip', 'sf-mixer-rig': 'spin', 'sf-roller-rig': 'roll', 'sf-grader-rig': 'grade', 'sf-bulldozer-rig': 'butane', 'sf-tovarach-rig': 'cikal', 'sf-backhoe-rig': 'work' };
  keys.forEach((k, i) => { const R = A[k]; if (!R) return; const o = R.scene.clone(true), L = TN_LEN[k] || 8; o.scale.setScalar(k === 'sf-mixer-rig' ? 8.47 : L); const P = at && at[i] ? at[i] : [x + i * gap, z, 0]; o.position.set(P[0], 0, P[1]); o.rotation.y = P[2] || 0; showG.add(o);
    const m = new THREE.AnimationMixer(o), c = R.clips.find(q => q.name === clip[k]); if (c) { const a = m.clipAction(c); if (k === 'sf-mcrane-rig') { a.setLoop(THREE.LoopOnce, 1); a.clampWhenFinished = true; } a.play(); }
    mix.push(m); out.push([k, o.position.x, o.position.z, L]); });
  let t0 = performance.now(); const g = showG; const tick = () => { if (g.userData.stop) return; const t = performance.now(), dt = Math.min(0.1, (t - t0) / 1000); t0 = t; for (const m of mix) m.update(dt); requestAnimationFrame(tick); }; tick();
  return out;
};
