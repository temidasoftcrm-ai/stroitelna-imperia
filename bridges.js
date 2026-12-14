// bridges.js — 🌉 bridges-real (f6): мостовете над реката в градовете по истинската карта (Париж, Лондон, Москва, Ню Йорк, Вашингтон) — истински модели
// под платното на улицата (платното, лентите и колите остават където са — на нивото на улицата; моделът е под и около тях).
// Къс пролет (< 140 м; и всички в Париж и Москва) — каменен мост с арки („Stone Bridge 3arch“), повторен по дължината и разтегнат по ширината;
// дълъг (в Ню Йорк, Лондон, Вашингтон) — висящ („LowPoly Manhattan Bridge“). Реката е по-дълбока (cityplan2-3d.js: D.wY), за да се виждат арките.
// Моделите: assets/heavy/bridge/stone.glb, assets/heavy/civic/bridge.glb (CREDITS.txt там).
//   bridgesView(G, P, D, { stone, susp }, flood) → група (или null)
import * as THREE from 'three';
import { mergeGeometries } from 'three/addons/utils/BufferGeometryUtils.js';
import { mnLightMat } from './morenashi.js';
// 🌊 nashi_more (14.12): НАШИТЕ мостове v2 (assets/nashi/more/, файловете идват от game.js PLAN2_MODELS) — разпознават се по корена на модела.
//   deck — platno_y (горната настилка, от дъното y = 0); W — ширината на платното (merki.shirina_platno); L — от bbox без устоите (ustoi_*) и основите (osnov*).
//   Дължината в модела е по Z → завъртаме към x. Устоите: ustoi_z_minus (+ osnova_ustoi_z_minus) — само на модула в −x края, ustoi_z_plus — само в +x края.
//   Основите (osnov*) са от y = 0 надолу (3 м) → scale.y = (дълбочина / 3). ⚡ Рисуванията: всички модули на всички мостове в града —
//   InstancedMesh по материал (каменният: ≤ 4 варианта × 8 материала; висящите: × 14), вместо по едно копие на модул.
const NASHI = { most_kamenen_3arki: { deck: 12, W: 12 }, most_visyasht_proliv_kompakt: { deck: 30, W: 39 }, most_visyasht_proliv: { deck: 40, W: 39 } };
const SUSP_SPLIT = 800;   // проливи под 800 м — компактният (530 м), по-дългите — големият (1230 м)
const OSN_M = 3;   // основите на каменния — 3 м под дъното в света (независимо от мащаба)

// платното в модела (височината на горната настилка, единиците на модела) — измерено в Blender по хоризонталните лица
const DECK = { stone: 13.0, susp: 1.02 };
const LONG = new Set(['newyork', 'london', 'washington']);
const prepped = new WeakMap();
const nashId = src => { let id = null; src.traverse(o => { if (!id && NASHI[o.name]) id = o.name; }); return id; };
const under = (m, re, top) => { for (let q = m; q && q !== top; q = q.parent) if (re.test(q.name || '')) return q.name; return null; };
// нашият: дължината → x, центриран по x/z, платното — на y = 0; bbox без устоите и основите
function prepNash(src, id) {
  const N = NASHI[id], o = src.clone(true), g = new THREE.Group(); g.add(o); o.rotation.y = Math.PI / 2; o.updateMatrixWorld(true);
  const b = new THREE.Box3(), bb = new THREE.Box3();
  o.traverse(m => { if (!m.isMesh || under(m, /^(ustoi_|osnov)/, g)) return; if (!m.geometry.boundingBox) m.geometry.computeBoundingBox(); bb.copy(m.geometry.boundingBox).applyMatrix4(m.matrixWorld); b.union(bb); });
  const c = b.getCenter(new THREE.Vector3()), s = b.getSize(new THREE.Vector3()); o.position.set(-c.x, -b.min.y - N.deck, -c.z);
  o.traverse(m => { if (!m.isMesh) return; const mt = m.material; if (!mt || Array.isArray(mt)) return; if (/^lampa/.test(mt.name || '')) m.material = mnLightMat(mt);
    else if (mt.metalness > 0.4) { mt.metalness = 0.3; mt.roughness = Math.max(mt.roughness ?? 0.5, 0.5); } });
  const r = { g, L: s.x, W: N.W, H: s.y, deck: N.deck, nash: id, parts: new Map() }; prepped.set(src, r); return r;
}
// копие в пространството на g: position/normal/uv (+ color) като Float32 (квантизираните от meshopt — разгънати), индекс Uint32
const ATTR = ['position', 'normal', 'uv', 'color'];
function flat(src, M, need) {
  const g = new THREE.BufferGeometry(), n = src.attributes.position.count;
  for (const k of need) { const a = src.attributes[k], sz = k === 'uv' ? 2 : 3, out = new Float32Array(n * sz);
    if (a) for (let i = 0; i < n; i++) { out[i * sz] = a.getX(i); out[i * sz + 1] = a.getY(i); if (sz > 2) out[i * sz + 2] = a.getZ(i); }
    else if (k === 'color') out.fill(1);
    g.setAttribute(k, new THREE.BufferAttribute(out, sz)); }
  g.setIndex(new THREE.BufferAttribute(src.index ? Uint32Array.from({ length: src.index.count }, (_, i) => src.index.getX(i)) : Uint32Array.from({ length: n }, (_, i) => i), 1));
  if (!src.attributes.normal) g.computeVertexNormals();
  g.applyMatrix4(M); return g;
}
// вариант на модула: vm/vp — устоят в −x/+x края; f — разтягане на основите по y → Map(материал → слята геометрия); кеширано
function nashParts(S, vm, vp, f) {
  const key = (vm ? 1 : 0) + (vp ? 2 : 0) + '|' + f.toFixed(2); if (S.parts.has(key)) return S.parts.get(key);
  const keep = [];
  S.g.traverse(q => { if (/^osnov/.test(q.name || '') && !/^osnov/.test(q.parent?.name || '')) { keep.push([q, q.position.y, q.scale.y]); q.position.y *= f; q.scale.y *= f; } });   // основите — от y = 0 надолу
  S.g.updateMatrixWorld(true);
  const byMat = new Map(), M = new THREE.Matrix4();
  S.g.traverse(m => { if (!m.isMesh || !m.geometry || Array.isArray(m.material)) return; const u = under(m, /^(ustoi_z_|osnova_ustoi_z_)/, S.g);
    if (u && (/minus$/.test(u) ? !vm : !vp)) return;
    (byMat.get(m.material) || byMat.set(m.material, []).get(m.material)).push(m); });
  for (const [q, y, sy] of keep) { q.position.y = y; q.scale.y = sy; } S.g.updateMatrixWorld(true);
  const out = new Map();
  for (const [mt, list] of byMat) {
    const need = ATTR.filter(k => k === 'position' || k === 'normal' || list.some(m => m.geometry.attributes[k]));
    const gs = list.map(m => flat(m.geometry, M.copy(m.matrixWorld), need)), geo = mergeGeometries(gs, false); for (const x of gs) x.dispose();
    if (geo) { geo.computeBoundingSphere(); out.set(mt, geo); } }
  S.parts.set(key, out); return out;
}
// веднъж за модела: дългата ос — по x, центриран по x/z, платното — на y = 0
function prep(src, kind) {
  if (prepped.has(src)) return prepped.get(src);
  const id = nashId(src); if (id) return prepNash(src, id);   // 🌊 nashi_more
  const o = src.clone(true), g = new THREE.Group(); g.add(o); let b = new THREE.Box3().setFromObject(o), s = b.getSize(new THREE.Vector3());
  if (s.z > s.x) { o.rotation.y = Math.PI / 2; o.updateMatrixWorld(true); b = new THREE.Box3().setFromObject(o); s = b.getSize(new THREE.Vector3()); }
  const c = b.getCenter(new THREE.Vector3()); o.position.set(-c.x, -b.min.y - DECK[kind] * (s.y / (b.max.y - b.min.y)), -c.z);
  o.traverse(m => { if (!m.isMesh) return; m.castShadow = m.receiveShadow = true; const mt = m.material; if (mt && mt.metalness > 0.4) { mt.metalness = 0.3; mt.roughness = Math.max(mt.roughness ?? 0.5, 0.5); } });
  const r = { g, L: s.x, W: s.z, H: s.y, deck: DECK[kind] }; prepped.set(src, r); return r;
}
const pt = (rd, s) => { const L = rd.L; let i = 1; while (i < L.length - 1 && L[i] < s) i++; const a = rd.pts[i - 1], b = rd.pts[i], t = (s - L[i - 1]) / ((L[i] - L[i - 1]) || 1); return [a[0] + (b[0] - a[0]) * t, a[1] + (b[1] - a[1]) * t]; };

export function bridgesView(G, P, D, M, flood) {
  if (!M || !M.stone || !D.wY) return null;
  const root = new THREE.Group(); root.name = 'bridgesReal'; root.userData.extShared = true;
  const S = prep(M.stone, 'stone'), U = M.susp ? prep(M.susp, 'susp') : null, depth = -D.wY + 1.5;   // арките — до дъното (малко под водата)
  const U2 = M.susp2 ? prep(M.susp2, 'susp') : null, inst = new Map();   // 🌊 nashi_more: компактният висящ; нашите модули → InstancedMesh (inst: вариант → матрици)
  const put = (P, key, w, x, sc) => { const r = inst.get(key) || inst.set(key, { P, list: [] }).get(key); w.updateMatrix(); r.list.push(w.matrix.clone().multiply(new THREE.Matrix4().compose(new THREE.Vector3(x, 0, 0), new THREE.Quaternion(), sc))); };
  if (flood) { if (!S.nash) flood(S.g, 0xffd9a0, 0.3); if (U && !U.nash) flood(U.g, 0xd8e8ff, 0.4); }   // нашите — без кърпежа (светлините им са свои)
  let n = 0;
  for (const rd of P.roads) { if (!rd.bridge || !rd.bridge.length || /^Ponte|Köprüsü/.test(rd.nm || '')) continue;
    const T = rd.L[rd.L.length - 1];
    for (const [b0, b1] of rd.bridge) { const s0 = Math.max(0, b0 + 1), s1 = Math.min(T, b1 - 1); if (s1 - s0 < 10) continue;
      const a = pt(rd, s0), b = pt(rd, s1), len = Math.hypot(b[0] - a[0], b[1] - a[1]); if (len < 10) continue;
      const W = (rd.w || 8) + 2 * (rd.walk || 2) + 1, ang = -Math.atan2(b[1] - a[1], b[0] - a[0]), w = new THREE.Group();
      w.position.set((a[0] + b[0]) / 2, -0.12, (a[1] + b[1]) / 2); w.rotation.y = ang;
      if (U && (len >= 140 && LONG.has(D.style))) {   // висящ: целият по дължината, кулите — в истинската пропорция
        const V = U.nash && U2 && len < SUSP_SPLIT ? U2 : U, k = len / V.L;
        if (V.nash) put(V, V.nash + '|both', w, 0, new THREE.Vector3(k, Math.min(1, Math.max(k, 0.8)), W / V.W));   // нашият: и двата устоя (в бреговете); височината — поне 0,8 (кулите ≥ 34 м над платното; при k·0,8 излизаха ~16 м)
        else { const o = V.g.clone(true); o.scale.set(k, k * 0.8, W / V.W); w.add(o); }
        w.userData.kind = 'susp'; if (V.nash) w.userData.nash = V.nash;
      } else {   // каменен: арките до водата; толкова пъти, колкото се побират с близки до оригинала пропорции
        const sy = depth / S.deck, nT = Math.max(1, Math.round(len / (S.L * sy * 1.15))), sx = len / (nT * S.L);
        for (let i = 0; i < nT; i++) { const x = -len / 2 + (i + 0.5) * len / nT;
          if (S.nash) { put(S, (i === 0 ? 1 : 0) + (i === nT - 1 ? 2 : 0) + '|' + (OSN_M / (3 * sy)).toFixed(2), w, x, new THREE.Vector3(sx, sy, W / S.W)); continue; }   // 🌊 устоят — само в двата края
          const o = S.g.clone(true); o.scale.set(sx, sy, W / S.W); o.position.x = x; w.add(o); }
        w.userData.kind = 'stone'; if (S.nash) { w.userData.nash = S.nash; w.userData.modules = nT; } }
      w.userData.road = rd.id; root.add(w); n++; } }
  if (!n) return null;
  if (inst.size) {   // 🌊 nashi_more: всички модули на нашите мостове — по едно InstancedMesh на (вариант, материал); отделна група (bridgesLook брои само мостовете в root)
    const ig = new THREE.Group(); ig.name = 'bridgesRealInst'; ig.userData.extShared = true; let draws = 0;
    for (const [key, { P, list }] of inst) { const [v, f] = key.split('|'), parts = P.nash === 'most_kamenen_3arki' ? nashParts(P, +v & 1, +v & 2, +f) : nashParts(P, true, true, 1);
      for (const [mt, geo] of parts) { const im = new THREE.InstancedMesh(geo, mt, list.length); list.forEach((m, i) => im.setMatrixAt(i, m)); im.instanceMatrix.needsUpdate = true;
        im.castShadow = !/^mn_lampa/.test(mt.name || ''); im.receiveShadow = true; im.computeBoundingSphere(); im.userData.extShared = true; ig.add(im); draws++; } }
    root.userData.nashDraws = draws; G.add(ig); root.userData.inst = ig; }
  G.add(root); return root;
}
