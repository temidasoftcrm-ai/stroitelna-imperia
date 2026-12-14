// xmasconvoy.js — 🎄 скрита изненада „Коледният керван“ (feature 'xmas-convoy'; потребителят, 01.11: „на 25 декември, когато е Коледа,
// да пуснем коледните камиони по улиците — пак като изненада, само веднъж“). НАШ керван: червените камиони с „Весела Коледа!“,
// елха и снежинки (логата на модела от Meshy са покрити в Blender). На 25 декември (датата на компютъра), привечер/нощем (16–23 ч),
// веднъж в годината: 5 камиона един след друг минават по улиците на града (маршрут по пътищата), със светещи гирлянди по ремаркето
// (мигат на смени топло-бяло/червено/зелено), фарове и звънчета; накрая излизат от града и изчезват. Първия път — съобщение и постижение.
// deps: { scene, S(), hour() 0..24, night() 0..1, roadRoute(x0, z0, x1, z1) → [{x, z}], roadPoint() → {x, z}, center() → [x, z], Sound?, toast, pop, save }
import * as THREE from 'three';
import { GLTFLoader } from 'three/addons/loaders/GLTFLoader.js';
import { S3_ON, s3Convoy } from './sfx3.js';   // 🔊 sfx-batch3: звънчетата (цикъл отблизо) и клаксонът (на старта и на завой)
import { KAM2_ON, k2XmasUS, k2XmasLoad, k2XmasLit, k2Blink } from './kam2nashi.js';   // 🎄🇺🇸 nashi_kam2 (по подразбиране; ?nashi_kam2=0 — старият): американският влекач preria26 + коледното ремарке на koleden26_v2 (ВРЕМЕННО до koleden_us26)

const N = 5, LEN = 17, GAP = 9, SPEED = 9;   // камиони; м дължина; м между тях; м/с
let proto = null, loading = null; const LD = {};
// 🎄🇺🇸 koleden_us26_z (ТОП 14.12): истинският американски коледен ТИР, един модел по +Z, средата в 0, земя y = 0 — в истински метри (22,66 м, k = 1);
//   гирляндите са в модела (lampichki / lampichki_kabina) — без кодовите (иначе нощем двойни), мигат те; „Merry Christmas“ (_en_z) в чуждите градове
const usLoad2 = sc => { const w = new THREE.Group(); w.add(sc.clone(true)); k2XmasLit(w, 0); w.userData.blt = true; w.userData.len = 22.7; return w; };
// 🎄🇺🇸 nashi_kam2: влекачът и ремаркето — в истински метри (без мащаба към LEN; ~19 м), изправени, центрирани по дължината; гирляндите — userData.pts (ремаркето + кабината)
const usLoad = () => k2XmasUS().then(u => { if (!u) return null; const inner = new THREE.Group(), w = new THREE.Group(); inner.add(u.cab.clone(true), u.trl.clone(true)); w.add(inner); w.updateMatrixWorld(true);
  const b = new THREE.Box3().setFromObject(w), dz = (b.min.z + b.max.z) / 2; inner.position.z -= dz;
  w.traverse(o => { if (o.isMesh) { o.castShadow = true; if (o.material) { o.material = o.material.clone(); o.material.emissive = new THREE.Color(0xffffff); o.material.emissiveMap = o.material.map; o.material.emissiveIntensity = 0; } } });
  w.userData.pts = [...u.info.trlPts, ...u.info.cabPts].map(p => [p[0], p[1], p[2] - dz]); return proto = w; });
const load0 = en => KAM2_ON ? k2XmasLoad(true, en).then(sc => sc ? usLoad2(sc) : usLoad()) : load();   // резервата: preria26 + ремаркето (ако файлът липсва)
const loadP = en => (LD[+!!en] || (LD[+!!en] = load0(!!en))).then(p => (proto = p));
const load = () => loading || (loading = new Promise(res => new GLTFLoader().load('assets/heavy/xmas/xmas-truck.glb', g => {
  g.scene.updateMatrixWorld(true); const b = new THREE.Box3().setFromObject(g.scene), s = b.getSize(new THREE.Vector3()), k = LEN / Math.max(s.x, s.z);
  const w = new THREE.Group(), inner = g.scene; inner.scale.setScalar(k); inner.rotation.y = s.x > s.z ? Math.PI / 2 : 0;   /* +π/2: −x → +z (с −π/2 кабината гледаше назад) */   // моделът е по x (кабината към −x) → кабината към +z
  w.add(inner); w.updateMatrixWorld(true); const b2 = new THREE.Box3().setFromObject(w); inner.position.y -= b2.min.y; inner.position.x -= (b2.min.x + b2.max.x) / 2; inner.position.z -= (b2.min.z + b2.max.z) / 2;
  w.traverse(o => { if (o.isMesh) { o.castShadow = true; if (o.material) { o.material = o.material.clone(); o.material.emissive = new THREE.Color(0xffffff); o.material.emissiveMap = o.material.map; o.material.emissiveIntensity = 0; } } });
  proto = w; res(w); }, undefined, () => res(null))));

export function createXmasConvoy(deps) {
  let cur = null, chk = 5;
  const today = () => { const d = new Date(); return d.getMonth() === 11 && d.getDate() === 25; };
  const lights = (g, i) => {   // гирлянди: светещи точки по горния и долния ръб на ремаркето (InstancedMesh, 3 цвята на смени)
    if (proto.userData.blt) { const out = []; g.traverse(o => { if (o.userData.k2L === 'blink') out.push(o); }); return out; }   // 🎄🇺🇸 koleden_us26_z: вградените гирлянди
    const geo = new THREE.SphereGeometry(0.16, 6, 4), cols = [0xfff2c8, 0xff3030, 0x30ff60], out = [];
    cols.forEach((c, ci) => { const m = new THREE.MeshBasicMaterial({ color: c, transparent: true, opacity: 1, depthWrite: false, blending: THREE.AdditiveBlending });
      const pts = proto.userData.pts ? proto.userData.pts.slice() : []; if (!proto.userData.pts) for (const side of [-1, 1]) for (const y of [1.25, 4.15]) for (let z = -LEN / 2 + 0.6; z < LEN * 0.22; z += 0.9) pts.push([side * 1.32, y, z]);
      const mine = pts.filter((_, k) => k % 3 === ci), im = new THREE.InstancedMesh(geo, m, mine.length), dm = new THREE.Object3D();
      mine.forEach((p, k) => { dm.position.set(...p); dm.updateMatrix(); im.setMatrixAt(k, dm.matrix); }); im.frustumCulled = false; g.add(im); out.push(im); });
    return out;
  };
  function start(force = false) {
    if (cur || !proto) return false; const c = deps.center ? deps.center() : [0, 0], p0 = deps.roadPoint && deps.roadPoint(), p1 = deps.roadPoint && deps.roadPoint();
    if (!p0 || !p1) return false;
    const a = deps.roadRoute(p0.x, p0.z, c[0], c[1]) || [], b = deps.roadRoute(c[0], c[1], p1.x, p1.z) || [], route = [...a, ...b.slice(1)];
    if (route.length < 3) return false;
    const L = [0]; for (let i = 1; i < route.length; i++) L.push(L[i - 1] + Math.hypot(route[i].x - route[i - 1].x, route[i].z - route[i - 1].z));
    const trucks = []; for (let i = 0; i < N; i++) { const g = proto.clone(true); g.traverse(o => { if (o.isMesh) o.material = o.material.clone(); }); const lt = lights(g, i); deps.scene.add(g); trucks.push({ g, lt, s: -i * ((proto.userData.len || LEN) + GAP) }); }   /* koleden_us26_z — 22,7 м (+9 м) */
    cur = { route, L, trucks, t: 0 };
    const S = deps.S(); if (S && !S.xmas) { S.xmas = { year: new Date().getFullYear(), city: S.cityId }; deps.pop && deps.pop('xmas-convoy', '🎄 Коледният керван пристигна!', 'Пет светещи камиона обикалят града. Весела Коледа! Постижение: „Коледен керван“.'); deps.save && deps.save(); }
    else deps.toast && deps.toast('🎄 Коледният керван минава през града!', 'good');
    if (deps.Sound && deps.Sound.jingle) try { deps.Sound.jingle(); } catch (e) { }
    return true;
  }
  const at = (s, out) => { const { route, L } = cur; s = Math.max(0, Math.min(L[L.length - 1] - 0.01, s)); let i = 1; while (i < L.length - 1 && L[i] < s) i++; const a = route[i - 1], b = route[i], f = (s - L[i - 1]) / ((L[i] - L[i - 1]) || 1);
    out.x = a.x + (b.x - a.x) * f; out.z = a.z + (b.z - a.z) * f; out.yaw = Math.atan2(b.x - a.x, b.z - a.z); return out; };
  const P = {};
  function update(dt) {
    if (!cur) {
      if (dt <= 0) return; chk -= dt; if (chk > 0) return; chk = 20;
      const S = deps.S(); if (!S || !today()) return; const h = deps.hour(); if (h < 16 || h >= 23) return;
      if (S.xmas && S.xmas.year === new Date().getFullYear()) return;   // веднъж в годината
      loadP(deps.en && deps.en()).then(() => start()); return;
    }
    const c = cur, n = deps.night ? deps.night() : 1, tt = performance.now() / 1000, tot = c.L[c.L.length - 1]; c.t += dt;
    let alive = 0;
    for (const T of c.trucks) { T.s += SPEED * dt; const vis = T.s > 0 && T.s < tot; T.g.visible = vis; if (!vis) { if (T.s < tot) alive++; continue; } alive++;
      at(T.s, P); T.g.position.set(P.x, 0.05, P.z); T.g.rotation.y = P.yaw;
      T.lt.forEach((im, k) => { if (!im.isInstancedMesh) return k2Blink(im, (Math.floor(tt * 2.5) + k) % 2 === 0, n); im.material.opacity = (0.35 + 0.65 * n) * ((Math.floor(tt * 2.5) + k) % 3 === 0 ? 1 : 0.35); });
      T.g.traverse(o => { if (o.isMesh && o.material && o.material.emissiveMap && !o.userData.k2L) o.material.emissiveIntensity = 0.35 * n; }); }   /* фаровете/гирляндите на koleden_us26 — както в модела / мигат */
    if (S3_ON) s3Convoy(c, c.trucks.filter(T => T.g.visible).map(T => ({ x: T.g.position.x, z: T.g.position.z, yaw: T.g.rotation.y })), dt);   // 🔊 sfx-batch3
    if (!alive) stop();
  }
  function stop() { if (!cur) return; for (const T of cur.trucks) deps.scene.remove(T.g); cur = null; }
  return { update, stop, test: () => loadP(deps.en && deps.en()).then(() => { stop(); return start(true); }), get busy() { return !!cur; } };
}
