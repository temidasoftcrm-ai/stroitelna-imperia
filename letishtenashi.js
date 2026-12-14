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
  a320: 'tesen_dvumotoren',   // тесен двумоторен (клас A320/737), TEMIDA AIR, LZ-TMA — 13.12
  regional: null,             // чака: регионален (турбовитлов / малък реактивен)
  wide: null,                 // чака: широкофюзелажен двумоторен
  cargo: null,                // чака: товарен четиримоторен
};
const TEH = ['pozharna_letishte', 'cisterna_gorivo', 'ketaring_kamion', 'avtobus_peron', 'follow_me', 'lentov_tovarach', 'vlekach_bagazh', 'bagazhna_kolichka', 'bagazhna_kolichka_pokrita'];
const INFRA = ['vetropokazatel', 'papi_4', 'ils_glisada', 'tabela_pateka_zhalta_a_c'];
const TPL = {}, NIGHT = new Map();   // NIGHT: емисивен материал → [сила, дневна част]
const NAV_RE = /^sv_(nav|strob|beacon)/;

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
function bake(scene) {
  scene.updateMatrixWorld(true);
  const inv = new THREE.Matrix4().copy(scene.matrixWorld).invert(), M = new THREE.Matrix4(), groups = new Map();
  scene.traverse(m => { if (!m.isMesh || Array.isArray(m.material)) return; (groups.get(m.material) || groups.set(m.material, []).get(m.material)).push(m); });
  const out = new THREE.Group();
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
  return out;
}
function tpl(url, url1, d1) {   // шаблон: слят LOD0 (+ LOD1 от d1 м)
  return Promise.all([LOAD(url), url1 ? LOAD(url1).catch(() => null) : null]).then(([a, b]) => {
    const l0 = bake(a.scene); if (!b) { l0.userData.nashiLet = 1; return l0; }
    const lod = new THREE.LOD(); lod.addLevel(l0, 0); lod.addLevel(bake(b.scene), d1); const r = new THREE.Group(); r.add(lod); r.userData.nashiLet = 1; return r;
  });
}
let LOAD = null, P = null;
// load(url) → Promise<gltf> (зареждачът на играта, с meshopt). Веднъж; грешка в един модел не спира другите (той остава стар).
export function lnLoad(load) {
  if (P) return P; LOAD = load;
  const job = (k, p) => p.then(s => { TPL[k] = s; }).catch(e => console.warn('nashi_letishte', k, e));
  return P = Promise.all([
    ...Object.entries(PLANE_ZA).filter(([, n]) => n).map(([k, n]) => job('plane:' + k, tpl(BASE + 'samoleti_civilni/' + n + '.glb', BASE + 'samoleti_civilni/' + n + '_lod1.glb', 170))),
    ...TEH.map(n => job(n, tpl(BASE + 'letishte_tehnika/' + n + '.glb'))),
    ...INFRA.map(n => job(n, tpl(BASE + 'letishte_infra/' + n + '.glb'))),
  ]);
}
export const lnPlaneTpl = kind => TPL['plane:' + kind] || null;   // шаблонът (в метри, нос +z) — airport.js го нормира (normPlane) като стария
export const lnNav = o => { const L = []; o.traverse(m => { if (m.isMesh && m.userData.nav) L.push(m); }); return L; };
export const lnObj = n => TPL[n] ? TPL[n].clone(true) : null;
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
