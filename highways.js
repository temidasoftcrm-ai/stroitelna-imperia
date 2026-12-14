// highways.js — Фаза 4: строеж на магистрали (държавни поръчки).
// Данни за истинските български магистрали + 3D модел на участък, който се „строи“ по етапи.
// game.js ползва: HIGHWAYS, HW_STAGES, segmentQuote(km), HW_MODELS, buildHighwayView(A, opts).
import * as THREE from 'three';
import { NASHI_SGR2, BENZ_VAR, tyrgMat, loadBenz } from './nashityrg.js';   // ⛽ nashi-sgradi2
import { canvasTex } from './texdata.js';   // fac-data (T1): статичните платна → собствени данни (не се губят)
import { feature } from './lab/feature.js';
import { loadSigns, sign } from './roadsigns.js';
import { NF_MATS } from './nightfloors.js';   // daynight.js пали тези материали вечер (emissiveIntensity = нощта)
import { makeWater } from './water.js';
import { PN, pnRow, pnReveal } from './patnashi.js';   // 🛣️ nashi_pat=1 (14.12): разделителят, мантинелите и бариерите — нашите модули (InstancedMesh)
import { t as tr } from './i18n.js';   // 🌐 lang-en: надписите на платното (f9, част C)
const HW_FAIR = feature('hw-pay-fair');

// Истинските магистрали, разделени на участъци между градовете от картата
export const HIGHWAYS = [
  { id: 'A1', nm: 'Тракия', color: '#1e6fd9', segs: [['sofia', 'pazardzhik'], ['pazardzhik', 'plovdiv'], ['plovdiv', 'stz'], ['stz', 'burgas']] },
  { id: 'A2', nm: 'Хемус', color: '#1e6fd9', segs: [['sofia', 'pleven'], ['pleven', 'vt'], ['vt', 'shumen'], ['shumen', 'varna']] },
  { id: 'A3', nm: 'Струма', color: '#1e6fd9', segs: [['sofia', 'pernik'], ['pernik', 'blg']] },
  { id: 'A4', nm: 'Марица', color: '#1e6fd9', segs: [['stz', 'haskovo']] },
  { id: 'A5', nm: 'Черно море', color: '#1e6fd9', segs: [['varna', 'burgas']] },
  { id: 'A7', nm: 'Русе — В. Търново', color: '#1e6fd9', segs: [['ruse', 'vt']] },
  // международни коридори (до съседните държави)
  { id: 'E80', nm: 'Тракия — Истанбул', color: '#1e6fd9', intl: true, segs: [['haskovo', 'edirne'], ['edirne', 'istanbul']] },
  { id: 'E75', nm: 'Коридор 10 — Белград', color: '#1e6fd9', intl: true, segs: [['sofia', 'nis'], ['nis', 'belgrade']] },
  { id: 'E79', nm: 'Струма — Солун — Атина', color: '#1e6fd9', intl: true, segs: [['blg', 'thessaloniki'], ['thessaloniki', 'athens']] },
  { id: 'E85', nm: 'Дунав мост — Букурещ', color: '#1e6fd9', intl: true, segs: [['ruse', 'bucharest']] },
  { id: 'E87', nm: 'Черноморски — Констанца', color: '#1e6fd9', intl: true, segs: [['varna', 'constanta']] },
  { id: 'E871', nm: 'София — Скопие', color: '#1e6fd9', intl: true, segs: [['sofia', 'skopje']] },
];
export const segId = (hw, i) => `${hw.id}-${i}`;

// Етапи на строежа на участък. need: техника, която отива на трасето (не е в града, докато трае).
export const HW_STAGES = [
  { nm: 'Земни работи', ico: '🚜', need: { bulldozer: 1, grader: 1, truck: 2, crew: 1 } },
  { nm: 'Пътна основа', ico: '🪨', need: { grader: 1, roller: 1, truck: 2, crew: 1 } },
  { nm: 'Асфалт', ico: '🛣️', need: { paver: 1, roller: 2, truck: 1, crew: 2 } },
  { nm: 'Мантинели и табели', ico: '🚧', need: { marker: 1, crane: 1, crew: 2 } },
];
// старите нужди (без пътна техника) — за участъци, започнати преди нея, за да не блокират старите записи
export const HW_NEED_OLD = [{ loader: 2, truck: 2, crew: 1 }, { truck: 2, tractor: 1, crew: 1 }, { truck: 1, tractor: 1, crew: 2 }, { crew: 2, crane: 1 }];
// цялата пътна техника, нужна за един участък (максимумът по етапите)
export const HW_FLEET = HW_STAGES.reduce((o, st) => { for (const [k, n] of Object.entries(st.need)) o[k] = Math.max(o[k] || 0, n); return o; }, {});
export const HW_REP = 2;              // нужна репутация за държавни поръчки
export const TOLL_PER_KM_DAY = 6;     // основна тол такса, € на км на ден (расте с дължината на магистралата — виж hwToll в game.js)

// Цена, срок и материали за участък с дължина km (държавата плаща reward при завършване)
// ⚡ hw-pay-fair (тест нов играч 21.11): материалите на участъка са ~7 500 €/км (+доставка), а държавата плащаше 5 200 €/км + 60 000 € —
// всеки участък беше на загуба (96 км: 741 хил. материали срещу 560 хил.). Сега 9 400 €/км + 60 000 € (~+25% печалба). base — старата формула (аутобаните ×2,5 са на печалба и без това)
export function segmentQuote(km, base = false) {
  const reward = Math.round((km * (HW_FAIR && !base ? 9400 : 5200) + 60000) / 5000) * 5000;
  const days = Math.max(6, Math.round(km / 9));
  // материалите по етапи (ще се купуват през economy.js)
  const mats = [
    { gravel: Math.round(km * 40), sand: Math.round(km * 30) },
    { gravel: Math.round(km * 55), concrete: Math.round(km * 8) },
    { concrete: Math.round(km * 10), sand: Math.round(km * 20) },
    { steel: Math.round(km * 1.2), concrete: Math.round(km * 3) },
  ];
  return { reward, days, mats, toll: Math.round(km * TOLL_PER_KM_DAY) };
}

// Модели, които трябва да са заредени в A (от assets/highway/ и assets/vehicles/)
export const HW_MODELS = {
  highway: ['road-straight-barrier', 'light-curved-double', 'sign-highway-wide', 'bridge-pillar-wide', 'road-bridge', 'construction-barrier', 'construction-light'],
};

// ---------------------------------------------------------------- машини за асфалта (процедурни)
const YEL = new THREE.MeshStandardMaterial({ color: 0xffb300, roughness: 0.55 });
const DARK = new THREE.MeshStandardMaterial({ color: 0x2a2a2c, roughness: 0.8 });
const STEEL = new THREE.MeshStandardMaterial({ color: 0x9aa0a6, roughness: 0.35, metalness: 0.7 });
const box = (w, h, d, m, x, y, z, g) => { const o = new THREE.Mesh(new THREE.BoxGeometry(w, h, d), m); o.position.set(x, y, z); o.castShadow = true; o.receiveShadow = true; g.add(o); return o; };
// кабина без стени: 4 стойки + покрив (ROPS)
function canopy(g, x, y, z, w, d, h) {
  for (const [sx, sz] of [[-1, -1], [1, -1], [-1, 1], [1, 1]]) box(0.1, h, 0.1, DARK, x + sx * w / 2, y + h / 2, z + sz * d / 2, g);
  box(w + 0.3, 0.12, d + 0.3, YEL, x, y + h, z, g);
}
// асфалтополагач: бункер отпред, вериги, платформа на оператора, широка плоча (screed) отзад през цялото платно
function makePaver(laneW) {
  const g = new THREE.Group();
  for (const sx of [-1, 1]) box(0.6, 0.8, 4.2, DARK, sx * 1.25, 0.4, 0.4, g);                    // вериги
  box(2.8, 1.2, 3.4, YEL, 0, 1.3, 0.3, g);                                                       // тяло
  // бункер за асфалт (отворен отгоре, с наклонени крила) — отпред
  box(3.2, 0.15, 1.9, YEL, 0, 1.05, 2.9, g);
  for (const sx of [-1, 1]) { const w = box(0.12, 1.1, 1.9, YEL, sx * 1.55, 1.6, 2.9, g); w.rotation.z = sx * 0.35; }
  box(3.2, 0.9, 0.12, YEL, 0, 1.5, 3.85, g);
  const load = box(2.6, 0.5, 1.6, new THREE.MeshStandardMaterial({ color: 0x151515, roughness: 0.9 }), 0, 1.35, 2.9, g);   // горещ асфалт в бункера
  load.castShadow = false;
  // платформа и покрив на оператора, конзола и седалка
  box(2.6, 0.12, 1.4, DARK, 0, 1.95, -0.7, g);
  box(0.5, 0.6, 0.5, DARK, -0.6, 2.3, -0.8, g);
  box(0.8, 0.5, 0.3, DARK, 0.4, 2.25, -0.3, g);
  canopy(g, 0, 2.0, -0.7, 2.4, 1.6, 1.6);
  // ауспух и маяк
  box(0.12, 1.2, 0.12, DARK, 1.0, 2.5, 0.9, g);
  const beacon = box(0.22, 0.2, 0.22, new THREE.MeshStandardMaterial({ color: 0xff8a00, emissive: 0xff6a00, emissiveIntensity: 1 }), 0, 3.75, -0.7, g);
  beacon.castShadow = false;
  // широка изглаждаща плоча отзад — покрива цялото платно
  box(laneW - 0.4, 0.45, 0.9, YEL, 0, 0.35, -1.9, g);
  box(laneW - 0.4, 0.1, 1.0, STEEL, 0, 0.08, -1.95, g);
  for (const sx of [-1, 1]) box(0.12, 0.9, 1.0, YEL, sx * (laneW / 2 - 0.2), 0.5, -1.9, g);    // странични щитове
  return g;
}
// тандемен валяк: два стоманени барабана, жълто шаси, ROPS с покрив
function makeRoller() {
  const g = new THREE.Group(), drums = [];
  for (const sz of [-1, 1]) {
    const d = new THREE.Mesh(new THREE.CylinderGeometry(0.75, 0.75, 1.9, 24), STEEL);
    d.rotation.z = Math.PI / 2; d.position.set(0, 0.75, sz * 1.35); d.castShadow = true; g.add(d); drums.push(d);
    box(2.1, 0.5, 0.25, YEL, 0, 1.25, sz * 1.35, g);                                              // капак над барабана
  }
  box(1.6, 0.9, 1.6, YEL, 0, 1.55, 0, g);                                                          // шаси/двигател
  box(1.2, 0.12, 1.1, DARK, 0, 2.05, 0, g);
  box(0.5, 0.5, 0.45, DARK, 0, 2.35, 0.1, g);
  canopy(g, 0, 2.05, 0, 1.5, 1.3, 1.5);
  g.userData.drums = drums;
  return g;
}

// ---------------------------------------------------------------- 3D изглед на участък
// Права отсечка с дължина LEN по оста Z: насип → чакъл → асфалт → оборудване. По средата — мост над река.
const CW = 9, MED = 3;     // ширина на платно и на разделителя (м)
const AB_CW = 14.4, AB_MED = 4;   // аутобан: 4 ленти × 3,6 м на посока, разделител 4 м
// асфалтът на аутобана: платно 14,4 × 10 м с бели ръбове и 3 прекъснати линии между лентите
let abLaneM = null;
const abLaneMat = () => abLaneM || (abLaneM = (() => {
  const c = document.createElement('canvas'); c.width = 288; c.height = 200; const x = c.getContext('2d');
  x.fillStyle = '#3a3c40'; x.fillRect(0, 0, 288, 200);
  for (let k = 0; k < 900; k++) { x.fillStyle = `rgba(${Math.random() < 0.5 ? '0,0,0' : '255,255,255'},0.05)`; x.fillRect(Math.random() * 288, Math.random() * 200, 2, 2); }
  x.fillStyle = '#f2f2f2'; x.fillRect(4, 0, 5, 200); x.fillRect(279, 0, 5, 200);   // ръбовете (плътни)
  for (let l = 1; l < 4; l++) for (let y = 0; y < 200; y += 100) x.fillRect(l * 72 - 2, y + 20, 4, 60);   // между лентите (прекъснати)
  const t = canvasTex(c); t.colorSpace = THREE.SRGBColorSpace; t.anisotropy = 4;
  return new THREE.MeshStandardMaterial({ map: t, roughness: 0.9 });
})());
const abRailMat = new THREE.MeshStandardMaterial({ color: 0xb8bcc2, roughness: 0.4, metalness: 0.6 });
// синя табела (аутобан) с текст
function abBoard(lines, w = 12, h = 3.6) {
  lines = lines.map(l => tr(l));
  const c = document.createElement('canvas'); c.width = 640; c.height = Math.round(640 * h / w); const x = c.getContext('2d');
  x.fillStyle = '#1d4fa8'; x.fillRect(0, 0, c.width, c.height); x.strokeStyle = '#fff'; x.lineWidth = 8; x.strokeRect(10, 10, c.width - 20, c.height - 20);
  x.fillStyle = '#fff'; x.textAlign = 'center'; x.textBaseline = 'middle';
  lines.forEach((ln, i) => { x.font = `bold ${i ? 46 : 64}px system-ui`; x.fillText(ln, c.width / 2, c.height * (lines.length === 1 ? 0.5 : 0.3 + i * 0.42), c.width - 40); });
  const t = canvasTex(c); t.colorSpace = THREE.SRGBColorSpace;
  const m = new THREE.MeshBasicMaterial({ map: t });
  const back = new THREE.Mesh(new THREE.PlaneGeometry(w, h), new THREE.MeshStandardMaterial({ color: 0x8a9096, metalness: 0.4 })); back.rotation.y = Math.PI; back.position.z = -0.02;
  const o = new THREE.Mesh(new THREE.PlaneGeometry(w, h), m); o.add(back); return o;
}
// пътен възел встрани от града (−x): друг аутобан тръгва настрани, с две криви отбивки (изход/вход) и портални табели преди него
function abExit(g, gear, { W, cw, med, z0, LEN, H, zE, name, exitTo }) {
  const y = H() + 0.03, SW = cw * 2 + med, R = 38, x0 = -W / 2, STUB = 220, add = (o, z) => { o.userData.z = z; g.add(o); gear.push(o); };
  // другият аутобан: две платна по −x
  for (let d = 0; d < STUB; d += 10) for (const sd of [-1, 1]) {
    const a = new THREE.Mesh(new THREE.PlaneGeometry(cw, 10), abLaneMat()); a.rotation.x = -Math.PI / 2; a.rotation.z = Math.PI / 2 + (sd > 0 ? Math.PI : 0); a.position.set(x0 - R * 0.6 - d - 5, y - 0.005, zE + sd * (cw + med) / 2); add(a, zE);
  }
  { const m = new THREE.Mesh(new THREE.BoxGeometry(STUB, 0.9, 0.6), new THREE.MeshStandardMaterial({ color: 0xd8d8d0, roughness: 0.8 })); m.position.set(x0 - R * 0.6 - STUB / 2, y + 0.45, zE); add(m, zE); }
  // криви отбивки (четвърт кръг, 7 м широки): от външния ръб на платното към другия аутобан
  const rampM = new THREE.MeshStandardMaterial({ color: 0x3a3c40, roughness: 0.9 });
  for (const sd of [-1, 1]) {
    const cz = zE + sd * (SW / 2 + R), rg = new THREE.RingGeometry(R - 3.5, R + 3.5, 28, 1, sd < 0 ? -Math.PI / 2 : 0, Math.PI / 2);
    const r = new THREE.Mesh(rg, rampM); r.rotation.x = -Math.PI / 2; r.position.set(x0 - R, y - 0.01, cz); add(r, cz);
    const edge = new THREE.Mesh(new THREE.RingGeometry(R + 3.3, R + 3.6, 28, 1, sd < 0 ? -Math.PI / 2 : 0, Math.PI / 2), new THREE.MeshBasicMaterial({ color: 0xf2f2f2 }));
    edge.rotation.x = -Math.PI / 2; edge.position.set(x0 - R, y + 0.005, cz); add(edge, cz);
  }
  // портални табели над платното откъм възела: 1000 м и при самия изход; отстрани — „Изход“
  const gantry = (z, lines) => {
    const post = new THREE.MeshStandardMaterial({ color: 0x8a9096, metalness: 0.5, roughness: 0.5 });
    for (const xx of [-W / 2 - 1, -med / 2 - 0.5]) { const p = new THREE.Mesh(new THREE.BoxGeometry(0.5, 8.5, 0.5), post); p.position.set(xx, y + 4.25, z); add(p, z); }
    const beam = new THREE.Mesh(new THREE.BoxGeometry(cw + 2, 0.5, 0.5), post); beam.position.set(-(cw + med) / 2, y + 8.3, z); add(beam, z);
    const b = abBoard(lines, cw - 1, 3.2); b.rotation.y = Math.PI; b.position.set(-(cw + med) / 2, y + 6.4, z - 0.3); add(b, z);   // към идващите коли (карат към +z)
  };
  gantry(zE - SW / 2 - R - 110, [`${name} ⬋ ${exitTo || 'Възел'}`, 'Изход 1000 м']);
  gantry(zE - SW / 2 - R - 20, [`⬋ ${name}`, exitTo || 'Изход']);
  const ex = abBoard(['⬋ Изход'], 4, 1.4); ex.position.set(x0 - 3, y + 2.6, zE - SW / 2 - R + 4); ex.rotation.y = Math.PI; add(ex, zE);
  const exP = new THREE.Mesh(new THREE.BoxGeometry(0.2, 2.4, 0.2), new THREE.MeshStandardMaterial({ color: 0x8a9096 })); exP.position.set(x0 - 3, y + 1.2, zE - SW / 2 - R + 4); add(exP, zE);
}
const RIVER_W = 26;
// крайпътен комплекс (Лабораторията → hw-service): откъм −x (посоката към +z) — забавителна лента, отбивка към паркинг
// с бензиностанция (истинските модели на играта), тревен остров и обратно включване. Връща пътя за колите (hwtraffic.js):
// { z0, z1, zs, xE, lotX } — в координатите на изгледа (z по оста, x напреки)
const SVC_L = 160, SVC_GAS = ['gas-big', 'gas-green', 'gas-lowpoly'];
function serviceArea(g, gear, A, { W, H, zs, py: pyNear = false }) {
  const y = H() + 0.04, xE = -W / 2, z0 = zs - SVC_L / 2, z1 = zs + SVC_L / 2, lotX = xE - 20, add = (o, z = zs) => { o.userData.z = z; g.add(o); gear.push(o); return o; };
  const poly = (pts, mat, yy) => { const sh = new THREE.Shape(pts.map(([x, z]) => new THREE.Vector2(x, -z))), m = new THREE.Mesh(new THREE.ShapeGeometry(sh), mat); m.rotation.x = -Math.PI / 2; m.position.y = yy; m.receiveShadow = true; return m; };
  // асфалтът: лента, отбивка, паркинг, отбивка, лента — един многоъгълник; островът е отгоре
  add(poly([[xE, z0], [xE - 4.5, z0 + 32], [xE - 16, z0 + 52], [xE - 54, z0 + 52], [xE - 54, z1 - 52], [xE - 16, z1 - 52], [xE - 4.5, z1 - 32], [xE, z1]], new THREE.MeshStandardMaterial({ color: 0x6a6d72, roughness: 0.9 }), y));   // като плочките на магистралата
  add(poly([[xE - 5.6, z0 + 38], [xE - 14, z0 + 54], [xE - 14, z1 - 54], [xE - 5.6, z1 - 38]], new THREE.MeshStandardMaterial({ color: 0x6f9a4e, roughness: 1 }), y + 0.04));
  add(poly([[xE - 0.2, z0 + 6], [xE - 0.5, z0 + 30], [xE - 0.8, z0 + 30]], new THREE.MeshBasicMaterial({ color: 0xf2f2f2 }), y + 0.02));   // клинът на отбивката
  // местата на паркинга: бели черти покрай далечния ръб
  const lineM = new THREE.MeshBasicMaterial({ color: 0xeeeeee });
  for (let z = z0 + 56; z <= z1 - 56; z += 4) { const l = new THREE.Mesh(new THREE.PlaneGeometry(5.5, 0.15), lineM); l.rotation.x = -Math.PI / 2; l.position.set(xE - 51, y + 0.02, z); add(l); }
  // бензиностанцията: първият одобрен модел, ~26 м, с навеса към паркинга
  const gk = SVC_GAS.find(n => A[n]), G2 = feature('hw-gas2');
  if (G2 && NASHI_SGR2) {   // ⛽ nashi-sgradi2: магистралната — нашият вариант 4 (40 × 32 м: голям навес, 4 острова, навес и паркоместа за камиони)
    const gs = new THREE.Group(); gs.position.set(xE - 40, y - 0.04, zs); add(gs);   // островите — успоредни на алеята; лентите между тях при xE − 45,7 / − 40 / − 34,3 (hwtraffic.js)
    const ld = url => import('three/addons/loaders/GLTFLoader.js').then(({ GLTFLoader }) => new GLTFLoader().loadAsync(url));
    loadBenz(ld, BENZ_VAR['gas-hw2']).then(g => { NF_MATS.add(tyrgMat()); gs.add(g.scene); }).catch(e => console.warn('nashi benz hw', e));
  } else if (G2) {   // ⛽ hw-gas2 (T1): бензиностанцията на потребителя (Meshy AI, Темидасофт; 20 × 23 м — по колите: колонката ~2,7 м, под навеса ~3 м): навесът — над колонките (xE − 30, където спират колите
    // в hwtraffic.js), магазинът — към паркинга; нощем светят панелите под навеса и пилонът с цените (NF_MATS), под навеса — светло петно
    const gs = new THREE.Group(); gs.position.set(xE - 34.5, y - 0.04, zs); gs.rotation.y = Math.PI / 2; add(gs);   // островите с колонките — успоредни на алеята; лентата между тях — при xE − 30 (там спират колите, hwtraffic.js)
    import('three/addons/loaders/GLTFLoader.js').then(({ GLTFLoader }) => new GLTFLoader().loadAsync('assets/_svaleni/gas/gas-hw2.glb')).then(gl => {
      const lit = {}; gl.scene.traverse(o => { if (!o.isMesh) return; o.castShadow = o.receiveShadow = true;
        if (o.name === 'price_sign') {   // таблото: кубът от Blender е с развивка-кръст (текстурата излизаше изрязана) — нова кутия със същия размер и пълно UV на всяка страна; цените — четливо, светят нощем
          o.geometry.computeBoundingBox(); const bb = o.geometry.boundingBox, sz = bb.getSize(new THREE.Vector3()), c = bb.getCenter(new THREE.Vector3());
          const pc = document.createElement('canvas'); pc.width = 256; pc.height = 640; const q = pc.getContext('2d'); q.fillStyle = '#0d1a2b'; q.fillRect(0, 0, 256, 640); q.fillStyle = '#f5b400'; q.fillRect(0, 0, 256, 150); q.fillStyle = '#0d1a2b'; q.font = 'bold 110px system-ui'; q.textAlign = 'center'; q.fillText('⛽', 128, 118);
          [['A95', '1.39'], ['A100', '1.55'], [tr('Дизел'), '1.35'], ['LPG', '0.69']].forEach(([a, v], k) => { const yy = 230 + k * 112;   /* € (не лв.) */ q.fillStyle = '#ffffff'; q.font = 'bold 44px system-ui'; q.textAlign = 'left'; q.fillText(a, 14, yy); q.fillStyle = '#ffc020'; q.font = 'bold 64px system-ui'; q.textAlign = 'right'; q.fillText(v, 244, yy + 4); });
          const pt = canvasTex(pc); pt.colorSpace = THREE.SRGBColorSpace; pt.anisotropy = 4;
          o.geometry = new THREE.BoxGeometry(sz.x, sz.y, sz.z).translate(c.x, c.y, c.z); o.material = new THREE.MeshStandardMaterial({ map: pt, emissive: 0xffffff, emissiveMap: pt, emissiveIntensity: 0, roughness: 0.6 }); o.material.userData.nfK = 1.2; NF_MATS.add(o.material); return; }
        const m = o.material, k = /^canopy_light/.test(o.name) ? 5 : /^canopy_band/.test(o.name) ? 1.8 : 0;   // панелите под навеса и лентата по челото му: денем — сиви, нощем светят (emissive × нощта)
        if (k && m) { if (!lit[m.uuid]) { m.emissiveIntensity = 0; m.userData.nfK = k; NF_MATS.add(m); lit[m.uuid] = 1; } o.castShadow = false; } });
      gs.add(gl.scene);
    }).catch(e => console.warn('hw-gas2', e));
    for (const [dx, dz] of [[0, -3], [0, 9]]) { const pl = new THREE.Mesh(new THREE.PlaneGeometry(14, 12), hwPoolMat()); pl.rotation.x = -Math.PI / 2; pl.position.set(xE - 30 + dx, y + 0.68, zs + dz); pl.renderOrder = 3; add(pl); }   // светлото петно — под целия навес (над плочата на станцията)   // светлото петно под навеса
  } else if (gk) {
    const o = clone(A, gk, 1); o.updateMatrixWorld(true); const sz = new THREE.Box3().setFromObject(o).getSize(new THREE.Vector3());
    o.scale.setScalar(26 / Math.max(sz.x, sz.z)); o.rotation.y = -Math.PI / 2; o.position.set(xE - 38, y - 0.04, zs); add(o);
  }
  // пилон с цените и табела 500 м преди отбивката
  const cv = document.createElement('canvas'); cv.width = 160; cv.height = 400; const x = cv.getContext('2d');
  x.fillStyle = '#123'; x.fillRect(0, 0, 160, 400); x.fillStyle = '#f5b400'; x.fillRect(0, 0, 160, 110); x.fillStyle = '#123'; x.font = 'bold 74px system-ui'; x.textAlign = 'center'; x.fillText('⛽', 80, 82);
  x.fillStyle = '#fff'; x.font = 'bold 30px system-ui'; [['A95', '2.65'], ['A100', '2.95'], [tr('Дизел'), '2.55'], ['LPG', '1.29']].forEach(([a, b], k) => { x.textAlign = 'left'; x.fillText(a, 10, 160 + k * 66); x.textAlign = 'right'; x.fillStyle = '#ffd54a'; x.fillText(b, 152, 160 + k * 66); x.fillStyle = '#fff'; });
  const tx = canvasTex(cv); tx.colorSpace = THREE.SRGBColorSpace;
  const py = new THREE.Mesh(new THREE.BoxGeometry(4, 10, 0.6), [0, 0, 0, 0, 1, 1].map(k => k ? new THREE.MeshBasicMaterial({ map: tx }) : new THREE.MeshStandardMaterial({ color: 0x223344 })));
  if (G2) { }   // hw-gas2: пилонът е в модела
  else if (pyNear) { py.position.set(xE - 10, y + 5, zs - 6); py.castShadow = true; add(py, zs - 6); }   // hw-link: на тревния остров срещу колонките (не на ръба на насипа)
  else { py.position.set(xE - 9, y + 5, z0 + 26); py.castShadow = true; add(py, z0 + 26); }
  const b = abBoard(['⛽ 🍴 P', '500 м'], 5, 2.6); b.rotation.y = Math.PI; b.position.set(xE - 2.5, y + 3.4, z0 - 200); add(b, z0 - 200);
  const bp = new THREE.Mesh(new THREE.BoxGeometry(0.2, 3.4, 0.2), new THREE.MeshStandardMaterial({ color: 0x8a9096 })); bp.position.set(xE - 2.5, y + 1.7, z0 - 200); add(bp, z0 - 200);
  // нощем: две лампи над паркинга
  for (const z of [zs - 22, zs + 22]) {
    const p = new THREE.Mesh(new THREE.BoxGeometry(0.3, 9, 0.3), new THREE.MeshStandardMaterial({ color: 0x777777 })); p.position.set(lotX + 4, y + 4.5, z); add(p);
    const h = new THREE.Mesh(new THREE.BoxGeometry(2.2, 0.3, 0.8), hwLampMat()); h.position.set(lotX + 3, y + 9, z); add(h);
    const pl = new THREE.Mesh(new THREE.PlaneGeometry(22, 22), hwPoolMat()); pl.rotation.x = -Math.PI / 2; pl.position.set(lotX + 2, y + 0.08, z); pl.renderOrder = 2; add(pl);
  }
  return { z0, z1, zs, xE, lotX };
}

// плочката без външната мантинела (страна sd: триъгълниците в крайните 5 % по x) — геометрията се пази за всички плочки
const RAIL_CUT = new Map();
function railCut(t, sd) {
  t.traverse(m => { if (!m.isMesh) return; const k = m.geometry.uuid + sd; if (!RAIL_CUT.has(k)) { const g0 = m.geometry.index ? m.geometry.toNonIndexed() : m.geometry, P = g0.attributes.position; g0.computeBoundingBox(); const bb = g0.boundingBox, lim = sd > 0 ? bb.max.x - 0.05 * (bb.max.x - bb.min.x) : bb.min.x + 0.05 * (bb.max.x - bb.min.x), keep = [];
    for (let f = 0; f < P.count; f += 3) { const cx = (P.getX(f) + P.getX(f + 1) + P.getX(f + 2)) / 3; if (sd > 0 ? cx < lim : cx > lim) keep.push(f, f + 1, f + 2); }
    const r = new THREE.BufferGeometry(); for (const [nm, a] of Object.entries(g0.attributes)) { const arr = new a.array.constructor(keep.length * a.itemSize); keep.forEach((i, j) => { for (let c = 0; c < a.itemSize; c++) arr[j * a.itemSize + c] = a.getComponent(i, c); }); r.setAttribute(nm, new THREE.BufferAttribute(arr, a.itemSize, a.normalized)); }
    r.computeBoundingSphere(); RAIL_CUT.set(k, r); }
    m.geometry = RAIL_CUT.get(k); });
}
function clone(A, n, s) {
  const o = A[n].scene.clone(true);
  o.scale.setScalar(s);
  o.traverse(m => { if (m.isMesh) { m.castShadow = true; m.receiveShadow = true; } });
  return o;
}
// прави нещо видимо само до текущия фронт на строежа
function reveal(list, front) { for (const o of list) if (o.userData.zs) pnReveal(o, front); else o.visible = o.userData.z <= front; }   // nashi_pat: редица инстанции — до фронта

// opts: { len = 240, river = true, ground = true, title, service } — без река/терен може да се сложи покрай град; service — z на крайпътния комплекс
// изходи към града (Лабораторията → hw-ramps): пътят от града минава ПОД магистралата (тя се вдига като над релсите — opts.over);
// откъм града (посоката −z) — изход и вход направо към южната улица на града (Т-кръстовища); от далечната страна (посоката +z) —
// полу-диамант: изход и вход към Т-кръстовище на пътя под магистралата. Всичко е на нивото на земята (не се вдига с надлеза).
// { cx — къде е пътят от града (z по оста), xs — оста на южната улица на града (x напреки, откъм +x), xr — дясната лента } →
// { group, paths: { nearOff, nearOn, farOff, farOn } } — пътищата за колите (hwtraffic.js) в координатите на изгледа [x, z]
const rSmooth = P => { const out = []; for (let i = 0; i < P.length - 1; i++) { const p0 = P[Math.max(0, i - 1)], p1 = P[i], p2 = P[i + 1], p3 = P[Math.min(P.length - 1, i + 2)], n = Math.max(2, Math.ceil(Math.hypot(p2[0] - p1[0], p2[1] - p1[1]) / 2)); for (let k = 0; k < n; k++) { const t = k / n, t2 = t * t, t3 = t2 * t; out.push([0, 1].map(j => 0.5 * (2 * p1[j] + (-p0[j] + p2[j]) * t + (2 * p0[j] - 5 * p1[j] + 4 * p2[j] - p3[j]) * t2 + (-p0[j] + 3 * p1[j] - 3 * p2[j] + p3[j]) * t3))); } } out.push(P[P.length - 1]); return out; };
// пътищата на рампите (без three — и за теста): { paths, ramps: [pts…] (асфалтът на рампите), xT }
// lanes (hw-link): със забавителна/ускорителна лента покрай платното (~75 м, по рамото на разширения насип), после рампата слиза;
// началото на изходите (cx ± 330) и краят на входовете (cx − 290 / cx + 330) са същите — колите (hwtraffic.js) отбиват и се вливат там
// blvd (hw-link, градовете с план): изходът и входът се отделят направо от улицата на града (булеварда) с лек завой — без „южната улица“
export function rampPaths(W, cx, xs, xr, lanes = false, blvd = false, clover = false) {
  const xe = W / 2, xT = -(xe + 30), lane = 1.75, ramps = [], ramp = P => { const pts = rSmooth(P); ramps.push(pts); return pts; }, xl = xe + 1.8;
  const xb = xs + 12, paths = lanes && blvd ? {
    nearOff: ramp([[xr, cx + 330], [xl, cx + 292], [xl, cx + 215], [xe + 4, cx + 112], [xe + 8, cx + 60], [xs - 8, cx + 17], [xs, cx + 6], [xb, cx + 3]]).concat(rSmooth([[xb, cx + 3], [xb + 30, cx + 3]]).slice(1)),
    nearOn: rSmooth([[xb + 30, cx - 3], [xb, cx - 3]]).concat(ramp([[xb, cx - 3], [xs, cx - 6], [xs - 8, cx - 17], [xe + 8, cx - 60], [xe + 4, cx - 112], [xl, cx - 165], [xl, cx - 245], [xr, cx - 290]]).slice(1)),
    farOff: ramp([[-xr, cx - 330], [-xl, cx - 292], [-xl, cx - 215], [-(xe + 9), cx - 160], [xT - 6, cx - 70], [xT - 6, cx - 12]]).concat(rSmooth([[xT - 6, cx - 12], [xT - 3, cx - 3], [xT + 4, cx + lane], [xb + 30, cx + lane]]).slice(1)),
    farOn: rSmooth([[xb + 30, cx - lane], [xT + 4, cx - lane], [xT - 3, cx + 3], [xT - 6, cx + 12]]).concat(ramp([[xT - 6, cx + 12], [xT - 6, cx + 70], [-(xe + 9), cx + 160], [-xl, cx + 215], [-xl, cx + 290], [-xr, cx + 330]]).slice(1)),
  } : lanes ? {
    nearOff: ramp([[xr, cx + 330], [xl, cx + 292], [xl, cx + 215], [xe + 6, cx + 172], [xs - 9, cx + 120], [xs - 4.5, cx + 95]]).concat(rSmooth([[xs - 4.5, cx + 95], [xs, cx + 91], [xs + lane, cx + 84], [xs + lane, cx + 40]]).slice(1)),
    nearOn: rSmooth([[xs + lane, cx - 30], [xs + lane, cx - 52], [xs, cx - 58]]).concat(ramp([[xs - 4.5, cx - 62], [xs - 9, cx - 82], [xe + 6, cx - 128], [xl, cx - 165], [xl, cx - 245], [xr, cx - 290]]).slice(1)),
    farOff: ramp([[-xr, cx - 330], [-xl, cx - 292], [-xl, cx - 215], [-(xe + 9), cx - 160], [xT - 6, cx - 70], [xT - 6, cx - 12]]).concat(rSmooth([[xT - 6, cx - 12], [xT - 3, cx - 3], [xT + 4, cx + lane], [xs - 6, cx + lane], [xs + lane, cx + 6], [xs + lane, cx + 40]]).slice(1)),
    farOn: rSmooth([[xs + lane, cx - 40], [xs + lane, cx - 8], [xs - 6, cx - lane], [xT + 4, cx - lane], [xT - 3, cx + 3], [xT - 6, cx + 12]]).concat(ramp([[xT - 6, cx + 12], [xT - 6, cx + 70], [-(xe + 9), cx + 160], [-xl, cx + 215], [-xl, cx + 290], [-xr, cx + 330]]).slice(1)),
  } : {
    // откъм града: изход от посоката −z → Т с южната улица (завой наляво към западната лента на улицата)
    nearOff: ramp([[xr, cx + 330], [xe + 1.8, cx + 272], [xe + 5.5, cx + 235], [xe + 9, cx + 190], [xs - 9, cx + 120], [xs - 4.5, cx + 95]]).concat(rSmooth([[xs - 4.5, cx + 95], [xs, cx + 91], [xs + lane, cx + 84], [xs + lane, cx + 40]]).slice(1)),
    // вход от южната улица (западната лента) → посоката −z
    nearOn: rSmooth([[xs + lane, cx - 30], [xs + lane, cx - 52], [xs, cx - 58]]).concat(ramp([[xs - 4.5, cx - 62], [xs - 9, cx - 82], [xe + 9, cx - 150], [xe + 5.5, cx - 195], [xe + 1.8, cx - 232], [xr, cx - 290]]).slice(1)),
    // далечната страна: изход от посоката +z → Т-то → наляво под магистралата към града
    farOff: ramp([[-xr, cx - 330], [-(xe + 1.8), cx - 272], [-(xe + 5.5), cx - 235], [-(xe + 12), cx - 170], [xT - 6, cx - 70], [xT - 6, cx - 12]]).concat(rSmooth([[xT - 6, cx - 12], [xT - 3, cx - 3], [xT + 4, cx + lane], [xs - 6, cx + lane], [xs + lane, cx + 6], [xs + lane, cx + 40]]).slice(1)),
    // от града под магистралата → Т-то → наляво по входа → посоката +z
    farOn: rSmooth([[xs + lane, cx - 40], [xs + lane, cx - 8], [xs - 6, cx - lane], [xT + 4, cx - lane], [xT - 3, cx + 3], [xT - 6, cx + 12]]).concat(ramp([[xT - 6, cx + 12], [xT - 6, cx + 70], [-(xe + 12), cx + 170], [-(xe + 5.5), cx + 235], [-(xe + 1.8), cx + 272], [-xr, cx + 330]]).slice(1)),
  };
  if (clover) {   // 🍀 nashi-detelina (1.12): частична детелина — отвъд магистралата (−x, нивите) две примки за левите завои; откъм града — досегашните рампи
    // примката: 270° надясно, R = 45 м; изходът (от платното +z) — в квадранта (−x, +z), входът (към платното +z) — в (−x, −z); височината — rampY + надлезът (o.over)
    const R = 45, G = 8, Lx = -(xe + G + R), Za = cx + R + lane, Zb = cx - R - lane, arcP = (ox, oz, a0, a1, n = 28) => Array.from({ length: n + 1 }, (_, k) => [ox + R * Math.cos(a0 + (a1 - a0) * k / n), oz + R * Math.sin(a0 + (a1 - a0) * k / n)]);
    const tail = [[xs - 6, cx + lane], [xs + lane, cx + 6], [xs + lane, cx + 40]], head = [[xs + lane, cx - 40], [xs + lane, cx - 8], [xs - 6, cx - lane]];
    ramps.splice(2, 2);   // старите далечни рампи (към Т-то) — не
    const rOff = ramp([[-xr, cx - 330], [-xl, cx - 292], [-xl, cx - 120], [-xl, cx - 10], [-(xe + 3), Za - 30], [-(xe + G), Za - 6], ...arcP(Lx, Za, 0, 1.5 * Math.PI).slice(1)]);
    paths.farOff = rOff.concat(rSmooth([[Lx, cx + lane], [Lx + 20, cx + lane], ...tail]).slice(1));
    const rOn = ramp([...arcP(Lx, Zb, 0.5 * Math.PI, 2 * Math.PI), [-(xe + G), Zb + 6], [-(xe + 3), Zb + 30], [-xl, cx + 10], [-xl, cx + 120], [-xl, cx + 290], [-xr, cx + 330]]);
    paths.farOn = rSmooth([...head, [Lx + 20, cx - lane], [Lx, cx - lane]]).concat(rOn.slice(1));
    paths.clover = true;
    if (clover === 'full') {   // 🍀 пълна детелина (има място и откъм града — магистралата е извън него): + 2 външни рампи отвъд и огледално (през центъра) — 2 примки и 2 външни рампи откъм града
      const Xo = -(xe + G + 2 * R + 18), P = (pts) => pts.map(([x, z]) => [-x, 2 * cx - z]);
      const F3 = [[-xr, cx - 330], [-xl, cx - 292], [-xl, cx - 2 * R - 60], [-(xe + 10), cx - 2 * R - 30], [Xo, cx - 2 * R - 10], [Xo, cx - lane - 14], [Xo - 8, cx - lane], [Xo - 40, cx - lane]];   // отвъд: надясно → пътя на запад
      const F4 = [[Xo - 40, cx + lane], [Xo - 8, cx + lane], [Xo, cx + lane + 14], [Xo, cx + 2 * R + 10], [-(xe + 10), cx + 2 * R + 30], [-xl, cx + 2 * R + 60], [-xl, cx + 290], [-xr, cx + 330]];   // от запад надясно → отвъд
      ramps.splice(0, 2);   // досегашните преки рампи откъм града — заменят се с външните около примките
      ramp(F3); ramp(F4);
      const nOff = ramp(P(F3)), nOn = ramp(P(F4));   // откъм града: изходът към града и входът от града — около примките
      ramps.push(P(rOff), P(rOn));   // примките откъм града (огледално)
      paths.nearOff = nOff.concat(rSmooth([[-Xo + 40, cx + lane], [-Xo + 70, cx + lane]]).slice(1)); paths.nearOn = rSmooth([[-Xo + 70, cx - lane], [-Xo + 40, cx - lane]]).concat(nOn.slice(1));
      return { paths, ramps, xT, xe, cloverX: Xo - 45, cloverX2: -Xo + 70, lanes: [[1, cx - 335, cx + 335], [-1, cx - 335, cx + 335]] };
    }
    return { paths, ramps, xT, xe, cloverX: Lx, lanes: [[1, cx + 200, cx + 335], [1, cx - 295, cx - 150], [-1, cx - 335, cx + 60], [-1, cx - 60, cx + 335]] };
  }
  return { paths, ramps, xT, xe, lanes: lanes ? [[1, cx + 200, cx + 335], [1, cx - 295, cx - 150], [-1, cx - 335, cx - 200], [-1, cx + 150, cx + 335]] : [] };   // [страна, z0, z1] — без мантинела, насипът — по-широк
}
// височината на рампа в точка с напречно x: върху насипа (до W/2 + 3) — на нивото на платното, после слиза плавно до земята (6 м)
export const rampY = (xe, vx, y0 = 0.25, top = 0.95, lift = 0) => { const t = Math.max(0, Math.min(1, (Math.abs(vx) - xe - 3) / 6)), s = t * t * (3 - 2 * t); return top - (top - y0) * s + lift * (1 - s); };   // lift (детелината): надлезът — до насипа
// o (hw-link): lanes — с успоредните ленти; tfix — площадката на Т-то стига рампите; front — улица покрай магистралата откъм града (градовете с план нямат „южна улица“);
// link: [[x, z]…] — пътят от нея до най-близката улица на града (linkW — ширината)
function cityRamps(W, cx, xs, xr, y0 = 0.25, o = {}) {   // над терена на града (иначе тревата го покрива)
  const g = new THREE.Group(), xe = W / 2, asph = new THREE.MeshStandardMaterial({ color: 0x55585e, roughness: 0.95, side: THREE.DoubleSide }), paint = new THREE.MeshBasicMaterial({ color: 0xf0f0f0, side: THREE.DoubleSide });
  g.userData.keep = true;   /* perf-cliff (citycull.js) не ги слива — видимостта им следва етапа на магистралата */
  const band = (pts, w, y, mat, hy = false) => { const pos = [], idx = []; pts.forEach((p, i) => { const a = pts[Math.max(0, i - 1)], b = pts[Math.min(pts.length - 1, i + 1)], dx = b[0] - a[0], dz = b[1] - a[1], l = Math.hypot(dx, dz) || 1, nx = -dz / l, nz = dx / l, yy = hy ? rampY(xe, p[0], y, 0.95, o.over && (o.clover || o.cloverBuild) ? overLift(o.over, p[1]) : 0) + (y - y0) : y; pos.push(p[0] + nx * w / 2, yy, p[1] + nz * w / 2, p[0] - nx * w / 2, yy, p[1] - nz * w / 2); if (i) { const k = 2 * i; idx.push(k - 2, k - 1, k, k - 1, k + 1, k); } });
    const geo = new THREE.BufferGeometry(); geo.setAttribute('position', new THREE.Float32BufferAttribute(pos, 3)); geo.setIndex(idx); geo.computeVertexNormals(); const m = new THREE.Mesh(geo, mat); m.receiveShadow = true; g.add(m); return m; };
  const off = (pts, d) => pts.map((p, i) => { const a = pts[Math.max(0, i - 1)], b = pts[Math.min(pts.length - 1, i + 1)], dx = b[0] - a[0], dz = b[1] - a[1], l = Math.hypot(dx, dz) || 1; return [p[0] - dz / l * d, p[1] + dx / l * d]; });
  const R = rampPaths(W, cx, xs, xr, !!o.lanes, !!o.blvd, o.clover || false), xT = R.xT, tw = o.tfix ? 14.5 : 9;
  for (const pts of R.ramps) { band(pts, 5, y0, asph, true); for (const d of [2.25, -2.25]) band(off(pts, d), 0.15, y0 + 0.02, paint, true); }   /* от насипа плавно надолу */
  // пътят от града под магистралата до Т-то от далечната страна (две ленти, прекъсната ос) и площадката на Т-то
  { const xF = o.clover ? R.cloverX : xT - 6, pts = rSmooth([[R.cloverX2 || (o.blvd ? xs + 12 : xs - 4), cx], [xF, cx]]); band(pts, 7.5, y0 - 0.01, asph); for (let x = xs - 6; x > xF + 6; x -= 6) band([[x, cx], [x - 3, cx]], 0.15, y0 + 0.02, paint); if (!o.clover) band([[xT - 6, cx - tw], [xT - 6, cx + tw]], 7.5, y0 - 0.005, asph); }   // 🍀 детелината: пътят — до примките, без Т-то
  const dash = (pts, y) => { let d = 0; for (let i = 1; i < pts.length; i++) { const l = Math.hypot(pts[i][0] - pts[i - 1][0], pts[i][1] - pts[i - 1][1]); if (d % 6 < 3) band([pts[i - 1], pts[i]], 0.15, y, paint); d += l; } };
  if (o.front && !o.blvd) { const pts = rSmooth([[xs, cx - 78], [xs, cx + 108]]); band(pts, 7.5, y0 - 0.012, asph); dash(pts, y0 + 0.02); }   // откъм града: улицата, в която влизат изходът и входът
  if (o.link && o.link.length > 1) { band(o.link, o.linkW || 7.5, y0 - 0.014, asph); dash(o.link, y0 + 0.018); }
  // табели „Изход“ преди отбивките
  for (const [x, z, ry] of [[xe + 3, cx + 380, 0], [-(xe + 3), cx - 380, Math.PI]]) { const b = abBoard(['↗ ИЗХОД', 'ГРАД'], 4.5, 2.4); b.rotation.y = ry; b.position.set(x, 3.6, z); g.add(b); const p = new THREE.Mesh(new THREE.BoxGeometry(0.2, 3.6, 0.2), new THREE.MeshStandardMaterial({ color: 0x8a9096 })); p.position.set(x, 1.8, z); g.add(p); }
  if (o.cloverBuild) {   // 🍀 „Подобри изхода“: строежът на детелината (бъдещата геометрия) върху стария изход — 1 колони, 2 + плоча, 3 + примките (чакъл)
    const F = rampPaths(W, cx, xs, xr, !!o.lanes, !!o.blvd, o.cloverMode || true), stg = o.cloverBuild, ry = p => rampY(xe, p[0], y0, 0.95, o.over ? overLift(o.over, p[1]) : 0);
    const beton = new THREE.MeshStandardMaterial({ color: 0xb8b4aa, roughness: 0.9 }), chakal = new THREE.MeshStandardMaterial({ color: 0x8e8778, roughness: 1, side: THREE.DoubleSide }), col = new THREE.BoxGeometry(1.4, 1, 1.4), trasa = new THREE.MeshBasicMaterial({ color: 0xff8a1e, side: THREE.DoubleSide });
    const g0 = g.children.length;
    for (const pts of F.ramps) { let acc = 99; for (let i = 1; i < pts.length; i++) { acc += Math.hypot(pts[i][0] - pts[i - 1][0], pts[i][1] - pts[i - 1][1]); const h = ry(pts[i]); if (h > 1.2 && acc > 12) { acc = 0; const c = new THREE.Mesh(col, beton); c.scale.y = h; c.position.set(pts[i][0], h / 2, pts[i][1]); c.castShadow = true; g.add(c); } }
      if (stg >= 2) { const hi = []; let run = []; for (const p of pts) { if (ry(p) > 1.2) run.push(p); else if (run.length) { if (run.length > 1) hi.push(run); run = []; } } if (run.length > 1) hi.push(run); for (const r of hi) band(r, 5.2, y0 - 0.05, beton, true); }
      if (stg >= 3) band(pts, 5, y0 - 0.02, chakal, true); else band(pts, 0.5, y0 + 0.03, trasa, true); }   // трасирането (оранжево) — докато няма примки
    for (const m of g.children.slice(g0)) m.userData.cloverPrev = 1;
  }
  R.paths.xe = xe; return { group: g, paths: R.paths };
}

// надлез над релсите в града (opts.over = [{ c, w }] — център и ширина по оста на магистралата): платното се качва по рампи
// до OVER_H, минава върху колони и плоча над коловозите и слиза; всичко с userData.z се вдига с overLift(over, z)
export const OVER_H = 7.5, OVER_RAMP = 80;
export function overLift(over, z) {
  let h = 0;
  for (const o of over || []) { const d = Math.abs(z - o.c) - o.w / 2; h = Math.max(h, d <= 0 ? OVER_H : d < OVER_RAMP ? OVER_H * (1 - d / OVER_RAMP) * (1 - d / OVER_RAMP) * (3 - 2 * (1 - d / OVER_RAMP)) : 0); }
  return h;
}
// лампите на магистралата: глава (свети) и петно на асфалта (адитивно, денем черно — не се вижда); общи материали за всички участъци
let HW_LAMP = null, HW_POOL = null;
function hwLampMat() { if (!HW_LAMP) { HW_LAMP = new THREE.MeshStandardMaterial({ color: 0x3a3a30, emissive: 0xffe0a0, emissiveIntensity: 0 }); NF_MATS.add(HW_LAMP); HW_LAMP.userData.nfK = 2.4; } return HW_LAMP; }
function hwPoolMat() {
  if (!HW_POOL) {
    const c = document.createElement('canvas'); c.width = c.height = 128; const x = c.getContext('2d'), gr = x.createRadialGradient(64, 64, 0, 64, 64, 64);
    gr.addColorStop(0, 'rgb(255,225,170)'); gr.addColorStop(0.3, 'rgb(120,104,78)'); gr.addColorStop(0.65, 'rgb(30,26,19)'); gr.addColorStop(1, 'rgb(0,0,0)'); x.fillStyle = '#000'; x.fillRect(0, 0, 128, 128); x.fillStyle = gr; x.fillRect(0, 0, 128, 128);   // адитивно — важи само цветът: избледнява към черно
    HW_POOL = new THREE.MeshStandardMaterial({ color: 0x000000, emissive: 0xffd8a0, emissiveMap: canvasTex(c), emissiveIntensity: 0, transparent: true, blending: THREE.AdditiveBlending, depthWrite: false });
    NF_MATS.add(HW_POOL); HW_POOL.userData.nfK = 0.8;
  }
  return HW_POOL;
}
export function buildHighwayView(A, opts = {}) {
  const g = new THREE.Group(); g.name = 'hwView';   // __dbg: намира изгледа в сцената
  const LEN = opts.len || 240, z0 = -LEN / 2, RIVER_Z = opts.river === false ? 1e9 : 20;
  if (opts.ground !== false) {
    const ground = new THREE.Mesh(new THREE.PlaneGeometry(600, 600), new THREE.MeshStandardMaterial({ color: 0x8fb36a, roughness: 1 }));
    ground.rotation.x = -Math.PI / 2; ground.position.y = -0.02; ground.receiveShadow = true; g.add(ground);
  }
  if (opts.river !== false) {
    const water = makeWater({ color: 0x3f86c9, repeat: 24 }); g.userData.water = water;
    const river = new THREE.Mesh(new THREE.PlaneGeometry(600, RIVER_W), water.material);
    river.rotation.x = -Math.PI / 2; river.position.set(0, 0.01, RIVER_Z); g.add(river);
  }
  const onBridge = z => Math.abs(z - RIVER_Z) < RIVER_W / 2 + 6;
  const OV = opts.over || [], onOver = z => OV.some(o => Math.abs(z - o.c) < o.w / 2 + 4);   // над коловозите — плоча на колони вместо насип
  const H = () => 0.9;     // платното е на една височина, мостът е продължение на насипа

  // opts.ab — аутобан: по 4 ленти във всяка посока (3,6 м), по-широк разделител, асфалт с маркировка вместо плочките на магистралата
  const AB = !!opts.ab, cw = AB ? AB_CW : CW, med = AB ? AB_MED : MED;
  const W = cw * 2 + med;
  const LZ = [opts.ramps, ...(opts.ramps2 || [])].filter(r => r && (r.lanes || r.clover)).flatMap(r => rampPaths(W, r.cx, r.xs, 0, true, false, r.clover || false).lanes), noRail =   /* hw-interchanges (T2): и успоредните ленти на допълнителните кръстовища */ (sd, z) => LZ.some(([s, a, b]) => s === sd && z > a && z < b);   // hw-link: успоредните ленти — без външната мантинела
  // 1) насип (пръст) — сегменти по 10 м
  const earth = [], gravel = [], asphalt = [], gear = [];
  const earthMat = new THREE.MeshStandardMaterial({ color: 0x7a5a3a, roughness: 1 });
  const gravelMat = new THREE.MeshStandardMaterial({ color: 0x9c968c, roughness: 1 });
  for (let z = z0; z < z0 + LEN; z += 10) {
    const zc = z + 5;
    if (onBridge(zc) || onOver(zc)) continue;
    const e = new THREE.Mesh(new THREE.BoxGeometry(W + 6, 0.6, 10), earthMat);
    e.position.set(0, 0.3, zc); e.receiveShadow = true; e.userData.z = zc; g.add(e); earth.push(e);
    const gr = new THREE.Mesh(new THREE.BoxGeometry(W + 1, 0.3, 10), gravelMat);
    gr.position.set(0, 0.75, zc); gr.receiveShadow = true; gr.userData.z = zc; g.add(gr); gravel.push(gr);
  }
  for (const [sd, a, b] of LZ) {   // насипът под успоредната лента: по-широк с 5 м
    const e = new THREE.Mesh(new THREE.BoxGeometry(5.5, 0.6, b - a), earthMat); e.position.set(sd * (W / 2 + 2.75), 0.3, (a + b) / 2); e.receiveShadow = true; e.userData.z = (a + b) / 2; g.add(e); earth.push(e);
    const gr = new THREE.Mesh(new THREE.BoxGeometry(5, 0.3, b - a), gravelMat); gr.position.set(sd * (W / 2 + 2.5), 0.75, (a + b) / 2); gr.receiveShadow = true; gr.userData.z = (a + b) / 2; g.add(gr); gravel.push(gr);
  }
  // мост: колони + плоча (колоните се появяват в етап 1, плочата в етап 2)
  for (let z = RIVER_Z - RIVER_W / 2 - 4; z <= RIVER_Z + RIVER_W / 2 + 4; z += 9) {
    for (const x of [-W / 2 + 2, 0, W / 2 - 2]) {
      const p = clone(A, 'bridge-pillar-wide', 3); p.scale.y = 1.6; p.position.set(x, 0, z); p.userData.z = z; g.add(p); gravel.push(p);
    }
  }
  // надлез: колони по три в ред и бетонна плоча под двете платна (с етапа на насипа/чакъла)
  // 🛣️ nashi-pat (1.12): нашата колона (bridge-pillar-wide → np_pat_kolona) и нашата плоча с борд и перило (road-bridge → np_pat_most) вместо сивите кутии
  const NP = !!A['road-bridge'] && !!A['bridge-pillar-wide'] && (() => { let y = false; A['road-bridge'].scene.traverse(m => { if (m.isMesh && m.material.name === 'nash_pat') y = true; }); return y; })();
  for (const o of OV) {
    for (let z = o.c - o.w / 2 - 4; z <= o.c + o.w / 2 + 4.01; z += (o.w + 8) / 3) for (const x of [-W / 2 + 2, 0, W / 2 - 2]) {
      if (NP) { const p = clone(A, 'bridge-pillar-wide', 1); p.scale.set(11, (OVER_H + 0.3) / 0.5, 11); p.position.set(x, -OVER_H - 0.15, z); p.userData.z = z; p.userData.over = 1; g.add(p); earth.push(p); continue; }
      const p = new THREE.Mesh(new THREE.BoxGeometry(1.4, OVER_H + 0.3, 1.4), new THREE.MeshStandardMaterial({ color: 0xbdbab2, roughness: 0.9 })); p.position.set(x, (OVER_H + 0.3) / 2 - OVER_H, z); p.castShadow = true; p.userData.z = z; p.userData.over = 1; g.add(p); earth.push(p);
    }
    for (let z = o.c - o.w / 2 - 4; z < o.c + o.w / 2 + 4; z += 10) { const zc = Math.min(z + 5, o.c + o.w / 2 + 4 - 0.01);
      if (NP) { const d = clone(A, 'road-bridge', 1); d.scale.set(W + 2, 10, 10); d.position.set(0, 0.9, zc); d.userData.z = zc; g.add(d); gravel.push(d); continue; }
      const d = new THREE.Mesh(new THREE.BoxGeometry(W + 2, 1, 10), new THREE.MeshStandardMaterial({ color: 0xa8a59d, roughness: 0.9 })); d.position.set(0, 0.4, zc); d.castShadow = d.receiveShadow = true; d.userData.z = zc; g.add(d); gravel.push(d); }
  }
  // 2) асфалт: две платна от плочки road-straight-barrier (по 9 м) — на моста отгоре
  if (AB) for (let z = z0; z < z0 + LEN; z += 10) {   // аутобан: две широки платна с 4 ленти и мантинели отстрани
    const zc = z + 5;
    for (const sd of [-1, 1]) {
      const a = new THREE.Mesh(new THREE.PlaneGeometry(cw, 10), abLaneMat()); a.rotation.x = -Math.PI / 2; if (sd > 0) a.rotation.z = Math.PI; a.position.set(sd * (cw + med) / 2, H(zc) + 0.03, zc); a.receiveShadow = true; a.userData.z = zc; g.add(a); asphalt.push(a);
      if (noRail(sd, zc) || (PN && A['pn-mantinela'])) continue;   // nashi_pat: мантинелите — по-долу (mantinela_w_4)
      const rail = new THREE.Mesh(new THREE.BoxGeometry(0.25, 0.7, 10), abRailMat); rail.position.set(sd * (W / 2 + 0.1), H(zc) + 0.4, zc); rail.userData.z = zc; g.add(rail); asphalt.push(rail);
    }
  }
  for (let z = z0; z < (AB ? z0 : z0 + LEN); z += CW) {
    const zc = z + CW / 2;
    for (const x of [-(CW + MED) / 2, (CW + MED) / 2]) {
      const t = clone(A, 'road-straight-barrier', CW);
      if (noRail(Math.sign(x), zc)) railCut(t, Math.sign(x));
      t.position.set(x, H(zc) + 0.02, zc);
      if (onBridge(zc)) { const deck = new THREE.Mesh(new THREE.BoxGeometry(CW, 0.8, CW), gravelMat); deck.position.set(x, H(zc) - 0.4, zc); deck.castShadow = true; deck.userData.z = zc; g.add(deck); asphalt.push(deck); }
      t.userData.z = zc; g.add(t); asphalt.push(t);
    }
  }
  // 3) оборудване: бетонен разделител, двойно осветление, сини табели
  const medMat = new THREE.MeshStandardMaterial({ color: 0xd8d8d0, roughness: 0.8 });
  // 🛣️ nashi_pat=1: разделителят — razdelitel_beton_4 (F-профил 1,07 м), мантинелите на аутобана — mantinela_w_4; модулите по 4 м (от z = 0 до −4 в модела),
  // всички — в няколко InstancedMesh-а (по един на материал); надлезът е вече в y (overLift), reveal — по броя инстанции до фронта
  const PNM = PN && !!A['pn-razdelitel'];
  const Yo = z => H(z) + overLift(OV, z), tilt = z => Math.asin(Math.max(-1, Math.min(1, -(Yo(z + 4) - Yo(z)) / 4)));   // модулът [z, z+4] — наклонен по рампата на надлеза
  if (PNM) { const L = []; for (let z = z0; z < z0 + LEN - 0.01; z += 4) L.push([0, Yo(z + 4), z + 4, 0, tilt(z)]); const R = pnRow(A, 'pn-razdelitel', L); if (R) { g.add(R); gear.push(R); } }
  if (PN && AB && A['pn-mantinela']) { const L = []; for (let z = z0; z < z0 + LEN - 0.01; z += 4) for (const sd of [-1, 1]) { if (noRail(sd, z + 2)) continue; L.push([sd * (W / 2 + 0.1), Yo(sd > 0 ? z + 4 : z) + 0.03, sd > 0 ? z + 4 : z, sd > 0 ? 0 : Math.PI, tilt(z)]); }   /* вдясно: пътят е към −x на модела; вляво — завъртян */
    const R = pnRow(A, 'pn-mantinela', L); if (R) { g.add(R); asphalt.push(R); } }
  for (let z = z0; z < z0 + LEN; z += 10) { if (PNM) break;
    const zc = z + 5;
    const m = new THREE.Mesh(new THREE.BoxGeometry(0.6, 0.9, 10), medMat);
    m.position.set(0, H(zc) + 0.45, zc); m.castShadow = true; m.userData.z = zc; g.add(m); gear.push(m);
  }
  for (let z = z0 + 10; z < z0 + LEN; z += 30) {
    const l = clone(A, 'light-curved-double', 14); l.position.set(0, H(z) + 0.9, z); l.rotation.y = Math.PI / 2; l.userData.z = z; g.add(l); gear.push(l);
    // нощем: светещите глави на двете рамена и топли петна светлина по платната
    l.updateMatrixWorld(true); const lb = new THREE.Box3().setFromObject(l);
    for (const sd of [-1, 1]) {
      const hx = sd < 0 ? lb.min.x + 0.7 : lb.max.x - 0.7, head = new THREE.Mesh(new THREE.BoxGeometry(1.1, 0.25, 0.6), hwLampMat()); head.position.set(hx, lb.max.y - 0.35, z); head.userData.z = z; g.add(head); gear.push(head);
      const pl = new THREE.Mesh(new THREE.PlaneGeometry(14, 18), hwPoolMat()); pl.rotation.x = -Math.PI / 2; pl.position.set(sd * (cw + med) / 2, H(z) + 0.07, z); pl.userData.z = z; pl.renderOrder = 2; g.add(pl); gear.push(pl);
    }
  }
  const service = opts.service != null ? serviceArea(g, gear, A, { W, H, zs: opts.service, py: !!opts.svcPy }) : null;
  const ramps = opts.ramps ? cityRamps(W, opts.ramps.cx, opts.ramps.xs, AB ? med / 2 + cw * 7 / 8 : med / 2 + cw * 3 / 4, 0.25, opts.ramps) : null; if (ramps) g.add(ramps.group);   // изходите към града (hw-ramps)
  // hw-interchanges (T2): допълнителните кръстовища (летището, гарата) — същите рампи и подлез, всяко със своя връзка към улицата
  const ramps2 = (opts.ramps2 || []).map(r => { const q = cityRamps(W, r.cx, r.xs, AB ? med / 2 + cw * 7 / 8 : med / 2 + cw * 3 / 4, 0.25, r); g.add(q.group); return q; });
  if (AB && opts.exit !== false) abExit(g, gear, { W, cw, med, z0, LEN, H, zE: opts.exitZ ?? z0 + LEN * 0.22, name: opts.abName || 'A', exitTo: opts.exitTo || '' });
  for (const z of [z0 + 30, z0 + LEN - 40]) {
    const sgn = clone(A, 'sign-highway-wide', 11); sgn.position.set(W / 2 + 1.5, 0, z); sgn.rotation.y = Math.PI / 2; sgn.userData.z = z; g.add(sgn); gear.push(sgn);
  }
  if (opts.title) {   // табела с името на магистралата
    const c = document.createElement('canvas'); c.width = 512; c.height = 160;
    const x = c.getContext('2d'); x.fillStyle = '#1e5fbf'; x.fillRect(0, 0, 512, 160); x.strokeStyle = '#fff'; x.lineWidth = 8; x.strokeRect(10, 10, 492, 140);
    x.fillStyle = '#fff'; x.font = 'bold 60px system-ui'; x.textAlign = 'center'; x.textBaseline = 'middle'; x.fillText(tr(opts.title), 256, 82, 470);
    const t = canvasTex(c); t.colorSpace = THREE.SRGBColorSpace;
    const board = new THREE.Mesh(new THREE.PlaneGeometry(9, 2.8), new THREE.MeshBasicMaterial({ map: t }));
    board.position.set(0, 8.5, z0 + LEN - 15); board.rotation.y = Math.PI; board.userData.z = z0 + LEN - 15; g.add(board); gear.push(board);
    const post = new THREE.Mesh(new THREE.BoxGeometry(W + 2, 0.4, 0.4), new THREE.MeshStandardMaterial({ color: 0x888888 }));
    post.position.set(0, 10, z0 + LEN - 15); post.userData.z = z0 + LEN - 15; g.add(post); gear.push(post);
  }
  // надлезът: всичко по оста се вдига по профила. Плочите (насип, чакъл, асфалт, разделител) се огъват по рампата връх по връх —
  // гладко, без стъпала (насипът — само горната страна, основата остава на земята); моделите (лампи, табели) — само се вдигат
  if (OV.length) {
    const v = new THREE.Vector3();
    const bend = (o, topOnly) => {
      o.updateMatrix(); const m = o.matrix, inv = m.clone().invert(), geo = o.geometry.clone(), pos = geo.attributes.position;
      for (let i = 0; i < pos.count; i++) { v.fromBufferAttribute(pos, i).applyMatrix4(m); if (!topOnly || v.y > 0.35) v.y += overLift(OV, v.z); v.applyMatrix4(inv); pos.setXYZ(i, v.x, v.y, v.z); }
      geo.computeVertexNormals(); geo.computeBoundingSphere(); o.geometry = geo;
    };
    for (const o of [...g.children]) {
      const z = o.userData.z; if (z == null) continue;
      if (o.userData.over) { o.position.y += OVER_H; continue; }   // колоните под плочата
      if (Math.max(overLift(OV, z - 6), overLift(OV, z), overLift(OV, z + 6)) <= 0) continue;
      if (o.isMesh && (o.geometry.type === 'BoxGeometry' || o.geometry.type === 'PlaneGeometry')) bend(o, earth.includes(o));
      else { o.position.y += overLift(OV, z); if (asphalt.includes(o)) o.rotation.x -= Math.atan(overLift(OV, z + 0.5) - overLift(OV, z - 0.5)); }   // плочките на обикновената магистрала — с наклона
    }
  }
  const Hf = z => H(z) + overLift(OV, z);   // за техниката по фронта
  // строителна площадка на фронта: конуси, бариери, лампи
  const front = new THREE.Group(); g.add(front);
  for (const x of [-W / 2 - 2, W / 2 + 2]) { const b = clone(A, 'construction-barrier', 5); b.position.set(x, 0, 0); front.add(b); }
  const fl = clone(A, 'construction-light', 6); fl.position.set(W / 2 + 3, 0, -3); front.add(fl);
  if (PN && fl.getObjectByName && front.children.some(o => o.name === 'pn_construction-barrier')) { for (const o of front.children) o.position.y = 0.9; fl.position.set(W / 2 + 1.6, 0.9, -6); fl.rotation.y = Math.PI; }   // nashi_pat: на банкета (не в насипа), стрелката — към готовата част (откъдето идват колите)
  // Лабораторията → road-signs: истински пластмасови бариери (оранжево-бели) напреки на платното пред строежа
  if (PN && A['pn-bariera']) { const L = []; for (let x = -W / 2 + 0.3; x + 2.14 <= W / 2; x += 2.2) L.push([x + 2.14, 0.9, 1.2, Math.PI / 2]); const R = pnRow(A, 'pn-bariera', L); if (R) front.add(R); }   // nashi_pat: пластмасовите бариери напреки (по 2,14 м)
  else if (feature('road-signs')) loadSigns().then(() => { for (let x = -W / 2 + 0.8, k = 0; x < W / 2; x += 1.3, k++) { const b = sign(k % 2 ? 'barrier' : 'barrier2', x, 1.2, 0); if (b) { b.position.y = 0.9; front.add(b); } } });
  // машини: асфалтополагач и валяк (процедурни), плюс самосвали от Kenney, ако са заредени
  const paver = makePaver(CW), rollers = [makeRoller(), makeRoller()];
  g.add(paver, ...rollers);
  // пресен (горещ) асфалт зад полагача — по-тъмна ивица, която валяците изглаждат
  const fresh = new THREE.Mesh(new THREE.PlaneGeometry(CW - 0.6, 16), new THREE.MeshStandardMaterial({ color: 0x1c1c1e, roughness: 0.55, transparent: true, opacity: 0.85 }));
  fresh.rotation.x = -Math.PI / 2; g.add(fresh);
  const trucks = [];
  // истинската техника на играта (vehmodels.js), иначе Kenney
  for (let k = 0; k < 2; k++) { const t = A['sf-dump'] ? clone(A, 'sf-dump', 7.5) : null;   /* №2: без детския камион */ if (t) { g.add(t); trucks.push(t); } }
  { const l = A['sf-excavator'] ? clone(A, 'sf-excavator', 8.5) : A['tractor-shovel'] ? clone(A, 'tractor-shovel', 2.2) : null; if (l) { g.add(l); trucks.push(l); } }
  if (A['sf-backhoe']) { const b = clone(A, 'sf-backhoe', 6.5); g.add(b); trucks.push(b); }

  // stage: 0..3, prog: 0..1 в рамките на етапа, t: секунди (за анимация)
  function update(stage, prog, t = 0) {
    if (g.userData.water) g.userData.water.update(t);
    const fz = z0 + LEN * prog;      // фронт на текущия етап
    reveal(earth, stage > 0 ? 1e9 : fz);
    reveal(gravel, stage > 1 ? 1e9 : stage === 1 ? fz : -1e9);
    reveal(asphalt, stage > 2 ? 1e9 : stage === 2 ? fz : -1e9);
    reveal(gear, stage > 3 ? 1e9 : stage === 3 ? fz : -1e9);
    const done = stage > 3;
    front.visible = !done;
    front.position.z = fz; front.position.y = overLift(OV, fz);
    const asph = stage === 2, lx = -(cw + med) / 2;
    paver.visible = fresh.visible = asph;
    rollers.forEach(r => r.visible = asph);
    // полагачът върви напред по фронта; плочата му е точно на ръба на асфалта
    paver.position.set(lx, Hf(fz) - 0.1, fz + 1.2);
    fresh.position.set(lx, Hf(fz) + 0.06, fz - 7);
    // два валяка ходят напред-назад по пресния асфалт, в двете половини на платното
    rollers.forEach((r, k) => {
      const zz = fz - 6 - k * 7 + Math.sin(t * 0.9 + k * 1.7) * 4;
      r.position.set(lx + (k ? 2.2 : -2.2), Hf(zz) - 0.1, zz);
      const dir = Math.cos(t * 0.9 + k * 1.7);
      r.rotation.y = dir >= 0 ? 0 : Math.PI;
      r.userData.drums.forEach(d => d.rotation.x += 0.05 * Math.sign(dir || 1));
    });
    trucks.forEach((tr, k) => {
      tr.visible = !done && stage < 3;
      const zz = fz - 10 - k * 9 + Math.sin(t * 0.8 + k) * 4;
      tr.position.set((k % 2 ? 1 : -1) * (W / 2 + 4), 0, zz);
      tr.rotation.y = Math.cos(t * 0.8 + k) >= 0 ? 0 : Math.PI;   // гледа накъдето се движи
    });
  }
  update(opts.stage ?? 0, opts.prog ?? 0);
  return { group: g, update, length: LEN, width: W, service, ramps, ramps2 };
}
