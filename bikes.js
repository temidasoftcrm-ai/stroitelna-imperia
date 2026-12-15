// bikes.js — 🚲 bikes (f9): велосипедисти и тротинетки по велоалеите в европейските градове (плана v2).
// Велоалея: червена ивица 0,9 м до бордюра на булевардите, околовръстните и кейовете (в Амстердам и Копенхаген — и по улиците),
// в посоката на движението (дясно/ляво според P.drive). Колоездачите карат по нея, на кръстовището завиват по друга алея
// (плавна дъга през възела), в задънена улица — обратно. Само близо до камерата (R м); нощем по-малко и с фарче/стоп; в дъжд — по-малко.
// Евтино: по една InstancedMesh на част (колело, рамка, торс, глава, крака/ръце — „кости“ с IK на педалите, тротинетка).
// const b = createBikes({ parent, plan() → { P, ox, oz } | null, many() → 0…1, hour(), wet(), night(), on() });  b.update(dt, target);  b.clear()
import * as THREE from 'three';
import { mergeGeometries } from 'three/addons/utils/BufferGeometryUtils.js';
import { feature } from './lab/feature.js';
const BGAP = feature('bike-gap'), NOCLIP = feature('no-clip');
import { PN_KOLELO, PN_KOLELO_URL, PN_KOLOEZDACH_URL, PN_KOLOEZDACH_FAR_URL, PN_TROTINETIST_URL } from './prevozninashi.js';
import { clone as skClone } from 'three/addons/utils/SkeletonUtils.js';   // 🚲 nashi_kolela (14.12 — по подразбиране; ?nashi_kolela=0 — bicycle.glb): нашето kolelo_gradsko_v1 (човекът — още cyclist.glb)
import { gfxLevel } from './gfxpresets.js';   // bikes-real: на „Ниско“/„Много ниско“ — процедурните части (без GLB)

const R = 420, MAX = 46, LANE_CLS = new Set(['blvd', 'ring', 'quay']);
// 🚲 city-life3: улиците с червена алея — game.js стеснява крайната лента на колите там (cityplan2 P.bikeOff), за да не влизат колите в алеята
export const bikeRoad = (rd, all) => !rd.noCars && !rd.oneway && rd.pts.length >= 2 && (LANE_CLS.has(rd.cls) || (!!all && rd.cls === 'street'));
const TOPS = [0x2b5fa8, 0xd23b3b, 0xf2b630, 0x2f7d4f, 0xeeeeee, 0x333333, 0xe56b1f, 0x8e44ad, 0x5bc0de], FRAMES = [0x1d1d1d, 0x1d1d1d, 0x1d1d1d, 0x8a1c1c, 0x24489c, 0x2f6f4f, 0xd8d2c4];
const SKIN = [0xf1c27d, 0xe0ac69, 0xc68642, 0x8d5524, 0xffdbac];
const bone = (w, d) => new THREE.BoxGeometry(w, 1, d).translate(0, 0.5, 0);   // по +y от началото — мащабът по y = дължината
function frameGeo() {   // рамката на колелото: тръби между точките (напред +z, нагоре y)
  const P = { rh: [0, 0.33, -0.52], fh: [0, 0.33, 0.52], bb: [0, 0.3, 0], st: [0, 0.86, -0.18], hd: [0, 0.92, 0.38], hb: [0, 1.04, 0.36] }, G = [];
  const tube = (a, b, r = 0.025) => { const A = new THREE.Vector3(...P[a]), B = new THREE.Vector3(...P[b]), d = B.clone().sub(A), g = new THREE.CylinderGeometry(r, r, d.length(), 5).translate(0, d.length() / 2, 0);
    g.applyQuaternion(new THREE.Quaternion().setFromUnitVectors(new THREE.Vector3(0, 1, 0), d.normalize())); g.translate(A.x, A.y, A.z); G.push(g); };
  tube('rh', 'bb'); tube('rh', 'st'); tube('bb', 'st'); tube('bb', 'hd'); tube('st', 'hd'); tube('hd', 'fh'); tube('hd', 'hb');
  G.push(new THREE.BoxGeometry(0.5, 0.03, 0.03).translate(0, 1.04, 0.36), new THREE.BoxGeometry(0.12, 0.04, 0.24).translate(0, 0.9, -0.2));   // кормило, седалка
  G.push(new THREE.BoxGeometry(0.16, 0.03, 0.42).translate(0, 0.62, -0.42));   // багажник отзад
  return mergeGeometries(G.map(g => g.toNonIndexed ? g.toNonIndexed() : g));
}
function scooterGeo() {
  const G = [new THREE.BoxGeometry(0.16, 0.05, 0.78).translate(0, 0.12, 0), new THREE.CylinderGeometry(0.022, 0.022, 0.98, 6).translate(0, 0.49, 0).rotateX(-0.18).translate(0, 0.1, 0.36), new THREE.BoxGeometry(0.46, 0.03, 0.03).translate(0, 1.06, 0.53)];
  return mergeGeometries(G.map(g => g.toNonIndexed()));
}

// ---- bikes-real (T1): градско колело с истински пропорции (спици, курбели с плочата, калници, багажник) и колоездач от заоблени „кости“
// (бедро/подбедрица/рамо/предмишница, обувки, длани, каска или коса), наведен напред, с ръце на кормилото; накланя се в завоя.
// Всяка част е една InstancedMesh, както досега; цвят на върха (тъмни гуми/седалка, метал) × цвят на инстанцията. realGeo() — точката за частите от GLB.
const RP = { rh: [0, 0.34, -0.52], fh: [0, 0.34, 0.54], bb: [0, 0.3, 0], st: [0, 0.82, -0.16], sd: [0, 0.95, -0.21], hd: [0, 0.86, 0.39], hb: [0, 1.06, 0.31] };
const PANTS = [0x26303d, 0x1d1d1d, 0x3b4a63, 0x8a7a5c, 0x4b5320, 0x5a5a5a], HAIR = [0x2a1a10, 0x4a2f1b, 0x111111, 0x8a6a3a, 0xc9a25a, 0x777777];
const HELMET = [0xeeeeee, 0x1d1d1d, 0xd23b3b, 0x2b5fa8, 0xf2b630, 0x2f7d4f], SHOE = [0x1d1d1d, 0xeeeeee, 0x5a4636, 0x2b5fa8];
const tint = (g, hex) => { const c = new THREE.Color(hex), n = g.attributes.position.count, a = new Float32Array(n * 3); for (let i = 0; i < n; i++) c.toArray(a, i * 3); g.setAttribute('color', new THREE.BufferAttribute(a, 3)); return g; };
const merged = G => mergeGeometries(G.map(g => { g = g.index ? g.toNonIndexed() : g; if (g.attributes.uv) g.deleteAttribute('uv'); return g; }));
function tube(a, b, r, hex = 0xffffff, seg = 6) { const A = new THREE.Vector3(...a), B = new THREE.Vector3(...b), d = B.clone().sub(A), g = new THREE.CylinderGeometry(r, r, d.length(), seg, 1, true).translate(0, d.length() / 2, 0);
  g.applyQuaternion(new THREE.Quaternion().setFromUnitVectors(new THREE.Vector3(0, 1, 0), d.normalize())); g.translate(A.x, A.y, A.z); return tint(g, hex); }
function realGeo() {
  const P = RP, DK = 0x161616, MET = 0xb8bcc2;
  // колело: ос по x, в равнината y–z, център в 0 (въртим го като инстанция)
  const W = [tint(new THREE.TorusGeometry(0.34, 0.024, 6, 28).rotateY(Math.PI / 2), DK), tint(new THREE.TorusGeometry(0.312, 0.011, 4, 28).rotateY(Math.PI / 2), MET), tint(new THREE.CylinderGeometry(0.03, 0.03, 0.09, 8).rotateZ(Math.PI / 2), MET)];
  for (let i = 0; i < 16; i++) { const a = i / 16 * Math.PI * 2; W.push(tube([i % 2 ? 0.03 : -0.03, 0, 0], [0, Math.sin(a) * 0.31, Math.cos(a) * 0.31], 0.0035, MET, 3)); }
  // рамка (бял цвят на върха → оцветява се от инстанцията), вилка, кормило, седалка, калници, багажник, фар, верига
  const F = [tube(P.rh, P.bb, 0.016), tube(P.rh, P.st, 0.014), tube(P.bb, P.st, 0.02), tube(P.bb, P.hd, 0.024), tube(P.st, P.hd, 0.02), tube(P.hd, [0, 0.95, 0.37], 0.022)];
  for (const x of [-0.05, 0.05]) F.push(tube([x, 0.86, 0.39], [x, 0.34, 0.54], 0.012, MET));
  F.push(tube(P.st, P.sd, 0.013, MET), tube([0, 0.95, 0.37], [0, 1.06, 0.33], 0.016, MET), tube([-0.3, 1.06, 0.31], [0.3, 1.06, 0.31], 0.012, MET));
  for (const x of [-1, 1]) F.push(tube([x * 0.22, 1.06, 0.31], [x * 0.33, 1.06, 0.31], 0.019, DK));   // ръкохватките
  F.push(tint(new THREE.BoxGeometry(0.15, 0.05, 0.27).translate(0, 0.96, -0.22), DK), tint(new THREE.BoxGeometry(0.08, 0.04, 0.1).translate(0, 0.965, -0.06), DK));   // седалката с носа
  const fender = (z, a0, a1) => tint(new THREE.TorusGeometry(0.375, 0.03, 4, 10, a1 - a0).rotateZ(a0).rotateY(Math.PI / 2).translate(0, 0.34, z), 0xffffff);   // ъгъл 0 — назад, π/2 — горе
  F.push(fender(-0.52, 0.25, 2.0), fender(0.54, 1.1, 2.8), tint(new THREE.BoxGeometry(0.17, 0.018, 0.4).translate(0, 0.72, -0.5), MET));
  for (const x of [-0.07, 0.07]) F.push(tube([x, 0.72, -0.32], [x, 0.34, -0.52], 0.007, MET, 3));
  F.push(tint(new THREE.CylinderGeometry(0.035, 0.035, 0.06, 8).rotateX(Math.PI / 2).translate(0, 0.98, 0.42), DK), tube([0.07, 0.4, 0], [0.07, 0.38, -0.52], 0.006, DK, 3), tube([0.07, 0.2, 0], [0.07, 0.3, -0.52], 0.006, DK, 3));
  // курбели с плочата и педалите: център в 0 (на каретката), лявата ръка нагоре (+y), дясната надолу — въртим като инстанция около x
  const C = [tint(new THREE.TorusGeometry(0.1, 0.008, 3, 20).rotateY(Math.PI / 2).translate(0.07, 0, 0), MET), tube([0.09, 0, 0], [0.09, -0.17, 0], 0.012, MET, 4), tube([-0.09, 0, 0], [-0.09, 0.17, 0], 0.012, MET, 4)];
  for (const s of [-1, 1]) C.push(tint(new THREE.BoxGeometry(0.1, 0.02, 0.08).translate(-s * 0.14, s * 0.17, 0), DK));
  const cap = new THREE.CapsuleGeometry(0.5, 1, 3, 8).scale(1, 0.5, 1).translate(0, 0.5, 0);   // заоблена „кост“ от y=0 до 1 → мащаб (ширина, дължина, дълбочина)
  const helmet = merged([tint(new THREE.SphereGeometry(0.135, 12, 6, 0, Math.PI * 2, 0, Math.PI * 0.52).scale(0.95, 0.85, 1.2), 0xffffff), tint(new THREE.BoxGeometry(0.2, 0.014, 0.07).translate(0, 0.005, 0.16), 0x333333)]);
  return { wheel: merged(W), frame: merged(F), crank: merged(C), limb: cap, head: new THREE.SphereGeometry(0.105, 12, 8).scale(0.92, 1.08, 1), cap: helmet };
}

// ---- bikes-real с моделите (T2): assets/vehicles/bicycle.glb („Low poly bicycle“, Khsuzan) и assets/people/cyclist.glb („Bearded man“, Agor_), CC BY 4.0.
// Колелото: рамка / колело / курбели (с педалите) — по една InstancedMesh, въртят се около оста си. Човекът: твърди части (торс с главата, бедро, подбедрица с ходилото,
// рамо, предмишница с дланта) с начало в ставата и по +y; поставят се с IK като процедурните. Дрехите, кожата, косата и брадата се оцветяват за всеки колоездач:
// текстурата е изпечена в цвят на върха по триъгълници + маска (0 — както е, 1 — горнище, 2 — панталон, 3 — кожа, 4 — коса, 5 — брада: цвят на косата или на кожата = обръснат).
// Ако GLB не се зареди — остават процедурните части от realGeo().
const BK = 1.06, RK = 0.92;   // колелото — малко по-голямо (седалката на 0,87 м), човекът (1,78 м) — малко по-нисък, за да стигне педалите без силно свити колене
const BCOL = { 'Material.005': -1, 'Material.006': 0x2a2a2a, 'Material.007': 0x1e2530, 'Material.008': 0xc8c8c8, 'material_0': 0x333333, 'Material.001': 0x1c1c1c, 'Material.002': 0xb0b4b8, 'Material.003': 0xc0c4c8, 'Material.009': 0x9a9ea4 };
let glbP = null;
function loadBikeGlb() {
  return glbP || (glbP = (async () => {
    const { GLTFLoader } = await import('three/addons/loaders/GLTFLoader.js'), L = new GLTFLoader();
    const [b, c] = await Promise.all([L.loadAsync(PN_KOLELO ? PN_KOLELO_URL : 'assets/vehicles/bicycle.glb'), L.loadAsync(PN_KOLELO ? PN_KOLOEZDACH_FAR_URL : 'assets/people/cyclist.glb')]);   // 🚲 nashi_kolela: човекът — нашият koloezdach_v2 (LOD2), cyclist.glb изобщо не се тегли
    b.scene.updateMatrixWorld(true); c.scene.updateMatrixWorld(true);
    // част от колелото в собствената си ос (с подчастите — педалите към курбела), цветовете на материалите — в цвят на върха (-1 = боята на рамката → цвят на инстанцията)
    const bpart = (name, paint) => { const n = b.scene.getObjectByName(name), inv = n.matrixWorld.clone().invert(), G = [];
      n.traverse(o => { if (!o.isMesh) return; const g = o.geometry.clone().applyMatrix4(inv.clone().multiply(o.matrixWorld)), k = BCOL[o.material.name] ?? 0x888888; G.push(tint(g, k < 0 ? paint : k)); });
      return { geo: merged(G).scale(BK, BK, BK), at: n.getWorldPosition(new THREE.Vector3()).multiplyScalar(BK) }; };
    const NB = PN_KOLELO ? nashBike(b.scene) : null;   // 🚲 nashi_kolela: рамката (ramka + kormilo), колелото, курбелите с педалите — по материала (lak → боята на инстанцията)
    const frame = NB ? NB.frame : bpart('frame', 0xffffff), wheel = NB ? NB.wheel : bpart('wheel_front', 0x9aa0a6), crank = NB ? NB.crank : bpart('crank', 0x9aa0a6);
    if (PN_KOLELO) { const kz = kzPhases(c), tr = await L.loadAsync(PN_TROTINETIST_URL).then(trotParts).catch(e => { console.warn('nashi_kolela: trotinetist26', e); return null; });   // 🛴 тротинетистът (ТОП 14.12)
      if (kz) return { frame: frame.geo, wheel: wheel.geo, crank: crank.geo, wF: NB.wF, wR: NB.wR, bb: crank.at, pedR: NB.pedR, nb: NB, kz, tr }; throw new Error('koloezdach_v2: няма pedal_cycle'); }
    // човекът: цветовете на текстурата по триъгълници
    const cn = n => c.scene.getObjectByName(n), mesh = n => { let m = null; cn(n).traverse(o => { if (o.isMesh && !m) m = o; }); return m; }, img = mesh('torso').material.map.image;
    const cv = document.createElement('canvas'); cv.width = img.width; cv.height = img.height; const cx = cv.getContext('2d'); cx.drawImage(img, 0, 0); const px = cx.getImageData(0, 0, img.width, img.height).data;
    const tris = g => { g = g.index ? g.toNonIndexed() : g.clone(); const uv = g.attributes.uv, p = g.attributes.position, out = [];
      for (let i = 0; i < p.count; i += 3) { const u = (uv.getX(i) + uv.getX(i + 1) + uv.getX(i + 2)) / 3, w = (uv.getY(i) + uv.getY(i + 1) + uv.getY(i + 2)) / 3;
        const x = Math.min(img.width - 1, Math.max(0, Math.floor((u - Math.floor(u)) * img.width))), y = Math.min(img.height - 1, Math.max(0, Math.floor((w - Math.floor(w)) * img.height))), o = (y * img.width + x) * 4;
        out.push({ c: [px[o] / 255, px[o + 1] / 255, px[o + 2] / 255], y: (p.getY(i) + p.getY(i + 1) + p.getY(i + 2)) / 3, z: (p.getZ(i) + p.getZ(i + 1) + p.getZ(i + 2)) / 3 }); }
      return { g, T: out }; };
    const mode = (T, f = () => true) => { const h = new Map(); for (const t of T) if (f(t)) { const k = t.c.map(v => Math.round(v * 12)).join(); let e = h.get(k); if (!e) h.set(k, e = { n: 0, c: t.c }); e.n++; } let best = null; for (const v of h.values()) if (!best || v.n > best.n) best = v; return best ? best.c : [1, 0, 1]; };
    const dist = (a, b) => Math.hypot(a[0] - b[0], a[1] - b[1], a[2] - b[2]), lum = c => 0.3 * c[0] + 0.59 * c[1] + 0.11 * c[2];
    const P = { torso: tris(mesh('torso').geometry), head: tris(mesh('head').geometry), thigh: tris(mesh('thigh_L').geometry), shin: tris(mesh('shin_L').geometry), upper: tris(mesh('upperarm_L').geometry), fore: tris(mesh('forearm_L').geometry) };
    const SH = mode(P.torso.T), PA = mode(P.thigh.T), SK = mode(P.fore.T, t => t.y > 0.33), HR = mode(P.head.T, t => t.y > 0.22);
    const bake = ({ g, T }, kinds, head = false) => { const n = g.attributes.position.count, col = new Float32Array(n * 3), mk = new Float32Array(n), cc = new THREE.Color();
      // най-близкият от еталоните (тоновете на ризата/панталона/кожата/косата в текстурата са по няколко нюанса); маскираните пазят само светлината на нюанса
      const refs = [[1, SH], [2, PA], [3, SK], [4, HR]].filter(([k]) => kinds.includes(k) || k === 3 || (head && k === 4));
      T.forEach((t, i) => { let m = 0, best = 0.45, ref = null; for (const [k, c] of refs) { const d = dist(t.c, c); if (d < best) { best = d; m = k; ref = c; } }
        if (head) {   // косата и брадата са в много нюанси (изпечена светлина — до почти черно): по тон и яркост, не по един еталон; кожата — светлите топли
          const [r0, g0, b0] = t.c, mx = Math.max(r0, g0, b0), mn = Math.min(r0, g0, b0), hue = mx === mn ? 0 : mx === r0 ? 60 * (((g0 - b0) / (mx - mn) + 6) % 6) : mx === g0 ? 60 * ((b0 - r0) / (mx - mn) + 2) : 60 * ((r0 - g0) / (mx - mn) + 4), warm = hue < 50 || hue > 340;
          if (m !== 3 && warm && mx > 0.62 && (mx - mn) / mx < 0.62) { m = 3; ref = SK; } else if (m !== 3 && (mx < 0.2 || (warm && mx < 0.62))) { m = 4; ref = HR; } }
        if (m === 4 && t.y < 0.12 && t.z > 0) m = 5;
        if (m) { const f = Math.max(m >= 4 ? 0.45 : 0.6, Math.min(1.35, lum(t.c) / Math.max(0.05, lum(ref)))); cc.setRGB(f, f, f); } else cc.setRGB(t.c[0], t.c[1], t.c[2], THREE.SRGBColorSpace);
        for (let j = 0; j < 3; j++) { cc.toArray(col, (i * 3 + j) * 3); mk[i * 3 + j] = m; } });
      g.setAttribute('color', new THREE.BufferAttribute(col, 3)); g.setAttribute('tintMask', new THREE.BufferAttribute(mk, 1)); g.deleteAttribute('uv'); return g; };
    // главата — в торса (относителното положение от позата в GLB); дланта — свита до юмрук около ръкохватката (не плоска като в T-позата)
    const tN = cn('torso'), headL = tN.matrix.clone().invert().multiply(cn('head').matrix);
    const torso = mergeGeometries([bake(P.torso, [1, 2]), bake(P.head, [], true).applyMatrix4(headL)]);
    const fore = bake(P.fore, [1]), fp = fore.attributes.position;
    for (let i = 0; i < fp.count; i++) { const y = fp.getY(i); if (y > 0.29) fp.setXYZ(i, fp.getX(i) * 0.8, 0.29 + (y - 0.29) * 0.42, 0.02 + (fp.getZ(i) - 0.02) * 0.8); }
    fore.computeVertexNormals();
    const hipL = cn('thigh_L').position.clone().applyMatrix4(tN.matrix.clone().invert());   // тазобедрената става в торса
    return { frame: frame.geo, wheel: wheel.geo, crank: crank.geo, wF: NB ? NB.wF : b.scene.getObjectByName('wheel_front').position.clone().multiplyScalar(BK), wR: NB ? NB.wR : b.scene.getObjectByName('wheel_rear').position.clone().multiplyScalar(BK), bb: crank.at,
      pedR: NB ? NB.pedR : b.scene.getObjectByName('pedal_R').position.clone().multiplyScalar(BK), nb: NB, torso, thigh: bake(P.thigh, [2]), shin: bake(P.shin, [2]), upper: bake(P.upper, [1]), fore, headL, hip: hipL,
      helmetL: headL.clone().multiply(new THREE.Matrix4().makeTranslation(0, 0.16, -0.01)).multiply(new THREE.Matrix4().makeScale(1.12, 1.12, 1.12)) };
  })().catch(e => { console.warn('bikes-real: GLB', e); return null; }));
}
// 🚲 nashi_kolela: нашето градско колело (kolelo_gradsko_v1, LOD1; 28", седалката 0,965 м) — умалено NK (седалката ~0,87 м, като на стария при BK), за да стигне
// човекът (cyclist.glb × RK) педалите. Части: рамка = ramka + kormilo (без предното колело), колело = kolelo_predno (ос X), курбели = pedali (+ педалите);
// цветът — от материала (lak → 0xffffff × боята на инстанцията, както стария). Ръкохватките и седалката — от геометрията.
const NK = 0.9;
// 🚲 nashi_kolela: далечните колоездачи — нашият koloezdach_v2 (LOD2, само тялото: кожа, коса, дрехи, обувки), изпечен в 4 пози от pedal_cycle
// (t = 0 / 0,25 / 0,5 / 0,75 — SkeletonUtils не трябва: скелетът на заредения модел, applyBoneTransform → обикновена мрежа); текстурите → цвят на върха;
// × NK, началото — на земята под колелото (като рамката от nashBike). drawGlb избира позата по r.cr и завърта курбела точно на нея (краката стоят на педалите).
const TAU = Math.PI * 2;
// разнообразие (14.12): маска по върховете от оригиналните материали — 1 горнище, 2 панталон (male_casualsuit02 по костите: краката и под таза), 3 коса;
// маскираните пазят само светлината на текстурата (яркост / средната яркост на областта) × цвета на колоездача (r.top / r.pants / r.hair — същите палитри)
const KZ_LEG = /(UpLeg|Leg|Foot|ToeBase)$/, KZ_PX = new Map(), LUM = c => 0.2126 * c[0] + 0.7152 * c[1] + 0.0722 * c[2];
let kzCv = null, CAPG = null;
const kzPix = im => { let e = KZ_PX.get(im); if (!e) { const cv = kzCv || (kzCv = document.createElement('canvas')), cx = cv.getContext('2d', { willReadFrequently: true }); cv.width = im.width; cv.height = im.height; cx.drawImage(im, 0, 0); e = { w: im.width, h: im.height, d: cx.getImageData(0, 0, im.width, im.height).data }; KZ_PX.set(im, e); } return e; };
function kzMaskOf(m) {
  const mt = m.material, nm = (mt.name || '') + ' ' + m.name, g = m.geometry, P = g.attributes.position, n = P.count, uv = g.attributes.uv, T = mt.map && mt.map.image ? kzPix(mt.map.image) : null;
  const kind = /short02|kosa/i.test(nm) ? 3 : /suit/i.test(nm) ? 1 : 0, col = new Float32Array(n * 3), mk = new Float32Array(n), cc = new THREE.Color(), v = new THREE.Vector3();
  let hipsY = -1e9, leg = null; const si = g.attributes.skinIndex, sw = g.attributes.skinWeight;
  if (kind === 1 && m.skeleton && si && sw) { const S = m.skeleton, hi = S.bones.findIndex(b => /Hips$/.test(b.name)); if (hi >= 0) hipsY = new THREE.Matrix4().copy(S.boneInverses[hi]).invert().elements[13]; leg = S.bones.map(b => KZ_LEG.test(b.name)); }
  const GW = ['getX', 'getY', 'getZ', 'getW'];
  for (let i = 0; i < n; i++) { if (T && uv) { let u = uv.getX(i), w = uv.getY(i); u -= Math.floor(u); w -= Math.floor(w); const o = (Math.min(T.h - 1, (w * T.h) | 0) * T.w + Math.min(T.w - 1, (u * T.w) | 0)) * 4; cc.setRGB(T.d[o] / 255, T.d[o + 1] / 255, T.d[o + 2] / 255, THREE.SRGBColorSpace); } else cc.setRGB(1, 1, 1);
    if (mt.color) cc.multiply(mt.color); cc.toArray(col, i * 3);
    let k = kind; if (leg) { let bi = 0, bw = -1; for (const f of GW) { const w = sw[f](i); if (w > bw) { bw = w; bi = si[f](i); } } v.fromBufferAttribute(P, i).applyMatrix4(m.bindMatrix); if (leg[bi] || v.y < hipsY) k = 2; }
    mk[i] = k; }
  return { col, mk };
}
const kzRefs = L => { const s = [0, 0, 0, 0], c = [0, 0, 0, 0]; for (const { col, mk } of L) for (let i = 0; i < mk.length; i++) { const k = mk[i]; if (k) { s[k] += LUM([col[i * 3], col[i * 3 + 1], col[i * 3 + 2]]); c[k]++; } } return s.map((v, k) => c[k] ? v / c[k] : 1); };
// каската: върху костта Head (нагоре по главата ~0,1 м), в координатите на модела
const kzHelm = sc => { let h = null; sc.traverse(o => { if (!h && o.isBone && /Head$/.test(o.name)) h = o; }); if (!h) return null; const p = new THREE.Vector3(), q0 = new THREE.Quaternion(), s0 = new THREE.Vector3(); h.matrixWorld.decompose(p, q0, s0);
  return { bone: h, w: new THREE.Matrix4().compose(p, q0, new THREE.Vector3(1, 1, 1)).multiply(new THREE.Matrix4().makeTranslation(0, 0.1, 0.005)).multiply(new THREE.Matrix4().makeScale(0.9, 0.9, 0.9)) }; };
function kzPhases(g) {
  const sc = g.scene, clip = g.animations.find(a => a.name === 'pedal_cycle'); if (!clip) return null;
  const mx = new THREE.AnimationMixer(sc); mx.clipAction(clip).play();
  const SK = []; sc.traverse(o => { if (o.isSkinnedMesh && !/^(migli|vezhdi|oci)/.test(o.name)) SK.push(o); });
  const v = new THREE.Vector3(), MK = SK.map(kzMaskOf), REF = kzRefs(MK);
  const COL = MK.map(({ col, mk }) => { const out = col.slice(); for (let i = 0; i < mk.length; i++) if (mk[i]) { const f = Math.max(0.25, Math.min(1.8, LUM([col[i * 3], col[i * 3 + 1], col[i * 3 + 2]]) / REF[mk[i]])); out[i * 3] = out[i * 3 + 1] = out[i * 3 + 2] = f; } return out; });
  const NKM = new THREE.Matrix4().makeScale(NK, NK, NK);
  return [0, 0.25, 0.5, 0.75].map(t => { mx.setTime(t * clip.duration); sc.updateMatrixWorld(true);
    const G = SK.map((m, k) => { m.skeleton.update(); const P = m.geometry.attributes.position, n = P.count, pos = new Float32Array(n * 3);
      for (let i = 0; i < n; i++) { v.fromBufferAttribute(P, i); m.applyBoneTransform(i, v); v.applyMatrix4(m.matrixWorld); v.toArray(pos, i * 3); }
      const g2 = new THREE.BufferGeometry(); g2.setAttribute('position', new THREE.BufferAttribute(pos, 3)); g2.setAttribute('color', new THREE.BufferAttribute(COL[k], 3)); g2.setAttribute('tintMask', new THREE.BufferAttribute(MK[k].mk, 1)); if (m.geometry.index) g2.setIndex(Array.from(m.geometry.index.array)); return g2; });
    const g3 = mergeGeometries(G); g3.computeVertexNormals(); g3.scale(NK, NK, NK); const H = kzHelm(sc); g3.userData.helm = H ? NKM.clone().multiply(H.w) : null; return g3; });
}
// 🛴 trotinetist26 (ТОП 14.12, LOD1, в метри, земя y = 0 под гумите): тротинетката (daska + kormilo + far + stop, по материалите — като nashBike part()),
// колелото wheel_F (опора в оста, въртене около X), изпеченият човек chovek — цвят по върховете от атласа + маска по височина и цвят
// (панталон 0,25–1,08 м, горнище 1,0–1,62 м, коса над 1,75 м — по преобладаващия цвят в пояса) → kzFarMat като далечните колоездачи
function trotParts(g) {
  const R = g.scene; R.updateMatrixWorld(true); const node = n => R.getObjectByName(n), inv = R.matrixWorld.clone().invert();
  const geoOf = (o, base) => { const g2 = o.geometry.clone().applyMatrix4((base ? base.matrixWorld.clone().invert() : inv.clone()).multiply(o.matrixWorld)); for (const a of Object.keys(g2.attributes)) if (a !== 'position' && a !== 'normal') g2.deleteAttribute(a); const m = Array.isArray(o.material) ? o.material[0] : o.material; return tint(g2, m && m.color ? m.color.getHex() : 0x888888); };
  const under = (o, top, re) => { for (let q = o; q && q !== top; q = q.parent) if (re.test(q.name)) return true; return false; };   // възлите с няколко материала са групи от мрежи
  const meshes = (n, skip, base) => { const top = node(n), G2 = []; if (top) top.traverse(o => { if (o.isMesh && !(skip && under(o, top, skip))) G2.push(geoOf(o, base)); }); return G2; };
  const G = [...meshes('daska'), ...meshes('kormilo', /^wheel_F/), ...meshes('stop')];
  const wf = node('wheel_F'), wr = node('wheel_R'), far = node('far'), stop = node('stop'), ch = node('chovek'), P = v => v.getWorldPosition(new THREE.Vector3());
  // човекът
  const hg = ch.geometry.clone().applyMatrix4(inv.clone().multiply(ch.matrixWorld)), pos = hg.attributes.position, uv = hg.attributes.uv, n = pos.count, mt = ch.material, T = mt.map && mt.map.image ? kzPix(mt.map.image) : null, col = new Float32Array(n * 3), cc = new THREE.Color();
  for (let i = 0; i < n; i++) { if (T && uv) { let u = uv.getX(i), w = uv.getY(i); u -= Math.floor(u); w -= Math.floor(w); const o = (Math.min(T.h - 1, (w * T.h) | 0) * T.w + Math.min(T.w - 1, (u * T.w) | 0)) * 4; cc.setRGB(T.d[o] / 255, T.d[o + 1] / 255, T.d[o + 2] / 255, THREE.SRGBColorSpace); } else cc.setRGB(0.7, 0.7, 0.7); cc.toArray(col, i * 3); }
  const C = i => [col[i * 3], col[i * 3 + 1], col[i * 3 + 2]], dist = (a, b) => Math.hypot(a[0] - b[0], a[1] - b[1], a[2] - b[2]);
  const mode = (lo, hi) => { const h = new Map(); for (let i = 0; i < n; i++) { const y = pos.getY(i); if (y < lo || y > hi) continue; const c = C(i), k = c.map(v => Math.round(v * 10)).join(); let e = h.get(k); if (!e) h.set(k, e = { n: 0, s: [0, 0, 0] }); e.n++; e.s[0] += c[0]; e.s[1] += c[1]; e.s[2] += c[2]; } let b = null; for (const e of h.values()) if (!b || e.n > b.n) b = e; return b ? b.s.map(v => v / b.n) : [1, 0, 1]; };
  const mP = mode(0.45, 0.95), mT = mode(1.2, 1.5), mH = mode(1.87, 1.93), mk = new Float32Array(n);
  for (let i = 0; i < n; i++) { const y = pos.getY(i), c = C(i); mk[i] = y > 0.25 && y < 1.08 && dist(c, mP) < 0.22 ? 2 : y > 1.0 && y < 1.62 && dist(c, mT) < 0.22 ? 1 : y > 1.75 && dist(c, mH) < 0.18 ? 3 : 0; }
  const REF = kzRefs([{ col, mk }]); for (let i = 0; i < n; i++) if (mk[i]) { const f = Math.max(0.25, Math.min(1.8, LUM(C(i)) / REF[mk[i]])); col[i * 3] = col[i * 3 + 1] = col[i * 3 + 2] = f; }
  for (const a of Object.keys(hg.attributes)) if (a !== 'position' && a !== 'normal') hg.deleteAttribute(a); hg.setAttribute('color', new THREE.BufferAttribute(col, 3)); hg.setAttribute('tintMask', new THREE.BufferAttribute(mk, 1));
  return { trot: merged(G), twheel: merged(meshes('wheel_F', null, wf)), tF: P(wf), tR: P(wr), tFar: new THREE.Box3().setFromObject(far).getCenter(new THREE.Vector3()), tStop: new THREE.Box3().setFromObject(stop).getCenter(new THREE.Vector3()), rider: hg };
}
function kzFarMat() {   // далечните: цвят на върха × (горнище — instanceColor, панталон — aPants, коса — aHair)
  const m = new THREE.MeshStandardMaterial({ color: 0xffffff, roughness: 0.8, vertexColors: true });
  m.onBeforeCompile = s => { s.vertexShader = s.vertexShader.replace('#include <common>', '#include <common>\nattribute float tintMask;\nattribute vec3 aPants;\nattribute vec3 aHair;')
    .replace('#include <color_vertex>', '#include <color_vertex>\n#ifdef USE_INSTANCING_COLOR\n  vColor = color.xyz * (tintMask < 0.5 ? vec3(1.0) : tintMask < 1.5 ? instanceColor.xyz : tintMask < 2.5 ? aPants : aHair);\n#endif'); };
  m.customProgramCacheKey = () => 'kz-far'; return m;
}
function kzNearMat(m0, U) {   // близките: текстурата остава; маскираните — яркостта ѝ × цвета (същата формула като далечните — без скок при прехода)
  const m = m0.clone(); m.onBeforeCompile = s => { Object.assign(s.uniforms, U);
    s.vertexShader = s.vertexShader.replace('#include <common>', '#include <common>\nattribute float tintMask;\nvarying float vMask;').replace('#include <begin_vertex>', '#include <begin_vertex>\nvMask = tintMask;');
    s.fragmentShader = s.fragmentShader.replace('#include <common>', '#include <common>\nvarying float vMask;\nuniform vec3 uTop;\nuniform vec3 uPants;\nuniform vec3 uHair;\nuniform vec3 uRef;')
      .replace('#include <map_fragment>', '#include <map_fragment>\nif (vMask > 0.5) { float L = dot(diffuseColor.rgb, vec3(0.2126, 0.7152, 0.0722)); diffuseColor.rgb = vMask < 1.5 ? uTop * clamp(L / uRef.x, 0.25, 1.8) : vMask < 2.5 ? uPants * clamp(L / uRef.y, 0.25, 1.8) : uHair * clamp(L / uRef.z, 0.25, 1.8); }'); };
  m.customProgramCacheKey = () => 'kz-near-' + m0.name; return m;
}
function nashBike(root) {
  root.updateMatrixWorld(true);
  const node = re => { let n = null; root.traverse(o => { if (!n && re.test(o.name)) n = o; }); return n; };
  const under = (o, re) => { for (let q = o; q && q !== root; q = q.parent) if (re.test(q.name)) return true; return false; };
  const part = (base, skip) => { const inv = base.matrixWorld.clone().invert(), G = [];
    base.traverse(o => { if (!o.isMesh || (skip && skip(o))) return; const g = o.geometry.clone().applyMatrix4(inv.clone().multiply(o.matrixWorld)); for (const a of Object.keys(g.attributes)) if (a !== 'position' && a !== 'normal') g.deleteAttribute(a);
      const m = Array.isArray(o.material) ? o.material[0] : o.material; G.push(tint(g, m && m.name === 'lak' ? 0xffffff : m && m.color ? m.color.getHex() : 0x888888)); });
    return merged(G).scale(NK, NK, NK); };
  const wF = node(/^kolelo_predno/), wR = node(/^kolelo_zadno/), ped = node(/^pedali/), pd = node(/^pedal_d/), at = o => o.getWorldPosition(new THREE.Vector3()).multiplyScalar(NK);
  const frame = part(root, o => under(o, /^(kolelo_(predno|zadno)|pedal)/));
  // седалката — най-горните върхове на рамката зад средата; ръкохватките — крайните (по x) върхове на кормилото
  const P = frame.attributes.position; let top = -1, sz = 0, n = 0; for (let i = 0; i < P.count; i++) if (P.getZ(i) < 0 && P.getY(i) > top) top = P.getY(i);
  for (let i = 0; i < P.count; i++) if (P.getZ(i) < 0 && P.getY(i) > top - 0.03) { sz += P.getZ(i); n++; }
  let mx = 0; for (let i = 0; i < P.count; i++) mx = Math.max(mx, Math.abs(P.getX(i)));   // най-широкото — кормилото (0,65 м)
  let gy = 0, gz = 0, c = 0; for (let i = 0; i < P.count; i++) if (Math.abs(P.getX(i)) > mx - 0.05) { gy += P.getY(i); gz += P.getZ(i); c++; }
  const gx = mx - 0.05; gy = c ? gy / c : 1.0 * NK; gz = c ? gz / c : 0.36 * NK;
  return { frame: { geo: frame }, wheel: { geo: part(wF) }, crank: { geo: part(ped), at: at(ped) }, wF: at(wF), wR: at(wR), pedR: pd.position.clone().multiplyScalar(NK),
    hip: [top + 0.1, n ? sz / n : -0.2], grip: [gx, gy, gz], lampY: wF.getWorldPosition(new THREE.Vector3()).y * NK + 0.42 * NK };
}
// 🚲 nashi_kolela v2 (ТОП 14.12): близките колоездачи (до NEAR_R м от центъра на камерата, най-много NEAR_MAX) — целият наш koloezdach_v2
// (скелет + колелото, × NK); педалите — pedal_cycle по изминатия път (1 цикъл = 4,398 м × NK — без приплъзване на колелата), на място — bike_idle.
// Далечните — инстанциите както досега.
const NEAR_R = 16, NEAR_MAX = 3;   // ~35 рисувания на колоездач (измерено 14.12)
let kzP = null;
const loadKz = () => kzP || (kzP = import('three/addons/loaders/GLTFLoader.js').then(({ GLTFLoader }) => new GLTFLoader().loadAsync(PN_KOLOEZDACH_URL)).then(g => {
  g.scene.traverse(o => { if (o.isMesh) { o.castShadow = true; o.frustumCulled = false; } });
  const SK = []; g.scene.traverse(o => { if (o.isSkinnedMesh && !/^(migli|vezhdi|oci)/.test(o.name)) SK.push(o); }); const MK = SK.map(kzMaskOf), REF = kzRefs(MK);   // маската — на геометрията (общата за копията)
  SK.forEach((m, k) => m.geometry.setAttribute('tintMask', new THREE.BufferAttribute(MK[k].mk, 1))); g.scene.updateMatrixWorld(true); const H = kzHelm(g.scene);
  return { REF, helmL: H ? H.bone.matrixWorld.clone().invert().multiply(H.w) : null, scene: g.scene, pedal: g.animations.find(a => a.name === 'pedal_cycle'), idle: g.animations.find(a => a.name === 'bike_idle') }; }).catch(e => { console.warn('nashi_kolela: koloezdach_v2', e); return null; }));
function riderMat() {   // MeshStandardMaterial + маската: цвят на върха, горнище (цвят на инстанцията), панталон/кожа/коса/брада (атрибути на инстанцията)
  const m = new THREE.MeshStandardMaterial({ color: 0xffffff, roughness: 0.8, vertexColors: true });
  m.onBeforeCompile = s => { s.vertexShader = s.vertexShader.replace('#include <common>', '#include <common>\nattribute float tintMask;\nattribute vec3 aPants;\nattribute vec3 aSkin;\nattribute vec3 aHair;\nattribute vec3 aBeard;')
    .replace('#include <color_vertex>', '#include <color_vertex>\n#ifdef USE_INSTANCING_COLOR\n  vColor = color.xyz * (tintMask < 0.5 ? vec3(1.0) : tintMask < 1.5 ? instanceColor.xyz : tintMask < 2.5 ? aPants : tintMask < 3.5 ? aSkin : tintMask < 4.5 ? aHair : aBeard);\n#endif'); };
  m.customProgramCacheKey = () => 'bikes-real-rider';
  return m;
}

export function createBikes(deps) {
  let G = null, M = null, net = null, netP = null; const riders = [], REAL = feature('bikes-real'), CL3 = feature('city-life3');   // bikes-real (T1)
  const CAP = REAL ? (/low/.test(gfxLevel()) ? 40 : 90) : MAX, RR = REAL ? 300 : R;   // bikes-real: повече колоездачи по-близо до камерата (потребителят: „да, по-гъсто“); на „Ниско“ — 40
  let glb = null, MG = false; if (REAL && !/low/.test(gfxLevel())) loadBikeGlb().then(g => { glb = g; });
  let KZ = null; const NEAR = new Map(); if (REAL && PN_KOLELO && !/low/.test(gfxLevel())) loadKz().then(k => { KZ = k && k.pedal ? k : null; });   // 🚲 v2: близките — скелетният   // докато GLB се зареди (или ако не стане) — процедурните части
  const m4 = new THREE.Matrix4(), m4b = new THREE.Matrix4(), m4c = new THREE.Matrix4(), q = new THREE.Quaternion(), v = new THREE.Vector3(), sc = new THREE.Vector3(), col = new THREE.Color(), UP = new THREE.Vector3(0, 1, 0), A = new THREE.Vector3(), B = new THREE.Vector3(), D = new THREE.Vector3();
  // ---- мрежата на алеите: за всяка улица с алея и посока — изместената линия до бордюра и точките на възлите
  function build(Pl) {
    const { P } = Pl, all = !!Pl.all, lanes = new Map(), byNode = new Map(), sgn = P.drive === 'L' ? -1 : 1;
    for (const rd of P.roads) {
      if (rd.noCars || rd.oneway || rd.pts.length < 2 || !(LANE_CLS.has(rd.cls) || (all && rd.cls === 'street'))) continue;
      if (rd.osmBridge && rd.nm === 'Мост') continue;   // 15.12: връзката през Босфора (osmConnect) — колоездачите караха по водата под моста
      for (const dir of [1, -1]) {
        const pts = dir > 0 ? rd.pts : rd.pts.slice().reverse(), off = (rd.w / 2 - 0.45) * sgn, line = [];
        for (let i = 0; i < pts.length; i++) { const a = pts[Math.max(0, i - 1)], b = pts[Math.min(pts.length - 1, i + 1)], l = Math.hypot(b[0] - a[0], b[1] - a[1]) || 1; line.push([pts[i][0] - (b[1] - a[1]) / l * off, pts[i][1] + (b[0] - a[0]) / l * off]); }
        // срез при възлите: колкото е половината от най-широката улица в тях (иначе алеята влиза в кръстовището)
        const from = dir > 0 ? rd.from : rd.to, to = dir > 0 ? rd.to : rd.from, cutOf = n => { const N = P.nodes[n]; return N && N.arms && N.arms.length > 1 ? Math.max(...N.arms.map(a => P.roads[a.road] ? P.roads[a.road].w / 2 + 1.5 : 6)) : 0; };
        const L = [0]; for (let i = 1; i < line.length; i++) L.push(L[i - 1] + Math.hypot(line[i][0] - line[i - 1][0], line[i][1] - line[i - 1][1]));
        // кръгово: алеята спира преди външния ръб на пръстена (колоездачите го обикалят — next())
        const rnd = n => P.nodes[n] && P.nodes[n].kind === 'round' && P.rounds.find(r2 => r2.node === n), Lt = L[L.length - 1];
        const cutR = (Ro, end) => { const Rr = Ro.outer + 1.5; for (let k = 0; k < Lt; k += 0.5) { const [x, z] = at({ line, L }, end ? Lt - k : k); if (Math.hypot(x - Ro.x, z - Ro.z) >= Rr) return k; } return Lt; };
        const r0 = rnd(from), r1 = rnd(to), s0 = r0 ? cutR(r0, false) : cutOf(from), s1 = Lt - (r1 ? cutR(r1, true) : cutOf(to)); if (s1 - s0 < 8) continue;
        const ln = { rd, dir, line, L, s0, s1, from, to, key: rd.id + ':' + dir }; lanes.set(ln.key, ln);
        if (!byNode.has(from)) byNode.set(from, []); byNode.get(from).push(ln);
      }
    }
    return { lanes: [...lanes.values()], byNode, P, ox: Pl.ox, oz: Pl.oz };
  }
  const at = (ln, s) => { const { line, L } = ln; let i = 1; while (i < L.length - 1 && L[i] < s) i++; const a = line[i - 1], b = line[i], t = Math.max(0, Math.min(1, (s - L[i - 1]) / ((L[i] - L[i - 1]) || 1))); return [a[0] + (b[0] - a[0]) * t, a[1] + (b[1] - a[1]) * t, Math.atan2(b[0] - a[0], b[1] - a[1])]; };
  // ---- червените ивици (една геометрия за целия град)
  function paint(N) {
    const pos = [], idx = []; let n = 0;
    // улица, която минава през кръгово, без да е свързана с него — без червено върху пръстена и острова
    for (const ln of N.lanes) { const sgn = N.P.drive === 'L' ? -1 : 1;
      const hi = feature('bos-wide') && ln.rd.osmBridge ? (ln.rd.bridge || []).filter(([a, b]) => b - a > 300) : [];   // bos-wide: над Босфора пътят е на платното на моста (~30 м горе) — ивицата долу по водата изглеждаше като път до моста
      for (let s = ln.s0; s < ln.s1; s += 4) { if (hi.some(([a, b]) => s > a && s < b)) continue; const s2 = Math.min(ln.s1, s + 4), [mx, mz] = at(ln, (s + s2) / 2); if (N.P.rounds.some(Ro => Math.hypot(mx - Ro.x, mz - Ro.z) < Ro.outer + 1)) continue; for (const ss of [s, s2]) { const [x, z, h] = at(ln, ss), nx = -Math.cos(h) * sgn, nz = Math.sin(h) * sgn;   // навън към бордюра (линията е изместена по (−dz, dx))
          pos.push(x + N.ox - nx * 0.45, 0.07, z + N.oz - nz * 0.45, x + N.ox + nx * 0.45, 0.07, z + N.oz + nz * 0.45); }
        idx.push(n, n + 1, n + 2, n + 1, n + 3, n + 2); n += 4; } }
    // червен пръстен по външния ръб на кръговите, до които стигат алеи
    const rs = new Set(); for (const ln of N.lanes) for (const n of [ln.from, ln.to]) { const Ro = N.P.nodes[n] && N.P.nodes[n].kind === 'round' && N.P.rounds.find(r2 => r2.node === n); if (Ro) rs.add(Ro); }
    for (const Ro of rs) { const R = Ro.outer - 0.9, K = 64; for (let k = 0; k < K; k++) { for (const a of [k / K * 6.2832, (k + 1) / K * 6.2832]) { const c = Math.cos(a), sn = Math.sin(a); pos.push(Ro.x + N.ox + c * (R - 0.45), 0.07, Ro.z + N.oz + sn * (R - 0.45), Ro.x + N.ox + c * (R + 0.45), 0.07, Ro.z + N.oz + sn * (R + 0.45)); }
      idx.push(n, n + 1, n + 2, n + 1, n + 3, n + 2); n += 4; } }
    const g = new THREE.BufferGeometry(); g.setAttribute('position', new THREE.Float32BufferAttribute(pos, 3)); g.setIndex(idx); g.computeVertexNormals();
    const m = new THREE.Mesh(g, new THREE.MeshStandardMaterial({ color: 0x9e3b32, roughness: 0.95, side: THREE.DoubleSide, polygonOffset: true, polygonOffsetFactor: -5, polygonOffsetUnits: -5 })); m.receiveShadow = true; m.name = 'bike-lanes'; return m;
  }
  function meshes() {
    const im = (geo, mat, n, cast = true) => { const o = new THREE.InstancedMesh(geo, mat, n); o.count = 0; o.castShadow = cast; o.frustumCulled = false; G.add(o); return o; };
    const dark = new THREE.MeshStandardMaterial({ color: 0x1b1b1b, roughness: 0.6 }), wh = new THREE.MeshStandardMaterial({ color: 0xffffff, roughness: 0.7 });
    MG = false;
    if (REAL && glb) { MG = true; const vc = (roughness, metalness = 0) => new THREE.MeshStandardMaterial({ color: 0xffffff, roughness, metalness, vertexColors: true }), rm = glb.kz ? null : riderMat();
      if (glb.kz) { const km = vc(0.8), K = { wheel: im(glb.wheel.clone(), vc(0.55, 0.3), CAP * 2), frame: im(glb.frame.clone(), vc(0.4, 0.2), CAP), crank: im(glb.crank.clone(), vc(0.4, 0.5), CAP),   /* 🚲 nashi_kolela: 4 пози на нашия колоездач */
        lampF: im(new THREE.SphereGeometry(0.045, 6, 4), new THREE.MeshBasicMaterial({ color: 0xfff6d8, toneMapped: false }), CAP, false), lampR: im(new THREE.SphereGeometry(0.035, 6, 4), new THREE.MeshBasicMaterial({ color: 0xff2a1a, toneMapped: false }), CAP, false) };
        const fm = kzFarMat(); glb.kz.forEach((g, k) => { g = g.clone(); for (const a of ['aPants', 'aHair']) g.setAttribute(a, new THREE.InstancedBufferAttribute(new Float32Array(CAP * 3), 3)); K['kz' + k] = im(g, fm, CAP); }); K.cap = im(realGeo().cap, vc(0.35), CAP);
        if (glb.tr) { const t = glb.tr, rg = t.rider.clone(); for (const a of ['aPants', 'aHair']) rg.setAttribute(a, new THREE.InstancedBufferAttribute(new Float32Array(CAP * 3), 3)); K.trot = im(t.trot.clone(), vc(0.45, 0.3), CAP); K.twheel = im(t.twheel.clone(), vc(0.6, 0.2), CAP * 2); K.trider = im(rg, fm, CAP); }   /* 🛴 */
        return K; }   /* разнообразие: дрехи, коса, каска */
      const rim = (geo, n) => { geo = geo.clone(); for (const a of ['aPants', 'aSkin', 'aHair', 'aBeard']) geo.setAttribute(a, new THREE.InstancedBufferAttribute(new Float32Array(n * 3), 3)); return im(geo, rm, n); };
      return { wheel: im(glb.wheel.clone(), vc(0.55, 0.3), CAP * 2), swheel: im(new THREE.TorusGeometry(0.1, 0.03, 5, 12).rotateY(Math.PI / 2), dark, CAP * 2), frame: im(glb.frame.clone(), vc(0.4, 0.2), CAP), crank: im(glb.crank.clone(), vc(0.4, 0.5), CAP),
        scoot: im(scooterGeo(), wh, CAP), torso: rim(glb.torso, CAP), thigh: rim(glb.thigh, CAP * 2), shin: rim(glb.shin, CAP * 2), upper: rim(glb.upper, CAP * 2), fore: rim(glb.fore, CAP * 2), cap: im(realGeo().cap, vc(0.35), CAP),
        lampF: im(new THREE.SphereGeometry(0.045, 6, 4), new THREE.MeshBasicMaterial({ color: 0xfff6d8, toneMapped: false }), CAP, false), lampR: im(new THREE.SphereGeometry(0.035, 6, 4), new THREE.MeshBasicMaterial({ color: 0xff2a1a, toneMapped: false }), CAP, false) }; }
    if (REAL) { const g = realGeo(), vc = (roughness, metalness = 0) => new THREE.MeshStandardMaterial({ color: 0xffffff, roughness, metalness, vertexColors: true });   // същият брой InstancedMesh като преди (10)
      return { wheel: im(g.wheel, vc(0.55, 0.3), CAP * 2), swheel: im(new THREE.TorusGeometry(0.1, 0.03, 5, 12).rotateY(Math.PI / 2), dark, CAP * 2), frame: im(g.frame, vc(0.35, 0.25), CAP), crank: im(g.crank, vc(0.4, 0.5), CAP),
        scoot: im(scooterGeo(), wh, CAP), limb: im(g.limb, new THREE.MeshStandardMaterial({ color: 0xffffff, roughness: 0.85 }), CAP * 13), head: im(g.head, new THREE.MeshStandardMaterial({ color: 0xffffff, roughness: 0.75 }), CAP * 4),
        cap: im(g.cap, vc(0.35), CAP), lampF: im(new THREE.SphereGeometry(0.045, 6, 4), new THREE.MeshBasicMaterial({ color: 0xfff6d8, toneMapped: false }), CAP, false), lampR: im(new THREE.SphereGeometry(0.035, 6, 4), new THREE.MeshBasicMaterial({ color: 0xff2a1a, toneMapped: false }), CAP, false) }; }
    return {
      wheel: im(new THREE.TorusGeometry(0.33, 0.028, 5, 18).rotateY(Math.PI / 2), dark, CAP * 2), swheel: im(new THREE.TorusGeometry(0.1, 0.03, 5, 12).rotateY(Math.PI / 2), dark, CAP * 2),
      frame: im(frameGeo(), wh, CAP), scoot: im(scooterGeo(), wh, CAP), torso: im(bone(0.34, 0.2), wh, CAP), head: im(new THREE.SphereGeometry(0.115, 8, 6), wh, CAP),
      leg: im(bone(0.12, 0.13), new THREE.MeshStandardMaterial({ color: 0x2c3440, roughness: 0.85 }), CAP * 4), arm: im(bone(0.08, 0.08), wh, CAP * 2),
      lampF: im(new THREE.SphereGeometry(0.06, 6, 4), new THREE.MeshBasicMaterial({ color: 0xfff6d8, toneMapped: false }), CAP, false), lampR: im(new THREE.SphereGeometry(0.05, 6, 4), new THREE.MeshBasicMaterial({ color: 0xff2a1a, toneMapped: false }), CAP, false),
    };
  }
  // кост от точка a до b (в местните координати на колелото) → инстанция
  function seg(o, a, b, c, w = 1, d = w) { D.subVectors(b, a); const l = D.length() || 0.001; q.setFromUnitVectors(UP, D.divideScalar(l)); m4b.compose(a, q, sc.set(w, l, d)); o.setMatrixAt(o.count, m4c.multiplyMatrices(m4, m4b)); if (c != null) o.setColorAt(o.count, col.setHex(c)); o.count++; }
  function put(o, x, y, z, c, s = 1) { m4b.makeTranslation(x, y, z); if (s !== 1) m4b.scale(sc.set(s, s, s)); o.setMatrixAt(o.count, m4c.multiplyMatrices(m4, m4b)); if (c != null) o.setColorAt(o.count, col.setHex(c)); o.count++; }
  const knee = (H, F, len, out) => {   // IK с два еднакви сегмента в равнината y–z; коляното — напред (+z)
    D.subVectors(F, H); const d = Math.min(D.length(), len * 2 - 0.001), h = Math.sqrt(Math.max(0, len * len - d * d / 4)); const vy = D.y / (D.length() || 1), vz = D.z / (D.length() || 1);
    let py = -vz, pz = vy; if (pz < 0) { py = -py; pz = -pz; } out.set(H.x + D.x / 2, H.y + D.y / 2 + py * h, H.z + D.z / 2 + pz * h); return out; };
  function spawn(N, tgt, near) {
    const L = N.lanes.filter(ln => { const [x, z] = at(ln, (ln.s0 + ln.s1) / 2); return Math.hypot(x + N.ox - tgt.x, z + N.oz - tgt.z) < (near ? RR * 0.7 : RR); }); if (!L.length) return null;
    const ln = L[(Math.random() * L.length) | 0], scoot = Math.random() < 0.22;   /* 🚲 nashi_kolela: тротинетките — чак с наш човек за тях (стария cyclist.glb вече го няма) */
    const pk = a => a[(Math.random() * a.length) | 0];
    // 15.12 (Амстердам, снимки за сайта): двама еднакви колоездачи един до друг — на успоредните алеи (двупосочната улица / дублираните пътища от OSM)
    // се раждаха на едно място с еднакви цветове. Сега: място без друг колоездач до 9 м и горнище/панталон, различни от най-близкия
    let s0 = ln.s0 + Math.random() * (ln.s1 - ln.s0); const clr = s1 => { const [x, z] = at(ln, s1); return riders.every(q => Math.hypot(q.x - x - N.ox, q.z - z - N.oz) > 9); };
    for (let k = 0; k < 6 && !clr(s0); k++) s0 = ln.s0 + Math.random() * (ln.s1 - ln.s0); if (!clr(s0)) return null;
    let nb = null, nd = 40; { const [x, z] = at(ln, s0); for (const q of riders) { const dq = Math.hypot(q.x - x - N.ox, q.z - z - N.oz); if (dq < nd) { nd = dq; nb = q; } } }
    const pkx = (a, no) => { for (let k = 0; k < 8; k++) { const c = pk(a); if (c !== no) return c; } return pk(a); };
    return { ln, s: s0, v: scoot ? 5 + Math.random() * 1.5 : 3.8 + Math.random() * 2.2, scoot, cr: Math.random() * 6.28, top: pkx(TOPS, nb && nb.top), fr: FRAMES[(Math.random() * FRAMES.length) | 0], skin: SKIN[(Math.random() * SKIN.length) | 0], tr: null, x: 0, z: 0, h: 0,
      wa: 0, lean: 0, pants: pkx(PANTS, nb && nb.pants), hair: pk(HAIR), shoe: pk(SHOE), helmet: Math.random() < 0.45 ? pk(HELMET) : null, beard: Math.random() < 0.35, shorts: Math.random() < 0.3, sleeve: Math.random() < 0.5, tall: 0.94 + Math.random() * 0.12 };   // bikes-real: облекло и ръст
  }
  function next(N, r) {   // на края на алеята: друга алея от същия възел (не обратно, ако има избор) — дъга през кръстовището
    const n = r.ln.to, opts = (N.byNode.get(n) || []).filter(l => l.rd !== r.ln.rd), back = N.lanes.find(l => l.rd === r.ln.rd && l.dir === -r.ln.dir);
    const nl = opts.length ? opts[(Math.random() * opts.length) | 0] : back; if (!nl) return false;
    const [ax, az] = at(r.ln, r.ln.s1), [bx, bz] = at(nl, nl.s0), Nd = N.P.nodes[n], c = Nd ? [Nd.x, Nd.z] : [(ax + bx) / 2, (az + bz) / 2];
    // кръгово: по външния ръб на пръстена в посоката на движението (дясно — обратно на часовника отгоре, ъгълът намалява), не през острова
    const Ro = Nd && Nd.kind === 'round' && N.P.rounds.find(r2 => r2.node === n);
    if (Ro) { const dir = N.P.drive === 'R' ? -1 : 1, R = Ro.outer - 0.9, dist = p => Math.hypot(p[0] - Ro.x, p[1] - Ro.z);
      // по линията на алеята (по платното) до радиуса на пръстена, после дъга, после по линията на следващата алея
      let sa = r.ln.s1; while (sa < r.ln.L[r.ln.L.length - 1] && dist(at(r.ln, sa)) > R) sa += 0.5; let sb = nl.s0; while (sb > 0 && dist(at(nl, sb)) > R) sb -= 0.5;
      const pa = at(r.ln, sa), pb = at(nl, sb), ta = Math.atan2(pa[1] - Ro.z, pa[0] - Ro.x), tb = Math.atan2(pb[1] - Ro.z, pb[0] - Ro.x);
      let dt = ((tb - ta) * dir) % 6.2832; if (dt < 0) dt += 6.2832; if (dt < 0.2) dt += 6.2832;
      const l1 = Math.hypot(pa[0] - ax, pa[1] - az), l2 = dt * R, l3 = Math.hypot(bx - pb[0], bz - pb[1]);
      r.tr = { arc: { x: Ro.x, z: Ro.z, ta, dt: dt * dir, R, a: [ax, az], pa, pb, b: [bx, bz], l1, l2, l3 }, t: 0, len: Math.max(2, l1 + l2 + l3), nl }; return true; }
    // 🚲 city-life3: през кръстовището — покрай бордюра: точката, където продълженията на двете алеи се пресичат (надясно — плътно до ъгъла;
    // наляво — направо до отсрещния ъгъл и оттам наляво, „на два етапа“, без да минава през средата пред колите); направо — по продължението на алеята
    if (CL3 && nl !== back) { const [, , ha] = at(r.ln, r.ln.s1), [, , hb] = at(nl, nl.s0), da = [Math.sin(ha), Math.cos(ha)], db = [Math.sin(hb), Math.cos(hb)], cr = da[0] * db[1] - da[1] * db[0];
      if (Math.abs(cr) < 0.35 && da[0] * db[0] + da[1] * db[1] > 0) { r.tr = { a: [ax, az], c: [(ax + bx) / 2, (az + bz) / 2], b: [bx, bz], t: 0, len: Math.max(2, Math.hypot(bx - ax, bz - az)), nl }; return true; }
      const t1 = ((bx - ax) * db[1] - (bz - az) * db[0]) / cr, t2 = ((bx - ax) * da[1] - (bz - az) * da[0]) / cr;   // a + da·t1 = b + db·t2
      if (Math.abs(cr) >= 0.35 && t1 > -0.5 && t2 < 0.5 && t1 < 45 && t2 > -45) { const X = [ax + da[0] * t1, az + da[1] * t1], rr = Math.min(3.5, Math.max(0, t1) * 0.45, Math.max(0, -t2) * 0.45);
        const p1 = [X[0] - da[0] * rr, X[1] - da[1] * rr], p2 = [X[0] + db[0] * rr, X[1] + db[1] * rr], l1 = Math.max(0, t1 - rr), l3 = Math.max(0, -t2 - rr), l2 = 2 * rr * 0.9;
        r.tr = { poly: { a: [ax, az], p1, X, p2, b: [bx, bz], l1, l2, l3 }, t: 0, len: Math.max(2, l1 + l2 + l3), nl }; return true; } }
    const cx = nl === back ? (ax + bx) / 2 + (c[0] - (ax + bx) / 2) * 0.5 : c[0] * 0.5 + (ax + bx) / 4, cz = nl === back ? (az + bz) / 2 + (c[1] - (az + bz) / 2) * 0.5 : c[1] * 0.5 + (az + bz) / 4;
    const len = Math.hypot(cx - ax, cz - az) + Math.hypot(bx - cx, bz - cz); r.tr = { a: [ax, az], c: [cx, cz], b: [bx, bz], t: 0, len: Math.max(2, len), nl }; return true;
  }
  function step(N, r, dt) {
    let x, z, h;
    if (r.tr && r.tr.arc) { const T = r.tr, A = T.arc; T.t += r.v * dt / T.len; const t = Math.min(1, T.t);
      const p = u => { const d = u * T.len, lr = (P, Q, k) => [P[0] + (Q[0] - P[0]) * k, P[1] + (Q[1] - P[1]) * k]; if (d < A.l1) return lr(A.a, A.pa, d / (A.l1 || 1)); if (d > A.l1 + A.l2) return lr(A.pb, A.b, Math.min(1, (d - A.l1 - A.l2) / (A.l3 || 1)));
        const th = A.ta + A.dt * (d - A.l1) / (A.l2 || 1); return [A.x + Math.cos(th) * A.R, A.z + Math.sin(th) * A.R]; };
      [x, z] = p(t); const [x2, z2] = p(Math.min(1, t + 0.01)), [x0, z0] = p(Math.max(0, t - 0.01)); h = Math.atan2(x2 - x0, z2 - z0);
      if (T.t >= 1) { r.ln = T.nl; r.s = T.nl.s0; r.tr = null; } }
    else if (r.tr && r.tr.poly) { const T = r.tr, Q = T.poly; T.t += r.v * 0.85 * dt / T.len;   // city-life3: права — дъга при ъгъла — права
      const p = u => { const d = Math.max(0, Math.min(1, u)) * T.len, lr = (A2, B2, k) => [A2[0] + (B2[0] - A2[0]) * k, A2[1] + (B2[1] - A2[1]) * k]; if (d <= Q.l1) return lr(Q.a, Q.p1, d / (Q.l1 || 1)); if (d >= Q.l1 + Q.l2) return lr(Q.p2, Q.b, Math.min(1, (d - Q.l1 - Q.l2) / (Q.l3 || 1)));
        const k = (d - Q.l1) / (Q.l2 || 1), m = 1 - k; return [m * m * Q.p1[0] + 2 * m * k * Q.X[0] + k * k * Q.p2[0], m * m * Q.p1[1] + 2 * m * k * Q.X[1] + k * k * Q.p2[1]]; };
      [x, z] = p(T.t); const [x2, z2] = p(T.t + 0.01), [x0, z0] = p(T.t - 0.01); h = Math.atan2(x2 - x0, z2 - z0);
      if (T.t >= 1) { r.ln = T.nl; r.s = T.nl.s0; r.tr = null; } }
    else if (r.tr) { const T = r.tr; T.t += r.v * 0.8 * dt / T.len; const t = Math.min(1, T.t), m = 1 - t;
      x = m * m * T.a[0] + 2 * m * t * T.c[0] + t * t * T.b[0]; z = m * m * T.a[1] + 2 * m * t * T.c[1] + t * t * T.b[1];
      const dx = 2 * m * (T.c[0] - T.a[0]) + 2 * t * (T.b[0] - T.c[0]), dz = 2 * m * (T.c[1] - T.a[1]) + 2 * t * (T.b[1] - T.c[1]); h = Math.atan2(dx, dz);
      if (T.t >= 1) { r.ln = T.nl; r.s = T.nl.s0; r.tr = null; } }
    else { r.s += r.v * dt; if (r.s >= r.ln.s1) { r.s = r.ln.s1; if (!next(N, r)) return false; } [x, z, h] = at(r.ln, r.s); }
    r.x = x + N.ox; r.z = z + N.oz; let dh = h - r.h; dh = Math.atan2(Math.sin(dh), Math.cos(dh)); r.h += dh * Math.min(1, dt * 6); r.cr += r.v * dt / 0.33 / 2.4;
    if (dt > 0) { const w = dh * Math.min(1, dt * 6) / dt, L = Math.max(-0.35, Math.min(0.35, Math.atan(r.v * w / 9.8))); r.lean += (L - r.lean) * Math.min(1, dt * 4); r.wa += r.v * dt / 0.34; }   // наклон в завоя, ъгъл на колелата
    return true;
  }
  const H = new THREE.Vector3(), F = new THREE.Vector3(), K = new THREE.Vector3(), Sh = new THREE.Vector3(), Hb = new THREE.Vector3();
  // bikes-real: двузвенно IK (рамо/лакът, бедро/коляно) — свивката е към pole
  const E = new THREE.Vector3(), Pl1 = new THREE.Vector3(), Ak = new THREE.Vector3(), Hn = new THREE.Vector3(), Hp = new THREE.Vector3(), Td = new THREE.Vector3(), eu = new THREE.Euler();
  const ik2 = (a, t, l1, l2, pole, out) => { D.subVectors(t, a); let d = D.length(); D.divideScalar(d || 1); d = Math.min(d, l1 + l2 - 0.001);
    const along = (l1 * l1 - l2 * l2 + d * d) / (2 * d), h = Math.sqrt(Math.max(0, l1 * l1 - along * along)); E.copy(pole).addScaledVector(D, -pole.dot(D)).normalize();
    return out.copy(a).addScaledVector(D, along).addScaledVector(E, h); };
  function putR(o, x, y, z, ang, c) { m4b.makeRotationX(ang).setPosition(x, y, z); o.setMatrixAt(o.count, m4c.multiplyMatrices(m4, m4b)); if (c != null) o.setColorAt(o.count, col.setHex(c)); o.count++; }
  function drawReal(r, night) {
    q.setFromEuler(eu.set(0, r.h, -r.lean, 'YXZ')); m4.compose(v.set(r.x, 0.06, r.z), q, sc.set(1, 1, 1));
    const k = r.tall, feet = [];
    if (r.scoot) {
      put(M.scoot, 0, 0, 0, 0x2a2d31); put(M.swheel, 0, 0.1, -0.36); put(M.swheel, 0, 0.1, 0.42);
      Hp.set(0, 0.98 * k, -0.04); Td.set(0, Math.cos(0.1), Math.sin(0.1)); feet.push([-0.08, 0.15, 0.12], [0.08, 0.15, -0.16]); Hn.set(0.21, 1.06, 0.53);
    } else {
      put(M.frame, 0, 0, 0, r.fr); putR(M.wheel, 0, 0.34, -0.52, r.wa); putR(M.wheel, 0, 0.34, 0.54, r.wa); putR(M.crank, 0, 0.3, 0, r.cr);
      Hp.set(0, 0.99, -0.2); Td.set(0, Math.cos(0.68), Math.sin(0.68));   // торсът — ~39° напред
      for (const [sx, ph] of [[-0.14, 0], [0.14, Math.PI]]) { const a = r.cr + ph; feet.push([sx, 0.3 + Math.cos(a) * 0.17, Math.sin(a) * 0.17]); }   // педалите (лявата курбела нагоре при cr=0)
      Hn.set(0.27, 1.06, 0.31);
    }
    // таз, торс, глава
    const thigh = 0.44 * k, shin = 0.44 * k, S = Pl1.copy(Hp).addScaledVector(Td, 0.54 * k);
    A.set(-0.11, Hp.y, Hp.z); B.set(0.11, Hp.y, Hp.z); seg(M.limb, A, B, r.pants, 0.2, 0.2);
    A.copy(Hp).addScaledVector(Td, -0.05); B.copy(S).addScaledVector(Td, 0.06); seg(M.limb, A, B, r.top, 0.36, 0.21);
    const hx = S.x, hy = S.y + 0.19 * k, hz = S.z + (r.scoot ? 0.02 : 0.08); put(M.head, hx, hy, hz, r.skin, k);
    if (r.helmet != null) put(M.cap, hx, hy + 0.035, hz - 0.01, r.helmet, k); else put(M.head, hx, hy + 0.025, hz - 0.022, r.hair, 1.04 * k);
    // крака: глезенът над педала, коляното напред и леко навън
    for (const [fx, fy, fz] of feet) { const sx = Math.sign(fx);
      Ak.set(fx * 0.75, fy + 0.07, fz - 0.04); A.set(sx * 0.1, Hp.y, Hp.z); ik2(A, Ak, thigh, shin, E.set(sx * 0.15, 0.2, 1), K);
      seg(M.limb, A, K, r.pants, 0.15); seg(M.limb, K, Ak, r.shorts ? r.skin : r.pants, 0.11);
      A.set(Ak.x, fy + 0.03, fz - 0.09); B.set(Ak.x, fy + 0.02, fz + 0.12); seg(M.limb, A, B, r.shoe, 0.095, 0.08); }
    // ръце: рамото → кормилото, лактите навън и надолу
    for (const sx of [-1, 1]) { A.set(sx * 0.17, S.y - 0.05, S.z); Hn.x = sx * Math.abs(Hn.x); ik2(A, Hn, 0.29 * k, 0.27 * k, E.set(sx * 0.8, -0.6, -0.4), K);
      seg(M.limb, A, K, r.top, 0.1); seg(M.limb, K, Hn, r.sleeve ? r.top : r.skin, 0.085); put(M.head, Hn.x, Hn.y, Hn.z, r.skin, 0.42); }
    const ls = night > 0.2 ? 1 : 0.001; put(M.lampF, 0, r.scoot ? 0.98 : 0.98, r.scoot ? 0.52 : 0.46, null, ls); put(M.lampR, 0, r.scoot ? 0.16 : 0.74, r.scoot ? -0.42 : -0.71, null, ls);
  }
  // с GLB частите: кост от a към b, „предната“ страна на частта (+z в GLB) — към hint; мащаб s (ръстът). Връща матрицата в m4d (за каската върху главата).
  const m4d = new THREE.Matrix4(), BX = new THREE.Vector3(), BY = new THREE.Vector3(), BZ = new THREE.Vector3(), HINT = new THREE.Vector3(0, 1, 1).normalize(), FWD = new THREE.Vector3(0, 0, 1), Sh2 = new THREE.Vector3(), Hip = new THREE.Vector3(), Pd = new THREE.Vector3();
  function part(o, a, b, hint, s, r) {
    BY.subVectors(b, a).normalize(); BZ.copy(hint).addScaledVector(BY, -hint.dot(BY)).normalize(); BX.crossVectors(BY, BZ);
    m4d.makeBasis(BX, BY, BZ).scale(sc.set(s, s, s)).setPosition(a); o.setMatrixAt(o.count, m4c.multiplyMatrices(m4, m4d)); o.setColorAt(o.count, col.setHex(r.top));
    const at = o.geometry.attributes, i3 = o.count * 3; for (const [k, hex] of [['aPants', r.pants], ['aSkin', r.skin], ['aHair', r.hair], ['aBeard', r.beard ? r.hair : r.skin]]) { col.setHex(hex); at[k].array[i3] = col.r; at[k].array[i3 + 1] = col.g; at[k].array[i3 + 2] = col.b; }
    o.count++; }
  function drawGlb(r, night) {
    q.setFromEuler(eu.set(0, r.h, -r.lean, 'YXZ')); m4.compose(v.set(r.x, r.by ?? 0.06, r.z), q, sc.set(1, 1, 1));   // r.by — гумите на платното (gndY)
    if (glb.kz && r.scoot) { const t = glb.tr; if (!t || !M.trot) return; m4.compose(v.set(r.x, (r.by ?? 0.06) + (glb.tireB || 0), r.z), q, sc.set(1, 1, 1));   // 🛴 гумите — на земята (y = 0 в модела)
      put(M.trot, 0, 0, 0); const wa = r.wa * 0.34 / 0.112; putR(M.twheel, t.tF.x, t.tF.y, t.tF.z, wa); putR(M.twheel, t.tR.x, t.tR.y, t.tR.z, wa);
      const o = M.trider, i3 = o.count * 3, at2 = o.geometry.attributes; put(o, 0, 0, 0, r.top); col.setHex(r.pants).toArray(at2.aPants.array, i3); col.setHex(r.hair).toArray(at2.aHair.array, i3);
      const ls = night > 0.2 ? 1 : 0.001; put(M.lampF, t.tFar.x, t.tFar.y, t.tFar.z + 0.02, null, ls); put(M.lampR, t.tStop.x, t.tStop.y, t.tStop.z - 0.02, null, ls); return; }
    if (glb.kz) { if (r.scoot) return; const k = Math.round(((((r.cr + Math.PI) % TAU) + TAU) % TAU) / TAU * 4) % 4;   // 🚲 nashi_kolela: позата по фазата; курбелът — точно на нея
      put(M.frame, 0, 0, 0, r.fr); putR(M.wheel, glb.wR.x, glb.wR.y, glb.wR.z, r.wa); putR(M.wheel, glb.wF.x, glb.wF.y, glb.wF.z, r.wa); putR(M.crank, glb.bb.x, glb.bb.y, glb.bb.z, k / 4 * TAU - Math.PI);
      const o = M['kz' + k], i3 = o.count * 3, at2 = o.geometry.attributes; put(o, 0, 0, 0, r.top); col.setHex(r.pants).toArray(at2.aPants.array, i3); col.setHex(r.helmet != null ? r.helmet : r.hair).toArray(at2.aHair.array, i3);   // под каската — косата в цвета ѝ (не стърчи)
      const hm = o.geometry.userData.helm; if (r.helmet != null && hm) { M.cap.setMatrixAt(M.cap.count, m4c.multiplyMatrices(m4, hm)); M.cap.setColorAt(M.cap.count, col.setHex(r.helmet)); M.cap.count++; }
      const ls = night > 0.2 ? 1 : 0.001; put(M.lampF, 0, glb.nb.lampY, glb.wF.z - 0.13, null, ls); put(M.lampR, 0, glb.wR.y + 0.26, glb.wR.z - 0.27, null, ls); return; }
    const s = RK * r.tall, feet = [], grips = [];
    if (r.scoot) {
      put(M.scoot, 0, 0, 0, 0x2a2d31); put(M.swheel, 0, 0.1, -0.36); put(M.swheel, 0, 0.1, 0.42);
      Hp.set(0, 0.24 + 0.86 * s, -0.08); Td.set(0, Math.cos(0.35), Math.sin(0.35)); feet.push([-0.07, 0.15, 0.1], [0.07, 0.15, -0.2]); grips.push([-0.21, 1.06, 0.48], [0.21, 1.06, 0.48]);
    } else {
      put(M.frame, 0, 0, 0, r.fr); putR(M.wheel, glb.wR.x, glb.wR.y, glb.wR.z, r.wa); putR(M.wheel, glb.wF.x, glb.wF.y, glb.wF.z, r.wa); putR(M.crank, glb.bb.x, glb.bb.y, glb.bb.z, r.cr);
      if (glb.nb) Hp.set(0, glb.nb.hip[0], glb.nb.hip[1]); else Hp.set(0, 0.97, -0.2); Td.set(0, Math.cos(0.38), Math.sin(0.38));   /* 🚲 nashi_kolela: тазът — над нашата седалка */   // тазът на седалката, торсът ~22° напред (градско колело)
      const c = Math.cos(r.cr), sn = Math.sin(r.cr), py = glb.pedR.y, pz = glb.pedR.z;
      for (const sx of [1, -1]) feet.push([glb.pedR.x * sx * 0.9, glb.bb.y + (py * c - pz * sn) * sx, glb.bb.z + (py * sn + pz * c) * sx]);   // педалите — по курбела (дясната, −x, нагоре при cr=0)
      for (const sx of [-1, 1]) grips.push(glb.nb ? [sx * glb.nb.grip[0], glb.nb.grip[1], glb.nb.grip[2]] : [sx * 0.3 * BK, 1.0 * BK, 0.4 * BK]);
    }
    // торс (с главата): „напред“ = гърдите; раменете — в торса
    B.copy(Hp).add(Td); part(M.torso, Hp, B, FWD, s, r); const T0 = m4d.clone();
    if (r.helmet != null) { m4b.multiplyMatrices(T0, glb.helmetL); M.cap.setMatrixAt(M.cap.count, m4c.multiplyMatrices(m4, m4b)); M.cap.setColorAt(M.cap.count, col.setHex(r.helmet)); M.cap.count++; }
    for (const [fx, fy, fz] of feet) { const sx = Math.sign(fx);
      Hip.set(sx * Math.abs(glb.hip.x), glb.hip.y, glb.hip.z).applyMatrix4(T0); Ak.set(fx, fy + 0.085, fz - 0.07);   // глезенът — над педала и малко назад (педалът под предната част на ходилото)
      ik2(Hip, Ak, 0.456 * s, 0.442 * s, E.set(sx * 0.15, 0.2, 1), K); part(M.thigh, Hip, K, HINT, s, r); part(M.shin, K, Ak, HINT, s, r); }
    for (const [gx, gy, gz] of grips) { const sx = Math.sign(gx);
      Sh2.set(sx * 0.178, 0.385, 0).applyMatrix4(T0); Hn.set(gx, gy + 0.01, gz - 0.06);   // китката — точно зад ръкохватката, юмрукът е около нея
      ik2(Sh2, Hn, 0.275 * s, 0.29 * s, E.set(sx * 0.7, -0.5, -0.6), K); part(M.upper, Sh2, K, HINT, s, r); part(M.fore, K, Hn, HINT, s, r); }
    const ls = night > 0.2 ? 1 : 0.001; if (r.scoot) { put(M.lampF, 0, 0.98, 0.52, null, ls); put(M.lampR, 0, 0.16, -0.42, null, ls); }
    else { put(M.lampF, 0, glb.nb ? glb.nb.lampY : 0.86 * BK, glb.wF.z - 0.13, null, ls); put(M.lampR, 0, glb.wR.y + 0.26, glb.wR.z - 0.27, null, ls); }   // фарът — на главината под кормилото, стопът — на калника зад задното колело
  }
  function draw(r, night) {
    if (REAL && MG) return drawGlb(r, night);
    if (REAL) return drawReal(r, night);
    m4.compose(v.set(r.x, 0.06, r.z), q.setFromAxisAngle(UP, r.h), sc.set(1, 1, 1));
    if (r.scoot) {
      put(M.scoot, 0, 0, 0, 0x2a2d31); put(M.swheel, 0, 0.1, -0.36); put(M.swheel, 0, 0.1, 0.42);
      H.set(0, 1.0, -0.02); Sh.set(0, 1.5, 0.04); for (const sx of [-0.1, 0.1]) { F.set(sx, 0.15, sx > 0 ? 0.12 : -0.14); A.set(sx, 1.0, -0.02); K.set(sx, 0.57, (F.z + A.z) / 2 + 0.03); seg(M.leg, A, K); seg(M.leg, K, F); }
      Hb.set(0, 1.06, 0.5);
    } else {
      put(M.frame, 0, 0, 0, r.fr); put(M.wheel, 0, 0.33, -0.52); put(M.wheel, 0, 0.33, 0.52);
      H.set(0, 0.9, -0.2); Sh.set(0, 1.42, 0.08);
      for (const [sx, ph] of [[-0.1, 0], [0.1, Math.PI]]) { const a = r.cr + ph; F.set(sx, 0.3 + Math.cos(a) * 0.17, Math.sin(a) * 0.17); A.set(sx, 0.9, -0.2); knee(A, F, 0.43, K); K.x = sx; seg(M.leg, A, K); seg(M.leg, K, F); }
      Hb.set(0, 1.04, 0.34);
    }
    seg(M.torso, H, Sh, r.top); put(M.head, Sh.x, Sh.y + 0.17, Sh.z + 0.03, r.skin);
    for (const sx of [-0.17, 0.17]) { A.set(sx, Sh.y - 0.05, Sh.z); B.set(sx * 1.3, Hb.y, Hb.z); seg(M.arm, A, B, r.top); }
    const ls = night > 0.2 ? 1 : 0.001; put(M.lampF, 0, r.scoot ? 0.98 : 0.95, r.scoot ? 0.52 : 0.42, null, ls); put(M.lampR, 0, r.scoot ? 0.16 : 0.66, r.scoot ? -0.42 : -0.64, null, ls);
  }
  // 🚲 височината на платното под алеята: платната в града са на 0,07–0,12 м (различни слоеве) — колелото на 0,06 потъваше до 5 см.
  // Лъч надолу само срещу плоските големи мрежи на земята (събрани веднъж), по 3 точки на алея (най-високата), в кеш по алеята
  let GND = null; const GH = new Map(), RC = new THREE.Raycaster(), GB = new THREE.Box3(), GO = new THREE.Vector3(), GDN = new THREE.Vector3(0, -1, 0);
  const gndList = () => { if (GND) return GND; let R = deps.parent(); while (R.parent) R = R.parent; R.updateMatrixWorld(true); GND = [];
    R.traverse(o => { if (!o.isMesh || o.isInstancedMesh || !o.visible || !o.geometry) return; for (let p = o; p; p = p.parent) if (p === G) return;
      GB.setFromObject(o); if (GB.min.y > -0.05 && GB.max.y < 0.3 && Math.max(GB.max.x - GB.min.x, GB.max.z - GB.min.z) > 6) GND.push(o); }); return GND; };
  let GBUD = 0; const laneY = (N, ln) => { let y = GH.get(ln.key); if (y != null) return y; if (GBUD-- <= 0) return null; /* до 3 нови алеи на кадър */ const L = gndList(), P = deps.parent(), py = P.getWorldPosition(GB.min).y; y = [];
    for (let s = ln.s0; s <= ln.s1 + 0.01; s += 4) { const [x, z] = at(ln, Math.min(s, ln.s1)); GO.set(x + N.ox, 0, z + N.oz); P.localToWorld(GO); GO.y += 3; RC.set(GO, GDN); RC.far = 3.5;   // по 4 м по алеята
      const h = RC.intersectObjects(L, false).find(h => h.point.y < 0.4); y.push(h ? Math.max(0.07, h.point.y - py) : 0.07); }   // не под платното (0,07): по-ниските слоеве (0,04) са под асфалта
    GH.set(ln.key, y); return y; };
  const ySeg = (Y, ln, s) => { const f = Math.max(0, Math.min(Y.length - 1, (s - ln.s0) / 4)), i = Math.floor(f), j = Math.min(Y.length - 1, i + 1); return Math.max(Y[i], Y[j]); };   // по-високата от двете съседни точки — без потъване
  const gndY = r => { if (!net || !r.ln) return 0.07; const T = r.tr, ln = T && T.nl && T.t > 0.5 ? T.nl : r.ln, Y = laneY(net, ln); if (Y == null) return null; return ySeg(Y, ln, T ? (ln === r.ln ? ln.s1 : ln.s0) : r.s); };   // null — още не е измерена
  function update(dt, tgt) {
    const Pl = deps.on() ? deps.plan() : null;
    if (!Pl || !tgt) { clear(); return; }
    if (netP !== Pl.P) { clear(); netP = Pl.P; net = build(Pl); G = new THREE.Group(); G.name = 'bikes'; deps.parent().add(G); if (net.lanes.length) G.add(paint(net)); M = meshes(); }
    if (!net.lanes.length) return;
    if (REAL && glb && !MG) { for (const o of Object.values(M)) { G.remove(o); o.geometry.dispose(); } M = meshes(); }   // bikes-real: GLB дойде — сменяме частите
    const h = deps.hour(), tod = h < 6 || h > 23 ? 0.12 : h < 7 || h > 21 ? 0.45 : 1, want = Math.round(CAP * deps.many() * tod * (deps.wet() ? 0.35 : 1));
    const d = Math.min(0.1, dt);
    const CR = BGAP && deps.cars ? deps.cars() : null;   // bike-gap (отзив 17.11 — колелата минаваха през колите): спира пред кола до 4,5 м отпред в своята лента, най-много 5 с
    const blocked = r => { const fx = Math.sin(r.h), fz = Math.cos(r.h);
      if (NOCLIP) for (const q of riders) { if (q === r) continue; const dx = q.x - r.x, dz = q.z - r.z, fw = dx * fx + dz * fz; if (fw > 0.3 && fw < 2.6 && Math.abs(dx * fz - dz * fx) < 0.6 && Math.cos((q.h || 0) - r.h) > 0.3) return true; }   // 🧱 no-clip: колело отпред в същата посока — изчаква зад него
      if (!CR || !CR.length) return false;
      for (const c of CR) { const dx = c.x - r.x, dz = c.z - r.z, fw = dx * fx + dz * fz; if (fw > 0.5 && fw < 4.5 && Math.abs(dx * fz - dz * fx) < 1.3) return true; } return false; };
    for (let i = riders.length - 1; i >= 0; i--) { const r = riders[i]; let dd = d; if (CR || NOCLIP) { if (blocked(r) && (r.wt = (r.wt || 0) + d) < 5) dd = 0; else if (r.wt >= 7) r.wt = 0; else if (r.wt) r.wt += d; }
      for (let j = 0; j < i && dd; j++) { const q = riders[j], dx = q.x - r.x, dz = q.z - r.z, fx = Math.sin(r.h), fz = Math.cos(r.h), fw = dx * fx + dz * fz;   // 15.12: рамо до рамо в същата посока (успоредните алеи) —
        if (Math.abs(fw) < 2.5 && Math.abs(dx * fz - dz * fx) < 2.6 && Math.cos((q.h || 0) - r.h) > 0.7) { dd *= 0.7; break; } }   // по-новият изостава, докато се разделят
      if (!step(net, r, dd) || Math.hypot(r.x - tgt.x, r.z - tgt.z) > RR * 1.25 || i >= want) riders.splice(i, 1); }
    if (riders.length < want) { const r = spawn(net, tgt, riders.length > 0); if (r) { step(net, r, 0); r.h = at(r.ln, r.s)[2]; riders.push(r); } }
    if (REAL && riders[0] && riders[0].scoot) { const i = riders.findIndex(r => !r.scoot); if (i > 0) [riders[0], riders[i]] = [riders[i], riders[0]]; }   // демото (bikeLook) гледа първия — нека е колоездач
    for (const o of Object.values(M)) o.count = 0;
    const near = new Set(); if (KZ && G) for (const r of riders.filter(r => !r.scoot && Math.hypot(r.x - tgt.x, r.z - tgt.z) < NEAR_R).sort((a, b) => Math.hypot(a.x - tgt.x, a.z - tgt.z) - Math.hypot(b.x - tgt.x, b.z - tgt.z)).slice(0, NEAR_MAX)) near.add(r);
    for (const [r, o] of NEAR) if (!near.has(r)) { o.obj.removeFromParent(); o.mx.stopAllAction(); NEAR.delete(r); }
    for (const r of near) { let o = NEAR.get(r);
      if (!o) { const obj = skClone(KZ.scene); obj.scale.setScalar(NK); const mx = new THREE.AnimationMixer(obj), P = mx.clipAction(KZ.pedal), I = KZ.idle ? mx.clipAction(KZ.idle) : null; P.play(); P.timeScale = 0; if (I) { I.play(); I.setEffectiveWeight(0); }
        const U = { uTop: { value: new THREE.Color(r.top) }, uPants: { value: new THREE.Color(r.pants) }, uHair: { value: new THREE.Color(r.helmet != null ? r.helmet : r.hair) }, uRef: { value: new THREE.Vector3(KZ.REF[1], KZ.REF[2], KZ.REF[3]) } };   // същите цветове като инстанцията
        obj.traverse(q => { if (!q.isMesh) return; if (q.isSkinnedMesh && q.geometry.attributes.tintMask) q.material = kzNearMat(q.material, U); else if (q.material && q.material.name === 'lak') { q.material = q.material.clone(); q.material.color.setHex(r.fr); } });
        if (r.helmet != null && KZ.helmL) { let hb = null; obj.traverse(q => { if (!hb && q.isBone && /Head$/.test(q.name)) hb = q; }); if (hb) { const hm = new THREE.Mesh(CAPG || (CAPG = realGeo().cap), new THREE.MeshStandardMaterial({ color: r.helmet, roughness: 0.35, vertexColors: true })); hm.matrixAutoUpdate = false; hm.matrix.copy(KZ.helmL); hm.castShadow = true; hb.add(hm); } }
        o = { obj, mx, P, I, ph: (((r.cr + Math.PI) % (2 * Math.PI)) + 2 * Math.PI) % (2 * Math.PI) / (2 * Math.PI), w: 1, px: r.x, pz: r.z }; obj.name = 'koloezdach_v2'; G.add(obj); NEAR.set(r, o); }
      const dist = Math.hypot(r.x - o.px, r.z - o.pz); o.px = r.x; o.pz = r.z; o.ph = (o.ph + dist / (4.398 * NK)) % 1;   // педалите — по изминатото (колелата се въртят точно колкото е пътят)
      const tw = d > 0 && dist / d > 0.4 ? 1 : 0; o.w += (tw - o.w) * Math.min(1, d * 3); o.P.setEffectiveWeight(o.I ? o.w : 1); if (o.I) o.I.setEffectiveWeight(1 - o.w);
      o.P.time = o.ph * o.P.getClip().duration; o.mx.update(d);
      o.obj.position.set(r.x, r.by ?? 0.06, r.z); o.obj.rotation.set(0, r.h, -r.lean, 'YXZ'); }
    if (glb) { const tb = glb.tireB ?? (glb.wheel.computeBoundingBox(), glb.tireB = glb.wF.y + glb.wheel.boundingBox.min.y);   // 🚲 гумите — на платното +1 см (долната точка на гумата след мащаба, не на око)
      GBUD = 3; for (const r of riders) { const g = gndY(r); if (g == null) { if (r.by == null) r.by = 0.08 - tb; continue; } const t = g + 0.01 - tb; r.by = r.by == null ? t : r.by + (t - r.by) * Math.min(1, d * 4); } }
    const night = deps.night(); for (const r of riders) if (!near.has(r)) draw(r, night);
    for (const o of Object.values(M)) { o.instanceMatrix.needsUpdate = true; if (o.instanceColor) o.instanceColor.needsUpdate = true; if (o.geometry.attributes.aPants) for (const k of ['aPants', 'aSkin', 'aHair', 'aBeard']) if (o.geometry.attributes[k]) o.geometry.attributes[k].needsUpdate = true; }
  }
  function clear() { GND = null; GH.clear(); riders.length = 0; for (const o of NEAR.values()) o.mx.stopAllAction(); NEAR.clear(); if (G) { G.parent && G.parent.remove(G); G.traverse(o => { if (o.geometry) o.geometry.dispose(); }); } G = null; M = null; net = null; netP = null; }
  return { update, clear, info: () => ({ lanes: net ? net.lanes.length : 0, riders: riders.length, scoot: riders.filter(r => r.scoot).length, arc: riders.filter(r => r.tr && r.tr.arc).length, at: riders.slice(0, 3).map(r => [Math.round(r.x), Math.round(r.z)]) }), riders: () => riders };
}
