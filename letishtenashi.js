// letishtenashi.js — ✈️ nashi_letishte (14.12, ?nashi_letishte=1; без флага — както досега): НАШИТЕ модели на летището (airport.js).
// Сградите (терминали, кули, хангар) вече са наши по подразбиране (nashigrad.js, група letishte, т.5). Тук — останалото:
//   • самолетите: PLANE_ZA — вид в играта → наш модел от assets/nashi/samoleti_civilni (копие от ~/3D_biblioteka/nashi/prevozni/samoleti_civilni,
//     blender/nash_letishte_nashi.sh). Вид без наш модел (null) остава със стария (Sketchfab/процедурния). НОВ МОДЕЛ = 1 ред тук + името в SAM на скрипта.
//   • наземната техника на стоянките (лентов товарач, багажно влакче, кетъринг, цистерна), follow-me пред кацналия самолет по рулежката,
//     летищната пожарна (вместо sf-car-FireAirport) и автобусът (вместо процедурната кутия) в трафика на летището;
//   • до главната писта: ветропоказател, PAPI, ILS глисада; указателни табели при напречните рулежки.
// Моделите са в метри, Y нагоре, лицето към +Z, опора долу в средата. Всеки шаблон се слива веднъж по материал (56 части на самолета → ~27 рисувания),
// с LOD1 за самолетите. Светлините (емисивните материали) нощем светят (lnNight), навигационните на самолета мигат с тези на играта (userData.nav).
import * as THREE from 'three';
import { mergeGeometries } from 'three/addons/utils/BufferGeometryUtils.js';

export const LN_ON = new URLSearchParams(location.search).get('nashi_letishte') !== '0';   // ТОП ★ 14.12 (073043_3q) — по подразбиране; ?nashi_letishte=0 — старите
const BASE = 'assets/nashi/';
// вид самолет в играта (airport.js PLANE_KINDS) → наш модел; null — чака наш модел (остава старият)
export const PLANE_ZA = {
  a320: 'tesen_dvumotoren_v2',   // тесен двумоторен (клас A320/737), TEMIDA AIR, LZ-TMA — v2 ТОП 14.12: прибиращ се колесник (клипа kolesnik_pribirane, ANIM)
  regional: 'turbovitlov',    // регионален турбовитлов (клас ATR 72), TEMIDA AIR CONNECT, LZ-TMC — ТОП 14.12; витлата и колесникът — подвижни (lnParts)
  wide: 'shirok_dvumotoren_v2',  // широкофюзелажен двумоторен (клас 777/A350/787), TEMIDA AIR, LZ-TMB — v2 ТОП 14.12: прибиращ се колесник с талиги (ANIM)
  cargo: 'tovaren',           // товарен широкофюзелажен двумоторен, TEMIDA CARGO, LZ-TMF — ТОП 14.12; вентилаторите, колесникът и товарната врата — подвижни (lnParts)
};
const TEH = ['pozharna_letishte', 'cisterna_gorivo', 'ketaring_kamion', 'avtobus_peron', 'follow_me', 'lentov_tovarach', 'vlekach_bagazh', 'bagazhna_kolichka', 'bagazhna_kolichka_pokrita'];
const INFRA = ['vetropokazatel', 'papi_4', 'ils_glisada', 'tabela_pateka_zhalta_a_c'];
const TPL = {}, NIGHT = new Map();   // NIGHT: емисивен материал → [сила, дневна част]
const NAV_RE = /^sv_(nav|strob|beacon)/;
// подвижните части (само при моделите в PODV): витлата, колесникът (с колелата и рулежната лампа) и капаците на нишите — отделни възли с опора
// на оста (локалната X — оста на въртене; ъглите — от json-а на модела: kolesnik_sastoyania / kolesnik_pribirane). Всяка част се слива по материал отделно.
// s — делът на колесника от прибирането (останалото — капаците), d — ъгълът на затворения капак (°):
//   турбовитловият — колесник 0→90°, капаци 0→95° (0,6 / 0,4); товарният — клипа kolesnik_pribirane: колесник кадри 15–195, капаци 195–255 → 0,75 / 0,25, 90°.
// Товарният има и вентилатори (ventilator_L/R — като витлата) и главната товарна врата (vrata_tovarna — шарнир горе, 0–120°).
const PODV = new Map([['turbovitlov', { s: 0.6, d: 95 }], ['tovaren', { s: 0.75, d: 90 }]]), PODV_RE = /^(vitlo_|ventilator_|kolesnik_|vratichka_|vrata_tovarna$)/;
// ✈️ v2 (14.12): многозвенният колесник (подпори от 2 звена, талигите на широкия, капаци с различни фази) — по glTF клипа kolesnik_pribirane
// (9 s: капаци 0–1 s → прибиране 1–7 s → капаци 7–9 s; 0 s — спуснат, 9 s — прибран; спускането — същите пози назад). Всеки LOD се пече на 3 части:
//   тялото (слято по материал) + „dol“ (колесникът и капаците в поза 0 s, слети по материал) + „gor“ (поза 9 s, без краката — те са зад затворените капаци)
//   + „a“ (анимираните възли като отделни групи в йерархията им — видима само докато колесникът се движи). Така паркираният/летящият е ~33 рисувания.
const ANIM = new Set(['tesen_dvumotoren_v2', 'shirok_dvumotoren_v2']), CLIP = new Map();   // CLIP: име → { dur, tr: [[възел, свойство, interpolant]] } (от LOD0)

// ---- сливането по материал (геометрията → Float32 в пространството на корена; квантизираните атрибути на _web се разгъват)
function flatGeo(src, M, uv, col) {
  const A = src.attributes, n = A.position.count, g = new THREE.BufferGeometry();
  const cp = (a, k, def) => { const o = new Float32Array(n * k).fill(def); if (a) for (let i = 0; i < n; i++) { o[i * k] = a.getX(i); if (k > 1) o[i * k + 1] = a.getY(i); if (k > 2) o[i * k + 2] = a.getZ(i); } return new THREE.BufferAttribute(o, k); };
  g.setAttribute('position', cp(A.position, 3, 0));
  if (A.normal) g.setAttribute('normal', cp(A.normal, 3, 0));
  if (uv) g.setAttribute('uv', cp(A.uv, 2, 0));
  if (col) g.setAttribute('color', cp(A.color, 3, 1));
  const ix = new Uint32Array(src.index ? src.index.count : n); for (let i = 0; i < ix.length; i++) ix[i] = src.index ? src.index.getX(i) : i;
  if (M.determinant() < 0) for (let i = 0; i + 2 < ix.length; i += 3) { const t = ix[i + 1]; ix[i + 1] = ix[i + 2]; ix[i + 2] = t; }   // огледален възел — обратен ред на върховете
  g.setIndex(new THREE.BufferAttribute(ix, 1)); g.applyMatrix4(M); if (!A.normal) g.computeVertexNormals();
  return g;
}
// piv: Map име → матрица на опората спрямо корена (от LOD1 — там възлите не са квантизирани и началото им е точно на оста; в _web при
// квантизацията началото на възела е изместено). Без piv — всичко се слива (както досега).
function bake(scene, piv) {
  scene.updateMatrixWorld(true);
  const inv = new THREE.Matrix4().copy(scene.matrixWorld).invert(), groups = new Map(), parts = new Map();
  scene.traverse(m => { if (!m.isMesh || Array.isArray(m.material)) return;
    let p = null; if (piv) for (let q = m; q && q !== scene; q = q.parent) if (PODV_RE.test(q.name)) p = q;   // най-горният подвижен прародител
    const G = p ? (parts.get(p) || parts.set(p, new Map()).get(p)) : groups;
    (G.get(m.material) || G.set(m.material, []).get(m.material)).push(m); });
  const out = new THREE.Group(); mergeInto(out, groups, inv);
  // части от един вид с ЕДНА И СЪЩА ос (напр. двата основни колесника — обща напречна ос) се сливат в една група (по-малко рисувания)
  const same = new Map(), d = new THREE.Vector3(), c = new THREE.Vector3(), r = v => v.toArray().map(x => Math.round(x * 50)).join(',');
  for (const [p, G] of parts) {
    const W = piv.get(p.name) || new THREE.Matrix4().multiplyMatrices(inv, p.matrixWorld);
    d.set(1, 0, 0).transformDirection(W); c.setFromMatrixPosition(W); c.addScaledVector(d, -c.dot(d));
    const key = p.name.replace(/_.*/, '') + '|' + r(d) + '|' + r(c) + '|' + Math.round(new THREE.Vector3().setFromMatrixScale(W).x * 100);
    const S = same.get(key); if (S) { for (const [m, L] of G) (S.G.get(m) || S.G.set(m, []).get(m)).push(...L); } else same.set(key, { p, W, G });
  }
  for (const { p, W, G } of same.values()) {
    const part = new THREE.Group(); W.decompose(part.position, part.quaternion, part.scale); part.name = p.name; part.userData.podv = p.name; part.userData.q0 = part.quaternion.toArray();
    mergeInto(part, G, new THREE.Matrix4().copy(W).invert().multiply(inv)); out.add(part);
  }
  return out;
}
const pivOf = scene => {   // опорите на подвижните части (най-горните) спрямо корена
  scene.updateMatrixWorld(true); const inv = new THREE.Matrix4().copy(scene.matrixWorld).invert(), P = new Map();
  scene.traverse(q => { if (PODV_RE.test(q.name) && !P.has(q.name)) { let top = true; for (let a = q.parent; a && a !== scene; a = a.parent) if (PODV_RE.test(a.name)) top = false; if (top) P.set(q.name, new THREE.Matrix4().multiplyMatrices(inv, q.matrixWorld)); } });
  return P;
};
function mergeInto(out, groups, inv) {
  const M = new THREE.Matrix4();
  for (const [mat, L] of groups) {
    const uv = !!(mat.map || mat.normalMap || mat.roughnessMap || mat.emissiveMap) && L.some(m => m.geometry.attributes.uv), col = !!mat.vertexColors;
    const geo = mergeGeometries(L.map(m => flatGeo(m.geometry, M.multiplyMatrices(inv, m.matrixWorld), uv, col)), false); if (!geo) continue;
    const o = new THREE.Mesh(geo, mat); o.name = mat.name || 'nash'; out.add(o);
    const e = mat.emissive ? mat.emissive.r + mat.emissive.g + mat.emissive.b : 0;
    if (NAV_RE.test(mat.name)) { o.userData.nav = 1; o.castShadow = false; }
    else if (/^avion_(prozorec|kabina_st)$/.test(mat.name)) { mat.emissive.setHex(0xffd48a); NIGHT.set(mat, [1.4, 0]); o.castShadow = false; }   // салонът и кабината — топло нощем
    else if (e > 0.02) { if (!NIGHT.has(mat)) NIGHT.set(mat, [Math.max(1, mat.emissiveIntensity), /papi|tabela|prepyatstvie/.test(mat.name) ? 0.3 : 0]); o.castShadow = false; }
    else o.castShadow = true;
    o.receiveShadow = true;
  }
}
// v2: клипа → [[обект в scene, свойство, interpolant]]; поза t на сцената на glTF-а
const clipOf = (g, scene) => { const c = (g.animations || []).find(a => a.name === 'kolesnik_pribirane'); if (!c) return null;
  const tr = []; for (const k of c.tracks) { const i = k.name.lastIndexOf('.'), o = scene.getObjectByName(k.name.slice(0, i)); if (o) tr.push([o, k.name.slice(i + 1) === 'position' ? 'position' : k.name.slice(i + 1), k.createInterpolant()]); }
  return { dur: c.duration || 9, tr }; };
const poseAt = (C, t) => { for (const [o, p, ip] of C.tr) o[p].fromArray(ip.evaluate(t)); };
function bakeA(g, nm) {
  const scene = g.scene, C = clipOf(g, scene); if (!C || !C.tr.length) return bake(scene);
  if (!CLIP.has(nm)) CLIP.set(nm, { dur: C.dur, tr: C.tr.map(([o, p, ip]) => [o.name, p, ip]) });
  const AS = new Set(C.tr.map(x => x[0])), own = m => { for (let q = m; q && q !== scene; q = q.parent) if (AS.has(q)) return q; return null; };
  const body = new Map(), mov = [], add = (G, m) => (G.get(m.material) || G.set(m.material, []).get(m.material)).push(m);
  const VN = new Map(), fan = m => { for (let q = m; q && q !== scene; q = q.parent) if (/^ventilator_/.test(q.name)) return q; return null; };   // вентилаторите — отделни (въртят се), не в тялото
  scene.traverse(m => { if (!m.isMesh || Array.isArray(m.material)) return; const v = fan(m); if (v) { add(VN.get(v) || VN.set(v, new Map()).get(v), m); return; } const o = own(m); if (o) mov.push([m, o]); else add(body, m); });
  poseAt(C, 0); scene.updateMatrixWorld(true);
  const inv = new THREE.Matrix4().copy(scene.matrixWorld).invert(), out = new THREE.Group(); mergeInto(out, body, inv);
  for (const [v, G] of VN) { const r = new THREE.Group(), Lv = new THREE.Matrix4().copy(inv).multiply(v.matrixWorld); Lv.decompose(r.position, r.quaternion, r.scale);
    mergeInto(r, G, new THREE.Matrix4().copy(v.matrixWorld).invert()); r.name = v.name; r.userData.podv = v.name; r.userData.q0 = r.quaternion.toArray(); out.add(r); }   // 🌀 v2: вентилаторите — около своята ос (локалната X, като витлата)
  // „a“: анимираните възли — групи в същата йерархия (родител — най-близкият анимиран прародител; локалната поза — после от клипа)
  const an = new THREE.Group(), GR = new Map(), L = new THREE.Matrix4(); an.userData.lnPoza = 'a'; an.visible = false; out.add(an);
  const grp = o => { if (GR.has(o)) return GR.get(o); let pa = null; for (let q = o.parent; q && q !== scene; q = q.parent) if (AS.has(q)) { pa = q; break; }
    if ((pa || scene) !== o.parent && o.parent !== scene) console.warn('nashi_letishte: междинен възел между', o.name, 'и', pa && pa.name);
    const r = new THREE.Group(); r.name = o.name; r.userData.lnA = o.name; L.copy(pa ? pa.matrixWorld : scene.matrixWorld).invert().multiply(o.matrixWorld); L.decompose(r.position, r.quaternion, r.scale);
    (pa ? grp(pa) : an).add(r); GR.set(o, r); return r; };
  const per = new Map(); for (const [m, o] of mov) add(per.get(o) || per.set(o, new Map()).get(o), m);
  for (const o of AS) { const r = grp(o); if (per.has(o)) mergeInto(r, per.get(o), new THREE.Matrix4().copy(o.matrixWorld).invert()); }
  // „dol“ (0 s) и „gor“ (край на клипа; краката — скрити зад капаците) — слети по материал
  for (const [t, k] of [[0, 'dol'], [C.dur, 'gor']]) {
    poseAt(C, t); scene.updateMatrixWorld(true); const G = new Map();
    for (const [m, o] of mov) if (k === 'dol' || o.name.startsWith('vratichka_')) add(G, m);
    const s = new THREE.Group(); s.userData.lnPoza = k; s.visible = k === 'dol'; mergeInto(s, G, inv); out.add(s);
  }
  return out;
}
function tpl(url, url1, d1, podv, an) {   // шаблон: слят LOD0 (+ LOD1 от d1 м); podv — с подвижни части (опорите — от LOD1): { s, d } от PODV; an — име на v2 модел (ANIM)
  return Promise.all([LOAD(url), url1 ? LOAD(url1).catch(() => null) : null]).then(([a, b]) => {
    if (an) { podv = { a: an }; const l0 = bakeA(a, an); if (!b) { l0.userData.nashiLet = 1; l0.userData.lnG = podv; return l0; }
      const lod = new THREE.LOD(); lod.addLevel(l0, 0); lod.addLevel(bakeA(b, an), d1); const r = new THREE.Group(); r.add(lod); r.userData.nashiLet = 1; r.userData.lnG = podv; return r; }
    const piv = podv ? pivOf((b || a).scene) : null;
    const l0 = bake(a.scene, piv); if (!b) { l0.userData.nashiLet = 1; if (podv) l0.userData.lnG = podv; return l0; }
    const lod = new THREE.LOD(); lod.addLevel(l0, 0); lod.addLevel(bake(b.scene, piv), d1); const r = new THREE.Group(); r.add(lod); r.userData.nashiLet = 1; if (podv) r.userData.lnG = podv; return r;
  });
}
let LOAD = null, P = null;
// load(url) → Promise<gltf> (зареждачът на играта, с meshopt). Веднъж; грешка в един модел не спира другите (той остава стар).
export function lnLoad(load) {
  if (P) return P; LOAD = load; if (NP_ON) lnPistaLoad();   // 🛬 nashi_pista: модулите на пистата — без да се чакат (летището се пресъздава, щом дойдат)
  const job = (k, p) => p.then(s => { TPL[k] = s; }).catch(e => console.warn('nashi_letishte', k, e));
  return P = Promise.all([
    ...Object.entries(PLANE_ZA).filter(([, n]) => n).map(([k, n]) => job('plane:' + k, tpl(BASE + 'samoleti_civilni/' + n + '.glb', BASE + 'samoleti_civilni/' + n + '_lod1.glb', 170, PODV.get(n), ANIM.has(n) ? n : null))),
    ...TEH.map(n => job(n, tpl(BASE + 'letishte_tehnika/' + n + '.glb'))),
    ...INFRA.map(n => job(n, tpl(BASE + 'letishte_infra/' + n + '.glb'))),
  ]);
}
export const lnPlaneTpl = kind => TPL['plane:' + kind] || null;   // шаблонът (в метри, нос +z) — airport.js го нормира (normPlane) като стария
export const lnNav = o => { const L = []; o.traverse(m => { if (m.isMesh && m.userData.nav) L.push(m); }); return L; };
export const lnObj = n => TPL[n] ? TPL[n].clone(true) : null;
// ---- подвижните части на копие o (от makePlane): { v — витлата/вентилаторите, k — колесниците, d — капаците на нишите, t — товарната врата,
//      s/dz — фазите на колесника (PODV) } (по всички LOD нива) или null
export function lnParts(o) {
  const P = { v: [], k: [], d: [], t: [], g: 0, s: 0.6, dz: 95, a: null, pz: [], an: {} };
  o.traverse(q => { const c = q.userData.lnG; if (c) { if (c.a) P.a = c.a; else { P.s = c.s; P.dz = c.d; } }
    if (q.userData.lnPoza) P.pz.push(q); if (q.userData.lnA) (P.an[q.userData.lnA] ||= []).push(q);   // v2: позите dol/gor/a и анимираните възли (по всички LOD)
    const n = q.userData.podv; if (n) (/^(vitlo|ventilator)_/.test(n) ? P.v : n.startsWith('kolesnik_') ? P.k : n.startsWith('vrata_') ? P.t : P.d).push(q); });
  return P.v.length || P.k.length || P.t.length || P.a ? P : null;
}
const _qx = new THREE.Quaternion(), _X = new THREE.Vector3(1, 0, 0);
const rotX = (q, a) => q.quaternion.fromArray(q.userData.q0).multiply(_qx.setFromAxisAngle(_X, a));   // около локалната X от покоя
// витлата: на двигатели — въртят се (t — секунди; ~4,5 оборота/s — без строб ефект); off — в покой (лопатка 1 нагоре)
export function lnSpin(P, t, on = true) { if (P) for (const q of P.v) rotX(q, on ? (t * 28) % (Math.PI * 2) : 0); }
// колесникът: g — 0 спуснат … 1 прибран. По kolesnik_sastoyania: прибиране — колесникът 0→90° (капаците отворени), после капаците 0→95°;
// спускане — обратно (капаците се отварят, после колесникът пада). Прибраният колесник се крие (по-малко рисувания).
export function lnGear(P, g) {
  if (P && P.a) {   // v2: по клипа kolesnik_pribirane (време = g × 9 s); в покой (0 / 1) — слетите пози, в движение — анимираните групи
    const C = CLIP.get(P.a); if (!C) return; g = Math.min(1, Math.max(0, g)); if (Math.abs(g - P.g) < 1e-3) return; P.g = g;
    const m = g <= 0 ? 'dol' : g >= 1 ? 'gor' : 'a'; for (const q of P.pz) q.visible = q.userData.lnPoza === m;
    if (m === 'a') { const t = g * C.dur; for (const [n, p, ip] of C.tr) { const v = ip.evaluate(t), L = P.an[n]; if (L) for (const q of L) q[p].fromArray(v); } }
    return;
  }
  if (!P || !P.k.length) return; g = Math.min(1, Math.max(0, g)); if (Math.abs(g - P.g) < 1e-3) return; P.g = g;
  const ak = Math.min(1, g / P.s) * Math.PI / 2, ad = Math.max(0, (g - P.s) / (1 - P.s)) * P.dz * Math.PI / 180;
  for (const q of P.k) { rotX(q, ak); q.visible = g < 1; }
  for (const q of P.d) rotX(q, ad);
}
// товарната врата (vrata_tovarna): a — ъгъл в градуси (0 — затворена … 120 — догоре); на карго стоянката — ~110°
export function lnDoor(P, a) { if (P) for (const q of P.t) rotX(q, a * Math.PI / 180); }
export function lnNight(night) { for (const [m, [k, d]] of NIGHT) m.emissiveIntensity = k * (d + (1 - d) * night); }

const put = (par, n, x, z, ry = 0, s = 1, y = 0) => { const o = lnObj(n); if (!o) return null; o.position.set(x, y, z); o.rotation.y = ry; if (s !== 1) o.scale.setScalar(s); par.add(o); return o; };
// техниката около паркиран самолет p (деца на p; нос +z, лявото крило +x, дясното −x): { len, span, r — полуширина на фюзелажа, k — номер на стоянката }
export function lnStand(p, { len: L, r: R, k = 0, cargo = false }) {
  const g = new THREE.Group(); g.position.y = -(p.userData.gearY || 0); p.add(g);
  put(g, 'lentov_tovarach', -(R + 3.9), 0.26 * L, Math.PI / 2);   // към предния товарен люк (лентата — към фюзелажа)
  const zt = 0.2 * L; put(g, 'vlekach_bagazh', -(R + 8), zt, -Math.PI / 2);   // багажното влакче — напречно навън (пред крилото; отзад е рулежката, отпред — терминалът)
  put(g, 'bagazhna_kolichka' + (k % 2 ? '_pokrita' : ''), -(R + 12), zt, -Math.PI / 2); put(g, 'bagazhna_kolichka_pokrita', -(R + 16.4), zt, -Math.PI / 2);
  if (!cargo && k % 3 !== 1) put(g, 'ketaring_kamion', -(R + 4.9), -0.28 * L, -Math.PI / 2);   // задната дясна врата: кутията към самолета, зад крилото
  if (cargo) put(g, 'cisterna_gorivo', R + 4.5, -0.33 * L);   // зад лявото крило (само на карго стоянката — на пътническите опашката стига рулежката)
  return g;
}
// до главната писта (локални координати на летището): x — оста на пистата, w — ширината, z1 — краят откъм подхода (самолетите идват от +z),
// lim — до къде на изток е свободно (следващата писта/рулежка), cz — напречните рулежки, tw — оста на главната рулежка
export function lnField(par, { x, w, z1, lim, cz = [], tw }) {
  const e = x + w / 2, g = new THREE.Group(); g.name = 'nashi-letishte-pole'; par.add(g);
  if (lim > e + 12) { const ws = put(g, 'vetropokazatel', e + 8, z1 - 2, 2.2); if (ws) ws.userData.ws = 1; }   // ветропоказател — до прага, вдясно (южно от линиите за изчакване на напречната рулежка z1 − 14)
  const s = Math.min(0.6, (lim - e - 3) / 43);
  if (s >= 0.25) { const o = put(g, 'papi_4', e + 1, z1 - 30); if (o) o.scale.set(-s, s, s); }   // PAPI: отляво няма място (рулежката) — огледално вдясно, лещите към подхода (+z)
  if (lim > e + 13) put(g, 'ils_glisada', e + 5, z1 - 62, 0, 0.8);   // глисадата — панелите към подхода
  if (tw != null) for (const z of cz) put(g, 'tabela_pateka_zhalta_a_c', (tw + 4 + x - w / 2) / 2, z - 10, Math.PI);   // между рулежката и пистата, лицето към идващите от север
  return g;
}
// follow-me: пред кацналия самолет по рулежката (tt — мястото в цикъла на кацане, airport.js LAND: 34–52 s по рулежката на юг)
export function lnFollow(par) { const o = lnObj('follow_me'); if (o) par.add(o); return o; }
const _d = new THREE.Vector3();
export function lnFollowAt(o, plane, tt, wait) {   // wait = [x, z] — чака на рулежката до 34 s; после — 0,6 дължини + 14 м пред носа; след 54 s — скрит
  if (!o) return; o.visible = tt < 54;
  if (!o.visible) return;
  const ahead = (plane.userData.len || 26) * 0.6 + 14;
  if (tt < 34) { o.position.set(wait[0], 0, wait[1] + ahead); o.rotation.set(0, 0, 0); return; }
  _d.set(0, 0, 1).applyQuaternion(plane.quaternion); _d.y = 0; _d.normalize();
  o.position.set(plane.position.x + _d.x * ahead, 0, plane.position.z + _d.z * ahead); o.rotation.set(0, Math.atan2(_d.x, _d.z), 0);
}

// ===================================================================================================================================
// 🛬 nashi_pista (14.12, ?nashi_pista=1 — само с LN_ON; без флага — процедурните): облицовка на пистите, рулежките и перона с НАШИТЕ модули
// от pat_i_ulica/letishte (копие в assets/nashi/letishte_infra, blender/nash_letishte_nashi.sh pista) + светлините, подходната система,
// ILS локализаторът, радарът, оградата и КПП. Само за air-runways2 (по подразбиране). Процедурните ивици остават в сцената (скрити) —
// самолетите карат по същите линии (LAND/TAKE в airport.js не се пипат); тревата на полето и нощното сияние около светлините остават.
// Мащаб: нашата писта е 45 м, в играта 14 м → напречно ×0,311; по дължината — цял брой модули (праг 250 + TDZ 300 + n × 50 + праг/край),
// разпънати точно до краищата в играта (×0,26–0,32 — близо до напречния, маркировката остава четима). Рулежката 23 м → 8 м (×0,348).
// Плоските модули — ×0,3 по височина (короната и банкетите остават, без да стърчат). Всичко — InstancedMesh (един draw call на шаблон × материал);
// материалите с едно име са общи за всички модули (текстурите са еднакви — по веднъж в паметта на видеокартата).
export const NP_ON = LN_ON && new URLSearchParams(location.search).get('nashi_pista') !== '0';   // ТОП 14.12 (075714_q)
const SURF = /^(treva_let|asfalt_|boya_|guma_sledi|beton_plochi|nomer_stoyanka|maslo)/;   // плоските модули: настилка, банкети, трева, боя (без вградените лампи — те са отделни модели по-долу; без номерата 09/27 — в играта пистите са 36/18 с L/C/R)
const NPT = {
  prag_09: { f: 'pista_45_prag_09', keep: SURF }, prag_27: { f: 'pista_45_prag_27', keep: SURF }, tdz: { f: 'pista_45_tdz', keep: SURF }, p50: { f: 'pista_45_50', keep: SURF }, krai: { f: 'pista_45_krai', keep: SURF },
  t50: { f: 'pateka_23_50', keep: SURF }, zavoj: { f: 'pateka_23_zavoj_90', keep: SURF }, vrazka: { f: 'pateka_23_vrazka_90', keep: SURF }, izhod: { f: 'pateka_23_barz_izhod_30', keep: SURF },
  plocha: { f: 'peron_plocha_60', keep: SURF }, stoyanka: { f: 'peron_stoyanka_60', keep: SURF },
  l_kray: { f: 'svetlina_kray_pista', lamp: 1 }, l_vgr: { f: 'svetlina_kray_pista_vgradena', lamp: 1 }, l_sinya: { f: 'svetlina_pateka_sinya', lamp: 1 }, l_zelena: { f: 'svetlina_pateka_zelena_vgradena', lamp: 1 },
  podhod: { f: 'svetlini_podhod_300', drop: /^treva_let$/, lamp: 1 }, ils_lok: { f: 'ils_lokalizator', drop: /^treva_let$/, shadow: 1 },
  radar: { f: 'radar_letishte', noNode: /^antena/, shadow: 1 }, radar_ant: { f: 'radar_letishte', onlyNode: /^antena/, shadow: 1 },
  ograda: { f: 'ograda_letishte_10' }, kpp: { f: 'kpp_portal', shadow: 1 },
};
const NPL = {}, NPM = {}, NPC = new Map();   // NPL: шаблон → [{ geo, mat, lit }]; NPM — огледаните; NPC: име на материала → общият материал
let NPP = null, NPDONE = false;
function npParts(scene, c) {   // като bake(), но → части за InstancedMesh; c.keep/drop — по материал, c.noNode/onlyNode — по възел; c.lamp — дребните материали в един
  scene.updateMatrixWorld(true);
  const inv = new THREE.Matrix4().copy(scene.matrixWorld).invert(), groups = new Map(); let body = null;
  scene.traverse(m => {
    if (!m.isMesh || Array.isArray(m.material)) return;
    let no = false, only = false; for (let o = m; o && o !== scene; o = o.parent) { if (c.noNode && c.noNode.test(o.name)) no = true; if (c.onlyNode && c.onlyNode.test(o.name)) only = true; }
    if (no || (c.onlyNode && !only)) return;
    const nm = m.material.name || ''; if ((c.keep && !c.keep.test(nm)) || (c.drop && c.drop.test(nm))) return;
    let mat = NPC.get(nm); if (!mat) NPC.set(nm, mat = m.material);
    if (c.lamp && !/^svetl_/.test(nm)) mat = body ||= mat;   // лампа 0,5 м: корпус, болтове, чупливо съединение — един материал; лещата — отделно (свети нощем)
    (groups.get(mat) || groups.set(mat, []).get(mat)).push(m);
  });
  const out = [];
  for (const [mat, L] of groups) {
    const uv = !!(mat.map || mat.normalMap || mat.roughnessMap || mat.emissiveMap) && L.every(m => m.geometry.attributes.uv), col = !!mat.vertexColors;
    const geo = mergeGeometries(L.map(m => flatGeo(m.geometry, new THREE.Matrix4().multiplyMatrices(inv, m.matrixWorld), uv, col)), false); if (!geo) continue;
    const e = mat.emissive ? mat.emissive.r + mat.emissive.g + mat.emissive.b : 0;
    if (e > 0.02 && !NIGHT.has(mat)) NIGHT.set(mat, [Math.max(1, mat.emissiveIntensity), 0]);
    out.push({ geo, mat, lit: e > 0.02 });
  }
  return out;
}
function mirGeo(src) { const g = src.clone(); g.scale(-1, 1, 1); const ix = g.index.array; for (let i = 0; i + 2 < ix.length; i += 3) { const t = ix[i + 1]; ix[i + 1] = ix[i + 2]; ix[i + 2] = t; } g.index.needsUpdate = true; return g; }
export function lnPistaLoad() {
  if (NPP || !NP_ON || !LOAD) return NPP; const F = {}, get = f => F[f] ||= LOAD(BASE + 'letishte_infra/' + f + '.glb');
  return NPP = Promise.all(Object.entries(NPT).map(([k, c]) => get(c.f).then(gl => { NPL[k] = npParts(gl.scene, c); }).catch(e => console.warn('nashi_pista', k, e)))).then(() => { NPDONE = true; });
}
export const lnPistaReady = () => NPP;
const NY = { rw: 0.09, tw: 0.07, x: 0.06, ap: 0.075, plate: 0.19 }, SY = 0.3;   // височините на облицовката (над процедурната: асфалт 0,04, боя 0,06, перон 0,03)
// P: { R, T — осите на пистите/рулежките (rwLayout), z0, z1 — краищата, hw — полуширина на пистата, mainX, twX — главните, cz — напречните рулежки,
//      xl — най-източната ос, xe — краят на полето, apron: { xa — ръбът към рулежката, xb — към терминала, za, zb, stands: [[z, ширина]] }, apron2: [x0, x1, z0, z1] | null }
// → { g, calls — draw calls, inst — инстанции, plate(x, z) → новото z на номера на пистата } или null (модулите още не са заредени)
export function lnPista(par, P) {
  if (!NPDONE) return null;
  if (par.userData.np) par.userData.np.traverse(o => { if (o.isInstancedMesh) o.dispose(); });   // предишното ниво (lvG.clear() не освобождава буферите)
  const g = new THREE.Group(); g.name = 'nashi-pista'; par.add(g); par.userData.np = g;
  const B = new Map(), Q = new THREE.Quaternion(), UP = new THREE.Vector3(0, 1, 0), V = new THREE.Vector3(), S = new THREE.Vector3();
  const add = (k, x, y, z, ry = 0, sx = 1, sy = 1, sz = 1) => { if (!NPL[k] || !NPL[k].length) return; let key = k; if (sx < 0) { key += '~m'; sx = -sx; }
    const m = new THREE.Matrix4().compose(V.set(x, y, z), Q.setFromAxisAngle(UP, ry), S.set(sx, sy, sz)); (B.get(key) || B.set(key, []).get(key)).push(m); };
  const hw = P.hw, sR = 2 * hw / 45, sT = 8 / 23, rw = [];
  // ---- пистите: от южния край (подходът е от юг, кацането — на север, т.е. по −z = посоката на модулите) — праг, TDZ, n × 50, праг отсреща (главната) / край с джоб (другите)
  for (const x of P.R) {
    const main = x === P.mainX, L = P.z1 - P.z0, base = main ? 800 : 610, k = Math.max(0, Math.round((L / sR - base) / 50)), sz = L / (base + 50 * k);
    let z = P.z1; const step = (n, len) => { add(n, x, NY.rw, z, 0, sR, SY, sz); z -= len * sz; };
    step('prag_09', 250); step('tdz', 300); for (let i = 0; i < k; i++) step('p50', 50);
    if (main) add('prag_27', x, NY.rw, P.z0, Math.PI, sR, SY, sz); else add('krai', x, NY.rw, z, 0, sR, SY, sz);
    rw.push({ x, sz, main });
    for (let zz = P.z0; zz <= P.z1 + 0.1; zz += 10) for (const sd of [-1, 1]) add('l_kray', x + sd * (hw + 0.5), NY.rw - 0.015, zz);   // издигнатите крайни (както процедурните — през 10 м)
    for (let zz = P.z0 + 7.5; zz < P.z1; zz += 15) add('l_vgr', x, NY.rw + 0.27 * SY, zz);   // вградените осови (върху короната)
  }
  // ---- рулежките: прави модули по z; главната завършва със завои към пистата (север — огледан = надясно, юг — наляво), по средата — Т-връзка
  const Rz = 45 * sT, cz = P.cz;
  const straight = (x0, z0, x1, z1, y) => { const dx = x1 - x0, dz = z1 - z0, L = Math.hypot(dx, dz); if (L < 1) return; const n = Math.max(1, Math.round(L / (50 * sT))), s = L / (50 * n), ry = Math.atan2(-dx, -dz);
    for (let i = 0; i < n; i++) add('t50', x0 + dx * i / n, y, z0 + dz * i / n, ry, sT, SY, s); };
  for (const x of P.T) {
    const main = x === P.twX, za = main ? cz[0] + Rz : P.z0 + 5, zb = main ? cz[2] - Rz : P.z1 - 5;
    straight(x, zb, x, za, NY.tw);
    for (let zz = P.z0 + 5; zz <= P.z1 - 5; zz += 15) for (const sd of [-1, 1]) add('l_sinya', x + sd * 4.4, NY.tw - 0.015, zz);   // сините странични — както процедурните
    for (let zz = za; zz <= zb; zz += 7.5) add('l_zelena', x, NY.tw + 0.14 * SY, zz);   // зелените осови
  }
  if (P.T.includes(P.twX)) { const x = P.twX;
    add('zavoj', x, NY.tw, cz[0] + Rz, 0, -sT, SY, sT); add('zavoj', x, NY.tw, cz[2] - Rz, Math.PI, sT, SY, sT);   // краищата на главната рулежка → към пистата (кацналият излиза по северния, излитащият влиза по южния)
    add('vrazka', x, NY.tw, cz[1], -Math.PI / 2, sT, SY, (P.mainX - x) / 130);   // Т-връзката по средата: точката „pista“ (130 м) — на оста на главната писта
  }
  if (P.xl > P.mainX + 1) for (const c of cz) straight(P.mainX, c, P.xl, c, NY.x);   // напречните — под пистите и рулежките на изток
  P.R.forEach((x, i) => { if (P.R.length === 4 && i === 1) return;   // бързите изходи — както процедурните (вътрешната от близката двойка — без)
    const tx = P.T.reduce((a, t) => Math.abs(t - x) < Math.abs(a - x) ? t : a, P.T[0]), dx = tx - x, s = Math.abs(dx) / 103.686;   // B на модела — (103,7; 327) м
    for (const zs of [44, -22]) add('izhod', x, NY.tw, zs, 0, dx < 0 ? -s : s, SY, s); });
  // ---- перонът: стоянка на всеки ръкав (входът — откъм рулежката, носът — към терминала), между тях — празни плочи
  const A = P.apron;
  if (A) { const D = A.xa - A.xb, sd = D / 60, iv = A.stands.map(([z, w]) => [z - w / 2, z + w / 2]).sort((a, b) => a[0] - b[0]);
    for (const [z, w] of A.stands) add('stoyanka', A.xa, NY.ap, z, Math.PI / 2, w / 60, SY, sd);
    const fill = (a, b) => { if (b - a < 0.5) return; const n = Math.ceil((b - a) / D), w = (b - a) / n; for (let i = 0; i < n; i++) add('plocha', A.xa, NY.ap, a + w * (i + 0.5), Math.PI / 2, w / 60, SY, sd); };
    let z = A.za; for (const [a, b] of iv) { fill(z, Math.min(a, A.zb)); z = Math.max(z, b); } fill(z, A.zb); }
  if (P.apron2) { const [x0, x1, z0, z1] = P.apron2, nc = Math.max(1, Math.round((x1 - x0) / 28)), d = (x1 - x0) / nc, nr = Math.max(1, Math.ceil((z1 - z0) / 28)), w = (z1 - z0) / nr;   // отделният перон на мега хъба — само плочи
    for (let c = 0; c < nc; c++) for (let r = 0; r < nr; r++) add('plocha', x1 - c * d, NY.ap, z0 + w * (r + 0.5), Math.PI / 2, w / 60, SY, d / 60); }
  // ---- полето: подходната система (на юг от прага на главната), ILS локализаторът (на север, след края), радарът и КПП (северозападно, до кулата), оградата
  add('podhod', P.mainX, 0.02, P.z1, 0, 0.3, 0.45, 0.3);   // 310 м → 93 м (процедурните „бягащи“ стробове стигат до +82 м)
  add('ils_lok', P.mainX, 0, P.z0 - 14, 0, 0.35, 0.35, 0.35);   // антените — към пистата (+z)
  const RX = 16, RZ = P.z0 - 8; add('radar', RX, 0, RZ, 0, 0.6, 0.6, 0.6);   // далеч от крилата (излитащите — по x = 46 ± 23, рулежката — до z0 + 14)
  add('kpp', 4, 0, P.z0 - 13, 0, 0.8, 0.8, 0.8);   // служебният вход: пътят по z през северната ограда (z0 − 18)
  const xE = P.xe - 1, zS = P.z1 + 18, zN = P.z0 - 18, gaps = P.R.map(x => [x - hw - 3, x + hw + 3]);   // пролуки срещу всяка писта (ниско летящите на подход/излитане)
  const fence = (x0, z0, x1, z1) => { const dx = x1 - x0, dz = z1 - z0, L = Math.hypot(dx, dz); if (L < 2) return; const n = Math.max(1, Math.round(L / 8)), s = L / (10 * n), ry = Math.atan2(-dx, -dz);
    for (let i = 0; i < n; i++) add('ograda', x0 + dx * i / n, 0, z0 + dz * i / n, ry, 0.8, 0.8, s); };   // бодливата тел (+x на модела) — навън
  const spans = (a, b) => { const out = []; let x = a; for (const [g0, g1] of gaps.slice().sort((p, q) => p[0] - q[0])) { if (g1 <= x || g0 >= b) continue; if (g0 > x) out.push([x, g0]); x = Math.max(x, g1); } if (x < b) out.push([x, b]); return out; };
  fence(xE, zS, xE, zN);   // изток: на север
  for (const [a, b] of spans(7.5, xE)) fence(b, zN, a, zN);   // север: на запад (до КПП)
  for (const [a, b] of spans(30, xE)) fence(a, zS, b, zS);   // юг: на изток (от рулежката — на запад са хангарите и отделният перон)
  // ---- InstancedMesh: един на шаблон × материал
  let calls = 0, inst = 0;
  for (const [key, Ms] of B) {
    const mir = key.endsWith('~m'), k = mir ? key.slice(0, -2) : key, parts = mir ? (NPM[k] ||= NPL[k].map(p => ({ ...p, geo: mirGeo(p.geo) }))) : NPL[k];
    for (const p of parts) { const im = new THREE.InstancedMesh(p.geo, p.mat, Ms.length); Ms.forEach((m, i) => im.setMatrixAt(i, m)); im.instanceMatrix.needsUpdate = true; im.computeBoundingSphere();
      im.receiveShadow = !p.lit; im.castShadow = !!NPT[k].shadow && !p.lit; im.name = 'np_' + k; g.add(im); calls++; }
    inst += Ms.length;
  }
  if (NPL.radar_ant && NPL.radar_ant.length) {   // антената на радара се върти (единична — обикновен обект)
    const ant = new THREE.Group(); ant.position.set(RX, 0, RZ); ant.scale.setScalar(0.6); g.add(ant);
    for (const p of NPL.radar_ant) { const o = new THREE.Mesh(p.geo, p.mat); o.castShadow = true; ant.add(o); calls++; }
    ant.children[0].onBeforeRender = () => { ant.rotation.y = performance.now() / 1000 * 0.9; };
  }
  const plate = (x, z) => { const r = rw.find(q => Math.abs(q.x - x) < 1); if (!r) return null; const zp = Math.max(16, 80 * r.sz + 6.5);   // номерът — след „пианото“ (50 + 30 м от края)
    return z > (P.z0 + P.z1) / 2 ? P.z1 - zp : r.main ? P.z0 + zp : null; };
  return { g, calls, inst, plate };
}
// скрива процедурните ивици/лампи на пистите (objs — каквото runways2 е сложил в lvG): остават keep(o) (тревата), нощното сияние (адитивно) и номерата (вдигнати над нашата настилка, след „пианото“)
export function lnPistaHide(objs, keep, np) {
  let n = 0;
  for (const o of objs) {
    if (!o.isMesh || keep(o) || (o.material && o.material.blending === THREE.AdditiveBlending)) continue;
    const gp = o.geometry.parameters; if (gp && gp.width === 7 && gp.height === 10.5) { o.position.y = NY.plate; const z = np.plate(o.position.x, o.position.z); if (z != null) o.position.z = z; continue; }
    if (o.visible) { o.visible = false; n++; }
  }
  return n;
}
