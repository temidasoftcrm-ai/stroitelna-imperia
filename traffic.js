// traffic.js — трафикът в града (Лабораторията → traffic2): ленти → дистанция → кръстовища (→ фарове — по-късно).
// Опростена симулация без физика:
//  • Ленти: всяка улица — по една насочена траектория за всяка посока (вдясно или вляво — drive), отрязана преди възлите;
//    през възела — плавни свързващи криви (Безие) от всяка входяща към всяка изходяща лента (без обръщане назад).
//  • Дистанция: колите по пътека са подредени по позиция; всяка следи само предната (в своята пътека или в следващата),
//    ускорение по IDM (минимум + скорост × време + според разликата в скоростите), реалната дължина на колата;
//    твърдо ограничение за една стъпка — никога не минава през предната, дори при забавен кадър.
//  • Кръстовища: светофар с фази (оста А направо/надясно → оста А наляво → оста Б направо/надясно → оста Б наляво, с жълто и
//    кратко всички-червено); без светофар — предимство по главната улица и „дясно“; влиза се само при свободна конфликтна
//    зона (без пресичаща се заета крива) и място на изходящата лента след кръстовището.
//  • Фиксирана стъпка (1/30 s), отделена от рисуването: при 4× се правят повече стъпки, без прескачане; колите се рисуват
//    между последните две стъпки (плавно). Таванът на колите (maxCars) е само визуален — доставките са другаде.
//  • Светлините: фаровете светят с нощта (общият материал — новата кола веднага е в текущото състояние); стоповете — по-ярки при
//    спиране и денем; мигачите — преди и в завоя, независимо от часа; истински прожектори — само за 4-те най-близки до камерата
//    коли нощем (без сенки), с хистерезис около здрача.
//  • 🚗 traffic-gap (55): освен предната по пътеката — коридорът пред колата (решетка 12 м, без O(N²)): никоя кола не минава през друга
//    (сливания, кръстовища, агенти, ремаркета); изпреварване на бавна кола в съседната лента в същата посока, ако е свободна;
//    кордонът на инцидент (opts.blockers с r/dx/dz/w) — колите от двете страни спират пред конусите, чакат на опашка, след 10–25 s обръщат.
// Мрежата: { nodes: [{ id, x, z, signal }], edges: [{ a, b, pts?: [[x,z]…], lanes: 1, w, rank }] } — сега от решетката
// на града (gridNetwork), после — от плана на улиците (част A).
import * as THREE from 'three';
import { canvasTex } from './texdata.js';   // fac-data (T1): статичните платна → собствени данни (не се губят)
import { lampMats, truckLamps, sirenKind, beaconsLit } from './vehmodels.js';
import { feature } from './lab/feature.js';   // car-lens (55): по-малките лещи на фаровете
import { makeRouter } from './junctionpaths.js';

const H = 1 / 30;                 // фиксираната стъпка, s
const V_LANE = 12, V_TURN = 6.5;  // желана скорост по улица / в завой, m/s
const A_MAX = 2.6, B_COMF = 3.5;  // ускорение и комфортно спиране, m/s²
const JAM_N = 8, JAM_S = 20, POL_T = 7;   // #28: задръстване — ≥ JAM_N спрели коли на подходите на възела ≥ JAM_S s; полицаят пуска по един подход за POL_T s
const S0 = 2.2, T_HEAD = 1.1;     // минимална дистанция (m) и време до предната (s)
const W_HEAVY = 6;                // автобусите и камионите — само по улици с платно поне толкова (m)
const G_TIME = 9, Y_TIME = 2.2, L_TIME = 4.5, ALLRED = 0.8;   // фазите на светофара, s

// ---- геометрия: полилиния с натрупани дължини; точка и посока по разстояние s
function mkPath(pts, kind, extra) {
  const cum = [0]; for (let k = 1; k < pts.length; k++) cum.push(cum[k - 1] + Math.hypot(pts[k][0] - pts[k - 1][0], pts[k][1] - pts[k - 1][1]));
  return { pts, cum, len: cum[cum.length - 1], kind, cars: [], ...extra };
}
function at(p, s, out) {
  s = Math.max(0, Math.min(p.len, s)); let k = 1; while (k < p.cum.length - 1 && p.cum[k] < s) k++;
  const a = p.pts[k - 1], b = p.pts[k], d = p.cum[k] - p.cum[k - 1] || 1, t = (s - p.cum[k - 1]) / d;
  out.x = a[0] + (b[0] - a[0]) * t; out.z = a[1] + (b[1] - a[1]) * t; out.yaw = Math.atan2(b[0] - a[0], b[1] - a[1]);
  out.y = p.ys ? p.ys[k - 1] + (p.ys[k] - p.ys[k - 1]) * t : 0; return out;   // височината (мостовете: plan.roadY)
}
// отместване на полилиния встрани (лентата): d > 0 — вдясно по посоката на движение
function offset(pts, d) {
  return pts.map((p, k) => {
    const a = pts[Math.max(0, k - 1)], b = pts[Math.min(pts.length - 1, k + 1)], dx = b[0] - a[0], dz = b[1] - a[1], l = Math.hypot(dx, dz) || 1;
    return [p[0] - dz / l * d, p[1] + dx / l * d];   // дясно от посоката (x, z) е (−dz, dx)
  });
}
function trim(pts, a, b) {   // маха a метра отначало и b от края
  const p = mkPath(pts), s0 = Math.min(a, p.len * 0.45), s1 = Math.max(s0 + 0.5, p.len - b), out = [], o = {};
  at(p, s0, o); out.push([o.x, o.z]);
  for (let k = 1; k < pts.length - 1; k++) if (p.cum[k] > s0 && p.cum[k] < s1) out.push(pts[k]);
  at(p, s1, o); out.push([o.x, o.z]); return out;
}
// най-малкият радиус на кривата → скорост в завоя (странично ускорение ≤ 2,5 m/s²), поне 2 m/s
function curveV(pts, vmax) {
  let r = 1e9; for (let k = 1; k < pts.length - 1; k++) { const a = pts[k - 1], b = pts[k], q = pts[k + 1], A = Math.hypot(b[0] - a[0], b[1] - a[1]), B = Math.hypot(q[0] - b[0], q[1] - b[1]), C = Math.hypot(q[0] - a[0], q[1] - a[1]), ar = Math.abs((b[0] - a[0]) * (q[1] - a[1]) - (b[1] - a[1]) * (q[0] - a[0])) / 2; if (ar > 1e-6) r = Math.min(r, A * B * C / (4 * ar)); }
  return Math.max(2, Math.min(vmax, Math.sqrt(2.5 * r)));
}
function bezier(p0, p1, p2, n = 10) { const out = []; for (let k = 0; k <= n; k++) { const t = k / n, u = 1 - t; out.push([u * u * p0[0] + 2 * u * t * p1[0] + t * t * p2[0], u * u * p0[1] + 2 * u * t * p1[1] + t * t * p2[1]]); } return out; }
const segX = (a, b, c, d) => { const r = (b[0] - a[0]) * (d[1] - c[1]) - (b[1] - a[1]) * (d[0] - c[0]); if (Math.abs(r) < 1e-9) return false; const t = ((c[0] - a[0]) * (d[1] - c[1]) - (c[1] - a[1]) * (d[0] - c[0])) / r, u = ((c[0] - a[0]) * (b[1] - a[1]) - (c[1] - a[1]) * (b[0] - a[0])) / r; return t > 0.02 && t < 0.98 && u > 0.02 && u < 0.98; };
function crosses(p, q) { for (let i = 1; i < p.pts.length; i++) for (let j = 1; j < q.pts.length; j++) if (segX(p.pts[i - 1], p.pts[i], q.pts[j - 1], q.pts[j])) return true; return false; }

// ---- мрежа → ленти, връзки, възли
export function buildLanes(net, drive = 'right') {
  const side = drive === 'left' ? -1 : 1, nodes = new Map(net.nodes.map(n => [n.id, { ...n, inL: [], outL: [], conns: [], deg: 0, rad: 0 }]));
  for (const e of net.edges) { for (const id of [e.a, e.b]) { const n = nodes.get(id); n.deg++; n.rad = Math.max(n.rad, (e.w || 8) * 0.5 + 0.6); } }
  const lanes = [];
  for (const e of net.edges) {
    const A = nodes.get(e.a), B = nodes.get(e.b), pts = e.pts || [[A.x, A.z], [B.x, B.z]], lw = (e.w || 8) / 2 / (e.lanes || 1);
    for (const [from, to, P] of [[A, B, pts], [B, A, [...pts].reverse()]]) for (let k = 0; k < (e.lanes || 1); k++) {
      const lp = trim(offset(P, side * lw * (k + 0.5)), from.deg > 1 ? from.rad : 0, to.deg > 1 ? to.rad : 0);
      const L = mkPath(lp, 'lane', { from: from.id, to: to.id, edge: e, rank: e.rank || 1, vmax: e.vmax || V_LANE });
      lanes.push(L); from.outL.push(L); to.inL.push(L);
    }
  }
  // връзките през възлите: от всяка входяща към всяка изходяща лента (без обратно по същата улица)
  for (const n of nodes.values()) {
    for (const a of n.inL) for (const b of n.outL) {
      if (b.edge === a.edge) continue;
      const p0 = a.pts[a.pts.length - 1], p2 = b.pts[0], da = dirEnd(a), db = dirStart(b);
      const turn = Math.atan2(da[0] * db[1] - da[1] * db[0], da[0] * db[0] + da[1] * db[1]);   // > 0 — наляво (в x,z при поглед отгоре: ляво е −)
      const kind = Math.abs(turn) < 0.35 ? 'straight' : (turn * side < 0 ? 'right' : 'left');
      const ctrl = lineX(p0, da, p2, db) || [(p0[0] + p2[0]) / 2, (p0[1] + p2[1]) / 2];
      const C = mkPath(bezier(p0, ctrl, p2, kind === 'straight' ? 2 : 10), 'conn', { node: n.id, inL: a, outL: b, turn: kind, vmax: kind === 'straight' ? V_LANE * 0.8 : V_TURN, occ: 0, conf: [] });
      n.conns.push(C);
    }
    for (const c of n.conns) for (const d of n.conns) if (c !== d && c.inL !== d.inL && (c.outL === d.outL || crosses(c, d))) c.conf.push(d);
    n.sig = n.signal && n.deg >= 3 ? makeSignal(n) : null;
  }
  return { lanes, nodes };
}
const dirEnd = p => { const a = p.pts[p.pts.length - 2], b = p.pts[p.pts.length - 1], l = Math.hypot(b[0] - a[0], b[1] - a[1]) || 1; return [(b[0] - a[0]) / l, (b[1] - a[1]) / l]; };
const dirStart = p => { const a = p.pts[0], b = p.pts[1], l = Math.hypot(b[0] - a[0], b[1] - a[1]) || 1; return [(b[0] - a[0]) / l, (b[1] - a[1]) / l]; };
function lineX(p, d, q, e) { const r = d[0] * e[1] - d[1] * e[0]; if (Math.abs(r) < 0.05) return null; const t = ((q[0] - p[0]) * e[1] - (q[1] - p[1]) * e[0]) / r; return [p[0] + d[0] * t, p[1] + d[1] * t]; }

// ---- светофар: входящите ленти по две оси (по посоката); фази: А направо+надясно, А наляво, Б направо+надясно, Б наляво
function makeSignal(n) {
  const axis = l => { const d = dirEnd(l); return Math.abs(d[0]) > Math.abs(d[1]) ? 'ew' : 'ns'; };
  for (const l of n.inL) l.axis = axis(l);
  const ph = [['ns', 'go'], ['ns', 'left'], ['ew', 'go'], ['ew', 'left']].filter(([ax, k]) => n.inL.some(l => l.axis === ax) && (k === 'go' || n.conns.some(c => c.inL.axis === ax && c.turn === 'left')));
  return { ph, i: 0, t: Math.random() * G_TIME, stage: 'green' };
}
function sigStep(s, dt) {
  s.t += dt; const [, k] = s.ph[s.i], g = k === 'left' ? L_TIME : G_TIME;
  if (s.stage === 'green' && s.t > g) { s.stage = 'yellow'; s.t = 0; }
  else if (s.stage === 'yellow' && s.t > Y_TIME) { s.stage = 'red'; s.t = 0; }
  else if (s.stage === 'red' && s.t > ALLRED) { s.stage = 'green'; s.t = 0; s.i = (s.i + 1) % s.ph.length; }
}
// може ли да тръгне по връзката c (по светофара): зелено за оста и вида на завоя; при „наляво“ във фазата „направо“ — само ако няма
// насрещен поток (тогава лявото е в своята фаза)
function sigAllows(s, c) {
  if (s.stage !== 'green') return false; if (s.sets) return s.sets[s.i].has(c);   // roadnet.js: фазата е множество от криви (конфликтните — никога заедно)
  const [ax, k] = s.ph[s.i];
  if (c.inL.axis !== ax) return false;
  return k === 'left' ? c.turn === 'left' : c.turn !== 'left' || !s.ph.some(p => p[0] === ax && p[1] === 'left');
}
// светофарът по подходи (за лампите в 3D): { [arm]: { go: 'red'|'yellow'|'green', left: … | null } } — go: направо и надясно,
// left: лявата стрелка (само ако оста има своя лява фаза; иначе null — лявото върви с go)
export function sigArms(n) {
  const s = n.sig; if (!s) return null;
  const [ax, k] = s.ph[s.i], st = s.stage === 'red' ? 'red' : s.stage, out = {};
  for (const l of n.inL) {
    const arm = l.armIn ?? l.axis, hasLeft = s.ph.some(p => p[0] === l.axis && p[1] === 'left'), mine = l.axis === ax;
    out[arm] = { go: mine && k === 'go' ? st : 'red', left: hasLeft ? (mine && k === 'left' ? st : 'red') : null, axis: l.axis };
  }
  return out;
}
// фазата за изгледа (кръгчетата на светофарите в game.js): оста със зелено и дали е жълто
export const sigView = s => s ? { axis: s.ph[s.i][0], yellow: s.stage === 'yellow', red: s.stage === 'red', left: s.ph[s.i][1] === 'left' } : null;

// ---- симулацията
// opts: { scene, net, drive, makeCar() → { obj, len, kind }, maxCars, onSignal(node, view) }
export function createTraffic(opts) {
  const { lanes, nodes } = opts.built || buildLanes(opts.net, opts.drive);   // built — готова мрежа (planNetwork)
  // собствен генератор (seed) — симулацията не зависи от чуждите Math.random (three.js, интерфейса): еднаква при 1× и 4×
  let seed = (opts.seed || 1) >>> 0;
  const rnd = () => { seed = (seed + 0x6D2B79F5) >>> 0; let t = seed; t = Math.imul(t ^ (t >>> 15), t | 1); t ^= t + Math.imul(t ^ (t >>> 7), t | 61); return ((t ^ (t >>> 14)) >>> 0) / 4294967296; };
  { const SG = new Map(); for (const L of lanes) if (L.kind === 'lane' && L.edge && L.from != null && L.ring == null && !L.sibs) { const k = (L.edge.id ?? '') + ':' + L.from + '>' + L.to; (SG.get(k) || SG.set(k, []).get(k)).push(L); }   // успоредните ленти (sibs) — за смяната на лента (laneTo) и маршрута от която и да е (anyFrom)
    for (const g of SG.values()) if (g.length > 1) { g.sort((a, b) => (a.laneI || 0) - (b.laneI || 0)); for (const L of g) L.sibs = g; } }
  const cars = [], tmp = {}, jp = !!opts.jp;   // jp — флагът junction-paths: посоката по хордата (без потрепване), забавяне преди завой, зоната до излизане на задницата, агенти
  let nAg = 0, cid = 0;
  // 🚗 traffic-gap: решетка 12 м — съседите на колата (позициите от предната стъпка; за стъпка колата минава ≤ 0,4 м)
  const GC = 12, GRID = new Map(), gk = (i, j) => (i + 32768) * 65536 + j + 32768, _near = [];
  function gridBuild() { GRID.clear(); for (const c of cars) { if (c.id == null) c.id = ++cid; const k = gk(Math.floor(c.x / GC), Math.floor(c.z / GC)), a = GRID.get(k); if (a) a.push(c); else GRID.set(k, [c]); } }
  function near(x, z, r) { _near.length = 0; const i1 = Math.floor((x + r) / GC), j1 = Math.floor((z + r) / GC); for (let i = Math.floor((x - r) / GC); i <= i1; i++) for (let j = Math.floor((z - r) / GC); j <= j1; j++) { const a = GRID.get(gk(i, j)); if (a) for (const o of a) _near.push(o); } return _near; }
  // коридорът пред колата (ширината ѝ + 0,3 м, до look м): най-близката кола в него — освен в успоредната/насрещната лента; gap — между броните по посоката.
  // Пресичащите се: ако и другата ни вижда пред себе си — минава по-старата (по-малкият id), без взаимно чакане; в кръстовището — без чакащите на стоп линията
  function ahead(c, look) {
    const hx = Math.sin(c.yaw), hz = Math.cos(c.yaw), fr = c.trl ? c.cab / 2 : c.L / 2; let best = null, bg = 1e9, bcd = 1;
    for (const o of near(c.x + hx * look / 2, c.z + hz * look / 2, look / 2 + 10)) {
      if (o === c || o.gone || (c.emOn && o.yieldT > 0) || (o.p !== c.p && (isSib(c.p, o.p) || o.p === oppOf(c.p)))) continue;
      const ox = o.tr ? (o.x + o.tr.x) / 2 : o.x, oz = o.tr ? (o.z + o.tr.z) / 2 : o.z, dx = ox - c.x, dz = oz - c.z, fw = dx * hx + dz * hz; if (fw <= 0) continue;   // ремаркето — по средата на двете части
      const cd = Math.cos(o.yaw - c.yaw); if (cd < -0.5) continue;   // насрещна
      const sn = Math.sqrt(Math.max(0, 1 - cd * cd)), acd = Math.abs(cd); if (Math.abs(dx * hz - dz * hx) > c.w / 2 + sn * o.L / 2 + acd * o.w / 2 + 0.3) continue;
      const g = fw - fr - (acd * o.L / 2 + sn * o.w / 2); if (g > look || g >= bg) continue;
      if (acd < 0.5) { if (c.p.kind === 'conn' && o.p.kind === 'lane' && o.wait > 0) continue;
        const ux = Math.sin(o.yaw), uz = Math.cos(o.yaw), f2 = -dx * ux - dz * uz; if (f2 > 0 && Math.abs(-dx * uz + dz * ux) < o.w / 2 + c.L / 2 + 0.3 && c.id < o.id) continue; }
      bg = g; best = o; bcd = cd;
    }
    return best ? { gap: bg, v: best.v * Math.max(0, bcd), car: best } : null;
  }
  // изпреварване: в съседната лента (същата посока) отпред и отзад има място — и колата отпред там не е бавна наблизо
  const passOk = (c, L2, vs) => { const s = Math.min(c.s, L2.len); for (const o of L2.cars) { const d = o.s - s, room = Math.abs(d) - (o.L + c.L) / 2;
    if (d >= 0 ? room < S0 + c.v * 0.9 || (o.v < vs + 1.5 && room < 30) : room < S0 + o.v * 1.2 + Math.max(0, o.v - c.v) * 1.5) return false; } return true; };
  // таван: ~30% от местата по лентите (иначе на късите улици между кръстовищата решетката се задръства)
  const capacity = Math.floor(lanes.reduce((t, l) => t + l.len, 0) / (4.5 + S0 + 2) * 0.3);
  let acc = 0, steps = 0, left = 0, parked = 0, ovN = 0, uN = 0;   // ovN/uN — traffic-gap: изпреварвания / обръщания пред кордона
  const drop = v => { if (v.remove) v.remove(); else if (v.obj) opts.scene.remove(v.obj); if (v.trailer?.obj) opts.scene.remove(v.trailer.obj); };   // #4: и задната секция на съчленения   // колата: обект (obj) или инстанция (set/remove)
  const free = (p, s, L) => p.cars.every(c => Math.abs(c.s - s) > (c.L + L) / 2 + S0 * 2);
  function spawn() {
    for (let k = 0; k < 12; k++) {
      const ins = lanes.filter(l => l.enter), fromEdge = ins.length && rnd() < 0.35, p = fromEdge ? ins[(rnd() * ins.length) | 0] : lanes[(rnd() * lanes.length) | 0]; if (p.len < 10) continue;
      if (opts.spawnW && !fromEdge && rnd() > opts.spawnW(p)) continue;
      if (opts.bulW && !fromEdge && rnd() > opts.bulW(p)) continue;   /* 🚗 koli (13.12): по-често по булевардите (широките улици) — опашки пред светофарите */   /* #42.8 traffic-grow: по-рядко там, където няма застроено */
      const v = opts.makeCar(); if (!v) return null;
      if (heavyKind(v) && narrow(p)) { drop(v); continue; }   // автобус/камион — не по тясна улица
      const s = fromEdge ? 3 : 2 + rnd() * (p.len - 4);   // от входа на града — в началото на лентата
      if (!free(p, s, v.len)) { drop(v); continue; }   // без нова кола на заето място
      const c = { em: v.obj ? sirenKind(v.obj) : null, obj: v.obj, set: v.set, rm: v.remove, w: v.w || 1.9, h: v.h || 1.45, L: v.len, kind: v.kind, heavy: heavyKind(v), p, s, v: 0, next: null, px: 0, pz: 0, pyaw: 0, x: 0, z: 0, yaw: 0, y: 0, py: 0, wait: 0, a: 0 };
      if (v.trailer) { c.trl = v.trailer.len; c.cab = v.cab || 6; c.tr = { obj: v.trailer.obj, x: 0, z: 0, yaw: 0, hitch: v.trailer.hitch, k: v.trailer.k, ax: v.trailer.ax }; c.trV = v.trailer; }   // #4: съчлененият автобус — задната секция като ремарке
      c.rear = []; c.blinkL = []; c.blinkR = []; for (const o of [v.obj, v.trailer?.obj]) if (o) o.traverse(m => { const l = m.userData.lamp; if (l === 'rear') c.rear.push(m); else if (l === 'blink') (m.userData.side === 'L' ? c.blinkL : c.blinkR).push(m); });
      c.rearMat = c.rear[0]?.material; c.brake = false;
      c.hist = [];
      insert(p, c); pickNext(c); at(p, s, tmp); c.x = c.px = tmp.x; c.z = c.pz = tmp.z; c.y = c.py = tmp.y; c.yaw = c.pyaw = tmp.yaw; if (c.tr) { pose(c); c.px = c.x; c.pz = c.z; c.pyaw = c.yaw; c.tr.px = c.tr.x; c.tr.pz = c.tr.z; c.tr.pyaw = c.tr.yaw; } cars.push(c); return c;
    }
    return null;
  }
  const heavyKind = v => v.kind ? v.kind === 'bus' || v.kind === 'truck' : v.len > 7.5;   // по вида; без вид — по дължината
  const narrow = l => (l.edge?.w || 99) < W_HEAVY;   // лентата е на тясна улица (Рим: 3–6 м)
  const unlist = c => { remove(c.p, c); if (c.tailC) { c.tailC.tails.delete(c); c.tailC = null; } };
  // точка на d метра от центъра на колата по пътя ѝ: назад — по изминатите пътеки (hist), напред — по следващите (маршрута или next)
  function along(c, d, out) {
    let p = c.p, s = c.s + d;
    if (s > p.len) { const fw = c.route ? c.route.slice(c.ri + 1) : c.next ? [c.next] : []; for (const q of fw) { if (s <= p.len) break; if (q.len < 0.05) continue; s -= p.len; p = q; } }   // празните връзки (в пръстена) — без посока, прескачат се
    else if (s < 0) for (const q of c.hist) { if (s >= 0) break; if (q.len < 0.05) continue; s += q.len; p = q; }
    at(p, s, out);
    if (s > p.len || s < 0) { const e = s > p.len ? s - p.len : s; out.x += Math.sin(out.yaw) * e; out.z += Math.cos(out.yaw) * e; }   // извън известния път — по права
    return out;
  }
  // позата: центърът е на пътя, посоката — по хордата между точките ±колесна база/2 (гладко през чупките на полилинията, без скок на ±180°);
  // влекач + ремарке (c.cab, c.trl): влекачът е отпред, ремаркето тегли от шарнира (точка по пътя), оста му — още по-назад по пътя
  const pa = {}, pb = {};
  function pose(c) {
    const head = c.trl ? c.L / 2 - c.cab / 2 : 0, wb = Math.min(5.5, (c.trl ? c.cab : c.L) * 0.62);
    along(c, head + wb / 2, pa); along(c, head - wb / 2, pb);
    c.x = (pa.x + pb.x) / 2; c.z = (pa.z + pb.z) / 2; c.y = (pa.y + pb.y) / 2;
    if (Math.hypot(pa.x - pb.x, pa.z - pb.z) > 0.05) c.yaw = Math.atan2(pa.x - pb.x, pa.z - pb.z);
    if (c.trl) {
      const hz = head - c.cab / 2 + (c.tr.hitch ?? 0.9); along(c, hz, pa); along(c, hz - (c.tr.ax ?? c.trl * 0.78), pb);   // шарнирът и задната ос на ремаркето (#4 съчлененият: шарнирът в хармониката)
      if (c.tr.hitch != null) { const d = c.tr.hitch - c.cab / 2; pa.x = c.x + Math.sin(c.yaw) * d; pa.z = c.z + Math.cos(c.yaw) * d; }   /* #4: шарнирът — на самата предна секция (без процеп в хармониката на завоите) */
      const yw = Math.hypot(pa.x - pb.x, pa.z - pb.z) > 0.05 ? Math.atan2(pa.x - pb.x, pa.z - pb.z) : c.tr.yaw, k = c.tr.k ?? c.trl / 2 - 0.9;
      let yt = yw; if (c.tr.hitch != null) { const dy = Math.atan2(Math.sin(yw - c.yaw), Math.cos(yw - c.yaw)), M = 0.96; if (Math.abs(dy) > M) yt = c.yaw + Math.sign(dy) * M; }   /* #4: хармониката — до ~55° (по острите чупки на лентите не се сгъва) */
      c.tr.yaw = yt; c.tr.x = pa.x - Math.sin(yt) * k; c.tr.z = pa.z - Math.cos(yt) * k;
    }
  }
  const insert = (p, c) => { let k = 0; while (k < p.cars.length && p.cars[k].s < c.s) k++; p.cars.splice(k, 0, c); };
  const remove = (p, c) => { const k = p.cars.indexOf(c); if (k >= 0) p.cars.splice(k, 1); };
  // смяна на лента (успоредна лента на същата улица): същото s, ако е свободно; рисуването — плавно (c.off → 0), мигачът — 3 s към новата лента
  let RC = null; const centreOf = p => { if (!RC) { RC = new Map(); for (const n of nodes.values()) for (const C of n.conns) if (C.ringIn) RC.set(C.outL.ring, n.id); }   /* #6: възелът на кръстовището (за пръстена — центърът на кръговото) */
    const r = p.ring ?? (p.kind === 'conn' && nodes.get(p.node)?.ring ? p.inL.ring : null); return r != null ? RC.get(r) : p.node; };
  const isSib = (p, q) => !!(q && p.kind === 'lane' && q.kind === 'lane' && p.sibs && p !== q && p.sibs.includes(q));
  const sideTo = (c, L2) => { const a = at(c.p, c.s, {}), b = at(L2, Math.min(c.s, L2.len), {}); return (a.x - b.x) * -Math.cos(c.yaw) + (a.z - b.z) * Math.sin(c.yaw) < 0 ? 'right' : 'left'; };   /* мигачът: 1,2 s преди смяната */
  function hopTo(c, L2) { const s = Math.min(c.s, L2.len); if (!L2.cars.every(o => Math.abs(o.s - s) > (o.L + c.L) / 2 + 2)) return false;
    const a = at(c.p, c.s, {}), b = at(L2, s, {}), lat = (a.x - b.x) * -Math.cos(c.yaw) + (a.z - b.z) * Math.sin(c.yaw); remove(c.p, c); c.p = L2; c.s = s; insert(L2, c); c.next = null; c.off = (c.off || 0) + lat; c.lcT = Math.max(c.lcT || 0, 2); c.lcSide = lat < 0 ? 'right' : 'left'; return true; }
  // следващата пътека: от лента — случайна връзка на възела (по-рядко обратно); от връзка — изходящата ѝ лента
  function pickNext(c) {
    if (c.route) { c.next = c.route[c.ri + 1] || null; return; }   // агент: маршрутът е избран предварително (вход → маневра → изход)
    if (c.p.kind === 'conn') { c.next = c.p.outL; return; }
    const n = nodes.get(c.p.to), L = n.conns.filter(x => x.inL === c.p);
    if (n.ring) {   // в пръстена: избраният изход; без избран (появила се в пръстена) или след 2 обиколки — първият изход; изходът дълго зает — още една обиколка (не спира пръстена)
      const again = c.ringP === c.p; if (!again) { c.ringP = c.p; c.ringK = (c.ringK || 0) + 1; } const last = c.ringK > 2 * n.ringN;
      const ex = L.find(x => x.exitArm != null && (x.exitArm === c.ringExit || c.ringExit == null || last)); c.next = (again && !last ? null : ex) || L.find(x => x.cont) || L[0] || null; return; }
    let Q = c.heavy ? L.filter(x => !narrow(x.outL)) : L;   // автобусът/камионът завива само към широка улица
    if (c.heavy && L.length && !Q.length) { c.next = null; c.park = true; return; }
    if (closed.size) { const q2 = Q.filter(x => !closed.has(x) && !closed.has(x.outL)); if (q2.length) Q = q2; }   // 🚧 затворената улица — в друга посока, ако има   // няма широк изход — спира в края на лентата и си отива (като на изхода от града)
    c.next = Q.length ? Q[(rnd() * Q.length) | 0] : null;
    if (c.next && c.next.ringIn) { c.ringExit = c.next.pickExit(rnd); c.ringK = 0; }   // влиза в кръгово — избира изход (не обратно)
  }
  // предната кола: в същата пътека (следващата по s) или в следващата (последната в нея) — разстояние между броните
  function leader(c) {
    const P = c.p.cars, k = P.indexOf(c);
    if (k < P.length - 1) { const f = P[k + 1]; return { gap: f.s - c.s - (f.L + c.L) / 2, v: f.v, car: f }; }
    const rest = c.p.len - c.s; if (isSib(c.p, c.next)) return null;   /* следва смяна на лента — съседната не е отпред */
    if (c.next && c.next.cars.length) { const f = c.next.cars[0]; return { gap: rest + f.s - (f.L + c.L) / 2, v: f.v, car: f }; }
    if (c.next && c.next.kind === 'conn' && c.next.outL.cars.length) { const f = c.next.outL.cars[0]; return { gap: rest + c.next.len + f.s - (f.L + c.L) / 2, v: f.v, car: f }; }
    return null;
  }
  // може ли да влезе във връзката c.next (стоп линията): светофар/предимство, свободна конфликтна зона, място след кръстовището
  // без предимството: светофар, свободна конфликтна зона, място след кръстовището
  // c.why — защо чака (дебъг изгледът на junctionpaths.js); jp: зоната е заета и докато задницата на излязлата кола е още в нея
  function canGo(c, C) {
    const n = nodes.get(C.node);
    if (n.pol) { if (C.inL.armIn !== n.pol.arm) { c.why = 'полицай'; return false; } }   // #28: полицаят пуска само един подход (светофарът не важи)
    else if (n.sig && !sigAllows(n.sig, C) && !c.emOn) { c.why = 'светофар'; return false; }   // #14: спешната с буркани — и на червено, щом зоната е свободна
    if (C.conf.some(d => d.cars.length || (jp && d.tails && d.tails.size))) { c.why = 'конфликтна зона'; return false; }   // пресичаща се крива — заета
    const tail = C.outL.cars[0];                                             // място след кръстовището
    if (tail && tail.s - tail.L / 2 < c.L + S0 + 1) { c.why = 'няма място след изхода'; return false; }
    if (C.cont && C.conf.some(e => e.claim && e.claim !== c && e.claim.next === e && e.inL.cars.includes(e.claim)) && c.p.len - c.s > c.v * c.v / 8 + 1) { c.why = 'пуска дългия'; return false; }   /* #6: дълго превозно средство чака на входа на кръговото — пръстенът спира преди входа */
    if (C.yieldTo && C.yieldTo.some(([seg, d]) => seg.cars.some(w => !(C.claim === c && w.v < 0.5) && seg.len - w.s < d + (jp ? w.L / 2 : 0)))) { c.why = 'пролука в пръстена'; return false; }   // кръгово: влизащият изчаква тези в пръстена
    return true;
  }
  function mayEnter(c) {
    const C = c.next; if (!C || C.kind !== 'conn') return true;
    if (closed.size && (closed.has(C) || closed.has(C.outL)) && !(c.route && C.outL === c.route[c.route.length - 1])) { c.why = 'затворено'; return false; }   // 🚧 чака на стоп линията (не в кръстовището) — оттук има обход или обратен завой
    if (c.agent && c.wait > 25 && !(nodes.get(C.node).sig && !sigAllows(nodes.get(C.node).sig, C))) return true;   // агентът (ТИР, техника) не остава завинаги — след 25 s минава (но не на червено)
    if (opts.ringClaim && C.ringIn && c.L > 9 && c.wait > 8 && (!C.claim || C.claim.next !== C || !C.inL.cars.includes(C.claim))) C.claim = c;   // #6 (bl25-05): автобусът/камионът чака пролука в пръстена > 8 s — заявява входа (колите в пръстена го пускат)
    if (!canGo(c, C)) return false;
    // предимство (без светофар): отстъпва само на кола, която чака на стоп линията и сама може да тръгне — иначе вечно блокиране
    if (!nodes.get(C.node).sig && !nodes.get(C.node).pol) for (const d of C.conf) { const w = d.inL.cars[d.inL.cars.length - 1]; if (w && w !== c && w.next === d && w.wait > 0 && priority(d, C, w, c) && canGo(w, d)) { c.why = 'предимство'; return false; } }
    return true;
  }
  // d (кола w) има предимство пред C (кола c): главната улица; при равни — който чака по-дълго (без вечно блокиране)
  const priority = (d, C, w, c) => d.inL.rank !== C.inL.rank ? d.inL.rank > C.inL.rank && c.wait < 6 : w.wait > c.wait + 0.3;
  // 🚧 затворените участъци (opts.blockers: инцидент, спусната бариера на прелез, ремонт) — пътеките на ≤ 7 м от тях; маршрутите (makeRouter) ги заобикалят,
  // агентите (ТИР, техника) със затворена пътека напред по маршрута — нов маршрут по най-близкия обход; при отваряне — обратно по най-краткия
  let closed = new Set(), clKey = '', clT = 0, RT = null; const allConns = [...nodes.values()].flatMap(n => n.conns);
  const nearP = (p, b, r) => { if (Math.hypot(p.pts[0][0] - b.x, p.pts[0][1] - b.z) > p.len + r) return false; for (let k = 1; k < p.pts.length; k++) { const a = p.pts[k - 1], q = p.pts[k], dx = q[0] - a[0], dz = q[1] - a[1], t = Math.max(0, Math.min(1, ((b.x - a[0]) * dx + (b.z - a[1]) * dz) / (dx * dx + dz * dz || 1))); if (Math.hypot(a[0] + dx * t - b.x, a[1] + dz * t - b.z) < r) return true; } return false; };
  function closures() {
    const BL = opts.blockers ? opts.blockers() : [], key = BL.map(b => Math.round(b.x) + ',' + Math.round(b.z) + (b.r ? ',' + Math.round(b.r) : '')).join(';'); if (key === clKey) return false;
    clKey = key; closed = new Set(); for (const p of lanes.concat(allConns)) if (BL.some(b => nearP(p, b, b.r ? b.r + 4 : 7))) closed.add(p);   /* traffic-gap: целият кордон */ return true;
  }
  function detour(c, from = c.p, s0 = c.s) {   // агентът: от мястото, където е, до същата цел — без затворените пътеки; null — няма такъв път
    RT = RT || makeRouter(api);
    const G = c.route[c.route.length - 1], ok = r => r && !r.paths.slice(1, -1).some(p => closed.has(p)) ? r : null, G2 = oppOf(G);
    return ok(RT.route({ p: from, s: s0 }, { p: G, s: c.goal }, { heavy: c.heavy, avoid: closed })) || (G2 && ok(RT.route({ p: from, s: s0 }, { p: G2, s: Math.max(0.5, G2.len - c.goal) }, { heavy: c.heavy, avoid: closed }))) || null;   // или от другата страна на улицата
  }
  const useRoute = (c, r) => { c.route = r.paths; c.ri = 0; c.hopW = null; c.goal = r.s1; c.detour = closed.size > 0; pickNext(c); };
  const aheadClosed = c => { let d = c.p.len - c.s; for (let i = c.ri + 1; i < c.route.length - 1 && d < 400; i++) { if (closed.has(c.route[i])) return true; d += c.route[i].len; } return false; };
  function replan() {
    const ch = closures(); if (!ch && (!closed.size || (clT += H) < 2)) return; clT = 0;
    for (const c of cars) { if (!c.route || c.arrived) continue;
      if (aheadClosed(c) || (ch && c.detour && !closed.size)) { const r = detour(c); if (r) { useRoute(c, r); continue; } }
      if (c.bw > 15) {   // стои пред затвореното без обход оттук (и изходите на кръстовището са затворени) — обръща в насрещната лента, ако оттам има
        const o = oppOf(c.p), s1 = o && Math.max(1, Math.min(o.len - 1, o.len - c.s)), r = o && free(o, s1, c.L) && detour(c, o, s1);
        if (r) { remove(c.p, c); c.p = o; c.s = s1; c.v = 0; c.bw = 0; c.hist = []; insert(o, c); useRoute(c, r); pose(c); c.px = c.x; c.pz = c.z; c.pyaw = c.yaw; if (c.tr) { c.tr.px = c.tr.x; c.tr.pz = c.tr.z; c.tr.pyaw = c.tr.yaw; } } } }
  }
  let OPP = null; const oppOf = p => { if (!OPP) { OPP = new Map(); for (const L of lanes) if (L.from != null) OPP.set(L.from + '>' + L.to, L); } return p.kind === 'lane' ? OPP.get(p.to + '>' + p.from) || null : null; };
  function step() {
    replan();
    while (cars.length - nAg < Math.min(opts.maxCars || 40, capacity)) if (!spawn()) break;   // и новите коли — на стъпка (еднакво при 1× и 4×)
    for (const n of nodes.values()) if (n.sig) sigStep(n.sig, H);
    // #28: полицаят — следващият подход с чакащи коли на всеки POL_T s; засичането на задръстване — веднъж в секунда (opts.onJam)
    for (const n of nodes.values()) { const P = n.pol; if (!P || (P.t += H) < POL_T && P.arm != null) continue; P.t = 0;
      const arms = [...new Set(n.inL.filter(l => l.cars.length).map(l => l.armIn))].sort((a, b) => a - b); P.arm = arms.length ? arms.find(a => a > (P.arm ?? -1)) ?? arms[0] : null; }
    for (const n of nodes.values()) if (n.pol) for (const l of n.inL) { const h = l.cars[l.cars.length - 1]; if (!h || h.route || h.wait < 3 || !h.next || h.next.kind !== 'conn' || h.next.ringIn) continue;   // полицаят пренасочва: изходът е запушен — към друг със свободно място
      const room = C => { const t = C.outL.cars[0]; return !t || t.s - t.L / 2 >= h.L + S0 + 1; }; if (room(h.next)) continue; const alt = n.conns.find(C => C.inL === l && room(C) && (!h.heavy || !narrow(C.outL))); if (alt) h.next = alt; }
    // #6: полицаят разплита заклещените (напр. автобус и бус на входа на кръговото): на всеки 2,5 s най-дълго стоящата кола до възела за 5 s не вижда колите пред себе си
    if (opts.ringClaim) for (const n of nodes.values()) { const P = n.pol; if (!P || (P.gT = (P.gT || 0) + H) < 2.5) continue; P.gT = 0; let w = null;
      for (const c of cars) if (c.stT > 5 && !(c.ghT > 0) && (c.x - n.x) ** 2 + (c.z - n.z) ** 2 < 2025 && (!w || c.stT > w.stT)) w = c; if (w) w.ghT = 5; }
    // #6: заклещени — кола стои > 30 s вътре в кръстовището/пръстена (там не се чака светофар): onJam({ lock: true }) и при малко коли
    if (opts.onJam && opts.ringClaim && steps % 30 === 0) for (const c of cars) { if (!(c.stT > 30) || (c.p.kind !== 'conn' && c.p.ring == null)) continue; const n = nodes.get(centreOf(c.p)); if (!n || n.pol || n.jamCd > steps) continue;
      n.jamCd = steps + 30 * 240; opts.onJam({ node: n.id, x: n.x, z: n.z, q: cars.filter(o => o.stT > 20 && (o.x - n.x) ** 2 + (o.z - n.z) ** 2 < 3600).length, lock: true }); }
    if (opts.onJam && steps % 30 === 0) for (const n of nodes.values()) { if (n.ring || n.deg < 3 || n.pol) continue; let q = 0; for (const l of n.inL) for (const c of l.cars) if (c.v < 0.3) q++;
      const stuck = n.inL.some(l => { const h = l.cars[l.cars.length - 1]; return h && h.wait > 30; });   // първата в опашката чака повече от цял цикъл на светофара
      n.jamT = q >= JAM_N && stuck ? (n.jamT || 0) + 1 : 0; if (n.jamT >= JAM_S && !(n.jamCd > steps)) { n.jamCd = steps + 30 * 240; n.jamT = 0; opts.onJam({ node: n.id, x: n.x, z: n.z, q }); } }
    const PK = opts.pace ? opts.pace() : 1, PA = Math.min(1.35, PK);   // traffic-pace: желаната скорост ×PK (и завоите), ускорението ×PA; спирането — както досега
    const MV = opts.movers ? opts.movers() : [], XS = opts.crossings ? opts.crossings() : [];   // XS — прелезите: { x, z, ux, uz (посоката на улицата), h (половината зона по улицата до бариерата), on }
    // #14: спешните с буркани (линейка/полиция/пожарна от трафика и идващите към инцидент) — колите пред тях отбиват вдясно и спират, те минават покрай тях
    for (const c of cars) c.emOn = !!c.em && beaconsLit(c.obj);
    const EMV = [...cars.filter(c => c.emOn).map(e => ({ x: e.x, z: e.z, yaw: e.yaw, self: e })), ...MV.filter(m => m.em)], SIDE = opts.drive === 'left' ? -1 : 1;   // извън трафика (техниката по стария път, ТИР без агент, спешните коли): { x, z, l, w } — колите спират пред тях
    for (const c of cars) { c.px = c.x; c.pz = c.z; c.py = c.y; c.pyaw = c.yaw; if (c.tr) { c.tr.px = c.tr.x; c.tr.pz = c.tr.z; c.tr.pyaw = c.tr.yaw; } }
    const G = feature('traffic-gap') && !window.__noGap, BLK = opts.blockers ? opts.blockers() : []; if (G) gridBuild();   // 🚗 traffic-gap (__noGap — сравнение преди/след в Лабораторията)
    for (const c of cars) {
      if (c.lcT > 0) c.lcT -= H;
      let hopG = 1e9; if (c.route && isSib(c.p, c.next)) { if (c.s > c.L + 2 && c.hopW == null) { c.hopW = 1.2; c.lcT = 1.2; c.lcSide = sideTo(c, c.next); } if (c.hopW != null && (c.hopW -= H) <= 0 && hopTo(c, c.next)) { c.hopW = null; c.ri++; pickNext(c); } else hopG = c.p.len - c.s - c.L / 2 - 8; }   /* маршрутът с смяна на лента (route hop): сменя веднага щом има място; иначе чака преди края на лентата */
      const gh = c.ghT > 0; if (gh) c.ghT -= H;   // #6: полицаят го пуска да се размине
      let vmax = c.p.vmax * (c.vk || 1) * PK, ld = gh ? null : leader(c);
      if (c.ovT > 0) c.ovT -= H;
      if (G && ld && ld.car && ld.car.p === c.p && !c.route && !c.emOn && c.p.kind === 'lane' && c.p.sibs && !(c.ovT > 0) && !(c.lcT > 0) && ld.gap < 25 && ld.v > 0.8 && ld.v < vmax * 0.7 && !ld.car.wait && ld.car.why !== 'кола отпред' && c.p.len - c.s > 35) {   // 🚗 по-бавна отпред — изпреварва в съседната лента
        const i = c.p.sibs.indexOf(c.p); for (const L2 of [c.p.sibs[i - 1], c.p.sibs[i + 1]]) if (L2 && !closed.has(L2) && passOk(c, L2, ld.v) && hopTo(c, L2)) { c.ovT = 8; c.ovN = (c.ovN || 0) + 1; ovN++; pickNext(c); ld = leader(c); break; } }
      if (jp && c.next) vmax = Math.min(vmax, Math.sqrt((c.next.vmax * (c.vk || 1) * PK) ** 2 + 2 * B_COMF * 0.6 * Math.max(0, c.p.len - c.s - c.L / 2)));   // по-бавно преди завоя, ускорява след него
      c.why = ld && ld.gap < 6 && ld.v < 0.5 ? 'кола отпред' : null;
      let gap = ld && !(c.emOn && ld.car && ld.car.yieldT > 0) ? ld.gap : 1e9, dv = ld ? c.v - ld.v : 0;   // спешната — покрай отбилите
      c.offT = c.emOn ? -SIDE * 0.5 : 0;
      if (!c.emOn && !c.agent) for (const e of EMV) { if (e.self === c) continue; const dx = c.x - e.x, dz = c.z - e.z; if (dx * dx + dz * dz > 2500) continue; const fw = dx * Math.sin(e.yaw) + dz * Math.cos(e.yaw), sd = Math.abs(dx * Math.cos(e.yaw) - dz * Math.sin(e.yaw)); if (fw > 0 && fw < 45 && sd < 3 && Math.cos(c.yaw - e.yaw) > 0.5) { c.yieldT = 2; break; } }
      if (c.yieldT > 0) { c.yieldT -= H; const g = 1 + c.v * c.v / (2 * B_COMF); if (g < gap) { gap = g; dv = c.v; } c.why = 'пропуска спешна'; c.offT = SIDE * 1.5; }
      if (c.emOn && jp && c.next && c.next.kind === 'conn' && nodes.get(c.next.node)?.sig && c.p.len - c.s < 25) vmax = Math.min(vmax, 6);   // внимателно през кръстовището
      c.blkA = false;
      for (const b of BLK) {   // 🚦 спусната бариера на прелез (railx.js): спира пред нея, ако е отпред в посоката му; който е минал — продължава
        if (G && b.r) {   // 🚧 traffic-gap: кордонът по улицата — спира пред конусите (от двете страни); вътре заварените — пред сцената
          const ax = c.x - b.x, az = c.z - b.z, al = ax * b.dx + az * b.dz; if (Math.abs(ax * b.dz - az * b.dx) > b.w + 1.5 || Math.abs(al) > b.r + 80) continue;
          const sg = Math.sin(c.yaw) * b.dx + Math.cos(c.yaw) * b.dz; if (Math.abs(sg) < 0.5) continue; const dist = -al * Math.sign(sg), fr = c.trl ? c.cab / 2 : c.L / 2; if (dist <= 0) continue;   // вече е отминал центъра — продължава
          const g = dist > b.r ? dist - b.r - fr - 1 : dist - 6 - fr; if (g < gap) { gap = Math.max(0, g); dv = c.v; c.why = 'блокада'; } c.blkA = true; continue; }
        const dx = b.x - c.x, dz = b.z - c.z, fw = dx * Math.sin(c.yaw) + dz * Math.cos(c.yaw), sd = Math.abs(dx * Math.cos(c.yaw) - dz * Math.sin(c.yaw));
        if (fw > 0 && fw < 40 && sd < 6) { const g = fw - c.L / 2 - 1; if (g < gap) { gap = Math.max(0, g); dv = c.v; } c.why = 'прелез'; }
      }
      if (!gh) for (const m of MV) { const dx = m.x - c.x, dz = m.z - c.z; if (dx * dx + dz * dz > 1600) continue; const fw = dx * Math.sin(c.yaw) + dz * Math.cos(c.yaw), sd = Math.abs(dx * Math.cos(c.yaw) - dz * Math.sin(c.yaw));
        if (fw > 0 && fw < 35 && sd < (m.w || 2.5) / 2 + (c.w || 2) / 2 + 0.3) { const g = fw - c.L / 2 - (m.l || 5) / 2 - 1; if (g < gap) { gap = Math.max(0, g); dv = c.v; c.why = 'машина отпред'; } } }
      // #16 прелезът: стоп линия 3 м пред бариерата, когато е спусната/идва влак; и никога не влиза, ако след прелеза няма място за цялата кола (да не остане на релсите)
      for (const X of XS) { const dx = X.x - c.x, dz = X.z - c.z; if (dx * dx + dz * dz > 6400) continue; const hx = Math.sin(c.yaw), hz = Math.cos(c.yaw);
        if (Math.abs(hx * X.ux + hz * X.uz) < 0.5 || Math.abs(dx * hz - dz * hx) > 12) continue;   // не е по тази улица
        const along = dx * hx + dz * hz, front = c.L / 2, nearD = along - X.h - 3, farD = along + X.h; if (front > nearD + 0.6 || nearD > 60) continue;   // вече е вътре — довършва
        const room = !ld || ld.v > 4 || front + ld.gap - S0 - c.L >= farD + 1;
        if (X.on || !room) { const g = nearD - front; if (g < gap) { gap = Math.max(0, g); dv = c.v; } c.why = 'прелез'; } }
      const blk = c.why === 'прелез';
      // стоп линията: ако не може да влезе — виртуално препятствие в края на лентата
      const stop = c.p.kind === 'lane' && c.next && c.p.len - c.s < 22 && !gh && !mayEnter(c);
      if (stop) { const g = c.p.len - c.s - c.L / 2 - 0.3; if (g < gap) { gap = g; dv = c.v; } c.wait += H; } else c.wait = 0;
      c.bw = (blk || c.why === 'затворено' || c.blkA) && c.v < 0.3 ? (c.bw || 0) + H : 0;   // колко стои пред затвореното (traffic-gap: и на опашката пред кордона)
      if (G && c.blkA && !c.route && c.p.kind === 'lane' && c.bw > (c.uT || (c.uT = 10 + rnd() * 15))) {   // 🚧 опашката пред кордона — обръща в насрещната лента, щом там има място
        const o = oppOf(c.p), s1 = o && Math.max(1, Math.min(o.len - 1, o.len - c.s)); if (o && free(o, s1, c.L)) { remove(c.p, c); c.p = o; c.s = s1; c.v = 0; c.bw = 0; c.uT = 0; c.hist = []; insert(o, c); pickNext(c); pose(c); c.px = c.x; c.pz = c.z; c.pyaw = c.yaw; uN++; } }
      if (c.park) { const g = c.p.len - c.s - c.L / 2 - 0.3; if (g < gap) { gap = g; dv = c.v; } }   // спира плавно в края
      if (hopG < gap) { gap = Math.max(0, hopG); dv = c.v; c.why = 'смяна на лента'; }
      if (G && !gh) { const o = ahead(c, Math.min(30, S0 + c.v * T_HEAD + c.v * c.v / (2 * B_COMF) + 3)); if (o && o.gap < gap) { gap = Math.max(0, o.gap); dv = c.v - o.v; c.why = c.why || 'кола отпред'; } }   // 🚗 коридорът — и кола от друга пътека
      if (c.route && !c.next) { const g = c.goal - c.s + S0; if (g < gap) { gap = g; dv = c.v; } if (c.goal - c.s < 1 && c.v < 0.3 && !c.arrived) { c.arrived = true; c.why = 'цел'; if (c.agent.onArrive) c.agent.onArrive(c); } }   // агентът — до целта на последната пътека
      if (stop && !c.route && c.wait > 6 && ((c.wait / H) | 0) % 90 === 0) pickNext(c);   // изходът дълго е зает — друга посока (шофьорът заобикаля)
      const ss = S0 + Math.max(0, c.v * T_HEAD + c.v * dv / (2 * Math.sqrt(A_MAX * B_COMF)));
      let a = A_MAX * PA * (1 - Math.pow(c.v / vmax, 4) - (gap < 1e8 ? Math.pow(ss / Math.max(0.1, gap), 2) : 0));
      a = Math.max(-9, Math.min(A_MAX, a)); c.a = a;
      let v = Math.max(0, c.v + a * H), ds = v * H;
      if (gap < 1e8) { const lim = Math.max(0, gap - 0.4); if (ds > lim) { ds = lim; v = Math.min(v, lim / H); } }   // твърдото ограничение за стъпката
      c.v = v; c.s += ds;
      c.stT = v < 0.3 && !c.arrived && !c.park && c.why !== 'светофар' && c.why !== 'полицай' ? (c.stT || 0) + H : 0;   // #6: колко стои (не на червено)
      if (c.s >= c.p.len && c.p.leave && !c.route) { c.gone = true; continue; }   // напуска града
      if (c.park && c.v < 0.3 && c.s >= c.p.len - c.L / 2 - 2) { c.gone = true; parked++; continue; }   // автобусът/камионът без широк изход
      while (c.s >= c.p.len && c.next) {   // към следващата пътека
        if (isSib(c.p, c.next)) { c.s = c.p.len; c.v = 0; break; }   /* смяната на лента не е станала — не минава в началото на съседната */
        if (c.p.kind === 'lane' && !gh && !mayEnter(c) && c.next.kind === 'conn') { c.s = c.p.len; c.v = 0; break; }
        const old = c.p; c.s -= old.len; remove(old, c); c.p = c.next; insert(c.p, c); if (c.route) c.ri++;
        if (jp) { c.hist.unshift(old); if (c.hist.length > 4) c.hist.pop(); if (old.kind === 'conn') { (old.tails || (old.tails = new Set())).add(c); if (c.tailC && c.tailC !== old) c.tailC.tails.delete(c); c.tailC = old; } }   // зоната се пази, докато задницата не излезе
        pickNext(c);
      }
      if (c.s > c.p.len) c.s = c.p.len;
      if (jp && c.tailC && (c.p !== c.tailC.outL || c.s - c.L / 2 > 0.5)) { c.tailC.tails.delete(c); c.tailC = null; }
      if (jp) pose(c); else { at(c.p, c.s, tmp); c.x = tmp.x; c.z = tmp.z; c.y = tmp.y; c.yaw = tmp.yaw; }
    }
    for (let k = cars.length - 1; k >= 0; k--) { const c = cars[k]; if (c.gone) { unlist(c); if (!c.agent) drop({ obj: c.obj, remove: c.rm, trailer: c.trV }); cars.splice(k, 1); left++; } }
    // блокирана дълго (вечно задръстване на затворен кръг) — изчезва и се появява на свободно място (трафикът е само за гледане); агентите — не
    for (let k = cars.length - 1; k >= 0; k--) { const c = cars[k]; if (c.v < 0.05) c.stuck = (c.stuck || 0) + H; else c.stuck = 0; if ((c.stuck > 40 || c.kick) && !c.agent) { unlist(c); drop({ obj: c.obj, remove: c.rm, trailer: c.trV }); cars.splice(k, 1); } }
    steps++;
  }
  // стопове, мигачи и истинските прожектори
  const spots = []; let nightOn = false, LI = null, POOL = null; const _f = new THREE.Vector3(), _pm = new THREE.Matrix4(), _pq = new THREE.Quaternion(), _pv = new THREE.Vector3(), _ps = new THREE.Vector3(1, 1, 1), _Y = new THREE.Vector3(0, 1, 0);
  // мигачът: завоят на връзката (в нея и 28 м преди нея); #42.2 blink-lane — и ~4 s преди завоя при скорост, при смяна на лента (3 s) и при отбиване пред спешна
  // ⚡ blink-real (собственикът 21.11: „завиват надясно, а мигачите са наляво“): етикетът turn на връзката (ленти, светофари) излиза обърнат спрямо
  // истинската посока (проверка: всички завои в Пловдив) — мигачът се пали по посоката на самата крива: расте ли yaw — наляво (вляво е (cos yaw, −sin yaw))
  const realTurn = p => { if (p.realTurn !== undefined) return p.realTurn; const P = p.pts; if (!P || P.length < 3 || p.turn === 'straight' || p.turn === 'uturn') return (p.realTurn = p.turn);
    const a = P[0], b = P[1], y = P[P.length - 2], z = P[P.length - 1]; let d = Math.atan2(z[0] - y[0], z[1] - y[1]) - Math.atan2(b[0] - a[0], b[1] - a[1]); d = (d + Math.PI * 3) % (Math.PI * 2) - Math.PI;
    return (p.realTurn = Math.abs(d) < 0.35 ? p.turn : d > 0 ? 'left' : 'right'); };
  const BREAL = feature('blink-real'), turnLbl = p => BREAL ? realTurn(p) : p.turn;
  const turnOf = c => { const BL = feature('blink-lane'); if (BL && c.lcT > 0) return c.lcSide; if (BL && c.yieldT > 0) return opts.drive === 'left' ? 'left' : 'right';
    return c.p.kind === 'conn' ? turnLbl(c.p) : c.next && c.next.kind === 'conn' && c.p.len - c.s < (BL ? Math.max(28, c.v * 4) : 28) ? turnLbl(c.next) : null; };
  function lights() {
    const blinkOn = (performance.now() % 800) < 400, B = lampMats();
    if (!LI && cars.some(c => c.set)) LI = lampInstances(opts.scene, Math.max(64, (opts.maxCars || 40) * 2));
    if (LI) LI.begin(truckLamps().front.emissiveIntensity);
    for (const c of cars) {
      if (c.set) {   // инстанция: фаровете, стоповете и мигачите — в общите InstancedMesh
        const br = c.a < -0.8 || c.v < 0.3, turn = turnOf(c);
        LI.car(c.rx, c.rz, c.ryaw, c.L, c.w, c.h, br, blinkOn && (turn === 'left' || turn === 'uturn'), blinkOn && turn === 'right', c.ry); continue;
      }
      const br = c.a < -0.8 || c.v < 0.3;
      if (br !== c.brake && c.rear.length) { c.brake = br; for (const m of c.rear) { const R = m.material && m.material.lampSet; m.material = R ? (br ? R.brake : R.night) : br ? B.brake : c.rearMat; } }   /* car-lights2: истинските стопове — свой стоп-материал (lampSet) */
      const turn = turnOf(c);
      const L = blinkOn && (turn === 'left' || turn === 'uturn'), R = blinkOn && turn === 'right';
      for (const m of c.blinkL) m.visible = L; for (const m of c.blinkR) m.visible = R;
    }
    if (LI) LI.end();
    const n = truckLamps().front.emissiveIntensity;   // нощта (0…1) — от общия материал на фаровете; хистерезис около здрача
    if (!nightOn && n > 0.35) nightOn = true; else if (nightOn && n < 0.2) nightOn = false;
    // car-pools (потребителят: „фаровете на полицейската се отразяват на пътя, а на другата отдолу не“): прожекторите са само 4 —
    // всяка кола получава меко светло петно пред фаровете (едно InstancedMesh, адитивно)
    if (feature('car-pools')) { if (!POOL) POOL = poolMesh(opts.scene, Math.max(64, (opts.maxCars || 40) * 2)); const k = nightOn ? Math.min(1, n) : 0; POOL.visible = k > 0;
      if (k > 0) { let i = 0; for (const c of cars) { if (i >= POOL.userData.max) break; const fx = Math.sin(c.ryaw), fz = Math.cos(c.ryaw), d = c.L / 2 + 5; POOL.setMatrixAt(i++, _pm.compose(_pv.set(c.rx + fx * d, 0.1 + c.ry, c.rz + fz * d), _pq.setFromAxisAngle(_Y, c.ryaw), _ps)); }
        POOL.count = i; POOL.instanceMatrix.needsUpdate = true; POOL.material.opacity = 0.5 * k; } }
    if (!opts.camera) return;
    if (!spots.length) { if (opts.spots) spots.push(...opts.spots); else for (let k = 0; k < 4; k++) { const sp = new THREE.SpotLight(0xfff0d0, 0, 38, 0.55, 0.6, 1.4); sp.castShadow = false; opts.scene.add(sp); opts.scene.add(sp.target); spots.push(sp); } }   // opts.spots (warm-spots): постоянните прожектори от сцената — броят на светлините не се мени и загретите шейдъри стават
    const C = opts.camera, gp = opts.scene.position || { x: 0, z: 0 }, sx = opts.spots ? gp.x : 0, sz = opts.spots ? gp.z : 0; C.getWorldDirection(_f); const tt = _f.y < -0.05 ? Math.min(600, -C.position.y / _f.y) : 60;   // към мястото, което камерата гледа (в координатите на трафика), не към самата камера
    const cp = { x: C.position.x + _f.x * tt - gp.x, z: C.position.z + _f.z * tt - gp.z }, near = nightOn ? [...cars].sort((a, b) => ((a.rx - cp.x) ** 2 + (a.rz - cp.z) ** 2) - ((b.rx - cp.x) ** 2 + (b.rz - cp.z) ** 2)).slice(0, 4) : [];
    spots.forEach((sp, k) => { const c = near[k]; sp.intensity = c ? 40 * Math.min(1, n) : 0; if (!c) return; const fx = Math.sin(c.ryaw), fz = Math.cos(c.ryaw);
      sp.position.set(sx + c.rx + fx * c.L * 0.5, 1.1 + c.ry, sz + c.rz + fz * c.L * 0.5); sp.target.position.set(sx + c.rx + fx * 14, c.ry, sz + c.rz + fz * 14); });
  }
  const lerpA = (a, b, t) => { let d = b - a; d = Math.atan2(Math.sin(d), Math.cos(d)); return a + d * t; };
  const api = {
    lanes, nodes, cars, opts, closed: () => closed,
    // dt — време на играта (с ускорението); maxSteps пази кадъра при голямо ускорение
    update(dt, maxSteps = 16) {
      acc += dt; let n = 0; while (acc >= H && n < maxSteps) { step(); acc -= H; n++; }
      if (acc > H * maxSteps) acc = 0;   // прекалено бавен кадър — без натрупване (колите не прескачат — стъпките са същите)
      const t = acc / H;
      for (const c of cars) { c.rx = c.px + (c.x - c.px) * t; c.rz = c.pz + (c.z - c.pz) * t; c.ry = c.py + (c.y - c.py) * t; c.ryaw = lerpA(c.pyaw, c.yaw, t); c.off = (c.off || 0) + ((c.offT || 0) - (c.off || 0)) * Math.min(1, dt * 2.5); if (Math.abs(c.off) > 0.01) { c.rx -= Math.cos(c.ryaw) * c.off; c.rz += Math.sin(c.ryaw) * c.off; }   /* #14: отбива встрани */ if (c.set) c.set(c.rx, 0.05 + c.ry, c.rz, c.ryaw); else { c.obj.position.set(c.rx, 0.05 + c.ry, c.rz); c.obj.rotation.y = c.ryaw; }
        if (c.tr && c.tr.obj) { const r = c.tr; r.obj.position.set(r.px + (r.x - r.px) * t, 0.05 + c.ry, r.pz + (r.z - r.pz) * t); r.obj.rotation.y = lerpA(r.pyaw, r.yaw, t); } }
      if (opts.onSignal) for (const nd of nodes.values()) if (nd.sig) opts.onSignal(nd, sigView(nd.sig));
      lights();
    },
    clear() { if (POOL) { opts.scene.remove(POOL); POOL.geometry.dispose(); POOL.material.map.dispose(); POOL.material.dispose(); POOL.dispose(); POOL = null; } for (const sp of spots) { if (opts.spots) { sp.intensity = 0; continue; } opts.scene.remove(sp); opts.scene.remove(sp.target); sp.dispose(); } spots.length = 0; for (const c of cars) drop({ obj: c.obj, remove: c.rm, trailer: c.trV }); cars.length = 0; if (LI) { LI.clear(); LI = null; } for (const l of lanes) l.cars.length = 0; for (const n of nodes.values()) for (const c of n.conns) c.cars.length = 0; },
    // светофарите: [{ node, x, z, arms: sigArms }] — за всички кръстовища със светофар (или само nodeId)
    // смяна на лента на агента (автобусът тръгва от спирката): същото s на успоредната лента, ако е свободно; рисуването — плавно (c.off → 0)
    laneTo(c, L2) { if (c.p === L2) return true; if (!isSib(c.p, L2)) return false; return hopTo(c, L2); },
    police(nodeId, on) { const n = nodes.get(nodeId); if (n) n.pol = on ? { arm: null, t: 0 } : null; return !!n; },   // #28: полицай на кръстовището
    jams: () => [...nodes.values()].filter(n => n.jamT > 0 || n.pol).map(n => ({ node: n.id, t: n.jamT || 0, pol: n.pol ? n.pol.arm : undefined })),
    signals: nodeId => [...nodes.values()].filter(n => n.sig && (nodeId == null || n.id === nodeId)).map(n => ({ node: n.id, x: n.x, z: n.z, arms: sigArms(n) })),
    stats: () => ({ ov: ovN, uturn: uN, pool: POOL ? [POOL.count, POOL.visible, +POOL.material.opacity.toFixed(2)] : null, night: nightOn, cars: cars.length, cap: capacity, steps, left, waiting: cars.filter(c => c.wait > 0).length, parked, agents: nAg }),
    // агент (jp): превозно средство с предварително избран маршрут (junctionpaths.js → route()): { obj, len, w, kind, route: { paths, s0, s1 },
    // onArrive(c), cab, trailer: { obj, len } (влекач с ремарке — len е общата дължина), vk — множител на скоростта }. Обектите са на викащия (не се трият).
    addAgent(a) {
      const r = a.route, p = r.paths[0], c = { obj: a.obj, w: a.w || 2.4, h: a.h || 3, L: a.len, kind: a.kind || 'truck', heavy: a.kind !== 'car', p, s: r.s0, v: 0, next: null, x: 0, z: 0, yaw: 0, y: 0, wait: 0, a: 0,
        agent: a, route: r.paths, ri: 0, goal: r.s1, vk: a.vk || 1, hist: [], rear: [], blinkL: [], blinkR: [], brake: false };
      if (a.trailer) { c.trl = a.trailer.len; c.cab = a.cab || 6; c.tr = { obj: a.trailer.obj, x: 0, z: 0, yaw: 0, hitch: a.trailer.hitch, k: a.trailer.k, ax: a.trailer.ax }; }   // hitch/k/ax — по избор (#4 съчлененият)
      if (a.obj) a.obj.traverse(m => { const l = m.userData.lamp; if (l === 'rear') c.rear.push(m); else if (l === 'blink') (m.userData.side === 'L' ? c.blinkL : c.blinkR).push(m); });
      c.rearMat = c.rear[0]?.material;
      insert(p, c); pickNext(c); pose(c); c.px = c.x; c.pz = c.z; c.py = c.y; c.pyaw = c.yaw; if (c.tr) { c.tr.px = c.tr.x; c.tr.pz = c.tr.z; c.tr.pyaw = c.tr.yaw; }
      cars.push(c); nAg++; return c;
    },
    // нов маршрут от мястото, където агентът е сега (route.paths[0] === c.p)
    retarget(c, r) { if (r.paths[0] !== c.p) return false; c.route = r.paths; c.ri = 0; c.hopW = null; c.goal = r.s1; c.arrived = false; pickNext(c); return true; },
    // мрежата е променена (roadnet.js update): колите на махнатите пътеки — навън (агентите — също; собственикът им вижда, че не са живи);
    // следващата пътека е махната — нов избор
    invalidate(removed) { for (let k = cars.length - 1; k >= 0; k--) { const c = cars[k], gone = removed.has(c.p) || (c.route && c.route.slice(c.ri).some(p => removed.has(p))) || c.hist.some(p => removed.has(p) && c.tailC === p);
        if (gone) { unlist(c); if (!c.agent) drop({ obj: c.obj, remove: c.rm, trailer: c.trV }); else nAg--; cars.splice(k, 1); continue; } if (c.next && removed.has(c.next)) pickNext(c); } },
    slow(c, k) { c.vk = k; c.slowK = k; return c; },   // 🚗 traffic-gap: демото — бавна кола
    removeAgent(c) { const k = cars.indexOf(c); if (k < 0) return; unlist(c); cars.splice(k, 1); nAg--; },
  };
  return api;
}

// ---- светлините на колите-инстанции: четири общи InstancedMesh (фарове, стопове, мигачи, светлото петно на асфалта пред колата) —
// 4 draw calls за всички коли.
// begin(нощ 0…1) → car(x, z, yaw, дължина, ширина, височина, спира, ляв, десен) за всяка кола → end()
// car-pools: светлото петно пред фаровете — четириъгълник 4,4 × 10 м с мек градиент (най-ярко до колата)
function poolMesh(scene, max) {
  const cv = document.createElement('canvas'); cv.width = 64; cv.height = 128; const x = cv.getContext('2d'), g = x.createRadialGradient(32, 8, 2, 32, 30, 70);
  g.addColorStop(0, 'rgba(255,240,210,1)'); g.addColorStop(0.45, 'rgba(255,235,200,0.45)'); g.addColorStop(1, 'rgba(255,230,190,0)'); x.fillStyle = g; x.fillRect(0, 0, 64, 128);
  const m = new THREE.InstancedMesh(new THREE.PlaneGeometry(4.4, 10).rotateX(-Math.PI / 2), new THREE.MeshBasicMaterial({ map: canvasTex(cv), transparent: true, opacity: 0.5, depthWrite: false, blending: THREE.AdditiveBlending, color: 0xfff0d8 }), max);
  m.count = 0; m.frustumCulled = false; m.renderOrder = 2; m.userData.max = max; scene.add(m); return m;
}
export function lampInstances(scene, max) {
  const t = truckLamps().front.emissiveMap, mk = col => new THREE.MeshBasicMaterial({ color: col, map: t, transparent: true, depthWrite: false, blending: THREE.AdditiveBlending, toneMapped: false });
  const geo = new THREE.PlaneGeometry(0.9, 0.9), fs = feature('car-lens') ? 0.42 : 0.9, F = new THREE.InstancedMesh(new THREE.PlaneGeometry(fs, fs), mk(0xfff0d0), max),   /* car-lens (55): леща ~0,4 м вместо петно 0,9 м */ R = new THREE.InstancedMesh(geo, mk(0xffffff), max), K = new THREE.InstancedMesh(geo, mk(0xffa21a), max * 2);
  // петното пред колата: конус, който избледнява напред (адитивно — избледнява към черно); лежи на асфалта, нощем
  const bc = document.createElement('canvas'); bc.width = 64; bc.height = 128; const bx = bc.getContext('2d'); bx.fillStyle = '#000'; bx.fillRect(0, 0, 64, 128);
  for (let y = 0; y < 128; y++) { const q = y / 127, w = 10 + q * 26, a = Math.pow(1 - q, 1.6) * (q < 0.06 ? q / 0.06 : 1), g = bx.createLinearGradient(32 - w, 0, 32 + w, 0); g.addColorStop(0, '#000'); g.addColorStop(0.5, `rgb(${Math.round(255 * a)},${Math.round(236 * a)},${Math.round(190 * a)})`); g.addColorStop(1, '#000'); bx.fillStyle = g; bx.fillRect(32 - w, y, 2 * w, 1); }
  const beamGeo = new THREE.PlaneGeometry(1, 1).rotateX(-Math.PI / 2);   // единичен квадрат на земята; горният край на текстурата (тясното) — към колата (−z), петното е напред (+z)
  const BM = new THREE.InstancedMesh(beamGeo, new THREE.MeshBasicMaterial({ map: canvasTex(bc), transparent: true, depthWrite: false, blending: THREE.AdditiveBlending, toneMapped: false, polygonOffset: true, polygonOffsetFactor: -2 }), max);
  for (const m of [F, R, K, BM]) { m.frustumCulled = false; m.renderOrder = 3; scene.add(m); }
  const M = new THREE.Matrix4(), Q = new THREE.Quaternion(), P = new THREE.Vector3(), S = new THREE.Vector3(), Y = new THREE.Vector3(0, 1, 0), dim = new THREE.Color(0x5a0808), hot = new THREE.Color(0xff2020);
  let nf = 0, nr = 0, nk = 0, nb = 0, night = 0; const SB = new THREE.Vector3();
  const put = (im, k, x, y, z, yaw, s) => { Q.setFromAxisAngle(Y, yaw); P.set(x, y, z); S.set(s, s, s); M.compose(P, Q, S); im.setMatrixAt(k, M); };
  return {
    begin(n) { night = Math.max(0, Math.min(1, n)); nf = nr = nk = nb = 0; F.material.color.setRGB(night, night * 0.94, night * 0.82); BM.material.color.setScalar(night * 0.9); },
    car(x, z, yaw, L, w, h, brake, bl, br, gy = 0) {   // gy — височината на платното (мост)
      const fx = Math.sin(yaw), fz = Math.cos(yaw), rx = Math.cos(yaw), rz = -Math.sin(yaw), y = gy + h * 0.42;   // напред (fx, fz), вляво (rx, rz)
      if (night > 0.02 && nb < max) { const bl2 = Math.max(8, L * 1.7); Q.setFromAxisAngle(Y, yaw); P.set(x + fx * (L / 2 + bl2 / 2), gy + 0.07, z + fz * (L / 2 + bl2 / 2)); SB.set(w * 2.2, 1, bl2); M.compose(P, Q, SB); BM.setMatrixAt(nb++, M); }   // петното на асфалта
      for (const sx of [-1, 1]) {
        if (night > 0.02 && nf < max) put(F, nf++, x + fx * (L / 2 + 0.05) + rx * sx * w * 0.36, y, z + fz * (L / 2 + 0.05) + rz * sx * w * 0.36, yaw, 1);
        if (nr < max && (brake || night > 0.02)) { put(R, nr, x - fx * (L / 2 + 0.05) + rx * sx * w * 0.42, y, z - fz * (L / 2 + 0.05) + rz * sx * w * 0.42, yaw + Math.PI, (brake ? 0.62 : 0.5) * (fs < 0.9 ? 0.55 : 1)); R.setColorAt(nr++, brake ? hot : dim); }   /* car-lens: по-малки стопове */
        if ((sx > 0 ? bl : br) && nk < max * 2) for (const e of [1, -1]) put(K, nk++, x + fx * e * (L / 2 + 0.06) + rx * sx * w * 0.47, y + 0.05, z + fz * e * (L / 2 + 0.06) + rz * sx * w * 0.47, e > 0 ? yaw : yaw + Math.PI, 0.47);
      }
    },
    end() { F.count = nf; R.count = nr; K.count = nk; BM.count = nb; for (const m of [F, R, K, BM]) m.instanceMatrix.needsUpdate = true; if (R.instanceColor) R.instanceColor.needsUpdate = true; },
    clear() { for (const m of [F, R, K, BM]) { scene.remove(m); m.material.dispose(); m.dispose(); } BM.material.map.dispose(); geo.dispose(); F.geometry.dispose(); beamGeo.dispose(); },   // и паметта (текстурата е общата на фаровете — остава)
  };
}

// ---- мрежата от сегашната решетка на града (докато планът с лентите от част A не е готов)
// g: { NBI, NBJ, tx(i), isRoad(i, j), TILE, signal(i, j) → bool, main(i|j) → rank }
export function gridNetwork(g) {
  const nodes = [], edges = [], id = (i, j) => i * 1000 + j, has = new Set();
  for (let bi = 0; bi <= g.NBI; bi++) for (let bj = 0; bj <= g.NBJ; bj++) {
    const i = 3 * bi, j = 3 * bj; if (!g.isRoad(i, j)) continue;
    nodes.push({ id: id(i, j), x: g.tx(i), z: g.tx(j), signal: g.signal(i, j) }); has.add(id(i, j));
  }
  for (let bi = 0; bi <= g.NBI; bi++) for (let bj = 0; bj <= g.NBJ; bj++) {
    const i = 3 * bi, j = 3 * bj; if (!has.has(id(i, j))) continue;
    if (has.has(id(i + 3, j)) && g.isRoad(i + 1, j) && g.isRoad(i + 2, j)) edges.push({ a: id(i, j), b: id(i + 3, j), w: g.TILE * 0.95, lanes: 1, rank: g.rank ? g.rank('j', j) : 1 });
    if (has.has(id(i, j + 3)) && g.isRoad(i, j + 1) && g.isRoad(i, j + 2)) edges.push({ a: id(i, j), b: id(i, j + 3), w: g.TILE * 0.95, lanes: 1, rank: g.rank ? g.rank('i', i) : 1 });
  }
  return { nodes, edges };
}

// ---- мрежата от плана на улиците v2 (cityplan2.js, част A): ленти — plan.lanePath, завои — plan.turnPath, кръгови — plan.roundPath
const RANK_V = { blvd: 14, ring: 11, quay: 12, hw: 22, street: 11, access: 8 };
export function planNetwork(P, o = {}) {   // o.jp — junction-paths: входовете/изходите на кръговите — допирателни криви (без отскок и чупка)
  const nodes = new Map(), lanes = [], NV = id => nodes.get(id);
  const carArms = n => n.arms.filter(a => !P.roads[a.road].noCars).length;   // пешеходните зони (roads[].noCars, напр. Рим) — без коли
  for (const n of P.nodes) nodes.set(n.id, { id: n.id, x: n.x, z: n.z, kind: n.kind, ctrl: n.ctrl, exit: n.endKind === 'exit', inL: [], outL: [], conns: [], deg: carArms(n) });
  // ленти: по всяко ребро, във всяка посока; armIn — клонът на крайния възел, armOut — на началния
  const armOf = (nodeId, roadId, end) => P.nodes[nodeId].arms.findIndex(a => a.road === roadId && a.end === end);
  for (const rd of P.roads) for (const dir of [1, -1]) {
    const n = rd.noCars ? 0 : rd.lanes[dir > 0 ? 0 : 1] || 0, from = dir > 0 ? rd.from : rd.to, to = dir > 0 ? rd.to : rd.from;
    const rank = P.nodes[to].arms[armOf(to, rd.id, dir > 0 ? 1 : 0)]?.rank ?? (rd.cls === 'blvd' ? 4 : 1);
    for (let i = 0; i < n; i++) {
      const L = mkPath(P.lanePath(rd.id, dir, i), 'lane', { from, to, edge: rd, rank, vmax: RANK_V[rd.cls] || V_LANE, laneI: i, nLanes: n, armIn: armOf(to, rd.id, dir > 0 ? 1 : 0), armOut: armOf(from, rd.id, dir > 0 ? 0 : 1) });
      if (P.roadY) { const Lr = rd.L[rd.L.length - 1]; L.ys = L.cum.map(q => P.roadY(rd.id, dir > 0 ? q / (L.len || 1) * Lr : Lr - q / (L.len || 1) * Lr)); }   // мостовете: височината по оста на пътя
      lanes.push(L); NV(from).outL.push(L); NV(to).inL.push(L);
    }
  }
  for (const n of P.nodes) {
    const N = NV(n.id);
    if (n.kind === 'round') { roundNet(P, n, N, nodes, lanes, o.jp); continue; }
    if (N.exit) { for (const l of N.inL) l.leave = true; for (const l of N.outL) l.enter = true; continue; }   // изход от града: идват и си отиват оттук
    for (const a of N.inL) {
      // задънен край — обратен завой; иначе — към всеки друг клон
      const outs = N.deg === 1 ? N.outL.filter(b => b.edge === a.edge) : N.outL.filter(b => b.armOut !== a.armIn);
      for (const b of outs) {
        const ang = (P.nodes[n.id].arms[b.armOut].angle - P.nodes[n.id].arms[a.armIn].angle + Math.PI * 3) % (Math.PI * 2) - Math.PI;   // ъгъл между клоновете
        const kind = N.deg === 1 ? 'uturn' : Math.abs(Math.abs(ang) - Math.PI) < 0.6 ? 'straight' : ((ang > 0) === (P.drive === 'R') ? 'right' : 'left');
        // коя лента към коя: наляво — от вътрешната към вътрешната, надясно — от външната към външната, направо — същата
        const ok = kind === 'left' ? a.laneI === 0 && b.laneI === 0 : kind === 'right' ? a.laneI === a.nLanes - 1 && b.laneI === b.nLanes - 1 : kind === 'uturn' ? a.laneI === 0 && b.laneI === 0 : b.laneI === Math.min(a.laneI, b.nLanes - 1);
        if (!ok) continue;
        const pts = kind === 'uturn' ? uturnPath(P, n, a, b) : P.turnPath(n.id, a.armIn, a.laneI, b.armOut, b.laneI);
        N.conns.push(mkPath(pts, 'conn', { node: n.id, inL: a, outL: b, turn: kind, vmax: curveV(pts, kind === 'straight' ? (a.vmax || V_LANE) * 0.8 : V_TURN), conf: [] }));
      }
    }
    for (const c of N.conns) for (const d of N.conns) if (c !== d && c.inL !== d.inL && (c.outL === d.outL || crosses(c, d))) c.conf.push(d);
    for (const c of N.conns) rampYs(c);
    for (const l of N.inL) l.rank = l.rank || 1;
    N.sig = n.ctrl === 'signal' && N.deg >= 3 ? makeSignal(N) : null;
  }
  return { lanes, nodes };
}
// крива от края на лентата a до началото на b, допирателна към двете (кубична Безие, дръжки ~ 0,4 от разстоянието)
function tangentCurve(a, b, n = 16) {
  const p0 = a.pts[a.pts.length - 1], p3 = b.pts[0], da = dirEnd(a), db = dirStart(b), d = Math.hypot(p3[0] - p0[0], p3[1] - p0[1]), h = Math.max(0.5, d * 0.42);
  const p1 = [p0[0] + da[0] * h, p0[1] + da[1] * h], p2 = [p3[0] - db[0] * h, p3[1] - db[1] * h], out = [];
  for (let k = 0; k <= n; k++) { const t = k / n, u = 1 - t; out.push([u * u * u * p0[0] + 3 * u * u * t * p1[0] + 3 * u * t * t * p2[0] + t * t * t * p3[0], u * u * u * p0[1] + 3 * u * u * t * p1[1] + 3 * u * t * t * p2[1] + t * t * t * p3[1]]); }
  return out;
}
// височината на връзката през възела: от края на влизащата до началото на излизащата лента (линейно)
function rampYs(c) { const a = c.inL.ys, b = c.outL.ys; if (!a && !b) return; const y0 = a ? a[a.length - 1] : 0, y1 = b ? b[0] : 0; c.ys = c.cum.map(q => y0 + (y1 - y0) * q / (c.len || 1)); }
// обратен завой в задънен край: по кръга за обръщане от плана (P.turns), иначе — крива през възела
function uturnPath(P, n, a, b) {
  const A = a.pts[a.pts.length - 1], B = b.pts[0], t = (P.turns || []).find(q => q.node === n.id);
  if (!t) return bezier(A, [n.x, n.z], B, 10);
  const r = Math.max(3, t.r - 2), a0 = Math.atan2(A[1] - t.z, A[0] - t.x), a1 = Math.atan2(B[1] - t.z, B[0] - t.x), dir = P.drive === 'L' ? 1 : -1;   // дясно движение — обратно на часовника отгоре (x — изток, z — юг)
  let d = (a1 - a0) * dir; while (d <= 0.3) d += Math.PI * 2;
  const out = [A]; for (let k = 1; k < 16; k++) { const ang = a0 + dir * d * k / 16; out.push([t.x + Math.cos(ang) * r, t.z + Math.sin(ang) * r]); } out.push(B); return out;
}
// кръгово: пръстенът се реже на отсечки при всеки вход и изход; във всяка точка — възел с връзка „напред“ и (при изход) „навън“
function roundNet(P, n, N, nodes, lanes, jp) {
  const ri = P.rounds.findIndex(r => r.node === n.id), R = P.rounds[ri], ring = R.ring, rp = mkPath(ring, 'tmp'), T = rp.len;
  // jp: изходът напуска пръстена 3,5 м по-рано, входът се влива 3,5 м по-късно, а лентите на клона свършват/започват 6 м по-навън
  // (зад разделителното островче) — входът и изходът стават плавни дъги вместо завой на място
  const D = jp ? 3.5 : 0, TR = 6, cutL = (L, atEnd) => { if (!jp || !L || L.len < TR + 10) return; const p2 = trim(L.pts, atEnd ? 0 : TR, atEnd ? TR : 0), q = mkPath(p2); if (L.ys) L.ys = q.cum.map(() => L.ys[atEnd ? 0 : L.ys.length - 1]); L.pts = q.pts; L.cum = q.cum; L.len = q.len; };   /* височината — плоска (кръговите не са на мост) */
  if (jp) for (const e of R.entries) { cutL(N.inL.find(l => l.armIn === e.arm && l.laneI === 0), true); cutL(N.outL.find(l => l.armOut === e.arm && l.laneI === 0), false); }
  const pts = []; R.entries.forEach((e, k) => { pts.push({ s: (e.inS + D) % T, in: k }); pts.push({ s: (e.outS - D + T) % T, out: k }); });
  pts.sort((a, b) => a.s - b.s);
  const segs = [], o = {};
  for (let k = 0; k < pts.length; k++) {   // отсечка от точка k до k+1 (по пръстена, затворено)
    const s0 = pts[k].s, s1 = k + 1 < pts.length ? pts[k + 1].s : pts[0].s + T, P2 = [];
    for (let s = s0; s < s1 - 0.01; s += 2) { at(rp, s % T, o); P2.push([o.x, o.z]); }
    at(rp, s1 % T, o); P2.push([o.x, o.z]);
    const id = `r${ri}:${k}`, idN = `r${ri}:${(k + 1) % pts.length}`;
    if (!nodes.has(id)) nodes.set(id, { id, ring: true, inL: [], outL: [], conns: [], deg: 2 });
    if (!nodes.has(idN)) nodes.set(idN, { id: idN, ring: true, inL: [], outL: [], conns: [], deg: 2 });
    const L = mkPath(P2.length > 1 ? P2 : [P2[0], P2[0]], 'lane', { from: id, to: idN, ring: ri, rank: 3, vmax: 7.5 });
    lanes.push(L); nodes.get(id).outL.push(L); nodes.get(idN).inL.push(L); segs.push(L);
  }
  const hasOut = a => segs.some((sg, k) => nodes.get(`r${ri}:${(k + 1) % pts.length}`).conns.some(c => c.exitArm === a));   // проверява се при избора — връзките са вече построени
  pts.forEach((q, k) => { nodes.get(`r${ri}:${k}`).ringN = pts.length; });
  pts.forEach((q, k) => {
    const V = nodes.get(`r${ri}:${k}`), inSeg = segs[(k - 1 + segs.length) % segs.length], outSeg = segs[k];
    const cont = mkPath([inSeg.pts[inSeg.pts.length - 1], outSeg.pts[0]], 'conn', { node: V.id, inL: inSeg, outL: outSeg, turn: 'straight', vmax: 7.5, conf: [], cont: true });
    V.conns.push(cont);
    if (q.out != null) {   // изход: от пръстена към излизащата лента на клона
      const arm = R.entries[q.out].arm, outL = N.outL.find(l => l.armOut === arm && l.laneI === 0);
      if (outL) { const pp = jp ? tangentCurve(inSeg, outL) : P.roundPath(ri, q.out, 'out'), c = mkPath(pp, 'conn', { node: V.id, inL: inSeg, outL, turn: 'right', vmax: jp ? curveV(pp, 6.5) : 6, conf: [], exitArm: arm }); V.conns.push(c); }
    }
    if (q.in != null) {    // вход: от влизащата лента на клона към пръстена — изчаква колите в пръстена отпреди тази точка
      const arm = R.entries[q.in].arm, inL = N.inL.find(l => l.armIn === arm && l.laneI === 0);
      if (inL) {
        const pp = jp ? tangentCurve(inL, outSeg) : P.roundPath(ri, q.in, 'in'), c = mkPath(pp, 'conn', { node: n.id, inL, outL: outSeg, turn: 'right', vmax: jp ? curveV(pp, 6.5) : 6, conf: [cont], ringIn: true, yieldTo: [[inSeg, 16]] });
        c.pickExit = r => { const ex = R.entries.map(e => e.arm).filter(a => a !== arm && hasOut(a)), all = ex.length ? ex : R.entries.map(e => e.arm).filter(hasOut); return all.length ? all[(r() * all.length) | 0] : null; };   // само ръкав с изходна връзка (еднопосочен навътре — не)
        N.conns.push(c); cont.conf.push(c);
      }
    }
  });
}

