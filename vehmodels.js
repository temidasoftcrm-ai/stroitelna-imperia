// vehmodels.js — истински 3D модели на строителна техника и коли за трафика (Sketchfab, CC-BY;
// авторите са в CREDITS.txt и „📜 Автори“). Регистрират се в A като { scene } и се ползват през model(име, мащаб).
//   строителна техника — нормализирана до дължина 1 (по z, предницата към +z, колелата на y = 0):
//     sf-roller (валяк), sf-backhoe (трактор-багер), sf-grader (грейдер), sf-dump (самосвал), sf-excavator (багер), sf-mcrane (автокран)
//   коли — от „Free Low Poly Vehicles Pack“ (RgsDev): sf-car-<Име>, в мащаба на града (лек автомобил ≈ CAR_LEN)
import * as THREE from 'three';
import { hubWheels } from './wheelspin.js';   // одитът №11: колелата — в главината
import { canvasTex } from './texdata.js';   // fac-data (T1): статичните платна → собствени данни (не се губят)
import { feature } from './lab/feature.js';
import { NF_MATS } from './nightfloors.js';
import { Sound } from './sound.js';
import { loadVans } from './vanlogo.js';   // бусовете (вместо УАЗ): sf-car-Van — 4 варианта; бригадата — с логото   // сирените на спешните коли (Лабораторията → sirens)   // нощем daynight.js вдига emissiveIntensity — фаровете на ТИР-овете
import { bake } from './tehnikanashi.js';
import { k2Ours } from './kam2nashi.js';   // 🚚 nashi_kam2 (ТОП 14.12, по подразбиране; ?nashi_kam2=0): фургонът box-truck → нашият furgon_kurier26 (game.js load подменя файла)
import { TIR_ON, loadNashiTir, loadNashiKamioni } from './tirnashi.js';   // 🚛 nashi_tir: нашите ТИР-ове вместо Scania R / Volvo (sf-trk-*, sf-semi-*)
import { NI_ON, NI_AMB, NI_FIRE, NI_CAR, NI_AMB_REG, NI_FIRE_REG, niLoadCar, niUse } from './nashiind.js';
import { PN_REAL, PN_CV, pnCarPrep } from './prevozninashi.js';   // 🚕 nashi_taksi (14.12, по подразбиране; ?nashi_taksi=0 — старите): таксито taksi_city_cab, пикапът chukar22
import { NS2_ON, NS2_SCHOOL, ns2SchoolSign, ns2SchoolLamps, ns2SignMat } from './sluzh2nashi.js';   // 🚌 nashi_sluzh2 (ТОП 14.12, по подразбиране; ?nashi_sluzh2=0 — старият): училищният микробус — uchilishten_mikrobus25
import { NP_ON, NP_CAR, NP_REG, npLoad, npUse } from './policianashi.js';   // 🚓 nashi_policia (ТОП 14.12, по подразбиране; ?nashi_policia=0 — старите): strazh22 / dozor22 / patrul22   // 🚑🚒 nashi_ind (?nashi_ind=1): линейките и пожарните — нашите (lineika23, puls24, pozharna24, pozharna_letishte)
   // 🚒 tehnika_nashi: сливането на нашата пожарна (функция — без проблем с кръговия import)

// истинският мащаб (Лабораторията → real-scale): дължините на колите по истинските им размери (lab/vehicles.html), влекачът с ремаркето — 16,5 м
const RS = feature('real-scale'), HITCH = RS ? 3.1 : 1.2;   // м — колко се застъпват влекачът и полуремаркето
const CAR_LEN = 4.5;   // дължината на седана в света на играта (другите коли са в същия мащаб); 1 единица ≈ 1 м (хората са ~1,9), всички коли — в истинските си метри
const GEAR = {
  roller: { f: 'roller', yaw: 0 }, backhoe: { f: 'backhoe2', yaw: 0 },   /* JCB 3CX (chimeracreations, CC BY) — замества стария (55) */ dump: { f: 'dump', yaw: 0 },
  grader: { f: 'grader', yaw: -Math.PI / 2 },   // ножът и предните колела са към +x
  excavator: { f: 'excavator', yaw: feature('gear-exc') ? 0 : Math.PI / 2 },   // старият: стрелата е към −x → завърта се напред; новият (Лабораторията) вече гледа напред
  mcrane: { f: 'mcrane', yaw: 0 },
};
export const CAR_NAMES = ['Sedan', 'Hatchback', 'SUV', 'Pickup', 'Van', 'Taxi', 'Muscle', 'Muscle_2', 'Sports', 'Roadster', 'Limousine', 'Truck', 'Truck_with_trailer', 'Bus', 'Ambulance', 'Firetruck', 'Police_Sedan', 'Police_SUV', 'Police_Muscle', 'Police_Sports'];

// обект → група с център в началото, колела на y = 0; k — мащаб (null: дължина 1 по z)
function wrap(obj, yaw = 0, k = null) {
  const g = new THREE.Group(), inner = new THREE.Group(); inner.add(obj); inner.rotation.y = yaw; g.add(inner);
  g.updateMatrixWorld(true);
  let bb = new THREE.Box3().setFromObject(g), s = bb.getSize(new THREE.Vector3());
  inner.scale.setScalar(k ?? 1 / s.z); g.updateMatrixWorld(true);
  bb = new THREE.Box3().setFromObject(g); const c = bb.getCenter(new THREE.Vector3());
  inner.position.set(-c.x, -bb.min.y, -c.z);
  return g;
}

// load(url) → Promise<gltf>; A — речникът с модели на играта. Връща Promise (липсващ файл не спира играта).
export function loadVehModels(load, A, base = 'assets/heavy/gear/') {
  const jobs = Object.entries(GEAR).map(([k, c]) => load(base + c.f + '.glb').then(g => { realLamps(g.scene); A['sf-' + k] = { scene: wrap(g.scene, c.yaw) }; })   /* car-lights2: светлините на техниката (грейдерът — работните отзад, без лъч) */.catch(e => console.warn('vehmodels', k, e)));
  if (feature('cars-more')) jobs.push(loadMoreCars(load, A));
  if (feature('school-bus')) jobs.push(loadSchoolBuses(load, A));   // school-bus (55, №7): училищните автобуси
  if (feature('buses-more')) jobs.push(loadMoreBuses(load, A));   // buses-more (55, №15): градските автобуси по региони   // cars-more (55): още 18 градски коли по региони
  jobs.push(Promise.resolve().then(() => feature('cars-real') && loadRealCars(load, A)).then(() => loadVans(load, A, M_PER)).then(() => { for (const k in A) if (/^sf-van-/.test(k)) realLamps(A[k].scene); }).then(() => feature('trucks-real') && loadRealTrucks(load, A)).then(() => loadPoliceCars(load, A)));
  return Promise.all(jobs);
}

// реалистичните коли (Sketchfab, CC-BY; assets/heavy/cars, нормализирани: дължина 1 по z, предницата към +z, текстури 512 px).
// Заместват част от „Free Low Poly Vehicles Pack“ под същите имена; дължината — истинската в метри × мащаба на града.
const REAL_CARS = {   // име: [файл, дължина в м]
  Sedan: ['car-polo', RS ? 4.05 : 4.4], Hatchback: ['car-p206', 3.8], SUV: ['car-renegade', 4.25], Pickup: ['car-hilux', 5.3], Taxi: ['car-taxi', 4.9],
Muscle: ['car-accord', RS ? 4.9 : 4.7], Muscle_2: ['car-corolla', RS ? 4.63 : 4.2], Police_Sedan: ['pol-belasco', 5.4], Bus: ['bus-citaro', 12], Limousine: ['car-limo', 7.6], Police_SUV: ['car-polsuv', RS ? 6.0 : 4.9], Truck: ['car-truck', 6.5],
};
const M_PER = CAR_LEN / 4.5;   // седанът от пакета (≈4,5 м) е CAR_LEN в света на играта
// cars-more (55): още градски коли (Sketchfab, CC-BY; нормализирани в Blender — предница +z, колела на 0, истинска дължина в м).
// регионите — тегла: bg България, eu Европа, ru Русия и бившият СССР (изтокът), am Северна Америка, xx останалият свят
export const CAR_POOL = {
  golf2: [3.99, { bg: 3, eu: 3, ru: 1 }], clio2: [3.81, { bg: 2, eu: 3 }], corsab: [3.73, { bg: 3, eu: 3, ru: 1 }], octavia: [4.69, { bg: 3, eu: 3, ru: 2, xx: 1 }],
  felicia: [3.86, { bg: 2, eu: 2, ru: 1 }], logan: [4.36, { bg: 3, eu: 2, ru: 3, xx: 2 }], duster: [4.34, { bg: 3, eu: 2, ru: 3, xx: 2 }], tesla3: [4.69, { eu: 1, am: 3, xx: 1 }],
  wagon: [5.0, { am: 2 }], sienna: [5.08, { am: 3, xx: 1 }], wrangler: [4.22, { am: 3, xx: 1 }], f150: [5.89, { am: 4 }], kenworth: [8.5, { am: 1 }],
  lada2107: [4.13, { bg: 1, ru: 4 }], vaz2104: [4.12, { bg: 1, ru: 3 }], niva: [3.74, { bg: 1, ru: 3 }], moskvich: [4.35, { ru: 2 }], uaz: [4.03, { ru: 2 }],
};
// v3.2.1 (бели коли нощем): GLB с KHR_materials_unlit (Jeep Renegade — sf-car-SUV, ВАЗ-ът на КАТ) идва като MeshBasicMaterial — без светлина:
// нощем бялата каросерия свети с пълна яркост (бял силует на паркинга и по пътя). Колите — винаги с нормален (осветен) материал.
export function litMats(root) {
  root.traverse(o => { if (!o.isMesh) return; const one = m => !m || !m.isMeshBasicMaterial ? m : Object.assign(new THREE.MeshStandardMaterial({ name: m.name, map: m.map, color: m.color, transparent: m.transparent, opacity: m.opacity, alphaTest: m.alphaTest, side: m.side, vertexColors: m.vertexColors, roughness: 0.55, metalness: 0.1 }), { userData: { ...m.userData, wasUnlit: true } });
    o.material = Array.isArray(o.material) ? o.material.map(one) : one(o.material); });
  return root;
}
// 🚌 avtobusi_nashi (13.12, ТОП ★ — по подразбиране; ?avtobusi_nashi=0 — старите): НАШИТЕ автобуси от Темида библиотеката (~/3D_biblioteka/nashi/prevozni/avtobusi, ТОП)
// вместо свалените (Sketchfab CC-BY / Meshy). Копията — assets/nashi/avtobusi/<име>.glb (= _web, meshopt). В метри, нос към +Z, земя y = 0 → wrap(…, M_PER).
// Светлините: lampa_far → lamp_head_C, lampa_stop → lamp_tail_C, lampa_migach_L/R → lamp_ind_L/R (realLamps). Съчлененият — цял (без двете секции на artic-bend).
export const AB_ON = new URLSearchParams(location.search).get('avtobusi_nashi') !== '0';   // ТОП ★ 13.12 (Дъската) — по подразбиране; ?avtobusi_nashi=0 — старите
export const AB_DIR = 'assets/nashi/avtobusi/';
const AB_MAP = { Bus: 'niskopodov_12', artic: 'sachlenen_18', roaz: 'malak_80', trolley: 'troleibus_80', xd40: 'us_gradski_80', liaz: 'niskopodov_12', town: 'elektrobus_12', school: 'school65' };
export const AB_COACH = { a: 'lukozen_mezhdugr', b: 'dvuetazhen_turist' };   // hw-coach (game.js)
// колелата wheel_* — в Float32 (_web файловете са с KHR_mesh_quantization: Int16 normalized; hubWheels() мести геометрията → three реже до [-1, 1] и колелото „отлита“)
function abF32(o) { const g = o.geometry; if (!g || g.userData.f32) return; for (const [n, at] of Object.entries(g.attributes)) { if (at.array instanceof Float32Array && !at.normalized && !at.isInterleavedBufferAttribute) continue;
  const f = new Float32Array(at.count * at.itemSize); for (let i = 0; i < at.count; i++) for (let c = 0; c < at.itemSize; c++) f[i * at.itemSize + c] = c === 0 ? at.getX(i) : c === 1 ? at.getY(i) : c === 2 ? at.getZ(i) : at.getW(i); g.setAttribute(n, new THREE.BufferAttribute(f, at.itemSize)); } g.userData.f32 = 1; }
export function abLamps(sc) { sc.traverse(o => { if (o.isMesh && /^wheel_/.test(o.name)) abF32(o); if (/^lampa_far/.test(o.name)) o.name = 'lamp_head_C'; else if (/^lampa_stop/.test(o.name)) o.name = 'lamp_tail_C'; else if (/^lampa_migach_([LR])/.test(o.name)) o.name = 'lamp_ind_' + o.name.slice(-1);
  else if (/^lampa_(gabarit|zaden_hod)/.test(o.name) && o.isMesh) for (const m of [].concat(o.material)) if (m && m.emissive) m.emissiveIntensity = 0; }); return sc; }   // габаритите/заден ход — денем не светят
function loadMoreCars(load, A) {
  return Promise.all(Object.entries(CAR_POOL).map(([k, [len]]) => load(PN_CV[k] || 'assets/heavy/cars/cv-' + k + '.glb').then(g => {
    if (PN_CV[k]) pnCarPrep(g.scene);   /* 🚗 nashi_koli2: миниванът / влекачът — наши, слети */ litMats(g.scene); g.scene.traverse(o => { if (o.isMesh) { o.castShadow = false; if (o.material && o.material.metalness > 0.5) o.material.metalness = 0.3; } });
    const sc = wrap(g.scene, 0, M_PER); addCarLights(sc, null); A['sf-cv-' + k] = { scene: sc };   /* файловете вече са в метри (len — за таблицата) */
    if (g.varList) { const vs = g.varList.map(v => { litMats(v); v.traverse(o => { if (o.isMesh) o.castShadow = false; }); const w = wrap(v, 0, M_PER); addCarLights(w, null); return w; }); A['sf-cv-' + k].variants = [sc, ...vs]; }   /* 🚗 nashi-sedani: 5-те наши седана — редуват се (model) */
    if (g.stil80) { litMats(g.stil80); g.stil80.traverse(o => { if (o.isMesh) o.castShadow = false; }); const s8 = wrap(g.stil80, 0, M_PER); addCarLights(s8, null); A['sf-cv-' + k].variants = [sc, s8, sc, sc, s8, sc, sc, sc, s8, sc]; }   /* 🚗 nashi-koli v17: смес — 3 от 10 в стил 80-те, 7 модерни (model() ги редува) */
  }).catch(e => console.warn('cars-more', k, e))));
}
// buses-more (55, №15): градски автобуси (Sketchfab, CC-BY; нормализирани в Blender като cars-more) — дължина в м и тегла по регион;
// Mercedes Citaro (sf-car-Bus) остава за Европа
export const BUS_POOL = {
  artic: [18.1, { eu: 2, bg: 1, xx: 2 }], roaz: [12.0, { bg: 2, ru: 3, eu: 1 }], trolley: [12.0, { bg: 2, ru: 3 }], xd40: [12.2, { am: 4 }],
};
// buses-more2 (f6): още два от галерията с неизползваните модели (Sketchfab, CC-BY) — ЛиАЗ-5292 (бяло-зелен, московски) предимно в Русия,
// Украйна, Беларус… и малко в България; „Generic Town Bus“ (бял, червен покрив, жълто-червени ленти) — още един вариант навсякъде другаде
if (feature('buses-more2')) Object.assign(BUS_POOL, { liaz: [12.0, { ru: 4, bg: 1 }], town: [12.0, { eu: 1, bg: 1, xx: 2, am: 1 }] });
function loadMoreBuses(load, A) {
  return Promise.all(Object.keys(BUS_POOL).map(k => load(AB_ON && AB_MAP[k] ? AB_DIR + AB_MAP[k] + '.glb' : 'assets/heavy/cars/bus-' + k + '.glb').then(g => {
    g.scene.traverse(o => { if (o.isMesh) { o.castShadow = false; if (o.material && o.material.metalness > 0.5) o.material.metalness = 0.3; } }); if (AB_ON && AB_MAP[k]) abLamps(g.scene);
    const sc = wrap(g.scene, 0, M_PER); addCarLights(sc, [0.38, 0.25]); A['sf-bus-' + k] = { scene: sc };
  }).catch(e => console.warn('buses-more', k, e))).concat(AB_ON ? [articNashi(load, A)] : []).concat((AB_ON ? [] : ['f', 'r']).map(h => load('assets/heavy/cars/bus-artic-' + h + '.glb').then(g => {   // bus-artic2 (55, №4): двете секции на съчленения
    g.scene.traverse(o => { if (o.isMesh) { o.castShadow = false; if (o.material && o.material.metalness > 0.5) o.material.metalness = 0.3; } });
    articSec(g.scene, h, A); }).catch(e => console.warn('bus-artic2', h, e)))));
}
// секция на съчленения: wrap (метри × M_PER), светлините; предната — без стоповете при хармониката, задната — без фаровете/лъча
function articSec(scene, h, A) {
    const sc = wrap(scene, 0, M_PER); addCarLights(sc); const cut = []; sc.traverse(o => { const l = o.userData.lampReal ? null : o.userData.lamp, z = o.position.z; if (h === 'f' ? l === 'rear' || (l === 'blink' && z < 0) : l === 'front' || (l === 'blink' && z > 0) || (!l && o.isMesh && o.geometry?.type === 'PlaneGeometry' && z > 0)) cut.push(o); });
    cut.forEach(o => o.removeFromParent()); A['sf-bus-artic-' + h] = { scene: sc };   /* без стоповете при хармониката (предната) и без фаровете/лъча (задната) */
}
// 🚌 avtobusi_nashi — пречупването (13.12, потребителят: „да се пречупва автобус“): нашият sachlenen_18 има възел zglob (ставата, z = −0,85 м) —
// под него е задната секция (karoseria_b, sekcia_b, wheel_R*, стопове). Предната = моделът без zglob (с хармониката), задната = поддървото на zglob.
// ARTIC (метри) се смята от кутиите: f/r — дължините, pf/pr — шарнирът спрямо центъра на всяка секция (като на стария Volvo).
// мешовете на F (освен хармониката) — по z на ставата: триъгълник с център < hz → в R (светът е общ: и двете са в координатите на модела)
function abCutZ(F, R, hz) {
  F.updateMatrixWorld(true); const todo = []; F.traverse(m => { if (m.isMesh && !/^garmonika/.test(m.name)) todo.push(m); });
  for (const m of todo) { abF32(m); const g0 = (m.geometry.index ? m.geometry.toNonIndexed() : m.geometry.clone()).applyMatrix4(m.matrixWorld), P = g0.attributes.position, n = P.count / 3, back = [];
    for (let t = 0; t < n; t++) if ((P.getZ(t * 3) + P.getZ(t * 3 + 1) + P.getZ(t * 3 + 2)) / 3 < hz) back.push(t); if (!back.length) continue;
    const bs = new Set(back), part = keep => { const tris = []; for (let t = 0; t < n; t++) if (bs.has(t) !== keep) tris.push(t); const out = new THREE.BufferGeometry();
      for (const [nm, at] of Object.entries(g0.attributes)) { const k = at.itemSize, arr = new Float32Array(tris.length * 3 * k); tris.forEach((t, i) => { for (let v = 0; v < 3; v++) for (let c = 0; c < k; c++) arr[(i * 3 + v) * k + c] = at.array[(t * 3 + v) * k + c]; }); out.setAttribute(nm, new THREE.BufferAttribute(arr, k)); }
      return tris.length ? out : null; };
    const gf = part(true), gb = part(false), mk = g => { const q = new THREE.Mesh(g, m.material); q.name = m.name; q.castShadow = m.castShadow; return q; };
    if (gb) R.add(mk(gb)); if (gf) F.add(mk(gf)); m.removeFromParent(); }
}
function articNashi(load, A) {
  return load(AB_DIR + AB_MAP.artic + '.glb').then(g => {
    const root = g.scene; root.traverse(o => { if (o.isMesh) { o.castShadow = false; if (o.material && o.material.metalness > 0.5) o.material.metalness = 0.3; } }); abLamps(root); root.updateMatrixWorld(true);
    const z0 = root.getObjectByName('zglob'); if (!z0) return;
    const hz = new THREE.Vector3().setFromMatrixPosition(z0.matrixWorld).z;
    const F = root.clone(true); F.getObjectByName('zglob').removeFromParent();
    const R = new THREE.Group(), zr = root.clone(true).getObjectByName('zglob'); zr.removeFromParent(); zr.position.copy(new THREE.Vector3().setFromMatrixPosition(z0.matrixWorld)); R.add(zr); R.updateMatrixWorld(true); for (const c of [...zr.children]) R.attach(c); zr.removeFromParent();   /* плоско (колелата wheel_R* — преки деца, като в предната) */
    abCutZ(F, R, hz);   /* общите мешове (detajli — огледала, калници за двете половини) — триъгълниците зад ставата → задната секция */
    const bF = new THREE.Box3().setFromObject(F), bR = (R.updateMatrixWorld(true), new THREE.Box3().setFromObject(R));
    Object.assign(ARTIC, { f: bF.max.z - bF.min.z, r: bR.max.z - bR.min.z, pf: hz - (bF.min.z + bF.max.z) / 2, pr: hz - (bR.min.z + bR.max.z) / 2, len: Math.max(bF.max.z, bR.max.z) - Math.min(bF.min.z, bR.min.z) });
    articSec(F, 'f', A); articSec(R, 'r', A);
  }).catch(e => console.warn('avtobusi_nashi artic', e));
}
// bus-artic2 (55, №4): съчлененият Volvo на 2 секции (Blender: срязан в средата на хармониката, всяка половина стига 0,4 м отвъд шарнира — застъпват се).
// A['sf-bus-artic-f'] / A['sf-bus-artic-r'] — центрирани като другите (wrap: център по x/z, основа y=0, +z напред); в метри × M_PER.
// Шарнирът: в предната — на z = ARTIC.pf от центъра ѝ; в задната — на z = ARTIC.pr от центъра ѝ (дължините f/r — с застъпването)
export const ARTIC = { f: 10.3, r: 8.6, pf: -4.75, pr: 3.9, len: 18.1 };
// school-bus (55, backlog 25.10 №7): училищните автобуси (Sketchfab, CC-BY — assets/heavy/CREDITS.txt), нормализирани в Blender (+z напред, в метри):
// bus-school — жълтият американски с муцуна (11,6 м); bus-schoolvan — бял микробус Hyundai H350 (6,2 м) с жълта табела отпред и отзад
// (по региона: bg „УЧИЛИЩЕН“, ru „ДЕТИ“, иначе „SCHOOL BUS“). A['sf-bus-school'], A['sf-bus-schoolvan-bg' | '-ru' | '-eu']; schoolBusFor(рег) → името
const SCHOOL_TXT = { bg: 'УЧИЛИЩЕН', ru: 'ДЕТИ', eu: 'SCHOOL BUS' };
function schoolSign(txt) {
  const c = document.createElement('canvas'); c.width = 256; c.height = 64; const x = c.getContext('2d');
  x.fillStyle = '#f7c600'; x.fillRect(0, 0, 256, 64); x.strokeStyle = '#111'; x.lineWidth = 6; x.strokeRect(3, 3, 250, 58);
  x.fillStyle = '#111'; x.font = 'bold 34px sans-serif'; x.textAlign = 'center'; x.textBaseline = 'middle'; x.fillText(txt, 128, 34, 236);
  const t = canvasTex(c); t.colorSpace = THREE.SRGBColorSpace; return new THREE.MeshStandardMaterial({ map: t, roughness: 0.6 });
}
function loadSchoolBuses(load, A) {
  const prep = g => { g.scene.traverse(o => { if (o.isMesh) { o.castShadow = false; for (const m of [].concat(o.material)) { if (m.metalness > 0.5) m.metalness = 0.3; if (m.emissiveMap) { m.emissive?.setScalar(0.35); } } } }); return g; };   /* емисивната карта на американския (светлините) — не на пълна сила денем */
  return Promise.all([
    load(AB_ON ? AB_DIR + AB_MAP.school + '.glb' : 'assets/heavy/cars/bus-school.glb').then(g => { if (AB_ON) abLamps(g.scene); const sc = wrap(prep(g).scene, 0, M_PER); addCarLights(sc); A['sf-bus-school'] = { scene: sc }; }).catch(e => console.warn('school-bus', e)),
    load(NS2_ON ? NS2_SCHOOL : 'assets/heavy/cars/bus-schoolvan.glb').then(g => { prep(g); if (NS2_ON) ns2SchoolLamps(g.scene); for (const [r, txt] of Object.entries(SCHOOL_TXT)) {
      const sc = wrap(g.scene.clone(true), 0, M_PER);
      if (NS2_ON) { ns2SchoolSign(sc, r === 'bg' ? null : ns2SignMat(txt)); addCarLights(sc); A['sf-bus-schoolvan-' + r] = { scene: sc }; continue; }   /* 🚌 nashi_sluzh2: табелите са на модела — bg: вграденият „УЧИЛИЩЕН“, ru/eu: платното по региона върху табелата (без отделни плоскости) */
      sc.updateMatrixWorld(true); const b = new THREE.Box3().setFromObject(sc), s = b.getSize(new THREE.Vector3()), mat = schoolSign(txt);
      for (const f of [1, -1]) { const p = new THREE.Mesh(new THREE.PlaneGeometry(s.x * 0.62, s.x * 0.155), mat); p.position.set((b.min.x + b.max.x) / 2, b.max.y - s.y * 0.07, f > 0 ? b.max.z - s.z * 0.115 : b.min.z - 0.02); if (f < 0) p.rotation.y = Math.PI; else p.rotation.x = -0.35; sc.add(p); }   /* отпред — над челното стъкло, леко наклонена; отзад — на вратите */
      addCarLights(sc); A['sf-bus-schoolvan-' + r] = { scene: sc }; } }).catch(e => console.warn('school-bus van', e)),
  ]);
}
export const schoolBusFor = reg => reg === 'am' ? 'sf-bus-school' : 'sf-bus-schoolvan-' + (reg === 'bg' ? 'bg' : reg === 'ru' ? 'ru' : 'eu');
export const busesFor = (reg, A) => [...Object.entries(BUS_POOL).filter(([k, [, w]]) => w[reg] && A['sf-bus-' + k]).map(([k, [, w]]) => ['sf-bus-' + k, w[reg]]), ...((reg === 'eu' || reg === 'bg') && A['sf-car-Bus'] ? [['sf-car-Bus', 2]] : [])];
// колите за региона: [[име в A, тегло]…]
export const carsFor = (reg, A) => Object.entries(CAR_POOL).filter(([k, [, w]]) => w[reg] && A['sf-cv-' + k]).map(([k, [, w]]) => ['sf-cv-' + k, w[reg]]);
function loadRealCars(load, A) {
  const SIREN_FILES = new Set(['car-polsuv']);   // REAL_CARS с версия с лещи в cars/sirens (sirens-real) — иначе моделираната лента + процедурната = двойна
  return Promise.all(Object.entries(REAL_CARS).map(([nm, [f, len]]) => { const ab = AB_ON && AB_MAP[nm], pn = PN_REAL[nm]; return load(pn ? pn : ab ? AB_DIR + ab + '.glb' : 'assets/heavy/cars/' + (feature('sirens-real') && SIREN_FILES.has(f) ? 'sirens/' : '') + f + '.glb').then(g => {
    if (pn) pnCarPrep(g.scene); litMats(g.scene); g.scene.traverse(o => { if (o.isMesh) o.castShadow = false; }); if (ab) abLamps(g.scene);
    const sc = wrap(g.scene, 0, ab || pn ? M_PER : len * M_PER);   /* 🚕 nashi_taksi: нашите са в метри (слети — tehnikanashi bake) */   /* avtobusi_nashi: нашият е в метри */
    if (/^Police/.test(nm)) { sc.userData.lens = LENS[f] || null; addBeacons(sc, len * M_PER, 'police'); }
    addCarLights(sc);
    A['sf-car-' + nm] = { scene: sc };
  }).catch(e => console.warn('real car', nm, e)); }));
}
// спешните коли за одобрение (Лабораторията → pol-*, fire-*, amb-*): одобрените заместват Police_Sedan / Firetruck / Ambulance,
// всички с мигащи буркани; при няколко одобрени — A[...].variants (game.js model() може да ги редува)
// 🚒 tehnika_nashi (одобрено 8.12, по подразбиране; ?tehnika_nashi=0 — старите): нашата пожарна pozharna24 (tehnikanashi.js bake — слята, сините лампи → siren_L/R)
const TN = new URLSearchParams(location.search).get('tehnika_nashi') !== '0';   // одобрено 8.12 — по подразбиране; ?tehnika_nashi=0 — старите
const EMERG_K = { Police_Sedan: 1, Ambulance: 1, Firetruck: 1 };   // всички коли са в истински метри (1 м ≈ 1 единица, хората ~1,9) — спешните вече не се уголемяват
const EMERG = {
  Police_Sedan: [['pol-charger', 5.1], /* Crown Victoria и Police Interceptor — изтрити (възможно от игри: Burnin' Rubber, Need for Speed) */ ['pol-nypd', 5.1], ['pol-suburban', 5.7], ['pol-belasco', 5.4] /* pol-suburban / pol-belasco (02.11, Meshy, Blender: без марките, собствени фарове/стопове lamp_*, лентата — siren_L/R) — американската полиция вместо Interceptor */, ...(feature('pol-new') ? [['pol-logan', 4.36], ['pol-duster', 4.34]] : [['pol-volga', 4.1]])],   // pol-volga — вече ВАЗ 2101 на КАТ (файлът — EMERG_FILE); pol-new — вместо нея Logan и Duster
  Firetruck: [['fire-us', 10], ['fire-man', 10.5], ['fire-titan', 10.8], ['fire-cyber', 10.5], ['fire-brigade', 8.6], ['fire-airport', 11]],   // fire-brigade / fire-airport (01.11, Meshy, Blender) — европейската цистерна и летищната   // fire-red — изтрита; fire-titan / fire-cyber (f6) — Meshy, Blender: колела wheel_*, буркани siren_*, стълба Ladder
  Ambulance: [['amb-gaz', RS ? 6.2 : 7], ['amb-us', 7.5], ['amb-eu', 7.2], ['amb-van', 6.8], ['amb-box', 7.5]],   // amb-van / amb-box (01.11, Meshy, Blender: dimiter-8e) — европейският бус и американската с кутията
};
// почиства модел на кола: маха плоските мешове (сянка/земя под колата — от тях amb-eu беше квадрат 5,8×5,8 и наполовина висок);
// връща завъртането, ако колата лежи по x (дължината трябва да е по z)
// real-sizes (55, одитът на f1): дължината е по каталога, но не по-широка от 2,6 м (пожарната излизаше 3,6 м широка) — еднакво по осите
const capW = (k, W0) => feature('real-sizes') && W0 * k > 2.6 ? 2.6 / W0 : k;
function tidyCar(sc) {
  sc.updateMatrixWorld(true); const all = new THREE.Box3().setFromObject(sc), S = all.getSize(new THREE.Vector3()), big = Math.max(S.x, S.y, S.z), drop = [];
  sc.traverse(m => { if (m.isMesh) { const b = new THREE.Box3().setFromObject(m), s = b.getSize(new THREE.Vector3()); if (s.y < big * 0.01 && Math.max(s.x, s.z) > big * 0.5) drop.push(m); } });
  for (const m of drop) m.parent.remove(m);
  sc.updateMatrixWorld(true); const s2 = new THREE.Box3().setFromObject(sc).getSize(new THREE.Vector3());
  return s2.x > s2.z * 1.15 ? [Math.PI / 2, s2.x, s2.z] : [0, s2.z, s2.x];   // [завъртане, дължина, ширина]
}
// спешна кола за оперативните карти (ops3d.js, opskit.js): копие на модела, почистено и обърнато като в играта, дължина len (м),
// светлинната лента/бурканите (kind: police | fire | ambulance); светят, докато car.userData.beaconsOn е истина (сирените — от картата)
// модели с предница към −Z (вървят на заден ход, ако не се обърнат)
export const CAR_FLIP = new Set(['amb-eu']);
export function emergCar(src, len, kind = 'police', name = '') { const sc0 = src.clone(true); sc0.traverse(m => { if (m.isMesh) m.castShadow = false; }); const [yaw, L0, W0] = tidyCar(sc0), k = capW(len / L0, W0), sc = wrap(sc0, yaw + (CAR_FLIP.has(name) ? Math.PI : 0), k); addBeacons(sc, L0 * k, kind); sc.userData.noSiren = 1; return sc; }
// отбелязаните в Лабораторията „Изтрий и намери нов подобен“: флагът (одобреният) остава, файлът — новият модел (55)
const EMERG_FILE = { 'fire-us': 'fire-us2', 'pol-volga': 'pol-vaz' };
// pol-new (55): полицейските коли от наличните (Blender, _source: scratchpad polcar.py) — Dacia Logan (бяла, синя лента „ПОЛИЦИЯ“, сини буркани) за България/Европа
// и Dacia Duster („ДПС ПОЛИЦИЯ“, червено-синя лента) за Русия; американските — за Америка. Всяка кола — с региона си (userData.polReg), model() избира по града
// amb-van / amb-box (потребителят: „полиция пожарна болница по градовете“): линейките по региона на града — само щом е включена някоя от новите
const AMB_REG = { 'amb-van': ['bg', 'eu', 'xx'], 'amb-box': ['am'], 'amb-us': ['am', 'xx'], 'amb-eu': ['eu', 'bg'], 'amb-gaz': ['ru', 'bg'] };
const POL_REG = { 'pol-logan': ['bg', 'eu', 'xx'], 'pol-duster': ['ru'], 'pol-charger': ['am', 'xx'], 'pol-nypd': ['am'], 'pol-suburban': ['am'], 'pol-belasco': ['am', 'xx'] };
// 🚒 fire-titan / fire-cyber (f6, решението на потребителя): Red Titan — американските градове; киберпънк пожарната (със стълбата) — само модерните мегаполиси;
// Европа (и останалите) — MAN със стълбата. Действа, щом някоя от двете е включена (иначе пожарните се редуват както досега)
const FIRE_REG = { 'pozharna24': ['bg', 'eu', 'ru', 'xx'], 'fire-titan': ['am'], 'fire-cyber': ['cyber'], 'fire-man': ['bg', 'eu', 'ru', 'xx'], 'fire-us': ['xx'], 'fire-brigade': ['bg', 'eu', 'ru', 'xx'], 'fire-airport': ['airport'] };   // fire-airport — само на летищата (A['sf-car-FireAirport'], airport.js)   // в Америка — само Red Titan
export const FIRE_CYBER = new Set(['dubai', 'singapore', 'tokyo', 'shanghai']);
export const fireVariants = (V, reg, cityId) => { if (reg !== 'airport') { const V2 = V.filter(v => (v.userData.fireReg || [])[0] !== 'airport'); if (V2.length) V = V2; }   /* летищната пожарна не излиза в града */ if (!feature('fire-titan') && !feature('fire-cyber')) return V; const k = FIRE_CYBER.has(cityId) ? 'cyber' : reg, r = V.filter(v => (v.userData.fireReg || []).includes(k)); return r.length ? r : V; };
export const polVariants = (V, reg) => { const r = V.filter(v => !v.userData.polReg || v.userData.polReg.includes(reg)); return r.length ? r : V; };
// фаровете на спешните коли (отчетени в Blender отпред, лъч до стъклото): [дял от полуширината, дял от височината, колко са навътре от предницата (дял от дължината)]
// emergLights слага там мигащите на смени фарове (emerg-wigwag); без запис — общите места (addTruckLamps)
const LENS = { 'pol-charger': [0.64, 0.47, 0.067], 'pol-nypd': [0.64, 0.42, 0.073], 'pol-vaz': [0.7, 0.38, 0.036],
  'car-polsuv': [0.64, 0.5, 0.052], 'fire-us2': [0.46, 0.3, 0.057], 'fire-man': [0.7, 0.3, 0.061], 'amb-gaz': [0.66, 0.36, 0.012], 'amb-us': [0.74, 0.4, 0.047], 'amb-eu': [0.68, 0.28, 0.023] };   // Firetruck (OzerGokmen, CC BY) · VAZ 2101 Road Police (eightismore, CC BY)
export function loadPoliceCars(load, A) {
  return Promise.all(Object.entries(EMERG).map(([nm, opts]) => {
    let ok = opts.filter(([f]) => feature(f) || (feature('pol-new') && (f === 'pol-logan' || f === 'pol-duster'))); if (!ok.length) return null;   /* pol-new: новите — с общия флаг */
    if (TN && nm === 'Firetruck') ok = [...ok.filter(([f]) => f !== 'fire-man' && f !== 'fire-brigade'), ['pozharna24', 8.2]];   // 🚒 tehnika_nashi: НАШАТА пожарна (Пламък 24) вместо MAN и цистерната в Европа
    if (NI_AMB && nm === 'Ambulance') ok = Object.keys(NI_AMB_REG).map(k => [k, NI_CAR[k][1]]);
    if (NP_ON && nm === 'Police_Sedan') ok = Object.keys(NP_CAR).map(k => [k, NP_CAR[k][1]]);   // 🚓 nashi_policia: вместо pol-* (по региона — NP_REG)   // 🚑 nashi_ind: вместо amb-* (Sketchfab/Meshy)
    if (NI_FIRE && nm === 'Firetruck') ok = [['pozharna24', 8.2], ['pozharna_us', 9.24], ['pozharna_letishte', 11.42]];   /* 🚒 nashi_pozharni (14.12 — по подразбиране; ?nashi_pozharni=0 — старите): + ретро водоноската в Америка */   // 🚒 nashi_ind: pozharna24 навсякъде, летищната ARFF вместо fire-airport
    return Promise.all(ok.map(([f, len]) => (npUse(f) ? npLoad(f) : niUse(f) ? niLoadCar(f) : load(f === 'pozharna24' ? 'assets/nashi/tehnika/pozharna24_l2.glb' : 'assets/heavy/cars/' + (feature('sirens-real') ? 'sirens/' : '') + (EMERG_FILE[f] || f) + '.glb')).then(g => { if (f === 'pozharna24' && !g.scene.userData.niBaked) bake(g.scene, [], { sirens: 1 }); litMats(g.scene); hubWheels(g.scene); g.scene.traverse(m => { if (m.isMesh) m.castShadow = false; }); const [yaw, L0, W0] = tidyCar(g.scene), K = L0 * capW(EMERG_K[nm] * len * M_PER / L0, W0 / M_PER) /* real-sizes: ширината ≤ 2,6 м */, sc = wrap(g.scene, yaw + (CAR_FLIP.has(f) ? Math.PI : 0), K / L0); /* мащабът е във вътрешната група — model() пипа само външния */ sc.userData.lens = LENS[EMERG_FILE[f] || f] || null; if (feature('pol-new') && POL_REG[f]) sc.userData.polReg = POL_REG[f]; if (FIRE_REG[f]) sc.userData.fireReg = FIRE_REG[f]; if (AMB_REG[f] && (feature('amb-van') || feature('amb-box'))) sc.userData.polReg = AMB_REG[f]; if (NI_FIRE && NI_FIRE_REG[f]) sc.userData.fireReg = NI_FIRE_REG[f]; if (NI_AMB && NI_AMB_REG[f]) sc.userData.polReg = NI_AMB_REG[f]; if (NP_ON && NP_REG[f]) { sc.userData.polReg = NP_REG[f]; sc.userData.nashiPol = f; }   /* 🚓 game.js: polVariants и без pol-new */ addBeacons(sc, K, nm === 'Firetruck' ? 'fire' : nm === 'Ambulance' ? 'ambulance' : 'police'); if (feature('car-lens')) addCarLights(sc); /* car-lens: и спешните коли — с фарове (нямаха) */ return sc; }).catch(() => null)))
      .then(list => { list = list.filter(Boolean); const air = list.find(v => (v.userData.fireReg || [])[0] === 'airport'); if (air) A['sf-car-FireAirport'] = { scene: air };   /* fire-airport — отделно, за летищата */
        if (air && list.length > 1) list = list.filter(v => v !== air); if (list.length) A['sf-car-' + nm] = { scene: list[0], variants: list };
        if (NP_ON && nm === 'Police_Sedan' && list.length) A['sf-car-Police_SUV'] = A['sf-car-Police_Sedan']; });   // 🚓 nashi_policia: джипът (car-polsuv) — също нашите, по региона
  }));
}

// модерни ТИР-ове (Лабораторията → trucks-real): влекачи Scania S и Volvo FH (Sketchfab, CC-BY; assets/heavy/trucks, дължина 1 по z).
//   A['sf-trk-0|1'] — само влекачът (дължина 1; trucks.js го мащабира и закача своето ремарке с товара)
//   A['sf-semi-0|1'] — влекач + бяло полуремарке с цветна ивица, в мащаба на града (магистралите, hwtraffic.js)
const TRK = ['scania-r', 'volvo'],   /* Scania R (radzig541, CC BY) — замества старата S-Series (55) */ SEMI_COL = [0xd62828, 0x1f5fbf];
export const truckLamps = (() => { let m = null; return () => m || (m = (() => {
  const c = document.createElement('canvas'); c.width = c.height = 64; const x = c.getContext('2d'), gr = x.createRadialGradient(32, 32, 1, 32, 32, 31);
  gr.addColorStop(0, 'rgba(255,250,225,1)'); gr.addColorStop(0.35, 'rgba(255,235,180,0.55)'); gr.addColorStop(1, 'rgba(255,220,150,0)'); x.fillStyle = gr; x.fillRect(0, 0, 64, 64);
  const t = canvasTex(c), mk = col => { const mm = new THREE.MeshStandardMaterial({ color: 0, emissive: col, emissiveMap: t, emissiveIntensity: 0, transparent: true, depthWrite: false, blending: THREE.AdditiveBlending }); NF_MATS.add(mm); return mm; };
  return { front: mk(0xd8ceb0), rear: mk(0xa01010) };
})()); })();
// фарове (отпред) и стопове (отзад) на обект с предница към +z и дължина len; w — ширина, y — височина на фаровете
// стоповете при спиране (и денем) и мигачите — общи материали; traffic.js сменя материала на стоповете и пали мигачите
export const lampMats = (() => { let m = null; return () => m || (m = (() => {
  const t = truckLamps().front.emissiveMap, mk = (col, k) => new THREE.MeshStandardMaterial({ color: 0, emissive: col, emissiveMap: t, emissiveIntensity: k, transparent: true, depthWrite: false, blending: THREE.AdditiveBlending });
  return { brake: mk(0xff1a1a, 2.2), blink: mk(0xffa21a, 2.4) };
})()); })();
export function addTruckLamps(o, len, w = 2.4, y = 1.1, rearZ = null) {
  const L = truckLamps(), B = lampMats(), fs = feature('car-lens') ? 0.42 : 0.9;
  for (const sx of [-1, 1]) {
    const f = new THREE.Mesh(new THREE.PlaneGeometry(0.9, 0.9), L.front); f.position.set(sx * w * 0.36, y, len / 2 + 0.05); f.userData.lamp = 'front'; o.add(f);
    const r = new THREE.Mesh(new THREE.PlaneGeometry(fs < 0.9 ? fs * 0.62 : 0.5, fs < 0.9 ? fs * 0.62 : 0.5), L.rear);   /* car-lens: стоповете ~0,26 м (бяха 0,5) */ r.rotation.y = Math.PI; r.position.set(sx * w * 0.42, y, (rearZ ?? -len / 2) - 0.05); r.userData.lamp = 'rear'; o.add(r);
    for (const [z, ry] of [[len / 2 + 0.06, 0], [(rearZ ?? -len / 2) - 0.06, Math.PI]]) {   // мигачите: отпред и отзад, в ъглите; лявата страна е +x (колата гледа към +z)
      const b = new THREE.Mesh(new THREE.PlaneGeometry(0.42, 0.42), B.blink); b.rotation.y = ry; b.position.set(sx * w * 0.47, y + 0.05, z); b.visible = false; b.userData.lamp = 'blink'; b.userData.side = sx > 0 ? 'L' : 'R'; o.add(b);
    }
  }
}
// фаровете на колите (Лабораторията → car-lights): двата фара и стоповете (addTruckLamps) + светло петно на асфалта пред колата —
// конус, който избледнява напред (адитивно, нощем; денем е черно — не се вижда)
let beamM = null;
const carBeam = () => beamM || (beamM = (() => {
  const c = document.createElement('canvas'); c.width = 64; c.height = 128; const x = c.getContext('2d');
  x.fillStyle = '#000'; x.fillRect(0, 0, 64, 128);
  for (let y = 0; y < 128; y++) { const t = y / 127, w = 10 + t * 26, a = Math.pow(1 - t, 1.6) * (t < 0.06 ? t / 0.06 : 1); const g = x.createLinearGradient(32 - w, 0, 32 + w, 0); g.addColorStop(0, 'rgba(0,0,0,1)'); g.addColorStop(0.5, `rgb(${Math.round(255 * a)},${Math.round(236 * a)},${Math.round(190 * a)})`); g.addColorStop(1, 'rgba(0,0,0,1)'); x.fillStyle = g; x.fillRect(32 - w, y, 2 * w, 1); }
  const m = new THREE.MeshStandardMaterial({ color: 0, emissive: 0xfff0d0, emissiveMap: canvasTex(c), emissiveIntensity: 0, transparent: true, depthWrite: false, blending: THREE.AdditiveBlending });
  NF_MATS.add(m); m.userData.nfK = 0.9; return m;
})());
// park-dark: паркираната кола — без фарове, стопове и лъч на пътя (групата от addCarLights е в общия модел, копията я носят)
export const darkParked = o => { if (o && feature('park-dark')) o.traverse(c => { if (c.userData.carLights) c.visible = false; if (c.material && c.material.lampSet) c.material = c.material.lampSet.off; }); return o; };   // car-lights2: истинските фарове — с изгасения материал
// 💡 car-lights2 (T2): истинските фарове на модела — възлите lamp_head_L/R, lamp_tail_L/R (и lamp_ind_L/R), отделени в Blender от стените на модела;
// нощем светят самите стени (фаровете — топло бяло, стоповете — червено, по кривата на нощта — NF_MATS) вместо процедурните кръгчета; при спиране стоповете
// светят по-силно (material.lampSet — traffic.js); мигачите (кръгчетата, traffic.js ги пали) — върху lamp_ind_*, иначе във външния край на фара/стопа;
// лъчът на пътя тръгва от фаровете. Модел без възлите — както досега (addTruckLamps).
const CL2 = feature('car-lights2'), LAMP_RX = /^lamp_(head|tail|ind)_[LRC]/, LAMP_EM = { head: 0xfff1d8, tail: 0xff1a0a }, LAMP_K = { head: 5, tail: 3.5 }, LAMP_M = new Map();
function lampMat(m, k, brake = false) {   // копие на материала на модела: светещо нощем (NF_MATS) или стоп (свети винаги)
  const key = m.uuid + k + brake; let c = LAMP_M.get(key); if (c) return c;
  c = m.isMeshStandardMaterial ? m.clone() : new THREE.MeshStandardMaterial({ color: m.color, map: m.map || null, transparent: m.transparent, opacity: m.opacity, side: m.side });   /* unlit (MeshBasic) — няма emissive */
  c.emissive = new THREE.Color(LAMP_EM[k]); c.emissiveMap = m.map || null; c.emissiveIntensity = brake ? 6 : 0; c.toneMapped = false; c.userData = { ...c.userData, nfK: LAMP_K[k] };   /* toneMapped — фарът да е бял, не сив */
  if (!brake) NF_MATS.add(c); LAMP_M.set(key, c); return c;
}
// материалите на истинския фар/стоп: night — нощем, brake — при спиране, off — изгасен (паркирана); свойството не се изброява — копията на колата
// (Object3D.clone копира userData през JSON) делят самите материали, а не плоски обекти
const lampSet = (m0, k) => { const R = { night: lampMat(m0, k), brake: k === 'tail' ? lampMat(m0, k, true) : null, off: m0 }; for (const m of [R.night, R.brake]) if (m && !m.lampSet) Object.defineProperty(m, 'lampSet', { value: R }); return R; };
// възлите lamp_* на модела — със светещите материали; → { head, tail, ind: [меш…], box(k, sx) — кутията им в координатите на sc (sx: +1 / −1 — само тази страна) } или null
// кутията на меша в света — само по върховете от индекса: в някои GLB (автобусите на -58) фарът е подмножество от индексите върху ОБЩИЯ
// масив с върховете на каросерията — computeBoundingBox би взел цялата каросерия (центърът ~0 → фаровете „от двете страни“ не се разпознават)
const IDXB = new WeakMap();
function idxBox(q) {
  const g = q.geometry, P = g && g.attributes.position; if (!P) return new THREE.Box3();
  let lb = IDXB.get(g); if (!lb) { lb = new THREE.Box3(); const v = new THREE.Vector3(), I = g.index;
    if (I) { const a = g.drawRange.start, e = Math.min(I.count, a + g.drawRange.count); for (let i = a; i < e; i++) lb.expandByPoint(v.fromBufferAttribute(P, I.getX(i))); } else { g.computeBoundingBox(); lb.copy(g.boundingBox); }
    IDXB.set(g, lb); }
  q.updateWorldMatrix(true, false); return lb.clone().applyMatrix4(q.matrixWorld);
}
function realLamps(sc) {
  if (!CL2) return null; const L = { head: [], tail: [], ind: [] }, seen = new Set();   /* seen — не userData: копията на вече подготвен модел (clone) носят userData и иначе се пропускат */
  sc.traverse(o => { const m = o.name && LAMP_RX.exec(o.name); if (m) o.traverse(q => { if (q.isMesh && !seen.has(q)) { seen.add(q); q.userData.lampReal = m[1]; L[m[1]].push(q); } }); });
  if (!L.head.length && !L.tail.length) return null;
  for (const k of ['head', 'tail']) for (const q of L[k]) { const m0 = q.material; if (Array.isArray(m0) || !m0 || m0.lampSet) continue; q.material = lampSet(m0, k).night; if (k === 'tail') q.userData.lamp = 'rear'; }
  sc.updateMatrixWorld(true); const inv = new THREE.Matrix4().copy(sc.matrixWorld).invert(), c = new THREE.Vector3();
  L.box = (k, sx = 0) => { const b = new THREE.Box3(); for (const q of L[k]) { const qb = idxBox(q).applyMatrix4(inv); if (!sx || Math.sign(qb.getCenter(c).x) === sx) b.union(qb); } return b.isEmpty() ? null : b; };
  return L;
}
export const lampsReal = sc => realLamps(sc);   // car-lights2: истинските светлини и на модели извън колите (мотокарът — forklift-real, техниката, бусовете, влекачите) — само светещите материали, без лъч
// car-lights2: o — с кръгчетата на addTruckLamps като преки деца; без тях там, където моделът има истински фарове/стопове (мигачите — на истинските места)
export const lampsFix = o => { const R = realLamps(o); if (R) lampsAt(o, R, 0); return R; };
// addTruckLamps в g, после: без кръгчетата там, където моделът има истински фарове/стопове; мигачите — на истинските места (z0 — g.position.z)
function lampsAt(g, R, z0) {
  for (const o of [...g.children]) {
    const l = o.userData.lamp, ps = Math.sign(o.position.x) || 1; if ((l === 'front' && R.box('head', ps)) || (l === 'rear' && R.box('tail', ps))) { g.remove(o); continue; } if ((l === 'front' && R.head.length) || (l === 'rear' && R.tail.length)) o.scale.setScalar(0.45);   /* по страна: липсващият фар (напр. cv-moskvich — само левият) остава кръгче */
    if (l !== 'blink') continue; const sx = o.userData.side === 'L' ? 1 : -1, front = o.position.z > 0, ind = front && R.box('ind', sx), b = ind || R.box(front ? 'head' : 'tail', sx); if (!b) continue;
    o.position.set(ind ? (b.min.x + b.max.x) / 2 : sx > 0 ? b.max.x - 0.06 : b.min.x + 0.06, (b.min.y + b.max.y) / 2, (front ? b.max.z + 0.04 : b.min.z - 0.04) - z0); o.scale.setScalar(0.6);
  }
}
export function addCarLights(sc) {
  if (!feature('car-lights') || sc.userData.emergLit) return;   // спешните (emerg-lights) си имат свои
  const R = realLamps(sc);
  sc.updateMatrixWorld(true); const b = new THREE.Box3().setFromObject(sc), s = b.getSize(new THREE.Vector3()), len = s.z;
  const g = new THREE.Group(); g.position.z = (b.min.z + b.max.z) / 2; g.userData.carLights = 1; sc.add(g);   // carLights — паркираните копия я крият (park-dark)
  addTruckLamps(g, len, s.x, s.y * 0.42); if (R) lampsAt(g, R, g.position.z);
  const hb = R && R.box('head'), pl = new THREE.Mesh(new THREE.PlaneGeometry(s.x * 2.2, len * 2.2), carBeam()); pl.rotation.x = -Math.PI / 2; pl.position.set(0, 0.06, (hb ? hb.max.z - g.position.z : len / 2) + len * 1.1); pl.renderOrder = 2; g.add(pl);
}
// truck-smooth (T1): полуремаркето — отделен възел „semi-trailer“ с шарнир на седлото (userData: zk — седлото, za — оста на ремаркето
// спрямо седлото, zf/zr — предната и задната ос на влекача, в координатите на композицията); колелата — на собствени оси (userData.wheelR),
// въртят се около x. Влекачите имат отделни колела в GLB (Scania: Vheel*, Volvo: Wheel*) — оста е в центъра на всяко.
function semiRig(semi, cab, trL, cabL) {
  semi.updateMatrixWorld(true);
  const zk = trL / 2 - 1.3 * M_PER, T = new THREE.Group(); T.name = 'semi-trailer'; T.position.z = zk;
  semi.userData.semi = { zk, za: -trL / 2 + 1.85 * M_PER - zk, zf: trL / 2 + cabL - HITCH * M_PER - 1.5 * M_PER, zr: zk };
  const rim = new THREE.MeshStandardMaterial({ color: 0x9aa0a6, roughness: 0.4, metalness: 0.5 }), dark = new THREE.MeshStandardMaterial({ color: 0x15171a });
  for (const c of [...semi.children]) if (c !== cab && c.position.z < trL / 2 - 0.01) {
    semi.remove(c); c.position.z -= zk; T.add(c);
    if (c.geometry?.type === 'CylinderGeometry') { c.userData.wheelR = 0.5 * M_PER;   // джанта с греди — да се вижда въртенето
      c.add(new THREE.Mesh(new THREE.CylinderGeometry(0.3 * M_PER, 0.3 * M_PER, 0.37 * M_PER, 10).rotateZ(Math.PI / 2), rim), new THREE.Mesh(new THREE.BoxGeometry(0.38 * M_PER, 0.07 * M_PER, 0.58 * M_PER), dark)); }
  }
  semi.add(T);
  const B = new THREE.Box3(), W = []; cab.traverse(m => { if (m.isMesh && /^(vheel|wheel)/i.test(m.name)) W.push(m); });
  for (const m of W) { B.setFromObject(m); const P = new THREE.Group(), s = B.getSize(new THREE.Vector3()); B.getCenter(P.position); P.userData.wheelR = Math.max(0.2, s.y / 2); semi.add(P); P.updateMatrixWorld(true); P.attach(m); }
}
// truck-box (T1): бял камион-фургон (Meshy AI, ТЕМИДАСОФТ) — 8 × 2,6 × 3,3 м, гледа към +z; в Blender: трите оси с колелата — отделни възли
// (wheel_front / wheel_rear1 / wheel_rear2, началото — на оста), фаровете и стоповете — емисионни възли (lamp_head_* / lamp_tail_*). A['sf-car-BoxTruck'] — в мащаба на града
function loadBoxTruck(load, A) {
  return load('assets/heavy/trucks/box-truck.glb').then(g => {
    const k2 = k2Ours(g), wr = k2 ? 0.385 : 0.49;   // 🚚 nashi_kam2: нашият furgon_kurier26 (7,94 × 2,5 м, 2 оси — wheel_front / wheel_rear1; гума R 0,385 м)
    g.scene.traverse(m => { if (m.isMesh) m.castShadow = false; if (/^wheel_/.test(m.name)) m.userData.wheelR = wr * M_PER; });
    const o = new THREE.Group(); g.scene.scale.setScalar(M_PER); o.add(g.scene); addTruckLamps(o, 8 * M_PER, (k2 ? 2.5 : 2.6) * M_PER, 0.8 * M_PER); lampsFix(o);
    A['sf-car-BoxTruck'] = { scene: o };
  }).catch(e => console.warn('box truck', e));
}
function loadRealTrucks(load, A) {
  const TV = { wrap, addTruckLamps, lampsFix, lampsReal, truckLamps };
  const box = TIR_ON ? loadNashiKamioni(load, A, TV, feature('truck-box')).then(ok => ok || !feature('truck-box') || loadBoxTruck(load, A))   // 🚚 nashi_tir: kurier26/pioner26 вместо фургона от Meshy + полуремаркетата на фирмата (tirnashi.js); без тях — старият
    : feature('truck-box') ? loadBoxTruck(load, A) : null;   // truck-box — заедно с влекачите (магистралата чака и него)
  if (TIR_ON) return Promise.all([box, loadNashiTir(load, A, TV)]);   // 🚛 nashi_tir (по подразбиране; ?nashi_tir=0 — Scania R / Volvo): нашите 6 ТИР-а (tirnashi.js)
  return Promise.all([box, ...TRK.map((f, i) => load('assets/heavy/trucks/' + f + '.glb').then(g => {
    g.scene.traverse(m => { if (m.isMesh) { m.castShadow = false; if (f === 'volvo') { m.material = m.material.clone(); m.material.color.multiplyScalar(2.2); } } });   // черният Volvo — малко по-светъл
    realLamps(g.scene); A['sf-trk-' + i] = { scene: wrap(g.scene, 0, null) };   // car-lights2: преди копията (кабината на полуремаркето ги носи)
    // полуремарке за магистралата: влекач 6 м + ремарке 13,6 м
    const semi = new THREE.Group(), cab = wrap(g.scene.clone(true), 0, null), cabL = 6 * M_PER, trL = 13.6 * M_PER, W = 2.5 * M_PER;
    cab.scale.setScalar(cabL); cab.position.z = trL / 2 + cabL / 2 - HITCH * M_PER; semi.add(cab);
    const box = new THREE.Mesh(new THREE.BoxGeometry(W, 2.9 * M_PER, trL), new THREE.MeshStandardMaterial({ color: 0xeeeeea, roughness: 0.6 })); box.position.y = 2.65 * M_PER; box.castShadow = false; semi.add(box);
    const stripe = new THREE.Mesh(new THREE.BoxGeometry(W + 0.02, 0.5 * M_PER, trL * 0.9), new THREE.MeshStandardMaterial({ color: SEMI_COL[i], roughness: 0.5 })); stripe.position.y = 2.2 * M_PER; semi.add(stripe);
    for (const z of [-trL / 2 + 1.2 * M_PER, -trL / 2 + 2.5 * M_PER]) for (const x of [-1, 1]) { const wh = new THREE.Mesh(new THREE.CylinderGeometry(0.5 * M_PER, 0.5 * M_PER, 0.35 * M_PER, 12).rotateZ(Math.PI / 2), new THREE.MeshStandardMaterial({ color: 0x15171a })); wh.position.set(x * W * 0.42, 0.5 * M_PER, z); semi.add(wh); }
    addTruckLamps(semi, 0, W, 0.9 * M_PER, -trL / 2);
    for (const c of semi.children) if (c.geometry?.type === 'PlaneGeometry' && c.position.z > 0) c.position.z = trL / 2 + cabL - HITCH * M_PER + 0.05;   // фаровете — на челото на влекача
    lampsFix(semi);   // car-lights2: истинските фарове на влекача — без кръгчетата
    if (feature('truck-smooth')) semiRig(semi, cab, trL, cabL);
    A['sf-semi-' + i] = { scene: semi };
  }).catch(e => console.warn('real truck', f, e)))]);
}

// сирена: когато бурканите светнат на кола близо до камерата — веднъж на включване, не по-често от 14 s за всички
// няколко записа на вид (Pixabay, CREDITS-pixabay.txt) — всяка кола си избира един и го пази
const SFX = n => new URL('assets/sfx/' + n, import.meta.url).href;   // спрямо модула — и от страниците в lab/ (иначе lab/assets/sfx → 404)
const SIREN = { police: ['', '-2', '-3', '-4', '-5'].map(k => SFX(`siren-police${k}.mp3`)), fire: ['', '-2', '-3', '-4'].map(k => SFX(`siren-fire${k}.mp3`)), ambulance: [SFX('siren-ambulance.mp3')] };
let sirenAt = -1e9;
// сирена от кола (вид police/fire/ambulance) на разстояние d от камерата — общото ограничение (не една върху друга) важи и за incidents.js
export function playSiren(kind, car, d, gap = 6) {
  const t = performance.now() / 1000; if (!feature('sirens2') || t - sirenAt < gap || d > 220) return false;
  sirenAt = t; const L = SIREN[kind] || SIREN.police; car.userData.sirenN ??= (Math.random() * L.length) | 0;
  Sound.file(L[car.userData.sirenN % L.length], Math.max(0.12, 0.8 - d / 260)); return true;
}
export const sirenKind = car => { let k = null; car.traverse(o => { if (!k && o.userData?.kind && o.userData.red) k = o.userData.kind; }); return k; };
// буркан: свой клас, за да оцелее анимацията при clone() (методите са в прототипа); всяко копие си прави свой материал.
// Леща (емисивна сфера) + ореол (спрайт): ляво червено, дясно синьо, редуват се ~2,5 Hz; включват се „от време на време“.
const beaconState = (car, t) => car.userData.forceBeacons || car.userData.beaconsOn || !car.userData.noBeacons && Math.sin(t / 20 * Math.PI * 2 + (car.id * 2.39) % 6.28) > 0.1;
export const beaconsLit = car => !!car && beaconState(car, performance.now() / 1000);   // #14: светят ли бурканите сега (трафикът: колите ѝ правят път)
const carOf = o => { let c = o.parent; while (c && !c.userData.isCar) c = c.parent; return c; };
class Beacon extends THREE.Mesh {
  onBeforeRender(renderer, scene, camera) {
    if (!this.userData.own) { this.material = this.material.clone(); this.userData.own = 1; }
    const car = carOf(this); if (!car) return;
    const t = performance.now() / 1000, on = beaconState(car, t), lit = on && (Math.floor(t * 5) + (this.userData.red ? 0 : 1)) % 2 === 0;
    this.material.emissiveIntensity = lit ? 4 : 0.15;
    if (this.userData.red) {
      if (!car.userData.noSiren && on && (!car.userData.sirenOn || car.userData.forceBeacons) && feature('sirens2') && t - sirenAt > (car.userData.forceBeacons ? 6 : 14) && (!car.userData.forceBeacons || Math.random() < 0.05)) {   // в демото — всеки път друга кола
        const d = this.getWorldPosition(new THREE.Vector3()).distanceTo(camera.position);
        if (d < 160) { sirenAt = t; const L = SIREN[this.userData.kind] || SIREN.police; car.userData.sirenN ??= (Math.random() * L.length) | 0; Sound.file(L[car.userData.sirenN % L.length], Math.max(0.15, 0.7 - d / 260)); }
      }
      car.userData.sirenOn = on;
    }
  }
}
class BeaconGlow extends THREE.Sprite {
  onBeforeRender() {
    if (!this.userData.own) { this.material = this.material.clone(); this.userData.own = 1; }
    const car = carOf(this); if (!car) return;
    const t = performance.now() / 1000, on = beaconState(car, t), lit = on && (Math.floor(t * 5) + (this.userData.red ? 0 : 1)) % 2 === 0;
    this.material.opacity = lit ? 1 : 0;
  }
}
let glowTex = null;
const BEACON = { r: new THREE.MeshStandardMaterial({ color: 0x501010, emissive: 0xff2020, emissiveIntensity: 0.15, roughness: 0.3 }), b: new THREE.MeshStandardMaterial({ color: 0x101850, emissive: 0x2060ff, emissiveIntensity: 0.15, roughness: 0.3 }) };
// светлинна лента на покрива (Лабораторията → beacons2): по 3 сегмента на страна, тройни проблясъци — лявата, после
// дясната страна (~1,4 Hz), вътрешните сегменти закъсняват малко (пробягване); ореол над всяка страна и цветно петно на пътя.
const BAR_COL = { police: [0xff2a2a, 0x2a6bff], ambulance: [0xff2a2a, 0x2a6bff], fire: [0xff2a2a, 0xff7a1a], utility: [0xffa000, 0xffc400] };   // utility — аварийните (енергетици, пътна помощ)
const BAR_T = 0.7, BAR_ON = [[0, 0.07], [0.12, 0.19], [0.24, 0.31]];
// 🚨 emerg-rhythm (01.11, одобрено в Blender: „бурканите 2 пъти ляво, два пъти дясно — ляво, дясно“, „да ги направим еднакви и при полицията и пожарните“):
// цикъл 1 s от 24 кадъра — ляво {0,1,3,4,12,13,14}, дясно {6,7,9,10,17,18,19}; еднакво за полиция, пожарни и линейки
const ER = feature('emerg-rhythm'), ER_ON = [new Set([0, 1, 3, 4, 12, 13, 14]), new Set([6, 7, 9, 10, 17, 18, 19])];
const barLit = (car, side, j, t) => { if (!beaconState(car, t)) return false; if (ER) return ER_ON[side ? 1 : 0].has(Math.floor((((t + (car.id || 0) * 0.37) % 1) + 1) % 1 * 24)); const u = (((t + (car.id || 0) * 0.37 - j * 0.025) / BAR_T) % 1 + 1) % 1 - side * 0.5; return BAR_ON.some(([a, b]) => u >= a && u < b); };
class BarSeg extends Beacon {
  onBeforeRender(renderer, scene, camera) { super.onBeforeRender(renderer, scene, camera); const car = carOf(this); if (car) this.material.emissiveIntensity = barLit(car, this.userData.side, this.userData.j, performance.now() / 1000) ? 2.6 : 0.35; }   /* угасналата страна — слабо в своя цвят (иначе лентата изглежда едноцветна) */
}
class BarGlow extends THREE.Sprite {
  onBeforeRender() { if (!this.userData.own) { this.material = this.material.clone(); this.userData.own = 1; } const car = carOf(this); if (car) this.material.opacity = barLit(car, this.userData.side, 0, performance.now() / 1000) ? 1 : 0; }
}
class BarPool extends THREE.Mesh {   // петното светлина на пътя: цветът на страната, която свети
  onBeforeRender() { if (!this.userData.own) { this.material = this.material.clone(); this.userData.own = 1; } const car = carOf(this); if (!car) return; const t = performance.now() / 1000, L = barLit(car, 0, 0, t), R = barLit(car, 1, 0, t);
    this.material.opacity = L || R ? 0.8 : 0; if (L || R) this.material.color.setHex(this.userData.cols[L ? 0 : 1]); }
}
// 🚨 истинските сирени (Лабораторията → sirens-real): assets/heavy/cars/sirens/*.glb имат лещи siren_L/siren_R (+L1/R1 отзад, siren_C — един буркан)
// точно върху моделираната лента/бурканите (Blender). Всяка леща става BarSeg (същият ритъм и звук като лентата на beacons2), + ореол и петно на пътя.
const SIREN_COL = { red: 0xff2a2a, blue: 0x2a6bff, white: 0xf4f6ff };
function realSirens(car, kind) {
  const nodes = []; car.traverse(o => { if (/^siren_[LRC]\d*$/.test(o.name)) nodes.push(o); }); if (!nodes.length) return false;
  const bb = new THREE.Box3().setFromObject(car), W = bb.max.x - bb.min.x, Lc = bb.max.z - bb.min.z, cols = [...(BAR_COL[kind] || BAR_COL.police)], segs = [];
  const sideOf = o => o.userData.side ?? (/_R/.test(o.name) ? 1 : 0);
  // 🚓 nashi_policia: цветът на страната — от първата НЕбяла леща (иначе siren_C — side 0, бяла — правеше ореола/петното отляво бели според реда на обхождане)
  for (const sd of [0, 1]) { const o = nodes.find(q => sideOf(q) === sd && SIREN_COL[q.userData.col] && q.userData.col !== 'white'); if (o) cols[sd] = SIREN_COL[o.userData.col]; }
  for (const o of nodes) { const side = sideOf(o), col = SIREN_COL[o.userData.col] ?? cols[side];
    const ms = []; o.traverse(m => { if (m.isMesh) ms.push(m); });
    for (const m of ms) { const mat = BEACON[side ? 'b' : 'r'].clone(); mat.emissive.setHex(col); mat.color.setHex(col).multiplyScalar(0.25); mat.transparent = true; mat.opacity = 0.6; mat.depthWrite = false;
      const sg = new BarSeg(m.geometry, mat); sg.name = m.name; sg.position.copy(m.position); sg.quaternion.copy(m.quaternion); sg.scale.copy(m.scale); sg.castShadow = false;   /* мащабът на лещата — като в модела (fire-man: 0,001 — с 1 ставаше огромен квадрат над кабината; потребителят, 03.11: „защо се получават такива квадрати от светлините на пожарната?“) */
      sg.userData = { red: false, kind, side, j: 0, col }; m.parent.add(sg); m.parent.remove(m); segs.push(sg); } }
  (segs.find(x => x.userData.side === 0) || segs[0]).userData.red = true;   // звукът и sirenKind — от една леща
  car.updateMatrixWorld(true);
  for (const sg of segs) { const g = new BarGlow(new THREE.SpriteMaterial({ map: glowTex, color: sg.userData.col ?? cols[sg.userData.side] /* ореолът — в цвета на своята леща (бялата siren_C — бял) */, transparent: true, depthWrite: false, blending: THREE.AdditiveBlending, opacity: 0 }));
    g.position.copy(car.worldToLocal(sg.getWorldPosition(new THREE.Vector3()))); g.position.y += W * 0.04; g.renderOrder = 2; g.scale.setScalar(W * 0.42); g.userData.side = sg.userData.side; car.add(g); }   /* по-малък ореол (бе W·0,9) — светещата страна покриваше цялата лента с един цвят */
  const pool = new BarPool(new THREE.PlaneGeometry(W * 3.2, Lc * 1.5).rotateX(-Math.PI / 2), new THREE.MeshBasicMaterial({ map: glowTex, color: cols[0], transparent: true, depthWrite: false, blending: THREE.AdditiveBlending, opacity: 0, polygonOffset: true, polygonOffsetFactor: -4 }));
  pool.position.set(0, bb.min.y + 0.06, (bb.min.z + bb.max.z) / 2); pool.userData.cols = cols; pool.renderOrder = 1; car.add(pool);
  return true;
}
function addLightBar(car, kind) {
  const bb = new THREE.Box3().setFromObject(car), W = bb.max.x - bb.min.x, Lc = bb.max.z - bb.min.z, y = bb.max.y + 0.02, z = (bb.min.z + bb.max.z) / 2 + Lc * 0.04;
  const bw = W * 0.66, bd = Math.max(0.12, W * 0.13), bh = Math.max(0.06, W * 0.055), cols = BAR_COL[kind] || BAR_COL.police;
  const base = new THREE.Mesh(new THREE.BoxGeometry(bw, bh * 0.6, bd), new THREE.MeshStandardMaterial({ color: 0x1a1c20, roughness: 0.5, metalness: 0.4 })); base.position.set(0, y + bh * 0.3, z); car.add(base);
  const sw = bw / 7, geo = new THREE.BoxGeometry(sw * 0.92, bh, bd * 0.9);
  for (const side of [0, 1]) for (let j = 0; j < 3; j++) {
    const k = side ? 'b' : 'r', mat = BEACON[k].clone(); mat.emissive.setHex(cols[side]); mat.color.setHex(cols[side]).multiplyScalar(0.25); mat.transparent = true; mat.opacity = 0.92;
    const m = new BarSeg(geo, mat), x = (side ? 1 : -1) * (bw / 2 - sw * (j + 0.5));
    m.position.set(x, y + bh * 0.6 + bh / 2, z); m.userData = { red: side === 0 && j === 0, kind, side, j }; car.add(m);
  }
  { const mid = new THREE.Mesh(new THREE.BoxGeometry(sw * 0.9, bh * 0.8, bd * 0.85), new THREE.MeshStandardMaterial({ color: 0xdddddd, emissive: 0xffffff, emissiveIntensity: 0.3 })); mid.position.set(0, y + bh * 0.6 + bh * 0.4, z); car.add(mid); }
  for (const side of [0, 1]) {
    const g = new BarGlow(new THREE.SpriteMaterial({ map: glowTex, color: cols[side], transparent: true, depthWrite: false, blending: THREE.AdditiveBlending, opacity: 0 }));
    g.position.set((side ? 1 : -1) * bw * 0.32, y + bh * 1.2, z); g.renderOrder = 2; g.scale.setScalar(W * 1.6); g.userData.side = side; car.add(g);
  }
  const pool = new BarPool(new THREE.PlaneGeometry(W * 3.2, Lc * 1.5).rotateX(-Math.PI / 2), new THREE.MeshBasicMaterial({ map: glowTex, color: cols[0], transparent: true, depthWrite: false, blending: THREE.AdditiveBlending, opacity: 0, polygonOffset: true, polygonOffsetFactor: -4 }));
  pool.position.set(0, bb.min.y + 0.06, (bb.min.z + bb.max.z) / 2); pool.userData.cols = cols; pool.renderOrder = 1; car.add(pool);
}
function addBeacons(car, len, kind = 'police') { addBeacons0(car, len, kind); if (feature('emerg-lights')) emergLights(car, kind); }
function addBeacons0(car, len, kind) {
  if (!glowTex) { const c = document.createElement('canvas'); c.width = c.height = 64; const x = c.getContext('2d'), gr = x.createRadialGradient(32, 32, 1, 32, 32, 31); gr.addColorStop(0, 'rgba(255,255,255,1)'); gr.addColorStop(0.12, 'rgba(255,255,255,0.7)'); gr.addColorStop(0.4, 'rgba(255,255,255,0.18)'); gr.addColorStop(1, 'rgba(255,255,255,0)'); x.fillStyle = gr; x.fillRect(0, 0, 64, 64); glowTex = canvasTex(c); }
  car.userData.isCar = true; car.updateMatrixWorld(true);
  if (feature('sirens-real') && realSirens(car, kind)) return;   // моделът си има лентата/бурканите — светят те (assets/heavy/cars/sirens)
  if (feature('beacons2')) return addLightBar(car, kind);
  const bb = new THREE.Box3().setFromObject(car), W = bb.max.x - bb.min.x, y = bb.max.y + 0.06, z = (bb.min.z + bb.max.z) / 2 + len * 0.08, r = Math.max(0.07, W * 0.04);
  const geo = new THREE.SphereGeometry(r, 12, 8);
  for (const [k, sx, col] of [['r', -1, 0xff3030], ['b', 1, 0x3070ff]]) {
    const m = new Beacon(geo, BEACON[k]); m.position.set(sx * W * 0.18, y, z); m.scale.y = 0.7; m.userData.red = k === 'r'; m.userData.kind = kind; car.add(m);
    const g = new BeaconGlow(new THREE.SpriteMaterial({ map: glowTex, color: col, transparent: true, depthWrite: false, blending: THREE.AdditiveBlending, opacity: 0 })); g.position.copy(m.position); g.position.y += r; g.material.depthTest = true; g.renderOrder = 2; g.scale.setScalar(W * 0.6); g.userData.red = k === 'r'; car.add(g);
  }
}

// 💡 светлините на спешните коли (Лабораторията → emerg-lights): фарове + стопове и светло петно пред колата (като car-lights),
// по-голям ореол на сирените, цветни петна на пътя отляво/отдясно (редуват се с проблясъците), окраската леко свети нощем,
// пожарните — бели работни светлини отстрани, линейките — задни прожектори. Само емисивни материали и спрайтове — без истински светлини/сенки.
const nightK = () => truckLamps().front.emissiveIntensity;   // 0 денем … 1 нощем (daynight.js → NF_MATS)
// нощните петна и лампи — MeshBasic (без отблясъци денем), прозрачността следва нощта; всеки материал е с една сила k
let EL = null;
const elMats = () => EL || (EL = (() => {
  const mk = (col, k, map = glowTex) => { const m = new THREE.MeshBasicMaterial({ color: col, map, transparent: true, opacity: 0, depthWrite: false, blending: THREE.AdditiveBlending, polygonOffset: true, polygonOffsetFactor: -4 }); m.userData.k = k; return m; };
  return { front: mk(0xfff2d8, 1), rear: mk(0xff2010, 0.9), work: mk(0xfff4e0, 1), pool: mk(0xfff0d8, 0.32), scene: mk(0xffffff, 0.4), beam: mk(0xfff0d0, 0.75, carBeam().emissiveMap) };
})());
class ElNight extends THREE.Mesh { onBeforeRender() { const k = this.material.userData.k; if (k != null) this.material.opacity = nightK() * k; } }   // стоповете при спиране (traffic.js сменя материала) — без k
// фаровете на спешната кола: докато бурканите светят — мигат на смени ляво/дясно (по 0,25 s); иначе — като ElNight
// emerg-rhythm: фаровете мигат на смени само „от време на време“ и само докато сирените са включени — последните 1,5 s от всеки 5 s, смяна на 0,125 s;
// иначе светят нормално. Връща -1 (нормално) или 0/1 — коя страна свети сега
const wigNow = (car, t) => { if (!car || !beaconState(car, t)) return -1; if (!ER) return Math.floor(t * 4) % 2; const u = ((t + (car.id || 0) * 0.37) % 5 + 5) % 5; return u < 3.5 ? -1 : Math.floor((u - 3.5) / 0.125) % 2; };
class ElWig extends THREE.Mesh { onBeforeRender() { if (!this.userData.own) { this.material = this.material.clone(); this.userData.own = 1; } const car = carOf(this), t = performance.now() / 1000, w = wigNow(car, t);
  this.material.opacity = w >= 0 ? ((w + this.userData.side) % 2 ? 0.95 : 0.06) : nightK() * (this.material.userData.k ?? 1); } }
// car-lights2: истинският фар на спешната кола — като ElWig, но свети самата стена на модела (собствено копие на материала, извън NF_MATS)
class ElRealWig extends THREE.Mesh { onBeforeRender() { if (!this.userData.own) { this.material = this.material.clone(); this.userData.own = 1; } const car = carOf(this), t = performance.now() / 1000, w = wigNow(car, t);
  this.material.emissiveIntensity = w >= 0 ? ((w + this.userData.sideN) % 2 ? 6 : 0.1) : nightK() * LAMP_K.head; } }
class ElWash extends THREE.Sprite {   // цветното сияние върху каросерията — страната, която свети
  onBeforeRender() { if (!this.userData.own) { this.material = this.material.clone(); this.userData.own = 1; } const car = carOf(this); if (car) this.material.opacity = barLit(car, this.userData.side, 0, performance.now() / 1000) ? this.userData.k * (0.4 + 0.6 * nightK()) : 0; }
}
class ElPool extends THREE.Mesh {     // петно на пътя отстрани на колата, в цвета на своята страна
  onBeforeRender() { if (!this.userData.own) { this.material = this.material.clone(); this.userData.own = 1; } const car = carOf(this); if (car) this.material.opacity = barLit(car, this.userData.side, 0, performance.now() / 1000) ? 0.85 * (0.3 + 0.7 * nightK()) : 0; }
}
const LIVERY = new Map();   // материал на модела → копие, което нощем леко свети с текстурата си
function emergLights(car, kind) {
  car.userData.emergLit = 1; const R = realLamps(car); car.updateMatrixWorld(true);   // car-lights2: истинските фарове (възлите lamp_*)
  const bb = new THREE.Box3().setFromObject(car), s = bb.getSize(new THREE.Vector3()), W = s.x, len = s.z, cz = (bb.min.z + bb.max.z) / 2, y0 = bb.min.y, E = elMats();
  let cols = BAR_COL[kind] || BAR_COL.police; const glows = [];
  car.traverse(o => { if (o instanceof BarPool) cols = o.userData.cols; if (o instanceof BarGlow || o instanceof BeaconGlow) glows.push(o); else if (o.isMesh && !(o instanceof Beacon) && !(o instanceof BarPool)) {
    const ms = Array.isArray(o.material) ? o.material : [o.material], out = ms.map(m => { if (!m?.isMeshStandardMaterial || !m.map || m.transparent || m.emissive.getHex()) return m;
      let L = LIVERY.get(m); if (!L) { L = m.clone(); L.emissive.setHex(0xffffff); L.emissiveMap = m.map; L.emissiveIntensity = 0; L.userData.nfK = 0.13; NF_MATS.add(L); LIVERY.set(m, L); } return L; });
    o.material = Array.isArray(o.material) ? out : out[0]; } });
  for (const g of glows) g.scale.multiplyScalar(1.7);   // по-силен ореол
  car.traverse(o => { if (o instanceof BarPool) o.scale.set(1.3, 1, 1.5); });
  const g = new THREE.Group(); g.position.z = cz; car.add(g);
  addTruckLamps(g, len, W, y0 + Math.min(s.y * 0.38, 1.0));
  const LZ = car.userData.lens; if (LZ) for (const o of g.children) if (o.userData.lamp === 'front') o.position.set(Math.sign(o.position.x) * LZ[0] * W / 2, y0 + LZ[1] * s.y, len / 2 - LZ[2] * len + 0.03);   // точно върху фаровете на модела
  if (R) { lampsAt(g, R, cz); if (feature('emerg-wigwag')) R.head = R.head.map(q => { const w = new ElRealWig(q.geometry, q.material); w.name = q.name; w.position.copy(q.position); w.quaternion.copy(q.quaternion); w.scale.copy(q.scale); w.userData = { ...q.userData, sideN: idxBox(q).applyMatrix4(car.matrixWorld.clone().invert()).getCenter(new THREE.Vector3()).x > 0 ? 1 : 0 }; q.parent.add(w); q.removeFromParent(); return w; }); }   // фаровете на смени — самите стени
  for (const o of [...g.children]) if (o.userData.lamp === 'front' || o.userData.lamp === 'rear') {   // фаровете/стоповете — без отблясъци денем (MeshBasic); userData.lamp остава за traffic.js
    const front = o.userData.lamp === 'front' && feature('emerg-wigwag'), m = new (front ? ElWig : ElNight)(o.geometry, E[o.userData.lamp]); m.position.copy(o.position); m.rotation.copy(o.rotation); m.userData = front ? { ...o.userData, side: o.position.x > 0 ? 1 : 0 } : o.userData; g.add(m); g.remove(o); }   // фаровете — на смени при бурканите
  const beam = new ElNight(new THREE.PlaneGeometry(W * 2.2, len * 1.8), E.beam); beam.rotation.x = -Math.PI / 2; const hb = R && R.box('head'); beam.position.set(0, y0 + 0.06, (hb ? hb.max.z - cz : len / 2) + len * 0.9); beam.renderOrder = 2; g.add(beam);
  for (const side of [0, 1]) {
    const sx = side ? 1 : -1;
    const w = new ElWash(new THREE.SpriteMaterial({ map: glowTex, color: cols[side], transparent: true, depthWrite: false, blending: THREE.AdditiveBlending, opacity: 0 }));
    w.position.set(sx * W * 0.25, y0 + s.y * 0.75, 0); w.scale.setScalar(Math.max(W, s.y) * 2.6); w.userData = { side, k: 0.45 }; w.renderOrder = 2; g.add(w);
    const p = new ElPool(new THREE.PlaneGeometry(W * 2.4, len * 1.4).rotateX(-Math.PI / 2), new THREE.MeshBasicMaterial({ map: glowTex, color: cols[side], transparent: true, depthWrite: false, blending: THREE.AdditiveBlending, opacity: 0, polygonOffset: true, polygonOffsetFactor: -4 }));
    p.position.set(sx * W * 1.3, y0 + 0.07, 0); p.userData = { side }; p.renderOrder = 1; g.add(p);
  }
  const plate = (x, y, z, ry, k = 0.55) => { const m = new ElNight(new THREE.PlaneGeometry(k, k), E.work); m.position.set(x, y, z); m.rotation.y = ry; g.add(m); };
  const ground = (x, z, w, d, M = E.pool) => { const m = new ElNight(new THREE.PlaneGeometry(w, d).rotateX(-Math.PI / 2), M); m.position.set(x, y0 + 0.08, z); m.renderOrder = 1; g.add(m); };
  if (kind === 'fire') {   // работните светлини: по три отстрани, високо, и бяло петно на земята до колата
    for (const sx of [-1, 1]) { for (const f of [-0.3, 0, 0.3]) plate(sx * (W / 2 + 0.04), y0 + s.y * 0.62, f * len, sx * Math.PI / 2); ground(sx * (W / 2 + W * 0.7), 0, W * 1.4, len * 0.75); }
  } else if (kind === 'ambulance') {   // задните прожектори горе в ъглите + петно зад колата
    for (const sx of [-1, 1]) plate(sx * W * 0.4, y0 + s.y * 0.86, -len / 2 - 0.05, Math.PI, 0.45);
    ground(0, -len / 2 - len * 0.22, W * 1.6, len * 0.45, E.scene);
  }
  if (ER) erFlashers(car, kind, cols, R);
}
// emerg-rhythm: мигащите лампи отстрани и отзад (в ритъма на бурканите) и белият стробоскоп на решетката на линейките —
// залепени за каросерията (лъч към колата), не висят във въздуха; ако лъчът не уцели колата — лампа няма
class ElFlash extends THREE.Mesh { onBeforeRender() { if (!this.userData.own) { this.material = this.material.clone(); this.userData.own = 1; } const car = carOf(this); if (car) this.material.opacity = barLit(car, this.userData.side, 0, performance.now() / 1000) ? 1 : 0.05; } }
class ElStrobe extends THREE.Mesh { onBeforeRender() { if (!this.userData.own) { this.material = this.material.clone(); this.userData.own = 1; } const car = carOf(this), t = performance.now() / 1000;
  this.material.opacity = car && beaconState(car, t) && Math.floor(((t + (car.id || 0) * 0.37) % 1 + 1) % 1 * 24) % 4 === (this.userData.side ? 2 : 0) ? 1 : 0.04; } }
function erFlashers(car, kind, cols, R) {
  car.updateMatrixWorld(true); const meshes = []; car.traverse(o => { if (o.isMesh && o.visible && !(o.material?.blending === THREE.AdditiveBlending) && !(o instanceof Beacon)) meshes.push(o); });
  const bb = new THREE.Box3(); for (const m of meshes) bb.expandByObject(m); if (bb.isEmpty()) return; const s = bb.getSize(new THREE.Vector3()), c = bb.getCenter(new THREE.Vector3());
  const rc = new THREE.Raycaster(), inv = car.matrixWorld.clone().invert();
  const stick = (p, dir) => { rc.set(p.clone().addScaledVector(dir, -4), dir); rc.far = 8; const h = rc.intersectObjects(meshes, false)[0]; return h ? h.point.addScaledVector(dir, -0.012) : null; };
  // pol-side-fix (потребителят: „да, може“): лъчът минава през дупка (калника над колелото на NYPD) — още няколко опита малко встрани, после — ръбът на кутията
  const stick2 = (at, dir) => { let p = stick(at, dir); if (p || !feature('pol-side-fix')) return p;
    for (const [dy, dz] of [[-0.08, 0], [0.08, 0], [0, -0.12], [0, 0.08], [-0.12, -0.12], [0.06, -0.2]]) { p = stick(at.clone().add(new THREE.Vector3(0, dy * s.y, dz * s.z)), dir); if (p) return p; }
    return dir.y === 0 && dir.z === 0 ? new THREE.Vector3(dir.x > 0 ? bb.min.x : bb.max.x, at.y, at.z).addScaledVector(dir, -0.012) : null; };
  const lamp = (Cls, col, at, dir, w, h, side) => { const p = stick2(at, dir); if (!p) return; const m = new Cls(new THREE.PlaneGeometry(w, h), new THREE.MeshBasicMaterial({ color: col, transparent: true, opacity: 0, depthWrite: false, blending: THREE.AdditiveBlending, side: THREE.DoubleSide }));
    m.position.copy(p.applyMatrix4(inv)); m.lookAt(m.position.clone().add(dir.clone().negate())); m.userData.side = side; m.renderOrder = 3; car.add(m); };
  const X = new THREE.Vector3(1, 0, 0), Z = new THREE.Vector3(0, 0, 1), V = (x, y, z) => new THREE.Vector3(x, y, z);
  const H = kind === 'police' ? 0.6 : kind === 'fire' ? 0.8 : 0.75, ys = c.y - s.y / 2 + s.y * H, zs = kind === 'police' ? [0.3] : kind === 'fire' ? [-0.35, 0, 0.3] : [-0.35, 0.3];
  zs.forEach((f, i) => { lamp(ElFlash, cols[1], V(bb.min.x - 1, ys, c.z + f * s.z), X, 0.3, 0.08, 1 - i % 2); lamp(ElFlash, cols[0], V(bb.max.x + 1, ys, c.z + f * s.z), X.clone().negate(), 0.3, 0.08, i % 2); });   /* хоризонтална ивица по дължината */   /* лъчът е към колата; страната на ритъма се редува по дължината */
  const yr = c.y - s.y / 2 + s.y * (kind === 'police' ? 0.5 : 0.84);
  for (const sx of [-1, 1]) lamp(ElFlash, cols[sx < 0 ? 0 : 1], V(c.x + sx * s.x * 0.36, yr, bb.min.z - 1), Z, 0.26, 0.12, sx < 0 ? 0 : 1);   // отзад горе (предницата е към +z)
  // pol-grille (потребителят: „1 да“ — лампите в решетката и при полицията): американската полиция — същите два стробоскопа на решетката, в червено и синьо
  const polGrille = kind === 'police' && feature('pol-grille') && (!car.userData.polReg || car.userData.polReg.includes('am'));
  if (kind === 'ambulance' || polGrille) {   // „на решетката две светлини — флаш бързо бяло, премигващо постоянно“
    const hb = R && R.box('head'), yg = hb ? (hb.min.y + hb.max.y) / 2 + 0.06 : c.y - s.y / 2 + s.y * 0.36;
    for (const sx of [-1, 1]) lamp(ElStrobe, polGrille ? cols[sx < 0 ? 0 : 1] : 0xffffff, V(c.x + sx * s.x * 0.12, yg, bb.max.z + 1), Z.clone().negate(), 0.2, 0.07, sx < 0 ? 0 : 1);
  }
}
