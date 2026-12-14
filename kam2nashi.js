// kam2nashi.js — 🚚🎄⛵ П3б камиони + лодка (ТОП 14.12, потребителят — ПО ПОДРАЗБИРАНЕ; ?nashi_kam2=0 — старите, свалените): НАШИТЕ от Темида библиотеката
// (~/3D_biblioteka/nashi/prevozni/kamioni/p3_si/* и korabi/lodki/lodka_grebna26, само четене; копията — assets/nashi/kamioni2/ и assets/nashi/lodki/).
// В метри, Y нагоре, лицето към +Z, опора долу в средата (koleden26_v2 — по X, кабината към −x, както иска xmasshow.js).
//   фургонът на магистралата (vehmodels.js loadBoxTruck — резервата без nashi_tir): box-truck → furgon_kurier26 (LOD2, 3 289 △; гума R 0,385 м)
//   камионите за материалите (game.js mats-truck2 → trucks.js build2, factory.js): mats-box → mats_furgon26, mats-flat → mats_platforma26 (_web)
//   коледният керван (xmasconvoy.js): xmas-truck → koleden26; шоуто „Коледа в Пловдив“ (xmasshow.js): xmas-truck2 → koleden26_v2 (_web)
//   гребната лодка в курортите (resortview.js; game.js я зарежда по SEA_MODELS / RESORT_MODELS): boat-row-small → lodka_grebna26 (мащаб 1,0)
// Подмяната е по пътя на файла — game.js load() минава през k2Url (nashi_koli=1 с kamion_bql има предимство — koliLoad проверява стария път първи).
import * as THREE from 'three';
import { mergeGeometries } from 'three/addons/utils/BufferGeometryUtils.js';
export const KAM2_ON = new URLSearchParams(location.search).get('nashi_kam2') !== '0';
const D = 'assets/nashi/kamioni2/';
export const K2_BOX = D + 'furgon_kurier26_lod2.glb';
const K2_V2 = D + 'koleden26_v2_web.glb';   // ремаркето на резервния k2XmasUS (preria26 + коледното ремарке)
// 🎄🇺🇸 koleden_us26 (ТОП 14.12): истинският американски коледен ТИР, 22,66 м (в истински метри — БЕЗ мащаба към LEN), вградени гирлянди
//   lampichki (Trailer) / lampichki_kabina (Cab) и венец на решетката; „Весела Коледа“ в БГ градовете, „Merry Christmas“ (_en) в чуждите
const DK = 'assets/nashi/kamioni/';
export const K2_XMAS = DK + 'koleden_us26_z_web.glb', K2_XMAS_EN = DK + 'koleden_us26_en_z_web.glb';   // керванът: един модел, +Z, средата в 0
export const K2_XMAS2 = DK + 'koleden_us26_web.glb', K2_XMAS2_EN = DK + 'koleden_us26_en_web.glb';     // шоуто: по X, кабината към −x, Cab/Trailer от шкворена
export const k2XmasUrl = (z, en) => z ? (en ? K2_XMAS_EN : K2_XMAS) : (en ? K2_XMAS2_EN : K2_XMAS2);
const XC = {};
export const k2XmasLoad = (z, en) => { const u = k2XmasUrl(z, en); return XC[u] || (XC[u] = gl(u).then(g => g && g.scene)); };   // → Promise<scene | null> (null → резервата k2XmasUS)
// k2XmasLit(G, k) — веднъж на шаблона: материалите — свои копия; палитрата и картината светят леко от картата си (emissiveMap = map, сила k);
//   светлините (материалът „svetlo“) остават както са в модела (userData.k2L = 'lamp'), гирляндите lampichki* — userData.k2L = 'blink' (мигат)
export function k2XmasLit(G, k = 0) {
  G.traverse(o => { if (!o.isMesh || !o.material) return; o.castShadow = true; const m = o.material = o.material.clone();
    if (/^lampichki/.test(o.name)) { o.userData.k2L = 'blink'; o.userData.k2E = m.emissiveIntensity || 2; return; }
    if (/svetlo/.test(m.name || '')) { o.userData.k2L = 'lamp'; return; }
    if (m.map) { m.emissive = new THREE.Color(0xffffff); m.emissiveMap = m.map; m.emissiveIntensity = k; } });
  return G;
}
// мигането на вградените гирлянди: ph — фазата (0 / 1 / 2), n — нощ 0..1
export const k2Blink = (o, on, n = 1) => { o.material.emissiveIntensity = (o.userData.k2E || 2) * (0.25 + 0.75 * n) * (on ? 1 : 0.3); };
export const K2_BOAT = 'assets/nashi/lodki/lodka_grebna26_web.glb';   // не в korabi/ — korabinashi.js пече всичко оттам в цвят по върховете (губят се текстурите дърво/боя)
const MAP = KAM2_ON ? {
  'assets/heavy/trucks/box-truck.glb': K2_BOX,
  'assets/heavy/gear/mats-box.glb': D + 'mats_furgon26_web.glb',
  'assets/heavy/gear/mats-flat.glb': D + 'mats_platforma26_web.glb',
  'assets/watercraft/boat-row-small.glb': K2_BOAT,
} : {};
export const k2Url = u => MAP[u] || u;
// зареденият модел наш ли е (g.scene.userData.url — game.js load0 го записва)
const OURS = new Set(Object.values(MAP));
export const k2Ours = g => !!(g && g.scene && OURS.has(g.scene.userData.url));

// ── сливане (координаторът, 14.12: „33–50 материала са твърде скъпи — слей ги като другите наши коли“) ──
// k2Prep(gltf | scene, o) — веднъж на шаблона (преди клонирането): мешовете се сливат по възел-собственик и по кофа материал:
//   собственици — коренът и възлите, които кодът търси/мести (cab, trailer, tovar, Cab, Trailer, всяко колело wheel_* — само горният му възел);
//   фаровете/стоповете lamp_* — всеки възел остава отделно (realLamps/lampsFix ги търсят по име и по страна), примитивите му — в един меш;
//   кофи без текстура (цветът → цвета на върховете, както tehnikanashi bake): D матово, P лъскаво (и боята), M метал, T стъкло; колелото — една кофа W;
//   с текстура или светеща карта — по материала (същият материал, с uv). o.keep — друг RegExp за собствениците; o.lamps = false — фаровете се сливат с другите.
const KEEP = /^(cab|trailer|tovar|Cab|Trailer|wheel_.+)$/, LAMP = /^lamp_/, GETC = ['getX', 'getY', 'getZ', 'getW'];
const BM = {};
const bmat = k => BM[k] || (BM[k] = new THREE.MeshStandardMaterial(k === 'P' ? { name: 'k2_boya', vertexColors: true, roughness: 0.3, metalness: 0.05 }
  : k === 'M' ? { name: 'k2_metal', vertexColors: true, roughness: 0.32, metalness: 0.8 }
  : k === 'T' ? { name: 'k2_steklo', vertexColors: true, roughness: 0.05, metalness: 0.1, transparent: true, opacity: 0.45, depthWrite: false }
  : k === 'W' ? { name: 'k2_kolelo', vertexColors: true, roughness: 0.7, metalness: 0.15 }
  : { name: 'k2_mat', vertexColors: true, roughness: 0.78, metalness: 0 }));
// Float32 копие в координатите на собственика (M): position, normal, uv (само при материал с текстура) или color (кофите)
function flatGeo(src, M, col, uv) {
  const n = src.attributes.position.count, g = new THREE.BufferGeometry();
  for (const nm of ['position', 'normal', ...(uv ? ['uv'] : [])]) { const a = src.attributes[nm]; if (!a) continue; const f = new Float32Array(n * a.itemSize);
    for (let i = 0; i < n; i++) for (let c = 0; c < a.itemSize; c++) f[i * a.itemSize + c] = a[GETC[c]](i); g.setAttribute(nm, new THREE.BufferAttribute(f, a.itemSize)); }
  if (col) { const C = src.attributes.color, f = new Float32Array(n * 3); for (let i = 0; i < n; i++) { f[i * 3] = col.r * (C ? C.getX(i) : 1); f[i * 3 + 1] = col.g * (C ? C.getY(i) : 1); f[i * 3 + 2] = col.b * (C ? C.getZ(i) : 1); } g.setAttribute('color', new THREE.BufferAttribute(f, 3)); }
  const I = src.index, ix = new Uint32Array(I ? I.count : n); for (let i = 0; i < ix.length; i++) ix[i] = I ? I.getX(i) : i; g.setIndex(new THREE.BufferAttribute(ix, 1));
  g.applyMatrix4(M); if (!src.attributes.normal) g.computeVertexNormals(); return g;
}
export const k2Stat = {};   // за проверка (__dbg): { url/име: [мешове преди, след] }
export function k2Prep(g, o = {}) {
  const root = g && (g.scene || g); if (!root || root.userData.k2Prep) return g;
  Object.defineProperty(root.userData, 'k2Prep', { value: true, enumerable: false });   /* копията не го наследяват като „готово“ */
  const keep = o.keep || KEEP, lamps = o.lamps !== false, isW = n => /^wheel_/.test(n.name);
  root.updateMatrixWorld(true);
  const meshes = []; root.traverse(m => { if (m.isMesh && !m.isSkinnedMesh && !m.isInstancedMesh && m.geometry && m.material && !Array.isArray(m.material) && !m.children.length && m.matrixWorld.determinant() > 0) meshes.push(m); });
  let before = 0; root.traverse(m => { if (m.isMesh) before++; });
  const groups = new Map(), M = new THREE.Matrix4();
  for (const m of meshes) {
    let p = m, owner = null, lamp = false;   // примитивите на възел с няколко материала (three: група с деца-мешове) — собственик е горният възел със същия вид име
    for (; p; p = p.parent) { if (p === root) { owner = root; break; } if (lamps && LAMP.test(p.name) && !LAMP.test(p.parent?.name || '')) { owner = p; lamp = true; break; } if (keep.test(p.name) && !(isW(p) && isW(p.parent || {}))) { owner = p; break; } }
    if (!owner || owner === m) continue;   // мешът сам е собственик (колело/фар с един материал) — остава както е
    const mat = m.material, tex = !!(mat.map || mat.emissiveMap);
    const k = lamp ? 'L' : tex ? 'X' + mat.uuid : isW(owner) ? 'W' : mat.transparent ? 'T' : (mat.metalness ?? 0) >= 0.5 ? 'M' : (mat.roughness ?? 1) <= 0.36 || (mat.emissive && mat.emissive.getHex()) ? 'P' : 'D';
    const key = owner.uuid + '|' + k; let G = groups.get(key); if (!G) groups.set(key, G = { owner, k, mat, list: [] });
    G.list.push(m);
  }
  for (const { owner, k, mat, list } of groups.values()) {
    if ((k === 'L' || k[0] === 'X') && list.length < 2) continue;   // нищо за сливане
    const inv = new THREE.Matrix4().copy(owner.matrixWorld).invert(), col = k.length === 1 && k !== 'L', uv = k[0] === 'X' || (k === 'L' && list.every(m => m.geometry.attributes.uv));
    const geos = list.map(m => flatGeo(m.geometry, M.multiplyMatrices(inv, m.matrixWorld), col ? m.material.color : null, uv));
    const geo = mergeGeometries(geos, false); for (const q of geos) q.dispose(); if (!geo) continue;
    const mesh = new THREE.Mesh(geo, col ? bmat(k) : mat); mesh.name = k === 'L' ? owner.name : 'k2_' + (k[0] === 'X' ? (mat.name || 'tex') : k);
    mesh.castShadow = list[0].castShadow; mesh.receiveShadow = true; if (k === 'T' || (mat.transparent && !col)) mesh.renderOrder = 2;
    for (const m of list) m.removeFromParent();
    owner.add(mesh);
  }
  root.updateMatrixWorld(true);
  let after = 0; root.traverse(m => { if (m.isMesh) after++; }); k2Stat[root.userData.url || o.name || root.name] = [before, after];
  return g;
}

// ── 🎄🇺🇸 коледният ТИР с АМЕРИКАНСКИ влекач (потребителят, 14.12; ВРЕМЕННО, докато дойде истинският koleden_us26 от Blender) ──
// k2XmasUS() → Promise<{ cab, trl, info } | null> — шаблони (клонирай ги), И ДВАТА с начало в ШКВОРЕНА, +z напред, земя y = 0, в метри:
//   cab — нашият preria26 (дълъг капак, assets/nashi/tir/preria26_vlekach_web.glb — по-подробен от vlekach_us26_v2_lod2), слят по материал;
//         началото — възелът sedlo; венецът от koleden26_v2 — на решетката му (възел reshetka, иначе челото на кутията)
//   trl — коледното ремарке Trailer от koleden26_v2 (без червения влекач), слято по материал
//   info — fa / ra (м пред шкворена: предната ос / средата на задните оси), ta (м зад шкворена: оста на ремаркето),
//          front / rear (м: челото на влекача пред шкворена / задният край на ремаркето зад него), trlPts / cabPts — точките на гирляндите [x, y, z]
export const K2_US_CAB = 'assets/nashi/tir/preria26_vlekach_web.glb';
let usP = null;
const gl = u => new Promise(res => import('three/addons/loaders/GLTFLoader.js').then(({ GLTFLoader }) => new GLTFLoader().load(u, res, undefined, () => res(null))));
export function k2XmasUS() {
  return usP || (usP = Promise.all([gl(K2_US_CAB), gl(K2_V2)]).then(([gc, gt]) => {
    if (!gc || !gt) return null;
    const V = () => new THREE.Vector3(), box = o => new THREE.Box3().setFromObject(o);
    // влекачът: позициите — преди сливането (k2Prep слива и възлите)
    const cs = gc.scene; cs.updateMatrixWorld(true);
    const sd = cs.getObjectByName('sedlo'); if (!sd) return null; const sp = sd.getWorldPosition(V()), cb = box(cs);
    const ax = rx => { const z = []; cs.traverse(o => { if (rx.test(o.name) && !rx.test(o.parent?.name || '')) z.push(o.getWorldPosition(V()).z); }); return z.length ? z.reduce((a, b) => a + b, 0) / z.length : null; };
    const zF = ax(/^wheel_1/), zR = ax(/^wheel_[2-9]/);
    const kab = cs.getObjectByName('kabina') || cs.getObjectByName('karoseria'), kb = kab ? box(kab) : cb;
    const rs = cs.getObjectByName('reshetka'), rb = rs ? box(rs) : null, gs = cs.getObjectByName('kabina_glass') || cs.getObjectByName('staklo'), gb = gs ? box(gs) : null;   // горният ред гирлянди — само над кабината (до предното стъкло), не над капака
    k2Prep(gc, { keep: /^$/, lamps: false, name: 'preria26_vlekach' });
    cs.position.set(-sp.x, -cb.min.y, -sp.z); const cab = new THREE.Group(); cab.name = 'k2_us_cab'; cab.add(cs);
    // ремаркето: Trailer от koleden26_v2 (по x, кабината към −x; начало в шкворена) → +z; венецът — настрана
    const ts = gt.scene; ts.updateMatrixWorld(true); const tb = box(ts), T = ts.getObjectByName('Trailer'); if (!T) return null;
    const kp = T.position.clone(), ta = T.userData.axle ?? 7.7, rear = tb.max.x - kp.x, front = cb.max.z - sp.z;
    const H = new THREE.Group(); H.rotation.y = Math.PI / 2; H.updateMatrixWorld(true); const ven = ts.getObjectByName('venec'); if (ven) H.attach(ven);   // в рамката +z (−x → +z)
    T.removeFromParent(); T.position.set(0, 0, 0); const ti = new THREE.Group(); ti.rotation.y = Math.PI / 2; ti.position.y = kp.y - tb.min.y; ti.add(T);
    const trl = new THREE.Group(); trl.name = 'k2_xmas_trl'; trl.add(ti); trl.updateMatrixWorld(true); k2Prep(trl, { keep: /^$/, lamps: false, name: 'koleden26_v2_trl' });
    if (ven) { H.updateMatrixWorld(true); const vb = box(H), vc = vb.getCenter(V()), gz = rb ? rb.max.z : cb.max.z - 0.35, gy = rb ? (rb.min.y + rb.max.y) / 2 : sp.y + 0.3;
      H.position.set(-vc.x, gy - cb.min.y - vc.y, gz - sp.z - vb.min.z + 0.02); cab.add(H); }   // в рамката на cab (шкворенът = 0, земя = 0)
    // гирляндите: ремаркето — двата ръба (както досега), по цялата му дължина; влекачът — долу по калниците, горе по ръба на кабината
    const trlPts = [], cabPts = [], hw = Math.min(1.3, (kb.max.x - kb.min.x) / 2 + 0.03);
    for (const s of [-1, 1]) { for (const y of [1.25, 4.15]) for (let z = -rear + 0.6; z < 1.6; z += 0.9) trlPts.push([s * 1.32, y, z]);
      for (let z = cb.min.z - sp.z + 0.4; z < front - 0.6; z += 0.9) cabPts.push([s * hw, 1.25, z]);
      for (let z = kb.min.z - sp.z + 0.2; z < (gb ? gb.max.z : kb.max.z) - sp.z - 0.1; z += 0.9) cabPts.push([s * hw, kb.max.y - cb.min.y - 0.08, z]); }
    const info = { fa: zF != null ? zF - sp.z : 6.3, ra: zR != null ? zR - sp.z : 0, ta, front, rear, trlPts, cabPts, len: front + rear };
    return { cab, trl, info };
  }));
}
