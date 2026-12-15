// trams.js — 🚋 trams (T1): трамваите по трамвайните линии на истинската карта (D.metro, kind 'tram' — Истанбул, Москва).
// Отсечките от OSM се съединяват в непрекъснати линии (краищата на ≤ 6 м, завой ≤ 50°), завоите се заглаждат (Чайкин). По всяка линия — двоен
// коловоз (±1,6 м от оста), спирки на ~400 м (кратък престой), трамваи в двете посоки; в края — обръщане. Съчленени: две секции по 14 м
// (модел tram-silver, Meshy — Темидасофт), всяка със своя ъгъл по точките на талигите — плавно по завоите. Пантограф, нощем — прозорците и фаровете.
// Трафикът: секциите са „машини“ за колите (movers — спират пред тях); трамваят спира пред кола в същата посока отпред (≤ 6 с — после има предимство).
// const T = createTrams({ THREE, parent, segs: [[[x, z], …]], off: [ox, oz], cut: [x0, x1] | null, proto: { A, B }, cars: () => [{ x, z, yaw }], seed });
//   T.update(dt, night); T.movers() → [{ x, z, l, w }]; T.info(); T.dispose()
import { feature } from './lab/feature.js';
const TGAP = feature('tram-gap'), NOCLIP = feature('no-clip'), TSNAP = feature('tram-snap'), TJUN = feature('tram-junction'), TKICK = feature('tram-kick');   // T: отзив 17.11 — два трамвая минаха един през друг
const SEC = 14.0, GAP = 0.35, STOP = 400, VMAX = 12, ACC = 1.0, DEC = 1.3, ALAT = 0.9;

const d2 = (a, b) => Math.hypot(a[0] - b[0], a[1] - b[1]);
export function chain(segs, snap = 6) {   // отсечките → линии
  const nodes = [], nodeOf = p => { for (const n of nodes) if (d2(n.p, p) < snap) return n; const n = { p, e: [] }; nodes.push(n); return n; };
  const E = segs.filter(s => s.length > 1).map((pts, i) => { const e = { i, pts, a: null, b: null, used: false }; e.a = nodeOf(pts[0]); e.b = nodeOf(pts[pts.length - 1]); e.a.e.push(e); e.b.e.push(e); return e; });
  const dirAt = (pts, end) => { const n = pts.length, p = end ? pts[n - 1] : pts[0]; let q = p; for (let k = 1; k < n; k++) { q = end ? pts[n - 1 - k] : pts[k]; if (d2(p, q) > 8) break; } return [p[0] - q[0], p[1] - q[1]]; };   // навън от края
  const out = [];
  for (const e0 of E) { if (e0.used) continue; e0.used = true; let line = e0.pts.slice();
    for (const fwd of [true, false]) { let node = fwd ? e0.b : e0.a;
      for (;;) { const tip = fwd ? line : line.slice().reverse(), dIn = dirAt(tip, true), L0 = Math.hypot(...dIn) || 1;
        let best = null, ba = 0.88;   // ≤ ~50°
        for (const e of node.e) { if (e.used) continue; const atA = e.a === node, pts = atA ? e.pts : e.pts.slice().reverse(), dOut = dirAt(pts, false), L1 = Math.hypot(...dOut) || 1, c = -(dIn[0] * dOut[0] + dIn[1] * dOut[1]) / (L0 * L1);
          if (c > ba) { ba = c; best = { e, pts, next: atA ? e.b : e.a }; } }
        if (!best) break; best.e.used = true; if (fwd) line = line.concat(best.pts.slice(1)); else line = best.pts.slice().reverse().concat(line.slice(1)); node = best.next; } }
    out.push(line); }
  return out;
}
const resample = (pts, step) => { const out = [pts[0]]; let carry = 0; for (let i = 1; i < pts.length; i++) { const a = pts[i - 1], b = pts[i], L = d2(a, b); let s = step - carry; while (s <= L) { out.push([a[0] + (b[0] - a[0]) * s / L, a[1] + (b[1] - a[1]) * s / L]); s += step; } carry = L - (s - step); } const last = pts[pts.length - 1]; if (d2(out[out.length - 1], last) > 0.3) out.push(last); return out; };
const chaikin = pts => { const o = [pts[0]]; for (let i = 0; i < pts.length - 1; i++) { const a = pts[i], b = pts[i + 1]; o.push([a[0] * 0.75 + b[0] * 0.25, a[1] * 0.75 + b[1] * 0.25], [a[0] * 0.25 + b[0] * 0.75, a[1] * 0.25 + b[1] * 0.75]); } o.push(pts[pts.length - 1]); return o; };
const lenOf = pts => { let L = 0; for (let i = 1; i < pts.length; i++) L += d2(pts[i - 1], pts[i]); return L; };
function cutBand(pts, cut) { if (!cut) return [pts]; const out = []; let cur = []; for (const p of resample(pts, 2)) { if (p[0] > cut[0] && p[0] < cut[1]) { if (cur.length > 1) out.push(cur); cur = []; } else cur.push(p); } if (cur.length > 1) out.push(cur); return out; }
function lane(pts, off) {   // (off > 0 — вдясно; лявото движение — с обратен знак от createTrams)   // успоредна линия (дясно от посоката при off > 0), с дължините
  const P = pts.map((p, i) => { const a = pts[Math.max(0, i - 1)], b = pts[Math.min(pts.length - 1, i + 1)], dx = b[0] - a[0], dz = b[1] - a[1], L = Math.hypot(dx, dz) || 1; return [p[0] - dz / L * off, p[1] + dx / L * off]; });
  const L = [0]; for (let i = 1; i < P.length; i++) L.push(L[i - 1] + d2(P[i - 1], P[i]));
  const vc = P.map((p, i) => { if (i < 3 || i > P.length - 4) return VMAX; const a = P[i - 3], b = P[i + 3], h1 = Math.atan2(p[1] - a[1], p[0] - a[0]), h2 = Math.atan2(b[1] - p[1], b[0] - p[0]); let dh = Math.abs(h2 - h1); if (dh > Math.PI) dh = 2 * Math.PI - dh; const R = (d2(a, p) + d2(p, b)) / Math.max(1e-3, dh); return Math.min(VMAX, Math.max(3, Math.sqrt(ALAT * R))); });
  return { P, L, T: L[L.length - 1], vc };
}
const at = (ln, s) => { s = Math.max(0, Math.min(ln.T, s)); let lo = 0, hi = ln.L.length - 1; while (hi - lo > 1) { const m = (lo + hi) >> 1; if (ln.L[m] <= s) lo = m; else hi = m; } const a = ln.P[lo], b = ln.P[hi], t = (s - ln.L[lo]) / ((ln.L[hi] - ln.L[lo]) || 1); return [a[0] + (b[0] - a[0]) * t, a[1] + (b[1] - a[1]) * t]; };
const vAt = (ln, s) => { let lo = 0, hi = ln.L.length - 1; s = Math.max(0, Math.min(ln.T, s)); while (hi - lo > 1) { const m = (lo + hi) >> 1; if (ln.L[m] <= s) lo = m; else hi = m; } return ln.vc[lo]; };

export function createTrams(o) {
  const { THREE } = o, g = new THREE.Group(); g.name = 'trams'; o.parent.add(g);
  let seed = ((o.seed || 5) % 2147483646) + 1; const rnd = () => (seed = (seed * 16807) % 2147483647) / 2147483647;
  const [ox, oz] = o.off || [0, 0], OFF = o.trackOff || 1.6;   // trams-blvd: коловозите — във вътрешните ленти на булеварда (±3,15 м)
  // линиите (в рамката на играта)
  let lines = [];
  for (const L of o.lines || chain(o.segs)) for (const piece of cutBand(L, o.cut)) { if (lenOf(piece) < (o.minLen || 300)) continue; let p = resample(piece, 3); p = chaikin(chaikin(p)); p = resample(p, 1.5).map(([x, z]) => [x + ox, z + oz]); lines.push(p); }
  lines.sort((a, b) => lenOf(b) - lenOf(a));
  { // OSM: всеки коловоз е отделен път — успоредният (≥ 60% от точките на ≤ 9 м от вече взета линия) отпада; взетата линия носи и двата коловоза
    const G = 10, grid = new Set(), key = (x, z) => Math.floor(x / G) + ',' + Math.floor(z / G), near = (x, z) => { for (let i = -1; i <= 1; i++) for (let j = -1; j <= 1; j++) if (grid.has((Math.floor(x / G) + i) + ',' + (Math.floor(z / G) + j))) return true; return false; };
    // 🚋 tram-snap (собственикът, 19.11: „да оправим трамвайните линии“ — София: линии 6 и 7 по 144 м на ~1 м една от друга, други двойки на 4–8 м
    // около кръстовищата → коловозите и трамваите им едни през други): там, където линията върви УСПОРЕДНО на вече взета (≤ 9 м, посоките ±25°),
    // точките ѝ легват точно върху взетата — общ коловоз (трамваите на двете линии се редят един зад друг — tram-gap); пресичащите се не се пипат
    const KP = new Map(), kpKey = (i, j) => i + ',' + j, KC = 6;
    const kpAdd = p => { for (let i = 0; i < p.length; i++) { const a = p[Math.max(0, i - 1)], b = p[Math.min(p.length - 1, i + 1)], l = d2(a, b) || 1, k = kpKey(Math.floor(p[i][0] / KC), Math.floor(p[i][1] / KC)); let L = KP.get(k); if (!L) KP.set(k, L = []); L.push([p[i][0], p[i][1], (b[0] - a[0]) / l, (b[1] - a[1]) / l]); } };
    const snap = p => { let n = 0; const out = p.map((q, i) => { const a = p[Math.max(0, i - 1)], b = p[Math.min(p.length - 1, i + 1)], l = d2(a, b) || 1, ux = (b[0] - a[0]) / l, uz = (b[1] - a[1]) / l; let best = null, bd = 81;
        const ci = Math.floor(q[0] / KC), cj = Math.floor(q[1] / KC); for (let di = -2; di <= 2; di++) for (let dj = -2; dj <= 2; dj++) for (const r of KP.get(kpKey(ci + di, cj + dj)) || []) { const dd = (r[0] - q[0]) ** 2 + (r[1] - q[1]) ** 2; if (dd < bd && Math.abs(ux * r[2] + uz * r[3]) > 0.9) { bd = dd; best = r; } }
        if (best) { n++; return [best[0], best[1]]; } return q; }); return n ? resample(chaikin(resample(out.filter((q, i) => i === 0 || d2(q, out[i - 1]) > 0.05), 3)), 1.5) : p; };   /* изглаждане на влизането в общия участък */
    // tram-snap: OSM кръг „отиване + връщане“ по същата улица (София, линия 4 — 47% от точките) — обратното минаване на ≤ 9 м отпада
    // (иначе 4 коловоза на една улица и трамваите на линията един през друг); остават парчетата от поне 150 м, трамваите обръщат в края
    const selfCut = p => { const dir = i => { const a = p[Math.max(0, i - 2)], b = p[Math.min(p.length - 1, i + 2)], l = d2(a, b) || 1; return [(b[0] - a[0]) / l, (b[1] - a[1]) / l]; };
      const bad = p.map((q, i) => { if (i < 60) return false; const di = dir(i); for (let j = 0; j < i - 60; j++) { if (d2(q, p[j]) < 9) { const dj = dir(j); if (di[0] * dj[0] + di[1] * dj[1] < -0.85) return true; } } return false; });
      if (!bad.some(Boolean)) return [p]; const runs = []; let cur = []; p.forEach((q, i) => { if (bad[i]) { if (cur.length > 1) runs.push(cur); cur = []; } else cur.push(q); }); if (cur.length > 1) runs.push(cur);
      return runs.filter(r => lenOf(r) >= 150); };
    if (TSNAP) lines = lines.flatMap(selfCut).sort((a, b) => lenOf(b) - lenOf(a));
    const keep = []; for (let p of lines) { if (TSNAP && keep.length) p = snap(p); const sm = p.filter((_, i) => i % 4 === 0), hit = sm.filter(q => near(q[0], q[1])).length; if (hit > sm.length * 0.6) continue; if (TSNAP) kpAdd(p);
      keep.push(p); for (const q of p) grid.add(key(q[0], q[1])); if (keep.length >= (o.maxLines || 12)) break; }
    lines = keep; }
  const own = [];
  // релсите: 2 коловоза × 2 релси, тънки инстанции по 3 м
  { const rails = []; for (const p of lines) for (const off of [OFF - 0.72, OFF + 0.72, -OFF - 0.72, -OFF + 0.72]) { const ln = lane(p, off); for (let s = 0; s < ln.T - 1; s += 3) rails.push([at(ln, s), at(ln, Math.min(ln.T, s + 3))]); }
    const geo = new THREE.BoxGeometry(0.09, 0.05, 1), im = new THREE.InstancedMesh(geo, new THREE.MeshStandardMaterial({ color: 0x8d9298, metalness: 0.7, roughness: 0.35 }), rails.length), m4 = new THREE.Matrix4(), q = new THREE.Quaternion(), up = new THREE.Vector3(0, 1, 0), v = new THREE.Vector3(), sc = new THREE.Vector3(); own.push(geo);
    rails.forEach(([a, b], i) => { const L = d2(a, b); q.setFromAxisAngle(up, Math.atan2(b[0] - a[0], b[1] - a[1])); im.setMatrixAt(i, m4.compose(v.set((a[0] + b[0]) / 2, 0.11, (a[1] + b[1]) / 2), q, sc.set(1, 1, L + 0.05))); }); g.add(im); }
  // спирките: по оста на линията на ~400 м — стълб с табела от двете страни
  const stopsOf = T => { const n = Math.max(1, Math.round(T / STOP)), out = []; for (let k = 0; k <= n; k++) out.push(Math.min(T - 20, Math.max(20, T * k / n))); return out; };
  { const pole = new THREE.CylinderGeometry(0.06, 0.06, 2.6, 6), sign = new THREE.BoxGeometry(0.6, 0.5, 0.06); own.push(pole, sign); const pm = new THREE.MeshStandardMaterial({ color: 0x3a3f46, metalness: 0.4 }), sm = new THREE.MeshStandardMaterial({ color: 0xf2c230, emissive: 0x332200 });
    if (!o.island) for (const p of lines) { const ax = lane(p, 0); for (const s of stopsOf(ax.T)) for (const sd of [1, -1]) { const c = at(lane(p, sd * (OFF + 2.4)), s); const a = new THREE.Mesh(pole, pm); a.position.set(c[0], 1.3, c[1]); g.add(a); const b = new THREE.Mesh(sign, sm); b.position.set(c[0], 2.4, c[1]); g.add(b); } } }
  // trams-blvd: островни перони между коловозите (в разделителната ивица) на спирките
  if (o.island) { const pg = new THREE.BoxGeometry(2 * OFF - 3.4, 0.32, 30), pm = new THREE.MeshStandardMaterial({ color: 0xbdb6a6, roughness: 0.9 }), cg = new THREE.BoxGeometry(2 * OFF - 3.6, 0.12, 9), cm = new THREE.MeshStandardMaterial({ color: 0x3f6f8f, roughness: 0.5, metalness: 0.3 }), pl = new THREE.CylinderGeometry(0.06, 0.06, 2.6, 6); own.push(pg, cg, pl);
    for (const p of lines) { const ax = lane(p, 0); for (const s of stopsOf(ax.T)) { const c = at(ax, s), a = at(ax, s + 5), y = Math.atan2(a[0] - c[0], a[1] - c[1]); const m = new THREE.Mesh(pg, pm); m.position.set(c[0], 0.16, c[1]); m.rotation.y = y; m.receiveShadow = true; g.add(m);
      const roof = new THREE.Mesh(cg, cm); roof.position.set(c[0], 2.9, c[1]); roof.rotation.y = y; g.add(roof); for (const k of [-3.5, 3.5]) { const q = at(ax, s + k), po = new THREE.Mesh(pl, pm); po.position.set(q[0], 1.6, q[1]); g.add(po); } } } }
  // 🚏 city-life3: хората на спирките (citylife3.js) — перонът (островът или тротоарът до стълба), пейка под навеса, пътищата за излизане
  if (o.life) { const wood = new THREE.MeshStandardMaterial({ color: 0x8a6a45, roughness: 0.8 }), bg = new THREE.BoxGeometry(0.46, 0.07, 3.4), lg = new THREE.BoxGeometry(0.4, 0.44, 0.08), kg = new THREE.BoxGeometry(0.06, 0.4, 3.4); own.push(bg, lg, kg);
    for (const [li, p] of lines.entries()) { const ax = lane(p, 0); for (const s of stopsOf(ax.T)) { const c = at(ax, s), a = at(ax, s + 4), b = at(ax, s - 4), l0 = Math.hypot(a[0] - b[0], a[1] - b[1]) || 1, ux = (a[0] - b[0]) / l0, uz = (a[1] - b[1]) / l0, nx = -uz, nz = ux, P = (al, la) => [c[0] + ux * al + nx * la, c[1] + uz * al + nz * la], so = o.walkOff || OFF + 7;
      if (o.island) { const W = Math.max(0.3, OFF - 1.7 - 0.5), y = Math.atan2(ux, uz), seats = [];
        const bn = new THREE.Group(); bn.position.set(c[0] - nx * 0.25, 0.32, c[1] - nz * 0.25); bn.rotation.y = y; g.add(bn); const sb = new THREE.Mesh(bg, wood); sb.position.set(0, 0.46, 0); bn.add(sb); const bk = new THREE.Mesh(kg, wood); bk.position.set(0.22, 0.7, 0); bn.add(bk); for (const z of [-1.4, 1.4]) { const lg2 = new THREE.Mesh(lg, wood); lg2.position.set(0, 0.22, z); bn.add(lg2); }
        for (const al of [-1.2, -0.4, 0.4, 1.2]) { const q = P(al, -0.2); seats.push({ x: q[0], z: q[1], yaw: Math.atan2(nx, nz), y: 0.46 }); }
        const exits = []; for (const e of [-1, 1]) for (const sd of [-1, 1]) exits.push([P(e * 14, 0), P(e * 16, sd * so), P(e * 40, sd * so)]);
        o.life.stop({ key: 'tram:' + li + ':' + Math.round(s), kind: 'tram', x: c[0], z: c[1], ux, uz, a: [-12, 12], l: [-W, W], face: null, seats, exits, cap: 7, y: 0.32 }); }
      else for (const sd of [-1, 1]) { const d0 = sd * (OFF + 2.4), q = P(0, d0), exits = [[P(-1, sd * so), P(-30, sd * so)], [P(1, sd * so), P(30, sd * so)]];
        o.life.stop({ key: 'tram:' + li + ':' + Math.round(s) + ':' + sd, kind: 'tram', x: q[0], z: q[1], ux, uz, a: [-6, 6], l: sd > 0 ? [0, 1.2] : [-1.2, 0], face: [-nx * sd, -nz * sd], seats: [], exits, cap: 5 }); } } } }
  // трамваите
  const roofM = new THREE.MeshStandardMaterial({ color: 0x000000, emissive: 0xffe2a8, emissiveIntensity: 0.75 }),   /* непрозрачна: прозрачната се губеше зад нощните петна */ nightM = new THREE.MeshStandardMaterial({ color: 0x000000, emissive: 0xffe7a8, emissiveIntensity: 1.6 }),   /* emissive — нощното осветяване не ги потъмнява */ headM = new THREE.MeshBasicMaterial({ color: 0xfff6dd }), tailM = new THREE.MeshBasicMaterial({ color: 0xff3020 });
  const pantoM = new THREE.MeshStandardMaterial({ color: 0x30343a, metalness: 0.6, roughness: 0.4 });
  const section = (proto, front) => { const s = new THREE.Group(), m = proto.clone(true); m.traverse(x => { if (x.isMesh) { x.castShadow = true; x.receiveShadow = true; } }); s.add(m);
    const win = []; for (const sd of [-1, 1]) { const w = new THREE.Mesh(new THREE.PlaneGeometry(SEC - 3, 0.75), nightM); own.push(w.geometry); w.rotation.y = sd * Math.PI / 2; w.position.set(sd * 1.31, 2.0, 0); s.add(w); win.push(w); }
    { const rg = new THREE.PlaneGeometry(0.9, 1.6); own.push(rg); for (let k = -2; k <= 2; k++) { const r = new THREE.Mesh(rg, roofM); r.rotation.x = -Math.PI / 2; r.position.set(0, 3.92, k * 2.3); s.add(r); win.push(r); } }   // нощем: мека светла ивица отгоре (над покрива) — вижда се от високата камера
    const lt = []; for (const sd of [-0.7, 0.7]) { const h = new THREE.Mesh(new THREE.SphereGeometry(0.16, 8, 6), front ? headM : tailM); own.push(h.geometry); h.position.set(sd, 0.9, (front ? 1 : -1) * (SEC / 2 - 0.1)); s.add(h); lt.push(h); }
    if (front && !proto.userData.ownPanto) {   // пантографът над средата на първата секция (tramvai_nashi: моделът си има собствен)
      const P2 = new THREE.Group(); P2.position.set(0, 3.55, -1.5); const arm = (x0, y0, z0, x1, y1, z1, r = 0.05) => { const a = new THREE.Vector3(x0, y0, z0), b = new THREE.Vector3(x1, y1, z1), L = a.distanceTo(b), mm = new THREE.Mesh(new THREE.CylinderGeometry(r, r, L, 5), pantoM); own.push(mm.geometry); mm.position.copy(a).add(b).multiplyScalar(0.5); mm.quaternion.setFromUnitVectors(new THREE.Vector3(0, 1, 0), b.clone().sub(a).normalize()); P2.add(mm); };
      arm(0, 0, -0.9, 0, 0.75, 0.2); arm(0, 0.75, 0.2, 0, 1.45, -0.6); arm(-0.85, 1.45, -0.6, 0.85, 1.45, -0.6, 0.04); arm(-0.5, 0, -1, 0.5, 0, -1, 0.06); s.add(P2); }
    g.add(s); return { s, win, lt }; };
  const trams = [], L2 = [];
  const SD = o.drive === 'L' ? -1 : 1;
  lines.forEach((p, li) => { const fwd = lane(p, SD * OFF), bwd = lane(p.slice().reverse(), SD * OFF), stops = stopsOf(fwd.T);
    const lanes = [{ ln: fwd, stops, list: [] }, { ln: bwd, stops: stops.map(s => fwd.T - s).reverse(), list: [] }]; L2.push(lanes);
    const n = Math.max(1, Math.min(4, Math.round(fwd.T / 900)));
    for (const [k, Ln] of lanes.entries()) for (let i = 0; i < n; i++) { const A = section(o.proto.A, true), B = section(o.proto.B, false), s0 = (Ln.ln.T - 60) * (i + 0.5 * k) / n + 40;
      const t = { li, k, A, B, s: Math.min(Ln.ln.T - 2, s0), v: 0, wait: rnd() * 6, lane: Ln, nextStop: 0, carT: 0 }; t.nextStop = Ln.stops.findIndex(z => z > t.s + 5); Ln.list.push(t); trams.push(t); } });
  L2.forEach(ls => ls.forEach(Ln => Ln.list.sort((a, b) => b.s - a.s)));
  // 🔀 tram-junction (собственикът, 20.11: „довърши двете кръстовища“ — София (280, 1600) и (360, 960): линиите се разклоняват под 45–70°,
  // коловозите им се пресичат и трамваите минаваха един през друг): местата, където коловози на различни линии се доближават под 2,8 м
  // под ъгъл (пресичане/сливане; успоредните в една посока — не, там се редят един зад друг), са зони; в зоната — по един трамвай:
  // който я наближи пръв, я запазва, другият спира 3 м преди нея; запазил, но стоящ пред нея над 15 s — губи я (без заклещване)
  const CZ = [];
  if (TJUN) { const LA = []; L2.forEach((ls, li) => ls.forEach(Ln => { Ln.cz = []; LA.push(Ln); }));
    const G = new Map(), gk = (x, z) => Math.floor(x / 6) + ',' + Math.floor(z / 6), dirAt = (P, i) => { const a = P[Math.max(0, i - 2)], b = P[Math.min(P.length - 1, i + 2)], l = d2(a, b) || 1; return [(b[0] - a[0]) / l, (b[1] - a[1]) / l]; };
    LA.forEach((Ln, ai) => { const P = Ln.ln.P; for (let i = 0; i < P.length; i += 2) { const k = gk(P[i][0], P[i][1]); let b = G.get(k); if (!b) G.set(k, b = []); b.push([ai, i]); } });
    const clusterAt = (x, z) => { for (let c = 0; c < CZ.length; c++) if (Math.hypot(CZ[c].x - x, CZ[c].z - z) < 12) return c; CZ.push({ x, z, owner: null, oz: null, ot: 0 }); return CZ.length - 1; };
    LA.forEach((Ln, ai) => { const P = Ln.ln.P, seen = new Map();
      for (let i = 0; i < P.length; i += 2) { const q = P[i], ci = Math.floor(q[0] / 6), cj = Math.floor(q[1] / 6), da = dirAt(P, i); let hit = false;
        for (let di = -1; di <= 1 && !hit; di++) for (let dj = -1; dj <= 1 && !hit; dj++) for (const [bi, j] of G.get((ci + di) + ',' + (cj + dj)) || []) { if (bi === ai) continue; const r = LA[bi].ln.P[j]; if (d2(q, r) > 2.8) continue; const db = dirAt(LA[bi].ln.P, j); if (da[0] * db[0] + da[1] * db[1] > 0.966) continue; hit = true; break; }
        if (!hit) continue; const c = clusterAt(q[0], q[1]), z = seen.get(c), sv = Ln.ln.L[i]; if (z) { z.s0 = Math.min(z.s0, sv); z.s1 = Math.max(z.s1, sv); } else { const nz = { c, s0: sv, s1: sv }; seen.set(c, nz); Ln.cz.push(nz); } } }); }
  const place = t => { const ln = t.lane.ln, f = s => at(ln, s);
    for (const [S, c] of [[t.A, t.s - SEC / 2], [t.B, t.s - SEC * 1.5 - GAP]]) { const p = f(c), a = f(c + SEC / 2 - 2), b = f(c - SEC / 2 + 2); S.s.position.set(p[0], 0.12, p[1]); S.s.rotation.y = Math.atan2(a[0] - b[0], a[1] - b[1]); } };
  trams.forEach(place);
  const LEN = 2 * SEC + GAP;
  // city-life3: вратите откъм перона (островът — между коловозите, отляво при дясно движение; стълбът — отдясно); по две на секция
  const doorMid = t => { const sx = (o.island ? 1 : -1) * SD, D = []; for (const S of [t.A, t.B]) { const y = S.s.rotation.y, Xx = Math.cos(y), Xz = -Math.sin(y), Zx = Math.sin(y), Zz = Math.cos(y);
    for (const dz of [-4, 4]) D.push({ x: S.s.position.x + Xx * sx * 1.4 + Zx * dz, z: S.s.position.z + Xz * sx * 1.4 + Zz * dz, nx: Xx * sx, nz: Xz * sx }); }
    const mx = D.reduce((a, q) => a + q.x, 0) / D.length, mz = D.reduce((a, q) => a + q.z, 0) / D.length; return [mx, mz, D]; };
  function update(dt, night) {
    if (!dt) return; dt = Math.min(dt, 0.25);
    const CR = o.cars ? o.cars() : [];
    for (const ls of L2) for (const Ln of ls) { Ln.list.sort((a, b) => b.s - a.s);
      Ln.list.forEach((t, i) => {
        if (t.ev && t.wait - dt <= 0) { if (o.life.busy(t.ev) && (t.evT += dt) < 25) { t.v = 0; return; } t.ev = null; }   // city-life3: чака качващите се и слизащите
        if (t.wait > 0) { t.wait -= dt; t.v = 0; if (t.wait <= 0 && t.endT && NOCLIP && ls[1 - t.k].list.some(o2 => o2 !== t && o2.s < 2 * LEN + 8)) t.wait = 1;   /* 🧱 no-clip: обръща чак когато началото на насрещния коловоз е свободно (иначе — в трамвая, който чака там) */
        if (t.wait <= 0 && t.endT) { t.endT = 0; const other = ls[1 - t.k]; Ln.list.splice(Ln.list.indexOf(t), 1); t.k = 1 - t.k; t.lane = other; t.s = LEN + 2; other.list.push(t); t.nextStop = other.stops.findIndex(z => z > t.s + 5); } return; }   // обръщане в края: на другия коловоз
        const ln = Ln.ln; let goal = ln.T - 2;   // докъдето може да стигне челото
        const st0 = t.nextStop >= 0 ? Ln.stops[t.nextStop] : null, st = st0 == null || !o.life ? st0 : Math.min(ln.T - 2.5, st0 + LEN / 2); if (st != null) goal = Math.min(goal, st);   /* city-life3: средата на трамвая — на средата на перона */
        const ahead = Ln.list[i - 1]; if (ahead) goal = Math.min(goal, ahead.s - LEN - 18);
        // кола отпред в същата посока (≤ 30 м, ≤ 2 м встрани): спира, но най-много 6 с
        let carGap = 1e9; { const p = at(ln, t.s), q = at(ln, t.s + 6), hx = q[0] - p[0], hz = q[1] - p[1], hl = Math.hypot(hx, hz) || 1, ux = hx / hl, uz = hz / hl;
          t.blkMut = false; t.blkRef = null; for (const c of CR) { const dx = c.x - p[0], dz = c.z - p[1], fw = dx * ux + dz * uz;
            if (NOCLIP) { const hl2 = (c.l || 4.5) / 2, sx = Math.sin(c.yaw || 0) * hl2, sz = Math.cos(c.yaw || 0) * hl2; let best = 1e9;   // 🧱 no-clip: центърът, предницата и задницата на колата (напречно спряла кола — центърът е встрани, а муцуната е на релсите)
              for (const [qx, qz] of [[dx, dz], [dx + sx, dz + sz], [dx - sx, dz - sz]]) { const f = qx * ux + qz * uz; if (f < -1 || f > 25) continue; if (Math.abs(qx * uz - qz * ux) > 1.45 + (c.w || 1.9) / 2 * 0.6) continue; best = Math.min(best, Math.max(0, f - 2)); }
              if (best < carGap) { carGap = best; t.blkMut = c.why === 'машина отпред'; t.blkRef = c.ref || null; } continue; }   // 🧱 no-clip: всяка кола/колело/човек в коридора — и напречно (пресича релсите), и съвсем отпред
            if (fw < 1 || fw > 30) continue; if (Math.abs(dx * uz - dz * ux) > 2.0) continue; if (Math.sin(c.yaw) * ux + Math.cos(c.yaw) * uz < 0.5 && fw > 8) continue; carGap = Math.min(carGap, fw - 4); } }
        if (TGAP && t.tgOff > 0) t.tgOff -= dt;   // tram-gap: след 25 s чакане на друг трамвай — 12 s без проверката (иначе заклещване на общ коловоз/пресичане)
        if (TGAP && !(t.tgOff > 0)) { const g0 = goal, p = at(ln, t.s), q = at(ln, t.s + 6), hl = Math.hypot(q[0] - p[0], q[1] - p[1]) || 1, ux = (q[0] - p[0]) / hl, uz = (q[1] - p[1]) / hl, me = trams.indexOf(t);   // tram-gap: трамваите от другите линии (общ участък, пресичане) — не минават един през друг
          const inFront = (px, pz, hx, hz, x, z) => { const dx = x - px, dz = z - pz, fw = dx * hx + dz * hz; return fw > -6 && fw < 40 && Math.abs(dx * hz - dz * hx) < 2.8 ? fw : null; };
          for (const o2 of trams) { if (o2 === t || o2.lane === Ln) continue; let fw = null;
            for (const S of [o2.A, o2.B]) { const ry = S.s.rotation.y; for (const k of [-6, 0, 6]) { const f = inFront(p[0], p[1], ux, uz, S.s.position.x + Math.sin(ry) * k, S.s.position.z + Math.cos(ry) * k); if (f != null && (fw == null || f < fw)) fw = f; } }   // краищата и средата на всяка секция
            if (fw == null) continue;
            // и аз ли съм пред него? (пресичане/насрещно) — тогава отстъпва само по-късният, за да не се заклещят
            const yo = o2.A.s.rotation.y, mutual = [t.A, t.B].some(S => inFront(o2.A.s.position.x, o2.A.s.position.z, Math.sin(yo), Math.cos(yo), S.s.position.x, S.s.position.z) != null);
            if (mutual && trams.indexOf(o2) > me) continue;
            goal = Math.min(goal, Math.max(t.s, t.s + fw - 4)); }
          if (goal < g0 && t.v < 0.2) { if ((t.tgT = (t.tgT || 0) + dt) > 25) { t.tgT = 0; t.tgOff = 12; } } else t.tgT = 0; }
        t.cg = carGap; t.ncr = CR.length;   // no-clip: за __dbg (какво вижда трамваят)
        if (TJUN && Ln.cz && Ln.cz.length) { const look = t.s + 8 + t.v * t.v / (2 * DEC);   // 🔀 tram-junction: зоните пред мен (и тази, в която съм)
          for (const z of Ln.cz) { const C = CZ[z.c]; if (C.owner === t && t.s - LEN - 3 > z.s1) { C.owner = null; continue; }   // минах цял — освобождавам
            if (z.s1 + LEN + 3 < t.s || z.s0 > look) continue;
            if (C.owner && C.owner !== t && C.owner.lane !== C.ol) C.owner = null;   // обърнал в края на линията — вече не е тук
            if (C.owner && C.owner !== t) { const w = C.owner, wz = C.oz; if (w.v < 0.2 && wz && w.s < wz.s0 - 1 && (C.ot += dt) > 15) { C.owner = null; } else { if (t.s < z.s0) goal = Math.min(goal, Math.max(t.s, z.s0 - 3)); continue; } }
            if (C.owner !== t) { C.owner = t; C.oz = z; C.ol = Ln; C.ot = 0; } } }
        if (carGap < 1e9) { if (!NOCLIP || t.v < 0.3) t.carT += dt; const lim = NOCLIP ? (t.blkMut ? 8 : 30) : 6;
          // 🚋 tram-kick (15.12, „колите и превозните средства да не минават едни през други“): след чакането трамваят вече не минава през
          // обикновената кола — тя изчезва от трафика (както заседналите 40 s), а трамваят продължава да чака, докато коридорът се освободи;
          // агентите (наша техника, автобуси) не се махат — за тях остава старото (минава след чакането)
          const kick = TKICK && t.carT >= lim && t.blkRef && !t.blkRef.agent; if (kick) t.blkRef.kick = true;
          if (t.carT < lim || kick) goal = Math.min(goal, t.s + carGap); } else t.carT = 0;   // no-clip: чака до 20 s (иначе — 6 s и минаваше през колата); времето тече само докато стои — в гъстия трафик не изтичаше, докато пълзи зад колите
        const d = goal - t.s; let want = Math.min(vAt(ln, t.s + 4), vAt(ln, t.s + 20) + 2, Math.sqrt(2 * DEC * Math.max(0, d)));
        t.v = want > t.v ? Math.min(want, t.v + ACC * dt) : Math.max(want, t.v - DEC * 1.6 * dt); t.s = Math.max(t.s, Math.min(goal, t.s + t.v * dt));   // никога назад
        if (st != null && st - t.s < 0.4 && t.v < 0.2) { t.ev = o.life ? o.life.arriveAt('tram', ...doorMid(t)) : null; t.evT = 0; t.wait = t.ev ? Math.max(6, t.ev.need) : 10 + rnd() * 10; t.nextStop++; if (t.nextStop >= Ln.stops.length) t.nextStop = -1; }
        else if (ln.T - 2 - t.s < 0.4 && t.v < 0.2) { t.wait = 18 + rnd() * 10; t.endT = 1; }
        place(t); }); }
    const nk = night ? 1 : 0; if (nk !== update.nk) { update.nk = nk; for (const t of trams) for (const S of [t.A, t.B]) { S.win.forEach(w => { w.visible = !!nk; }); S.lt.forEach(h => { h.visible = !!nk || S === t.A; }); } }
  }
  const movers = () => { const out = []; for (const t of trams) for (const S of [t.A, t.B]) { const y = S.s.rotation.y, sx = Math.sin(y), cz = Math.cos(y); for (const k of [-4.5, 0, 4.5]) out.push({ x: S.s.position.x + sx * k, z: S.s.position.z + cz * k, l: 5, w: 2.6, v: t.v, tram: t, carT: t.carT }); } return out; };
  const info = () => ({ zones: CZ.length, lines: lines.length, km: +(lines.reduce((a, p) => a + lenOf(p), 0) / 1000).toFixed(1), trams: trams.length, moving: trams.filter(t => t.v > 0.5).length, stops: L2.reduce((a, ls) => a + ls[0].stops.length, 0), first: trams[0] ? { x: Math.round(trams[0].A.s.position.x), z: Math.round(trams[0].A.s.position.z) } : null });
  update(0.01, false);
  return { group: g, update, movers, info, trams, lines, dispose() { o.parent.remove(g); own.forEach(x => x.dispose && x.dispose()); } };
}
