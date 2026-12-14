// opsquake.js — 🌍 оперативната 3D карта „Земетресение — X по Рихтер“ (логиката: quake.js → KINDS.quake; основата: opskit.js — не се пипа).
// Улица по оста X (z = 0), от двете страни — блокове (z = ±24). Срутените (m.n, 3–8) са в средата: руината (zemetrnashi.js — ВРЕМЕННО
// изгорелите v2, „прашасани“), купове развалини и паднали плочи към улицата; останалите блокове стоят (напукани, потъмнели от праха).
// Пунктът на линейките (палатки с червен кръст) — на запад (x ≈ −78). Газовата тръба — до втората руина (теч → бяла струя, пожар → пламъци).
// Екипите: 🦺 спасителите (нашият сапьор — копае с лопата) и 🐕 кучето (kuche_ovcharka — души по руините, лае при откритие);
// 🚑 линейките (onAmb) и парамедиците (hn2Uniform('medic')) при извадените; 🚜 сапьорите с количките + багерът bager22 (клип dig);
// 🏗️ автокранът avtokran24 (клип work) — идва по улицата, стъпва до руината; 🚒 пожарникарите (нашият пожарникар) — при газта.
// Откритите затрупани — оранжеви флагчета по руините (мигат); прахът — над руините, докато се копае; вторичният трус — клати камерата.
import { openOpsScene, THREE } from './opskit.js';
import { onAmb } from './opsnashi.js';
import { pnOps } from './prevozninashi.js';
import { hn2Uniform, hn2Prop } from './horanashi2.js';
import { HN_K } from './horanashi.js';   // мащабът на нашите хора (както hn2Uniform)
import { ZM, zmRuin, zmTemp, zmDust, zmFoot, zmFit, zmKup, zmMast, zmCone, zmAim, zmGlow, zmLampOn, zmHeads } from './zemetrnashi.js';
import { qzNight, qzLit } from './quake.js';   // 🌙 нощта на мястото и дали прожекторите светят
import { S3_ON, s3Ping, s3Shot, s3Stop } from './sfx3.js';   // 🔊 sfx-batch3: кучето, чукът, багерът/кранът, генераторът (записани, по разстоянието от камерата)

const CARS = 'assets/heavy/cars/', LANE = 3.2, SIDE = 24, TRI = [-78, 9], SLOTS = [0, -24, 24, -48, 48, -72, 72];
const INTACT = ['soviet', 'panel12', 'brick', 'stalin', 'dbrick'];
// местата на сградите: по x от средата навън, редуват се северна (−) и южна (+) страна; срутените — първите m.n
const spots = () => { const L = []; for (const x of SLOTS) for (const s of [-1, 1]) L.push([x + (s > 0 ? 6 : 0), s * SIDE, s]); return L; };

export function openOpsQuake(ops, o = {}) {
  const m0 = ops.active(); if (!m0) return null; const reg = m0.reg === 'us' ? 'us' : 'eu', R = spots().slice(0, m0.n);
  const gas = R[Math.min(1, R.length - 1)], ruinAt = i => R[i % R.length];
  return openOpsScene(ops, o, {
    title: `Земетресение — ${m0.mag.toFixed(1)} по Рихтер`, sky: 0xb4b0a6, cam: [-10, 48, 92], target: [0, 3, 0], bounds: [-95, 95, -60, 60], maxDist: 150, minY: 8,
    sirens: { med: 'siren-ambulance', fire: 'siren-fire', sar: 'siren-police-2' },
    ambient: { file: 'amb-crowd', vol: m => m.out ? 0.05 : 0.18 },
    cars: {
      // 🚓🚒🚑 градските служби (безплатни, на място още при отварянето): патрулката — напреки на улицата (изток), пожарната и линейката — до нея; бурканите светят
      svc: [{ model: CARS + (reg === 'us' ? 'pol-belasco.glb' : 'pol-logan.glb'), kind: 'police', len: 4.8, path: [[160, LANE], [64, LANE], [64, -2]] }, { model: CARS + 'fire-man.glb', kind: 'fire', len: 9, path: [[160, -LANE], [50, -LANE]] }, { ...onAmb(reg), kind: 'ambulance', path: [[-160, LANE], [-32, LANE]] }],
      sar: [{ model: pnOps('assets/heavy/vans/van-transit.glb'), len: 5.2, path: [[-160, LANE], [ruinAt(0)[0] - 12, LANE]] }],
      med: [{ ...onAmb(reg), kind: 'ambulance', path: [[-160, -LANE], [TRI[0] + 8, -LANE]] }, { ...onAmb(reg), kind: 'ambulance', path: [[-160, -LANE], [TRI[0] + 16, -LANE]], delay: 0.02 }],
      dig: [{ model: pnOps('assets/heavy/gear/dump.glb'), len: 8, path: [[160, -LANE], [ruinAt(1)[0] + 14, -LANE]] }],
      fire: [{ model: CARS + 'fire-man.glb', kind: 'fire', len: 9, path: [[160, LANE], [gas[0] + 12, LANE]] }],
      light: [{ model: ZM.RESCUE_TRUCK || pnOps(CARS + 'car-truck.glb'), len: ZM.RESCUE_TRUCK ? ZM.RESCUE_TRUCK_LEN : 7, path: [[-160, -LANE], [ruinAt(0)[0] - 20, -LANE]] }],   // 💡 ВРЕМЕННО — камионът (← RESCUE_TRUCK)
    },
    labelAt: k => k === 'crane' ? craneLb : k === 'dig' ? bagerLb : k === 'light' ? lightLb : null,
    build: K => build(K, m0, R, gas),
  });
}
let craneLb = null, bagerLb = null, lightLb = null;

function build(K, m0, R, GAS) {
  const { scene, mat, plane, box, own, load, fitTo, shadows, person, drop, walkTo } = K;
  scene.fog.near = 120; scene.fog.far = 320;
  const rnd = (a => () => (a = (a * 16807) % 2147483647) / 2147483647)(7 + m0.id);
  // ---- земя, улица, тротоари, пукнатини по асфалта
  plane(420, 300, mat(0x7a7c70), 0, 0, 0);
  plane(420, 12, mat(0x3f4145, { roughness: 0.95 }), 0, 0.02, 0);
  for (const z of [-7.5, 7.5]) box(420, 0.18, 3, mat(0x9b978c), 0, 0.09, z);
  plane(30, 22, mat(0x8a877c), TRI[0], 0.03, TRI[1] + 4);   // площадката на пункта
  if (ZM.CRACK) for (let i = 0; i < 7; i++) load(i % 2 && ZM.CRACK2 ? ZM.CRACK2 : ZM.CRACK).then(g => { if (!g || K.shut()) return; const c = g.scene.clone(true); c.traverse(q => { if (q.isMesh) { q.castShadow = false; q.receiveShadow = true; } });   // 🕳️ нашите пукнатини: мащаб 1, y = 0,03 върху пътя (zatapka — тъмното дъно остава: пътят е плътен)
    c.position.set(-36 + i * 12 + (rnd() - 0.5) * 4, 0.03, (rnd() - 0.5) * 6); c.rotation.y = (rnd() - 0.5) * 0.9; scene.add(c); });
  else { const cm = mat(0x1d1c1a); for (let i = 0; i < 9; i++) { const c = box(4 + rnd() * 7, 0.05, 0.25 + rnd() * 0.3, cm, -30 + rnd() * 60, 0.04, -4 + rnd() * 8); c.rotation.y = (rnd() - 0.5) * 1.2; } }   // временните пукнатини
  // ---- сградите: срутените (руина + купове + плочи) и целите наоколо
  const ruins = [], dustSpots = [], flagSpots = [];
  const slabM = mat(0x9c968a), rubM = mat(0x8d877b), rebarM = mat(0x5a3a28, { metalness: 0.4 });
  for (const [i, [x, z, s]] of R.entries()) {
    const k = m0.kinds[i] || 'wood', fz = z - s * 9;   // фасадата към улицата
    load(zmRuin(k)).then(g => { if (!g || K.shut()) return; const src = g.scene.clone(true); if (zmTemp(k)) { zmDust(src, THREE); src.traverse(q => { if (q.isMesh) [].concat(q.material).forEach(own); }); }   /* прашасаните копия на материалите — освобождават се при затваряне */
      const foot = zmFoot(k), r = foot ? zmFit(src, { wid: 18, half: 12, h: k === 'tower' ? 26 : k === 'frame' ? 8 : 15, ctr: { x, z } }, s > 0 ? Math.PI : 0, foot, THREE) : fitTo(src, { w: 18, maxH: k === 'tower' ? 16 : 11 });   // нашите — по отпечатъка (купчината прелива към улицата)
      if (!foot) { shadows(r); r.position.set(x, 0, z); r.rotation.y = s > 0 ? Math.PI : 0; } scene.add(r); ruins.push(r); });
    if (zmFoot(k)) { dustSpots.push([x, 6, z]); for (let j = 0; j < 4; j++) flagSpots.push([x - 6 + j * 4 + rnd(), 1.6 + rnd() * 1.4, fz + s * (1 + rnd() * 2)]); continue; }   // нашите си носят купчината — без кутиите
    // временните руини (изгорелите): куп от кутии към улицата, плочи, арматура (нашите zemetr_* си носят купчината — възела kup)
    for (let j = 0; j < 9; j++) { const b = box(1.2 + rnd() * 2.8, 0.5 + rnd() * 1.3, 1 + rnd() * 2.2, rubM, x - 8 + rnd() * 16, 0.3, fz - s * rnd() * 4); b.rotation.set(rnd() * 0.4, rnd() * 3, rnd() * 0.4); }
    for (let j = 0; j < 3; j++) { const p = box(5 + rnd() * 3, 0.3, 3 + rnd() * 2, slabM, x - 6 + j * 6, 0.9 + rnd() * 0.6, fz - s * (1 + rnd() * 2.5)); p.rotation.set((rnd() - 0.5) * 0.7, rnd() * 0.6, (rnd() - 0.5) * 0.6); }
    for (let j = 0; j < 6; j++) { const rb = box(0.06, 2 + rnd() * 2, 0.06, rebarM, x - 7 + rnd() * 14, 1.4, fz + s * rnd() * 2); rb.rotation.set((rnd() - 0.5) * 1.2, 0, (rnd() - 0.5) * 1.2); }
    dustSpots.push([x, 6, z]); for (let j = 0; j < 4; j++) flagSpots.push([x - 6 + j * 4 + rnd(), 1.6 + rnd() * 1.4, fz + s * (1 + rnd() * 2)]);
  }
  const all = spots(); for (const [i, [x, z, s]] of all.entries()) { if (i < R.length) continue;
    const kind = INTACT[i % INTACT.length]; load(`assets/heavy/blocks/${kind}.glb`).then(g => { if (!g || K.shut()) return; const b = fitTo(g.scene.clone(true), { w: 18, maxH: 20 + (i % 3) * 4 }); shadows(b); b.position.set(x, 0, z); b.rotation.y = s > 0 ? Math.PI : 0; scene.add(b); }); }
  // ---- пунктът: палатки с червен кръст, носилки (кутии), одеяла
  const tentM = mat(0xf2f2f0), red = mat(0xd32f2f);
  for (const dx of [-8, 0, 8]) { const g = new THREE.Group(); g.position.set(TRI[0] + dx, 0, TRI[1] + 8); scene.add(g); box(6, 0.1, 5, tentM, 0, 2.6, 0, g); for (const [a, b] of [[-2.9, -2.4], [2.9, -2.4], [-2.9, 2.4], [2.9, 2.4]]) box(0.08, 2.6, 0.08, tentM, a, 1.3, b, g); box(1.4, 0.02, 0.4, red, 0, 2.66, 0, g); box(0.4, 0.02, 1.4, red, 0, 2.66, 0, g); }
  const stretchM = mat(0xe8a23a); if (ZM.STRETCHER) load(ZM.STRETCHER).then(g => { if (!g || K.shut()) return; for (let j = 0; j < 5; j++) { const n = g.scene.clone(true); shadows(n); n.position.set(TRI[0] - 9 + j * 3.6, 0.125, TRI[1] + 2); scene.add(n); } });   // 🦺 nashi_zemetr: нашите носилки (крачетата — до −0,125)
  else for (let j = 0; j < 5; j++) box(0.6, 0.12, 1.9, stretchM, TRI[0] - 9 + j * 3.6, 0.5, TRI[1] + 2);   // ВРЕМЕННО: носилките (← ZM.STRETCHER, nosilka.glb)
  // ---- газовата тръба: жълта тръба, пробита до втората руина; струя (теч) и огън (пожар)
  const pipeM = mat(0xf2c200, { metalness: 0.4 }); { const p = new THREE.Mesh(own(new THREE.CylinderGeometry(0.18, 0.18, 10, 10)), pipeM); p.rotation.z = Math.PI / 2; p.position.set(GAS[0] - 2, 0.4, GAS[1] - Math.sign(GAS[1]) * 11); scene.add(p); }
  const gasP = [GAS[0] + 3, 0.6, GAS[1] - Math.sign(GAS[1]) * 11], gasFire = K.fire(gasP[0], gasP[1], gasP[2], 2.2, 9, true), ruinFire = K.fire(GAS[0], 2.5, GAS[1], 3, 10, true);
  // ---- откритите затрупани: оранжеви флагчета (мигат)
  const flagM = own(new THREE.MeshStandardMaterial({ color: 0xff7a00, emissive: 0xff5a00, emissiveIntensity: 0.6 })), flags = flagSpots.map(([x, y, z]) => { const g = new THREE.Group(); g.position.set(x, y, z); box(0.05, 1.2, 0.05, mat(0xdddddd), 0, 0.6, 0, g); box(0.45, 0.3, 0.03, flagM, 0.22, 1.05, 0, g); g.visible = false; scene.add(g); return g; });
  // ---- техниката: багерът (bager22, клип dig) и автокранът (avtokran24, клип work) — анимирани с наши миксери
  const mix = []; let bager = null, crane = null, grab = null;
  const rig = (url, len, clip, cb) => load(url).then(g => { if (!g || K.shut()) return; const v = fitTo(g.scene.clone(true), { len }); shadows(v); v.visible = false; scene.add(v);
    const M = new THREE.AnimationMixer(v), c = g.animations.find(a => a.name === clip) || g.animations[0]; let A = null; if (c) (A = M.clipAction(c)).play(); mix.push(M); cb({ v, M, A, g }); });
  // 🚜 nashi_zemetr: багерът с хидравличния чук (chuka — удря в 2–6 s; dig/work с чука копаят във въздуха); иначе bager22 с кофата
  rig(ZM.BAGER_CHUK || ZM.BAGER, ZM.BAGER_CHUK ? ZM.BAGER_CHUK_LEN : ZM.BAGER_LEN, ZM.BAGER_CHUK ? ZM.BAGER_CHUK_CLIP : ZM.BAGER_CLIP, x => { bager = x; x.tip = ZM.BAGER_CHUK ? x.v.getObjectByName('chuk_shilo') : null; x.hitN = -1; x.tw = new THREE.Vector3(); });
  // 🦾 багерът с щипката (hvashta, 8,8 s): вади отломки от третата руина; отломката е в челюстите 2,8–5,9 s
  const debM = mat(0x9a948a, { roughness: 0.95 }), deb = ZM.SHTIPKA ? box(1.3, 0.55, 0.9, debM, 0, -50, 0) : null; if (deb) deb.visible = false;
  if (ZM.SHTIPKA) rig(ZM.SHTIPKA, ZM.SHTIPKA_LEN, ZM.SHTIPKA_CLIP, x => { grab = x; x.jaw = x.v.getObjectByName('shtipka'); });
  // 🏗️ камионът с кран-манипулатор (вместо автокрана): razgavane (веднъж) → rabota (цикъл) → sgavane преди тръгване; плочата — в куката 3,0–8,5 s
  if (ZM.MANIP) rig(ZM.MANIP, ZM.MANIP_LEN, 'razgavane', x => { crane = x; x.man = true; x.A.stop(); x.act = {}; x.dur = {};
    for (const c of x.g.animations) { const a = x.M.clipAction(c); if (c.name !== 'rabota') { a.setLoop(THREE.LoopOnce, 1); a.clampWhenFinished = true; } x.act[c.name] = a; x.dur[c.name] = c.duration; }
    x.st = 'rest'; x.lastT = 0; x.hook = x.v.getObjectByName('kran_kuka'); x.pl = x.v.getObjectByName('plocha'); x.vz = x.v.getObjectByName('plocha_vazhe');
    if (x.pl) { x.plPar = x.pl.parent; x.plPos = x.pl.position.clone(); x.plQ = x.pl.quaternion.clone(); x.plS = x.pl.scale.clone(); } if (x.vz) x.vz.visible = false;
    x.play = n => { for (const [k, a] of Object.entries(x.act)) if (k !== n) a.stop(); const a = x.act[n]; if (a) a.reset().play(); }; });
  else rig(ZM.KRAN, ZM.KRAN_LEN, ZM.KRAN_CLIP, x => { crane = x; });
  const _w = new THREE.Vector3(), _q = new THREE.Quaternion();
  // ✨ искрите от чука (адитивни спрайтове — общ материал)
  const sparkM = own(new THREE.SpriteMaterial({ color: 0xffc46a, transparent: true, blending: THREE.AdditiveBlending, depthWrite: false })), sparks = [];
  for (let k = 0; k < 10; k++) { const sp = new THREE.Sprite(sparkM); sp.visible = false; sp.scale.setScalar(0.16); sp.userData.v = new THREE.Vector3(); sp.userData.life = 0; scene.add(sp); sparks.push(sp); }
  const spark = p => { let n = 3; for (const sp of sparks) { if (sp.userData.life > 0) continue; sp.position.copy(p); sp.userData.v.set((Math.random() - 0.5) * 5, 2 + Math.random() * 3, (Math.random() - 0.5) * 5); sp.userData.life = 0.35 + Math.random() * 0.2; sp.visible = true; if (!--n) break; } };
  // ---- хората: спасителите (нашият сапьор с лопата), кучето, сапьорите с количките, парамедиците, пожарникарите, спасените
  let dogSrc = null, medSrc = null;
  load(ZM.DOG_SPAS || ZM.DOG).then(g => { if (!g || K.shut()) return; dogSrc = { scene: g.scene, animations: g.animations, k: 1 }; });
  hn2Uniform('medic').then(g => { if (!K.shut()) medSrc = g; }).catch(() => {});
  // 🦺 nashi_zemetr: спасителите spasitel_m_36 / spasitel_z_31 (вградени idle/walk/…) + klipove_spas_v1 (kopae_raztsi, nosi_nosilka_pred/_zad, signal) + носилката
  let spasSrc = [], nosSrc = null; const lensM = [];
  if (ZM.RESCUER) Promise.all([load(ZM.RESCUER.m), load(ZM.RESCUER.z), load(ZM.CLIPS_SPAS), load(ZM.STRETCHER)]).then(([gm, gz, gc, gn]) => { if (K.shut()) return;
    const C = {}; for (const c of (gc && gc.animations) || []) C[c.name] = c; nosSrc = gn ? (gn.scene.getObjectByName('nosilka') || gn.scene) : null;
    spasSrc = [[gm, ZM.RESCUER_H.m, 'm'], [gz, ZM.RESCUER_H.z, 'z']].filter(([g]) => g).map(([g, h, sx]) => { const by = {}; for (const c of g.animations) by[c.name] = c;
      g.scene.traverse(o => { for (const q of o.material ? [].concat(o.material) : []) if (/lampa_svetlina/.test(q.name) && !lensM.includes(q)) { q.userData.e0 = q.emissiveIntensity; lensM.push(q); } });   // лещата на челника: свети само нощем
      return { scene: g.scene, animations: [by.walk, by.idle, ...g.animations, ...Object.values(C)].filter(Boolean), clips: { ...C, Ped_Idle: by.idle, Idle: by.idle, Walk: by.walk }, nashi: true, sx, k: HN_K * (h > 1.82 ? 1.82 / h + (h - 1.82) / h * 0.4 : 1) }; });
  }).catch(e => console.warn('nashi_zemetr спасители', e && e.message));
  // 🔦 челниците: истински SpotLight-ове само за първите двама спасители (създадени още тук, със сила 0 — без прекомпилация на материалите)
  const HL = ZM.RESCUER ? Array.from({ length: ZM.HEADLAMP.n }, () => { const L = new THREE.SpotLight(ZM.HEADLAMP.col, 0, ZM.HEADLAMP.d, ZM.HEADLAMP.a, ZM.HEADLAMP.pen, 1); L.castShadow = false; scene.add(L); scene.add(L.target); return L; }) : [];
  // 🚑 носилката: двама спасители от един пол (близък ръст) изнасят спасения до линейката; задният — на 2,12 м зад предния в неговите оси
  let carry = null, carried = 0, carryN = 0; const NTS = 1.4;   // timeScale на носачите → ~0,77 м/с
  const dollM = mat(0xc7752e, { roughness: 0.9 }), skinM = mat(0xd9a57e);
  function carryStart(m) {
    const src = spasSrc[carryN % spasSrc.length], f = R[carryN % R.length]; carryN++; if (!src || !f) return null;
    const P = person(src), Z = person(src), k = src.k; P.p.scale.setScalar(k); Z.p.scale.setScalar(k);
    const from = [f[0] + 3, f[1] - f[2] * 12], to = m.teams.svc && m.teams.svc.st === 'onsite' ? [-37, LANE + 2.4] : [TRI[0] + 3, -LANE - 2.4], wp = [[from[0], to[1]], to];   // до линейката на градските служби (иначе — до линейките на пункта): първо през улицата, после покрай колите
    P.at(from[0], from[1], Math.atan2(wp[0][0] - from[0], wp[0][1] - from[1]), 0);
    const root = (P.body.getObjectByName('mixamorigHips') || {}).parent || P.body, n = nosSrc.clone(true); n.position.set(...ZM.NOS.t); n.scale.setScalar(ZM.NOS.s); root.add(n);
    const doll = new THREE.Group(), b = new THREE.Mesh(own(new THREE.CapsuleGeometry(0.19, 1.15, 4, 10)), dollM), hd = new THREE.Mesh(own(new THREE.SphereGeometry(0.12, 12, 10)), skinM);
    b.rotation.x = Math.PI / 2; b.position.set(0, 0.2, -0.1); hd.position.set(0, 0.2, 0.72); doll.add(b, hd); n.add(doll);   // пострадалият — завит с одеяло, на гръб (главата към предния)
    P.anim('nosi_nosilka_pred'); Z.anim('nosi_nosilka_zad'); P.mixer.timeScale = Z.mixer.timeScale = NTS; return { P, Z, wp };
  }
  function carryStep(c, dt) { const { P, Z } = c, d = -ZM.NOS.zad * P.p.scale.x; let done = walkTo(P, c.wp[0][0], c.wp[0][1], ZM.NOS.v * NTS, dt); if (done && c.wp.length > 1) { c.wp.shift(); done = false; }
    Z.at(P.x - Math.sin(P.ry) * d, P.z - Math.cos(P.ry) * d, P.ry, 0); return done; }
  const carryEnd = () => { if (!carry) return; drop(carry.P); drop(carry.Z); carry = null; };
  const sar = [], dogs = [], diggers = [], medics = [], ffs = [], saved = [];
  const fit = (L, want, mk) => { while (L.length < want) { const P = mk(L.length); if (!P) break; L.push(P); } while (L.length > want) drop(L.pop()); };
  let shake = 0, sh = new THREE.Vector3(), lastFound = 0, barkT = 0;
  window.__qzScene = { K, R, dbg: () => ({ bager, grab, crane, truck, carry, sar, dogs, masts, spotL, HL }), after() { shake = 2.2; for (const [x, y, z] of dustSpots) for (let k = 0; k < 4; k++) K.puff(x + (Math.random() - 0.5) * 10, y, z, 3, 0.45); } };
  for (const [x, y, z] of dustSpots) for (let k = 0; k < 5; k++) K.puff(x + (Math.random() - 0.5) * 12, y - 3, z, 3.5, 0.5);   // прахът от срутването
  const tdrive = (tm, path, m) => { if (!tm || tm.st === 'ready') return null; let u = 1; if (tm.st === 'enroute') u = Math.max(0, Math.min(1, (m.t - tm.t0) / tm.eta)); else if (tm.st === 'back') u = Math.max(0, 1 - (m.t - tm.t0) / 0.18);
    if (u <= 0) return null; const [a, b] = path, e = 1 - Math.pow(1 - u, 2); return [a[0] + (b[0] - a[0]) * e, a[1] + (b[1] - a[1]) * e]; };

  // ---- 💡 прожекторите: 3 мачти между руините и улицата; по един истински SpotLight на мачта (без сенки), фалшиви конуси и ярки петна
  // (светлините се създават тук, с 0 сила — иначе нова светлина по-късно прекомпилира всички материали)
  const masts = R.slice(0, 3).map(([x, z, s], i) => ({ at: [x + (i % 2 ? -11 : 11), z - s * 15], aim: new THREE.Vector3(x, 4, z), g: null, heads: [], tel: [] }));
  for (const M of masts) { const put = g => { g.position.set(M.at[0], 0, M.at[1]); g.lookAt(M.aim.x, 0, M.aim.z); g.visible = false; scene.add(g); M.g = g; M.heads = zmHeads(g); g.traverse(o => { if (/^masta_\d/.test(o.name)) M.tel.push([o, o.scale.y]); }); };
    if (ZM.LIGHT_TOWER) load(ZM.LIGHT_TOWER).then(g => { if (g && !K.shut()) { const c = g.scene.clone(true); shadows(c); put(c); M.tel = []; lensOf(c);   // 💡 нашата кула: вдигането — с клиповете (razgavane / sgavane), не с кода
      M.mx = new THREE.AnimationMixer(c); M.act = {}; for (const a of g.animations) { const x = M.mx.clipAction(a); x.setLoop(THREE.LoopOnce, 1); x.clampWhenFinished = true; M.act[a.name] = x; } M.ramka = c.getObjectByName('ramka'); M.up = 0; mix.push(M.mx); } }); else { const g = zmMast(THREE); put(g); M.heads = g.userData.heads; } }
  const spotL = masts.map(M => { const L = new THREE.SpotLight(ZM.LIGHT_COL, 0, ZM.LIGHT_TOWER ? ZM.SPOT.d : 90, ZM.LIGHT_TOWER ? ZM.SPOT.a : 0.55, ZM.LIGHT_TOWER ? ZM.SPOT.pen : 0.9, 2); L.castShadow = false; scene.add(L); scene.add(L.target); L.target.position.copy(M.aim); return L; });
  const cones = masts.flatMap(() => [zmCone(THREE), zmCone(THREE)]); cones.forEach(c => scene.add(c));
  const glows = masts.flatMap(() => [0, 1, 2, 3].map(() => zmGlow(THREE))); glows.forEach(g => scene.add(g));
  // 🔦 лещите на нашите прожектори (prozhektor_svetlina): 0 денем, ~6 нощем
  const lens = new Set(); function lensOf(o) { o.traverse(q => { for (const mm of q.material ? [].concat(q.material) : []) if (mm.name === 'prozhektor_svetlina') lens.add(mm); }); }
  // 🚒 спасителният камион (екипът „Прожектори“): opskit го кара по улицата (cfg.cars.light) — тук само клиповете, бурканите, шкафовете и прожекторите (конуси и петна, без истински светлини)
  let truck = null; const tCones = ZM.RESCUE_TRUCK ? [zmCone(THREE), zmCone(THREE)] : [], tGlows = ZM.RESCUE_TRUCK ? [0, 1, 2, 3].map(() => zmGlow(THREE)) : []; tCones.forEach(c => scene.add(c)); tGlows.forEach(g => scene.add(g));
  let truckG = null; if (ZM.RESCUE_TRUCK) load(ZM.RESCUE_TRUCK).then(g => { if (g && !K.shut()) truckG = g; });
  function truckFind() { const o = scene.getObjectByName('spas_kamion26'); if (!o) return null; const T = { o, M: new THREE.AnimationMixer(o), act: {}, up: 0, ramka: o.getObjectByName('ramka'), heads: zmHeads(o), A: [], B: [], shk: [] };
    for (const a of truckG.animations) { const x = T.M.clipAction(a); x.setLoop(THREE.LoopOnce, 1); x.clampWhenFinished = true; T.act[a.name] = x; } mix.push(T.M); lensOf(o);
    const mA = [], mB = []; o.traverse(q => { const k = /^lampa_sinya_(\d)/.exec(q.name); if (k && q.isMesh) { const grp = ZM.BEACON_A.includes(+k[1]) ? T.A : T.B; q.material = own(q.material.clone()); q.material.userData.e0 = q.material.emissiveIntensity || 1; grp.push(q.material); }
      if (/^shkaf_[LD]\d$/.test(q.name)) T.shk.push([q, q.scale.y]); }); return T; }
  let lit = 0; const hp = new THREE.Vector3(), nightSky = new THREE.Color(0x0b1424), daySky = new THREE.Color();
  // 🔊 sfx-batch3: кучето лае при откритие (и понякога, докато души); багерът — мотор и хидравличният чук при руината, докато копае;
  // автокранът — моторът (по-ниско); генераторът на прожекторите — тих цикъл, докато светят. Всичко — по разстоянието от камерата на картата.
  let s3f = -1, s3sn = 5;
  function snd(m, tt, dt, lOn) {
    const cam = K.cam, dg = dogs[0], work = k => m.teams[k] && m.teams[k].st === 'onsite' && !m.recov;
    if (s3f < 0 || !dg) s3f = m.found;
    else if (m.found > s3f + 0.5) { s3f = m.found; s3sn = 6 + Math.random() * 6; s3Shot('quake-dog', dg.x, 0.6, dg.z, { ops: 1, cam, vol: 0.55, near: 20, r: 200, floor: 0.3, gap: 2 }); }
    else if ((s3sn -= dt) <= 0) { s3sn = 8 + Math.random() * 10; s3Shot('quake-dog', dg.x, 0.6, dg.z, { ops: 1, cam, vol: 0.22, near: 20, r: 180, floor: 0.15, dur: 1.3, rate: 0.94 + Math.random() * 0.12 }); }
    if (bager && bager.v.visible) { const p = bager.v.position, w = work('dig'), f = R[1 % R.length];
      s3Ping('o.excavator', 'quake-excavator', p.x, 2, p.z, { cam, vol: w ? 0.3 : 0.16, near: 20, r: 220, floor: 0.2 });
      if (w && (bager.tip ? bager.hitting : tt % 11 < 7)) { const q = bager.tip ? bager.tw : { x: f[0], y: 2, z: f[1] }; s3Ping('o.breaker', 'quake-breaker', q.x, q.y, q.z, { cam, vol: 0.24, near: 20, r: 200, floor: 0.15 }); } }   // 🔨 nashi_zemetr: само докато чукът удря, от върха на шилото
    if (crane && crane.v.visible) { const p = crane.v.position; s3Ping('o.crane', 'quake-excavator', p.x, 2, p.z, { cam, vol: work('crane') ? 0.2 : 0.12, near: 20, r: 220, floor: 0.15, rate: 0.82 }); }
    if (lOn && lit > 0.05 && masts[0]) s3Ping('o.gen', 'light-generator', masts[0].at[0], 1, masts[0].at[1], { cam, vol: 0.13 * lit, near: 15, r: 160, floor: 0.12 });
  }
  return {
    update(m, tt, dt) {
      const on = k => m.teams[k] && m.teams[k].st === 'onsite', P0 = K.peds();
      // прахът: над руините, докато се копае (и малко — първите часове)
      const dusty = (on('dig') || on('crane') || on('sar')) && !m.recov ? 0.25 : m.t < 0.3 ? 0.35 : 0.04;
      if (Math.random() < dusty) { const d = dustSpots[(Math.random() * dustSpots.length) | 0]; if (d) K.puff(d[0] + (Math.random() - 0.5) * 12, 2 + Math.random() * 4, d[2], 2.4, 0.38); }
      // газът: бяла струя при теч, огън при пожар
      if (m.gas === 'leak' && Math.random() < 0.6) K.puff(gasP[0], gasP[1] + 0.4, gasP[2], 0.8, 0.18);
      gasFire.update(tt, m.gas === 'fire' ? 1 : 0); ruinFire.update(tt, m.gas === 'fire' ? 0.8 : 0); if (m.gas === 'fire' && Math.random() < 0.4) K.puff(GAS[0], 6, GAS[1], 2.5, 0.75);
      // флагчетата: колкото открити (до 1 на човек, най-много всички места)
      const nf = Math.min(flags.length, Math.ceil(m.found)); flags.forEach((f, i) => { f.visible = i < nf; }); flagM.emissiveIntensity = 0.4 + 0.5 * Math.abs(Math.sin(tt * 4));
      // 🦺 спасителите: по 2 на руина (до 6) — копаят на ръка пред руината
      if (spasSrc.length) fit(sar, on('sar') ? Math.min(6, R.length * 2) : 0, i => { const src = spasSrc[i % spasSrc.length], P = person(src), f = flagSpots[(i * 2) % flagSpots.length], sg = Math.sign(f[2]);   // 🦺 нашите: на колене, ровят с ръце (купчината — на 0,35–0,6 м пред тях)
        P.at(f[0] + (i % 2 ? 1.2 : -1.2), f[2] - sg * 0.9, sg > 0 ? 0 : Math.PI, 0); P.anim('kopae_raztsi'); P.mixer.timeScale = 0.9 + Math.random() * 0.2; P.lamp = P.body.getObjectByName('lampa_chelna'); return P; });
      else if (P0.length || K.sap()) fit(sar, on('sar') ? Math.min(6, R.length * 2) : 0, i => { const src = K.sap() || K.ff() || P0[0]; if (!src) return null; const P = person(src, { tint: 0xff8c00 }); const f = flagSpots[(i * 2) % flagSpots.length]; P.at(f[0] + (i % 2 ? 1.2 : -1.2), f[2] - Math.sign(f[2]) * 1.5, Math.sign(f[2]) > 0 ? 0 : Math.PI, 0);
        if (src.nashi2 === 'sapper' && hn2Prop(P.body, 'lopata')) P.anim('Kopae'); else P.anim(src === K.ff() ? 'Gasi' : 'Work'); return P; });
      // 🐕 кучето: обикаля пред руините и души; щом се открие човек — лае ~3 s
      if (dogSrc) fit(dogs, on('sar') && !m.recov ? Math.min(2, R.length) : 0, i => { const P = person(dogSrc); P.body.traverse(q => { if (/LOD1/i.test(q.name)) q.visible = false; }); const f = R[i]; P.at(f[0] - 6, f[1] - Math.sign(f[1]) * 10, 0, 0); P.seg = [f[0] - 8, f[0] + 8, f[1] - Math.sign(f[1]) * 10]; P.dir = 1; P.anim(ZM.DOG_CLIPS.sniff); return P; });
      if (m.found > lastFound + 0.5) { barkT = 3; lastFound = m.found; } else if (m.found < lastFound) lastFound = m.found; barkT -= dt;
      if (sar[0] && sar[0].src.sx) sar[0].anim(barkT > 0 ? 'signal' : 'kopae_raztsi');   // 🙌 откриха човек — първият дава знак („V“ над главата)
      { const nk = qzNight(m); for (const q of lensM) q.emissiveIntensity = (q.userData.e0 ?? 1) * Math.min(1, nk * 1.5);   // 🔦 челниците нощем
        HL.forEach((L, i) => { const P = sar[i], on2 = nk > 0.3 && P && P.lamp; L.intensity = on2 ? ZM.HEADLAMP.i * Math.min(1, (nk - 0.3) * 3) : 0; if (!on2) return; P.lamp.updateWorldMatrix(true, false); P.lamp.getWorldPosition(L.position); L.target.position.copy(P.lamp.localToWorld(_w.set(0, 0, 3))); }); }
      // 🚑 носилката: всеки спасен (докато спасителите са на място) — двама го изнасят до линейката
      if (spasSrc.length && nosSrc) { if (!on('sar') || m.out) carryEnd(); else if (!carry && m.rescued >= carried + 1) { carried = Math.floor(m.rescued); carry = carryStart(m); }
        if (carry && carryStep(carry, dt)) carryEnd(); }
      for (const [i, P] of dogs.entries()) { if (barkT > 0) { P.anim(ZM.DOG_CLIPS.bark); continue; } const walk = (tt + i * 3) % 9 < 6; P.anim(walk ? ZM.DOG_CLIPS.walk : ZM.DOG_CLIPS.sniff);   // 6 s ходи, 3 s души
        if (walk && walkTo(P, P.dir > 0 ? P.seg[1] : P.seg[0], P.seg[2], 0.9, dt)) P.dir = -P.dir; }
      // 🚜 сапьорите с количките: напред-назад между руината и улицата
      fit(diggers, on('dig') ? 4 : 0, i => { const src = K.sap() || K.ff() || P0[0]; if (!src) return null; const P = person(src, { tint: 0x4b6b3a }); const f = R[(i + 1) % R.length]; P.a = [f[0] - 4 + i * 2, f[1] - Math.sign(f[1]) * 11]; P.b = [f[0] - 4 + i * 2, Math.sign(f[1]) * 5.5]; P.at(...P.a, 0, 0); P.dir = 1;
        if (src.nashi2 === 'sapper') hn2Prop(P.body, 'kolichka'); P.anim(src.nashi2 === 'sapper' ? 'Buta' : 'Walk'); return P; });
      for (const P of diggers) if (walkTo(P, ...(P.dir > 0 ? P.b : P.a), 0.9, dt)) P.dir = -P.dir;
      // 🚑 парамедиците: клекнали при спасените на пункта
      if (medSrc) fit(medics, on('med') ? 3 : 0, i => { const P = person(medSrc); P.at(TRI[0] - 9 + i * 3.6 + 0.8, TRI[1] + 2, -Math.PI / 2, 0); P.anim('Ped_Idle'); return P; });
      // 🚒 пожарникарите: при газта, докато има теч/пожар (после стоят до колата)
      if (K.ff()) fit(ffs, on('fire') ? 3 : 0, i => { const P = person(K.ff()); P.at(gasP[0] - 3 + i * 2, gasP[2] - Math.sign(gasP[2]) * 3, Math.sign(gasP[2]) > 0 ? 0 : Math.PI, 0); if (P.src.nashi) hn2Prop(P.body, 'markuch'); return P; });
      for (const P of ffs) P.anim(m.gas === 'fire' || m.gas === 'leak' ? 'Gasi' : 'Idle');
      // ✅ спасените: седят на пункта (до 18), с одеяла (оранжев оттенък), ако има медици
      if (P0.length) fit(saved, Math.min(18, Math.round(m.rescued)), i => { const P = person(P0[(i + 2) % P0.length], { tint: m.teams.med.st === 'onsite' ? 0xd9822b : null }); P.at(TRI[0] - 10 + (i % 6) * 3.2, TRI[1] + 12 + Math.floor(i / 6) * 2.4, Math.PI, 0); P.anim(i % 3 ? 'Sit_Breathing' : 'Idle'); return P; });
      // 🚜 багерът: идва по улицата, после копае до втората руина
      bagerLb = null; if (bager) { const tm = m.teams.dig, f = R[1 % R.length], to = [f[0] + 9, f[1] - Math.sign(f[1]) * 12], p = tdrive(tm, [[170, -LANE], to], m);
        bager.v.visible = !!p; if (p) { bager.v.position.set(p[0], 0, p[1]); bager.v.rotation.y = tm.st === 'onsite' ? (Math.sign(f[1]) > 0 ? 0 : Math.PI) : -Math.PI / 2; bager.M.timeScale = tm.st === 'onsite' && !m.recov ? 1 : 0; bagerLb = [p[0], 7, p[1]]; } }
      // 🔨 чукът: в 2–6 s от chuka — 4 удара/с; при всеки удар прах и искри от върха на шилото (звукът — snd: quake-breaker от върха)
      if (bager && bager.tip && bager.A) { const [h0, h1, hz] = ZM.CHUK_HIT, t = bager.A.time; bager.hitting = bager.v.visible && bager.M.timeScale > 0 && t >= h0 && t < h1;
        if (bager.hitting) { bager.tip.updateWorldMatrix(true, false); bager.tip.localToWorld(bager.tw.set(0, -ZM.CHUK_TIP, 0)); bager.tw.y = Math.max(0.05, bager.tw.y); const n = Math.floor((t - h0) * hz);
          if (n !== bager.hitN) { bager.hitN = n; K.puff(bager.tw.x, bager.tw.y + 0.2, bager.tw.z, 1.1, 0.22); spark(bager.tw); } } else bager.hitN = -1; }
      for (const sp of sparks) if (sp.userData.life > 0) { sp.userData.life -= dt; sp.userData.v.y -= 14 * dt; sp.position.addScaledVector(sp.userData.v, dt); if (sp.position.y < 0.03) { sp.position.y = 0.03; sp.userData.v.y *= -0.3; } sp.visible = sp.userData.life > 0; }
      // 🦾 щипката: идва с багерите, вади отломки от третата руина; отломката — в челюстите 2,8–5,9 s, после остава там, където я пусна
      if (grab) { const tm = m.teams.dig, f = R[2 % R.length], sg = Math.sign(f[1]), to = [f[0] - 10, f[1] - sg * 11.5], p = tdrive(tm, [[175, -LANE], to], m);   /* встрани от спасителите при флагчетата */
        grab.v.visible = !!p; if (p) { grab.v.position.set(p[0], 0, p[1]); grab.v.rotation.y = tm.st === 'onsite' ? (sg > 0 ? 0 : Math.PI) : -Math.PI / 2; grab.M.timeScale = tm.st === 'onsite' && !m.recov ? 1 : 0; }
        if (deb && grab.jaw && grab.A) { const t = grab.A.time, [a0, a1] = ZM.SHTIPKA_HOLD, hold = !!p && grab.M.timeScale > 0 && t >= a0 && t < a1; grab.jaw.updateWorldMatrix(true, false);
          if (hold) { grab.jaw.localToWorld(deb.position.set(0, -ZM.SHTIPKA_GRIP, 0)); grab.jaw.getWorldQuaternion(deb.quaternion); deb.visible = true; grab.had = true; }
          else if (grab.had && !grab.down) { deb.position.y = 0.3; deb.rotation.set(0.2, deb.rotation.y, 0.1); grab.down = true; }   // пусната — на купа
          if (hold) grab.down = false; if (!p) deb.visible = false; } }
      // 🏗️ автокранът: идва, стъпва до първата руина и работи
      craneLb = null; if (crane && crane.man) { const tm = m.teams.crane, f = R[0], sg = Math.sign(f[1]), dir = sg < 0 ? -1 : 1, to = [f[0] - 10, f[1] - sg * 10.5], C = crane;   // 🏗️ манипулаторът: спира с дясната страна към руината
        const work = tm.st === 'onsite' && !m.recov, folded = C.st === 'rest' || C.st === 'folded';
        if (work && folded) { C.play('razgavane'); C.st = 'unfold'; }
        else if (C.st === 'unfold' && C.act.razgavane && C.act.razgavane.time >= C.dur.razgavane - 0.02) { if (work) { C.play('rabota'); C.st = 'work'; C.lastT = 0; } else { C.play('sgavane'); C.st = 'fold'; } }
        else if (C.st === 'work' && !work) C.foldReq = true;
        if (C.st === 'work' && C.act.rabota) { const t = C.act.rabota.time, [p0, p1] = ZM.MANIP_PLOCHA;
          if (C.foldReq && t < C.lastT) { C.foldReq = false; C.play('sgavane'); C.st = 'fold'; }   // сгъва се в края на цикъла (rabota почва и свършва в работната поза)
          else if (C.pl && C.hook) { if (t >= p0 && t < p1) { if (C.pl.parent !== scene) scene.attach(C.pl); C.hook.updateWorldMatrix(true, false); C.hook.getWorldPosition(_w); C.pl.position.copy(_w); C.pl.position.y -= ZM.MANIP_VAZHE * C.v.children[0].scale.y;   /* fitTo: мащабът е във вътрешната група */ C.v.getWorldQuaternion(C.pl.quaternion); if (C.vz) C.vz.visible = true; C.pick = C.pick || C.pl.position.clone().setY(0.2); }
            else if (t >= p1) { if (C.pl.parent !== C.plPar) { C.plPar.add(C.pl); C.pl.position.copy(C.plPos); C.pl.quaternion.copy(C.plQ); C.pl.scale.copy(C.plS); } if (C.vz) C.vz.visible = false; }
            else if (C.pick) { if (C.pl.parent !== scene) scene.attach(C.pl); C.pl.position.copy(C.pick); C.v.getWorldQuaternion(C.pl.quaternion); if (C.vz) C.vz.visible = false; } }   // следващата плоча — на земята, откъдето куката взе предишната
          C.lastT = t; }
        if (C.st === 'fold' && C.act.sgavane && C.act.sgavane.time >= C.dur.sgavane - 0.02) C.st = 'folded';
        if (C.st !== 'work' && C.pl && C.pl.parent !== C.plPar) { C.plPar.add(C.pl); C.pl.position.copy(C.plPos); C.pl.quaternion.copy(C.plQ); C.pl.scale.copy(C.plS); if (C.vz) C.vz.visible = false; }
        let p = tdrive(tm, [[-175 * dir, dir * LANE], to], m); if (tm.st === 'back' && (C.st === 'unfold' || C.st === 'work' || C.st === 'fold')) { p = to; if (C.st === 'work') C.foldReq = true; }   // тръгва чак след сгъването
        C.v.visible = !!p; if (p) { C.v.position.set(p[0], 0, p[1]); C.v.rotation.y = dir * Math.PI / 2; C.M.timeScale = 1; craneLb = [p[0], 6, p[1]]; } }
      else if (crane) { const tm = m.teams.crane, f = R[0], to = [f[0] - 10, f[1] - Math.sign(f[1]) * 13], p = tdrive(tm, [[-170, LANE], to], m);
        crane.v.visible = !!p; if (p) { crane.v.position.set(p[0], 0, p[1]); crane.v.rotation.y = tm.st === 'onsite' ? (Math.sign(f[1]) > 0 ? 0 : Math.PI) : Math.PI / 2; crane.M.timeScale = tm.st === 'onsite' && !m.recov ? 1 : 0; craneLb = [p[0], 6, p[1]]; } }
      for (const M of mix) M.update(dt);
      // небето — прашно в началото, после се прочиства
      const k = Math.min(1, m.t / 0.8), nk = qzNight(m); daySky.setRGB(0.66 + k * 0.06, 0.64 + k * 0.12, 0.58 + k * 0.22); K.sky.copy(daySky).lerp(nightSky, nk); scene.fog.color.copy(K.sky);
      K.sun.intensity = 2.1 * (1 - 0.93 * nk); K.hemi.intensity = 1.1 * (1 - 0.78 * nk);   // 🌙 нощта на мястото (часът при труса + изминалото)
      // 🧱 купчините на нашите руини слягат с разчистването (багерът и кранът)
      for (const r of ruins) if (r.userData.parts) zmKup(r.userData.parts, 1 - Math.min(1, m.clear / 100) * 0.3);
      // 💡 прожекторите: мачтите стоят, щом екипът е на място; светват при здрач (плавно), телескопът се вдига
      const lOn = m.teams.light && m.teams.light.st === 'onsite'; lit += ((qzLit(m) ? 1 : 0) - lit) * Math.min(1, dt * 1.5); lightLb = null;
      masts.forEach((M, i) => { if (!M.g) return; M.g.visible = lOn;
        if (M.mx) { if (lOn && !M.up) { M.up = 1; M.act.sgavane && M.act.sgavane.stop(); M.act.razgavane.reset().play(); } else if (!lOn && M.up) { M.up = 0; M.mx.stopAllAction(); }   // вдига се, щом екипът е на място
          if (M.up && M.act.razgavane.time >= M.act.razgavane.getClip().duration - 0.02) { if (M.ramka) M.ramka.rotation.y = 0; M.heads.forEach(h => { h.rotation.x = ZM.LIGHT_TILT; }); } }   // вдигната: рамката — към руината (+Z на кулата), наклон за близката руина for (const [o, s0] of M.tel) o.scale.y = s0 * (0.45 + 0.55 * lit); if (!lOn) return; if (i === 0) lightLb = [M.at[0], ZM.LIGHT_TOWER_H + 3, M.at[1]];
        M.g.updateMatrixWorld(true); M.heads[0].getWorldPosition(hp); spotL[i].position.copy(hp); spotL[i].intensity = 600 * lit;
        const ends = [M.heads[0], M.heads[M.heads.length - 1]]; ends.forEach((h, j) => { const c = cones[i * 2 + j]; c.visible = lit > 0.02; if (!c.visible) return; h.getWorldPosition(hp); zmAim(c, hp, M.aim.clone().add(new THREE.Vector3((j ? 4 : -4), -3, 0)), 6.5); });
        M.heads.slice(0, 4).forEach((h, j) => { const gl = glows[i * 4 + j]; gl.visible = lit > 0.02; if (!gl.visible) return; h.getWorldPosition(gl.position); gl.scale.setScalar((M.mx ? 1.1 : 2.6) + 0.3 * Math.sin(tt * 3 + j));   /* нашата кула: 4 прожектора един до друг — по-малки петна */ gl.material.opacity = lit; }); });
      if (!lOn) { cones.forEach(c => { c.visible = false; }); glows.forEach(g => { g.visible = false; }); spotL.forEach(L => { L.intensity = 0; }); }
      zmLampOn(THREE, lOn ? lit : 0); for (const q of lens) q.emissiveIntensity = 6 * (lOn ? lit : 0);
      // 🚒 камионът: vdigane на място, spuskane при тръгване; бурканите A/B ~2 Hz; шкафовете отворени; рамката — към руините (вляво/вдясно)
      if (truckG && !truck) truck = truckFind();
      if (truck) { const tm = m.teams.light, T = truck, here = tm.st === 'onsite', blink = tm.st === 'enroute' || here, ph = ((tt * 4) | 0) % 2;
        if (here && !T.up) { T.up = 1; T.act.spuskane && T.act.spuskane.stop(); T.act.vdigane && T.act.vdigane.reset().play(); } else if (!here && T.up) { T.up = 0; T.act.vdigane && T.act.vdigane.stop(); T.act.spuskane && T.act.spuskane.reset().play(); }
        T.A.forEach(q => { q.emissiveIntensity = blink && !ph ? q.userData.e0 : 0; }); T.B.forEach(q => { q.emissiveIntensity = blink && ph ? q.userData.e0 : 0; });
        const raised = T.up && T.act.vdigane && T.act.vdigane.time >= T.act.vdigane.getClip().duration - 0.02; T.shk.forEach(([q, s0]) => { q.scale.y = T.up ? Math.max(0.08, q.scale.y - dt * 0.6) : s0; });
        if (raised && T.ramka) { T.ramka.rotation.y = R[0][1] < 0 ? Math.PI / 2 : -Math.PI / 2; T.heads.forEach(h => { h.rotation.x = 0.35; }); }   // руините вляво от камиона (той гледа към +X) → рамката наляво
        const tl = raised && lit > 0.02; T.o.updateMatrixWorld(true);
        tCones.forEach((c, j) => { c.visible = tl; if (!tl) return; const h = T.heads[j ? T.heads.length - 1 : 0]; h.getWorldPosition(hp); zmAim(c, hp, h.localToWorld(_w.set(0, 0, 16)), 4.5); });
        tGlows.forEach((g, j) => { const h = T.heads[j]; g.visible = tl && !!h; if (!g.visible) return; h.getWorldPosition(g.position); g.scale.setScalar(2.2); g.material.opacity = lit; }); }
      if (S3_ON) snd(m, tt, dt, lOn);   // 🔊 sfx-batch3
      // вторичният трус: клатим камерата (отместването се връща в следващия кадър)
      K.cam.position.sub(sh); K.ctl.target.sub(sh); sh.set(0, 0, 0);
      if (shake > 0) { shake -= dt; const a = Math.min(1, shake) * 0.6; sh.set(Math.sin(tt * 31) * a, Math.sin(tt * 23) * a * 0.5, Math.sin(tt * 27 + 1) * a); K.cam.position.add(sh); K.ctl.target.add(sh); }
    },
    close() { craneLb = bagerLb = lightLb = null; carryEnd(); HL.forEach(L => { L.intensity = 0; }); for (const q of lensM) q.emissiveIntensity = q.userData.e0 ?? q.emissiveIntensity; zmLampOn(THREE, 0); window.__qzScene = null; for (const M of mix) M.stopAllAction(); s3Stop('o.'); },
  };
}
