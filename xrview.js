// xrview.js — 🥽 xr-view (опит, 29.11): градът като макет пред играча в Quest 3 (WebXR). Само гледане + мерене на кадрите.
// Включва се с флага 'xr-view' (Лаб) или с ?xr=1 (на очилата: tools/xrserve.py → https://<компютъра>:8813/?xr=1&pc=1).
// Как работи: светът НЕ се мащабира — камерата на очилата е в „rig“, увеличен S пъти (играчът е великан над града).
// Логиката на играта (LOD, отрязването, небето) вижда `camera` на мястото на главата в координатите на града.
// Управление: лява палка — местене на града; дясна палка — ↔ въртене, ↕ мащаб; спусъците — масата нагоре/надолу;
// A — сенките (замразени/живи); B — таблото с кадрите; X — скорост на играта; Y — изход.
// ?xrsave=1 — зарежда записа от сървъра (/__xr/save.json) в слот 1 и влиза в града (новият origin на очилата няма записи).
import * as THREE from 'three';
import { feature } from './lab/feature.js';
import { createXrBreak } from './xrbreak.js';   // 🛑 vr-break (30.11): почивка във VR — 30 мин табло, 60 мин запис и изход

const Q = new URLSearchParams(location.search);
export const XR_ON = feature('xr-view') || Q.get('xr') === '1';

if (XR_ON && Q.get('xrsave')) {   // ?xrsave=ny | plovdiv (1 = ny)   // еднократно: записът от сървъра → слот 1 → презареждане без параметъра
  try {
    const r = await fetch('/__xr/save.json?f=' + encodeURIComponent(Q.get('xrsave')), { cache: 'no-store' });
    if (r.ok) { localStorage.setItem('stroi-save-v1', await r.text()); localStorage.setItem('stroi-slot', '1'); sessionStorage.setItem('stroiEnter', '1'); }
  } catch (e) { console.warn('xrsave', e); }
  Q.delete('xrsave'); location.replace(location.pathname + '?' + Q.toString()); await new Promise(() => { });
}
// при всяко презареждане с ?xr=1 — направо в града (иначе играта отваря картата, градът не се рисува и бутонът остава „Зарежда“)
if (XR_ON && !Q.get('xrsave')) try { if (localStorage.getItem('stroi-save-v1')) sessionStorage.setItem('stroiEnter', '1'); } catch { }

if (XR_ON && Q.get('iwer') === '1') {   // тест на компютъра: емулатор на Quest 3 (tools/xr/iwer.module.min.js)
  try { const { XRDevice, metaQuest3 } = await import('./tools/xr/iwer.module.min.js'); const d = new XRDevice(metaQuest3); d.installRuntime({ forceInstall: true }); d.stereoEnabled = true; window.XRDEV = d; } catch (e) { console.warn('iwer', e); }
}
const log = (kind, data) => { try { fetch('/__xr/log', { method: 'POST', body: JSON.stringify({ t: Date.now(), kind, ...data }) }).catch(() => { }); } catch (e) { } };
if (XR_ON) {
  addEventListener('error', e => log('err', { msg: String(e.message), at: (e.filename || '').split('/').pop() + ':' + e.lineno }));
  addEventListener('unhandledrejection', e => log('err', { msg: String(e.reason && e.reason.message || e.reason) }));
}

export function createXrView({ renderer, scene, camera, controls, sun, postFx, setSpeed, getSpeed, showMap }) {
  if (!XR_ON || !navigator.xr) { if (XR_ON) log('info', { msg: 'няма navigator.xr', ua: navigator.userAgent }); return null; }
  const xr = renderer.xr;
  const rig = new THREE.Group(); rig.name = 'xrRig'; rig.matrixAutoUpdate = false;
  const xrCam = new THREE.PerspectiveCamera(90, 1, 0.03, +(Q.get('xrfar') || 3) + 40); rig.add(xrCam);   // дълбочината на очите (небето е без проверка на дълбочината)
  const st = { on: false, mode: 'vr', C: new THREE.Vector3(), yaw: 0, S: 500, h: 0.8, dist: 0.75, shadows: false, hud: true, sess: null,
    fr: 0, frT: 0, fps: 0, ms: [], lastT: 0, worst: 0 };
  // ---- таблото (пред очите, долу): кадри, рисувания, триъгълници, мащаб
  const cv = document.createElement('canvas'); cv.width = 512; cv.height = 128; const cx = cv.getContext('2d');
  const tex = new THREE.CanvasTexture(cv); tex.colorSpace = THREE.SRGBColorSpace;
  const hud = new THREE.Mesh(new THREE.PlaneGeometry(0.32, 0.08), new THREE.MeshBasicMaterial({ map: tex, transparent: true, depthTest: false, depthWrite: false, toneMapped: false, fog: false }));
  hud.position.set(0, -0.17, -0.6); hud.rotation.x = -0.25; hud.renderOrder = 9999; xrCam.add(hud);
  const drawHud = () => { cx.clearRect(0, 0, 512, 128); cx.fillStyle = 'rgba(10,14,22,.78)'; cx.fillRect(0, 0, 512, 128);
    const i = st.ci || renderer.info.render, good = st.fps >= 68 ? '#6f6' : st.fps >= 45 ? '#fd5' : '#f66';
    cx.font = 'bold 44px system-ui'; cx.fillStyle = good; cx.fillText(`${st.fps.toFixed(0)} к/с`, 14, 52);
    cx.font = '26px system-ui'; cx.fillStyle = '#dde'; cx.fillText(`рисувания ${i.calls} · △ ${(i.triangles / 1e6).toFixed(2)} млн`, 200, 48);
    if (st.dioGen) { cx.fillStyle = '#fd5'; cx.fillText('⏳ строи макета…', 14, 104); tex.needsUpdate = true; return; }
    cx.fillText(`най-бавен ${st.worst.toFixed(0)} ms · 1:${Math.round(st.S)} · сенки ${st.shadows ? 'живи' : 'стоп'} · ×${spd()}`, 14, 104); tex.needsUpdate = true; };
  const spd = () => { try { return getSpeed ? getSpeed() : '?'; } catch (e) { return '?'; } };   // докато играта се зарежда, `speed` още не съществува
  const brk = createXrBreak({ renderer, rig, xrCam, setSpeed, getSpeed: spd, busy: () => !!st.dioGen });   // 🛑 vr-break
  // ---- великанът: реалната точка (0, h, -dist) пред играча = центърът C на града
  const SPH = new THREE.Sphere(), M = new THREE.Matrix4(), Rq = new THREE.Quaternion(), UP = new THREE.Vector3(0, 1, 0), T = new THREE.Vector3(), Sv = new THREE.Vector3();
  const updRig = () => { Rq.setFromAxisAngle(UP, st.yaw); T.set(0, st.h, -st.dist).applyQuaternion(Rq).multiplyScalar(st.S); Sv.setScalar(st.S);
    M.compose(T.subVectors(st.C, T), Rq, Sv); rig.matrix.copy(M); rig.matrixWorld.copy(M); rig.matrixWorldNeedsUpdate = false; for (const c of rig.children) c.updateMatrixWorld(true); };
  // ---- макетът: плоча под града, рамка около изрязания квадрат, маса и под (VR). Отделна сцена в метри — без изрязването и без денонощието
  const props = new THREE.Scene(), pg = new THREE.Group(); pg.matrixAutoUpdate = false; props.add(pg);
  props.add(new THREE.HemisphereLight(0xf2f4ff, 0x40362c, 1.6)); { const dl = new THREE.DirectionalLight(0xffffff, 1.4); dl.position.set(0.6, 3, 1.2); props.add(dl); }
  const L = 1.2, box = (w, h, d, col, x, y, z, rough = 0.8) => { const m = new THREE.Mesh(new THREE.BoxGeometry(w, h, d), new THREE.MeshStandardMaterial({ color: col, roughness: rough, metalness: 0 })); m.position.set(x, y, z); return m; };
  const model = new THREE.Group(), table = new THREE.Group(); pg.add(model, table);
  { const fw = 0.035, fh = 0.045, top = 0.012, wood = 0x4a2f1f, y = top - fh / 2;   // рамката (горният ръб ~1 см над земята на града) и плочата под нея
    model.add(box(L + 2 * fw, fh, fw, wood, 0, y, -(L / 2 + fw / 2)), box(L + 2 * fw, fh, fw, wood, 0, y, L / 2 + fw / 2), box(fw, fh, L, wood, -(L / 2 + fw / 2), y, 0), box(fw, fh, L, wood, L / 2 + fw / 2, y, 0));
    model.add(box(L, 0.03, L, 0x2b2b2b, 0, -0.016, 0)); }
  { const tw = 1.7, tt = 0.04, leg = 0.06;   // масата: плот под макета, 4 крака до пода
    table.add(box(tw, tt, tw, 0x6b4a32, 0, -fhOff() - tt / 2, 0, 0.6));
    for (const [sx, sz] of [[-1, -1], [1, -1], [-1, 1], [1, 1]]) table.add(box(leg, 1, leg, 0x3d2a1c, sx * (tw / 2 - 0.08), 0, sz * (tw / 2 - 0.08)));
    const fl = new THREE.Mesh(new THREE.PlaneGeometry(10, 10), new THREE.MeshStandardMaterial({ color: 0x2a2e36, roughness: 1 })); fl.rotation.x = -Math.PI / 2; fl.name = 'floor'; table.add(fl);
    const grid = new THREE.GridHelper(10, 20, 0x3c4350, 0x343a45); grid.name = 'grid'; grid.position.y = 0.002; table.add(grid); }
  function fhOff() { return 0.035; }   // плотът на масата — малко под плочата
  const ROOM = new THREE.Color(0x1d2129);
  const updProps = () => {   // макетът е в реалното пространство: центърът — (0, h, -dist); масата и подът — от реалния под нагоре
    pg.matrix.copy(rig.matrix); pg.matrixWorld.copy(pg.matrix);   // pg = rig (метри → света на града)
    model.position.set(0, st.h, -st.dist);
    table.visible = st.mode !== 'mr'; table.children[0].position.set(0, st.h - fhOff() - 0.02, -st.dist); 
    for (let i = 0; i < 4; i++) { const lg = table.children[1 + i], [sx, sz] = [[-1, -1], [1, -1], [-1, 1], [1, 1]][i], r = new THREE.Vector3(sx * (1.7 / 2 - 0.08), 0, sz * (1.7 / 2 - 0.08)); lg.scale.y = Math.max(0.05, st.h - fhOff() - 0.04); lg.position.set(r.x, lg.scale.y / 2, r.z - st.dist); }
    pg.updateMatrixWorld(true); };
  // ---- изрязването: само квадрат около центъра (макетът на масата) — и в VR, и в MR
  const clip = [new THREE.Plane(), new THREE.Plane(), new THREE.Plane(), new THREE.Plane()]; const updClip = () => { const c = st.C, clipR = 0.6 * st.S;   /* половината маса ≈ 60 см */ clip[0].set(new THREE.Vector3(1, 0, 0), -(c.x - clipR)); clip[1].set(new THREE.Vector3(-1, 0, 0), c.x + clipR); clip[2].set(new THREE.Vector3(0, 0, 1), -(c.z - clipR)); clip[3].set(new THREE.Vector3(0, 0, -1), c.z + clipR); };
  // ---- кадрите на страницата: по време на сесията window.requestAnimationFrame не върви → опашка, обслужвана от кадъра на очилата
  // Quest спира window.requestAnimationFrame по време на сесията: кадърът на играта, заявен ПРЕДИ влизането, остава заседнал там завинаги.
  // Затова заявките се прихващат още отсега (pend: id → cb), а при влизане чакащите се местят към кадъра на очилата.
  const rafOrig = window.requestAnimationFrame.bind(window), cafOrig = window.cancelAnimationFrame.bind(window); let rq = new Map(), rid = 1e9; const pend = new Map();
  const rafXr = cb => { const id = ++rid; rq.set(id, cb); return id; }, cafXr = id => { if (!rq.delete(id)) cafOrig(id); };
  const rafWin = cb => { const id = rafOrig(t => { pend.delete(id); cb(t); }); pend.set(id, cb); return id; }, cafWin = id => { pend.delete(id); cafOrig(id); };
  if (!window.XRDEV) { window.requestAnimationFrame = rafWin; window.cancelAnimationFrame = cafWin; }
  // ---- подмени: рендерът, postFx, контролите, разделителната способност
  const render0 = renderer.render.bind(renderer), setPR0 = renderer.setPixelRatio.bind(renderer), upd0 = controls.update.bind(controls);
  const saved = {};
  // three r160 setProjectionFromUnion смесва метри (near/far на очите) с единиците на града (разстоянието между очите × S) → грешна пирамида
  // за отрязването и градът изчезва. След обновяването: общата камера = средата между очите + широка пирамида в метри (изгледът е в метри).
  const updCam0 = xr.updateCamera.bind(xr), MID = new THREE.Vector3(), PW = new THREE.Matrix4().makePerspective(-0.03 * 1.6, 0.03 * 1.6, 0.03 * 1.5, -0.03 * 1.6, 0.03, +(Q.get('xrfar') || 3));   // далечината в метри: зад масата — не се рисува
  xr.updateCamera = cam => { updCam0(cam); if (!st.on) return; const xc = xr.getCamera(), cs = xc.cameras; if (cs.length < 1) return;
    xc.matrixWorld.copy(cs[0].matrixWorld); if (cs.length > 1) { MID.setFromMatrixPosition(cs[0].matrixWorld).lerp(T.setFromMatrixPosition(cs[1].matrixWorld), 0.5); xc.matrixWorld.setPosition(MID); }
    xc.matrixWorldInverse.copy(xc.matrixWorld).invert(); xc.projectionMatrix.copy(PW); xc.projectionMatrixInverse.copy(PW).invert(); };
  // спрайтовете (надписите: „ГАРАЖ“, имената…) играта ги пресъздава често — затова не по списък, а направо: докато се рисува за очилата, нито един спрайт не е „в кадъра“
  const isp0 = THREE.Frustum.prototype.intersectsSprite; let noSpr = false;
  THREE.Frustum.prototype.intersectsSprite = function (sp) { return noSpr ? false : isp0.call(this, sp); };
  // ---- 🏙️ макетът: при влизане градът се „отпечатва“ веднъж — всичко видимо се слива по материал (няколкостотин рисувания вместо ~5 000),
  //      на порции по ~10 ms на кадър; после във VR се рисува само макетът (играта продължава, но не се рисува). Масата се нагласява по целия град.
  const dioG = new THREE.Group(); dioG.name = 'xr-dio'; dioG.visible = false; const dioMats = new Map();
  function dioClear() { for (const m of dioG.children) m.geometry.dispose(); dioG.clear(); for (const m of dioMats.values()) m.dispose(); dioMats.clear(); st.dioOK = false; st.dioGen = null; if (dioG.parent) dioG.parent.remove(dioG); }
  // ⚡ евтините материали за макета: Lambert (светлина по върхове) вместо PBR — Quest се задъхва от пикселите (по-близо = по-бавно), не от играта; ?xrpbr=1 — оригиналните
  function dioMat(m, vc) { if (Q.get('xrpbr') === '1') { if (!vc || m.vertexColors) return m; const k = m.uuid + 'v'; let c = dioMats.get(k); if (!c) { c = m.clone(); c.vertexColors = true; dioMats.set(k, c); } return c; }
    const k = m.uuid + (vc ? 'v' : ''); let c = dioMats.get(k); if (c) return c;
    c = new THREE.MeshLambertMaterial({ color: m.color ? m.color.clone() : 0xffffff, map: m.map || null, vertexColors: vc, transparent: !!m.transparent, opacity: m.opacity == null ? 1 : m.opacity, alphaTest: m.alphaTest || 0, side: m.side, depthWrite: m.depthWrite,
      emissive: m.emissive ? m.emissive.clone() : 0x000000, emissiveMap: m.emissiveMap || null, emissiveIntensity: m.emissiveIntensity == null ? 1 : m.emissiveIntensity, polygonOffset: m.polygonOffset, polygonOffsetFactor: m.polygonOffsetFactor, polygonOffsetUnits: m.polygonOffsetUnits });
    if (m.isMeshStandardMaterial && m.metalness > 0.5) c.color.multiplyScalar(0.8);   // металът без отражения е твърде светъл
    dioMats.set(k, c); return c; }
  function* dioBuild() {
    const t0 = performance.now(), DET = Q.get('xrdetail') !== '1', CARS = Q.get('xrcars') !== '1', BUD = +(Q.get('xrtris') || 1500000);
    const skip = new Set(saved.hidden || []); const parts = []; const stack = scene.children.slice(); let n = 0; const IM = new THREE.Matrix4(), SP = new THREE.Sphere();
    while (stack.length) { const o = stack.pop(); if (++n % 300 === 0) yield;
      if (!o.visible || skip.has(o) || o === dioG || o === rig || o.isLight || o.isCamera) continue;
      if (CARS && (o.userData.traffic || o.userData.isCar || o.name === 'carLights')) continue;
      if (o.isSprite || o.isPoints || o.isLine || o.name === 'mtn-backdrop') continue;
      for (const c of o.children) stack.push(c);
      if (!o.isMesh || o.isSkinnedMesh || !o.geometry || !o.geometry.attributes.position || !o.layers.test(camera.layers)) continue;
      const mats = Array.isArray(o.material) ? o.material : [o.material];
      if (mats.some(m => !m || m.isShaderMaterial || m.blending === THREE.AdditiveBlending || (m.map && m.map.isCanvasTexture && o.geometry.type === 'PlaneGeometry'))) continue;   // ефектите и табелите
      const g = o.geometry; if (!g.boundingSphere) g.computeBoundingSphere(); if (!g.attributes.normal) continue;
      const total = g.index ? g.index.count : g.attributes.position.count, nt = total / 3, gr = g.boundingSphere.radius * o.matrixWorld.getMaxScaleOnAxis();
      if (DET) { if (o.isInstancedMesh) { if (o.name === 'catenary' || (o.parent && o.parent.name === 'seaside' && nt * o.count > 2000) || (gr < 15 && nt > 400) || (gr < 3 && nt * o.count > 50000)) continue; }
        else if (gr < 3.5 && nt > 300) continue; }   // дребните подробни модели (бусове, пейки, палми…) — в 1:500 са милиметри
      const grs = Array.isArray(o.material) ? (g.groups.length ? g.groups : [{ start: 0, count: total, materialIndex: 0 }]) : [{ start: 0, count: total, materialIndex: -1 }];
      const N = o.isInstancedMesh ? o.count : 1;
      for (let i = 0; i < N; i++) { const Mx = new THREE.Matrix4(); if (o.isInstancedMesh) { o.getMatrixAt(i, IM); Mx.multiplyMatrices(o.matrixWorld, IM); } else Mx.copy(o.matrixWorld);
        SP.copy(g.boundingSphere).applyMatrix4(Mx); const col = o.isInstancedMesh && o.instanceColor ? new THREE.Color().fromArray(o.instanceColor.array, i * 3) : null;
        for (const gp of grs) { const mat = gp.materialIndex < 0 ? o.material : mats[gp.materialIndex]; if (!mat || mat.visible === false) continue; const s = gp.start, c = Math.min(gp.count, total - s); if (c < 3) continue;
          parts.push({ g, Mx, mat, s, c, r: SP.radius, x: SP.center.x, z: SP.center.z, col }); } }
    }
    yield;
    // масата — по целия град (без огромните земя/море)
    let x0 = 0, x1 = 0, z0 = 0, z1 = 0; { const xs = [], zs = []; for (const p of parts) if (p.r > 4 && p.r < 60 && Math.abs(p.x) < 50000 && Math.abs(p.z) < 50000) { xs.push(p.x); zs.push(p.z); }   // без скритите „далеч“ (±1e9) и без земята
      if (xs.length > 10) { xs.sort((a, b) => a - b); zs.sort((a, b) => a - b); const q = (A, f) => A[Math.floor((A.length - 1) * f)]; x0 = q(xs, 0.03); x1 = q(xs, 0.97); z0 = q(zs, 0.03); z1 = q(zs, 0.97); const pad = 0.08 * Math.max(x1 - x0, z1 - z0); x0 -= pad; x1 += pad; z0 -= pad; z1 += pad; } }
    // бюджет триъгълници: първо големите (сгради, земя), дребното — докъдето стигне
    parts.sort((a, b) => b.r - a.r); let tris = 0, k = 0; for (; k < parts.length; k++) { tris += parts[k].c / 3; if (tris > BUD) break; } const dropped = parts.length - k; parts.length = k;
    const keys = new Map();
    for (const p of parts) { const uv = !!p.g.attributes.uv, vc = !!(p.mat.vertexColors && p.g.attributes.color), ic = !!p.col && !vc; const key = p.mat.uuid + (uv ? 'u' : '') + (vc ? 'v' : '') + (ic ? 'c' : '');
      let e = keys.get(key); if (!e) keys.set(key, e = { mat: p.mat, uv, vc, ic, list: [], nv: 0, ni: 0 }); e.list.push(p); e.ni += p.c; }
    yield;
    const NM = new THREE.Matrix3(), V = new THREE.Vector3(); let map = new Int32Array(1024).fill(-1); let work = 0;
    for (const e of keys.values()) {
      const nvMax = e.ni; const pos = new Float32Array(nvMax * 3), nor = new Float32Array(nvMax * 3), uv = e.uv ? new Float32Array(nvMax * 2) : null, colA = (e.vc || e.ic) ? new Float32Array(nvMax * 3) : null, idx = new Uint32Array(e.ni);
      let nv = 0, ni = 0;
      for (const p of e.list) { const g = p.g, P = g.attributes.position, Nn = g.attributes.normal, U = g.attributes.uv, Cc = g.attributes.color, I = g.index;
        if (map.length < P.count) map = new Int32Array(P.count).fill(-1); NM.getNormalMatrix(p.Mx); const used = []; const plain = A => A && !A.isInterleavedBufferAttribute && !A.normalized && A.array instanceof Float32Array ? A.array : null, pa = plain(P), na = plain(Nn), ua = plain(U), ia = I ? I.array : null;
        for (let j = p.s; j < p.s + p.c; j++) { const vi = ia ? ia[j] : j; let m = map[vi];
          if (m < 0) { m = map[vi] = nv++; used.push(vi);
            if (pa) V.set(pa[vi * 3], pa[vi * 3 + 1], pa[vi * 3 + 2]); else V.set(P.getX(vi), P.getY(vi), P.getZ(vi)); V.applyMatrix4(p.Mx); pos[m * 3] = V.x; pos[m * 3 + 1] = V.y; pos[m * 3 + 2] = V.z;
            if (na) V.set(na[vi * 3], na[vi * 3 + 1], na[vi * 3 + 2]); else V.set(Nn.getX(vi), Nn.getY(vi), Nn.getZ(vi)); V.applyMatrix3(NM).normalize(); nor[m * 3] = V.x; nor[m * 3 + 1] = V.y; nor[m * 3 + 2] = V.z;
            if (uv) { if (ua) { uv[m * 2] = ua[vi * 2]; uv[m * 2 + 1] = ua[vi * 2 + 1]; } else { uv[m * 2] = U.getX(vi); uv[m * 2 + 1] = U.getY(vi); } }
            if (colA) { if (e.vc) { colA[m * 3] = Cc.getX(vi); colA[m * 3 + 1] = Cc.getY(vi); colA[m * 3 + 2] = Cc.getZ(vi); } else { colA[m * 3] = p.col.r; colA[m * 3 + 1] = p.col.g; colA[m * 3 + 2] = p.col.b; } } }
          idx[ni++] = m; }
        for (const vi of used) map[vi] = -1; work += p.c; if (work > 60000) { work = 0; yield; } }
      const geo = new THREE.BufferGeometry(); geo.setAttribute('position', new THREE.BufferAttribute(pos.slice(0, nv * 3), 3)); geo.setAttribute('normal', new THREE.BufferAttribute(nor.slice(0, nv * 3), 3));
      if (uv) geo.setAttribute('uv', new THREE.BufferAttribute(uv.slice(0, nv * 2), 2)); if (colA) geo.setAttribute('color', new THREE.BufferAttribute(colA.slice(0, nv * 3), 3));
      geo.setIndex(new THREE.BufferAttribute(idx.slice(0, ni), 1)); geo.computeBoundingSphere();
      const mat = dioMat(e.mat, e.vc || e.ic);
      const mesh = new THREE.Mesh(geo, mat); mesh.matrixAutoUpdate = false; mesh.receiveShadow = false; mesh.castShadow = false; mesh.renderOrder = 0; dioG.add(mesh); yield;
    }
    dioG.updateMatrixWorld(true); st.dioOK = true;
    if (x1 > x0 && !st.dioFit) { st.dioFit = true; st.C.set((x0 + x1) / 2, 0, (z0 + z1) / 2); st.S = THREE.MathUtils.clamp(Math.max(x1 - x0, z1 - z0) / 1.15, 20, 8000); }
    log('dio', { ms: Math.round(performance.now() - t0), meshes: dioG.children.length, tris: Math.round(tris), dropped, parts: parts.length, box: [x0, x1, z0, z1].map(Math.round), S: Math.round(st.S) });
  }
  renderer.render = (sc, cam) => {
    if (sc === scene && cam === camera && !st.on && !st.ready && renderer.info) { st.cityFr = (st.cityFr || 0) + 1; if (st.cityFr > 30) { st.ready = true; readyBtns(); log('ready', { how: 'city', sec: Math.round(performance.now() / 1000) }); } }   // градът се рисува вече 30 кадъра → готово за очилата
    if (!st.on || !xr.isPresenting || sc !== scene || cam !== camera) { if (st.on) st.other = (st.other || 0) + 1; return render0(sc, cam); }
    st.mine = (st.mine || 0) + 1; st.fr0 = (st.fr0 || 0) + 1;
    if (st.dioGen) { const t0 = performance.now(); try { while (performance.now() - t0 < 30) if (st.dioGen.next().done) { st.dioGen = null; break; } } catch (e) { st.dioGen = null; console.error(e); log('err', { msg: 'dio ' + e.message }); } }
    const useDio = st.dioOK && !window.__xrNoDio;
    updRig(); renderer.clippingPlanes = window.__xrClipOff ? [] : clip; if (!st.shadows) renderer.shadowMap.needsUpdate = st.shadowOnce ? (st.shadowOnce = false, true) : false;
    const spr = []; if (useDio) { dioG.visible = true; for (const o of scene.children) if (o.visible && o !== dioG && o !== rig && !o.isLight && o !== sun) { spr.push(o); o.visible = false; } }   // 🏙️ само макетът (и светлините)
    else {
    if (!st.sprT || performance.now() - st.sprT > 1000) { st.sprT = performance.now(); st.sprL = []; scene.traverse(o => { if (o === rig) return; const mp = o.isMesh && o.material && o.material.map; if (o.isSprite || o.isPoints || o.name === 'mtn-backdrop' || (mp && mp.isCanvasTexture && o.geometry && o.geometry.type === 'PlaneGeometry' && !o.isInstancedMesh)   /* само плоските табели — сградите също имат текстури от платно (texdata/memfix), не ги пипай */ || (o.isMesh && o.material && o.material.alphaMap && o.material.blending === THREE.AdditiveBlending)   /* + светлинните колони (височината им расте с разстоянието до камерата); точките (размерът им е спрямо разстоянието в метри → огромни) */) st.sprL.push(o); }); }   /* + табелите с текст (плоскости с рисувана текстура: „ГАРА“, имената на кварталите) */
    if (!st.outT || performance.now() - st.outT > 1000) { st.outT = performance.now(); st.outL = []; const R = 0.6 * st.S, x0 = st.C.x - R, x1 = st.C.x + R, z0 = st.C.z - R, z1 = st.C.z + R;
      const CARS = Q.get('xrcars') !== '1', DET = Q.get('xrdetail') !== '1'; scene.traverse(o => { if (CARS && (o.userData.traffic || o.userData.isCar || o.name === 'carLights')) { st.outL.push(o); return; }   /* колите (≈1000 рисувания; в 1:500 кола е 9 мм) — ?xrcars=1 ги връща */
        if (o === rig || !o.isMesh || !o.geometry) return; const g = o.geometry; if (!g.boundingSphere) { try { g.computeBoundingSphere(); } catch (e) { return; } } if (!g.boundingSphere) return;
        const nt = (g.index ? g.index.count : (g.attributes.position ? g.attributes.position.count : 0)) / 3;
        if (DET) { if (o.isInstancedMesh) { const ir = g.boundingSphere.radius * o.matrixWorld.getMaxScaleOnAxis(); if (o.name === 'catenary' || (o.parent && o.parent.name === 'seaside' && nt * o.count > 2000) || (ir < 15 && nt > 400) || (ir < 3 && nt * o.count > 50000)) { st.outL.push(o); return; } }   /* дребен декор на хиляди копия (брегът, жиците на релсите) */
          else { SPH.copy(g.boundingSphere).applyMatrix4(o.matrixWorld); if (SPH.radius < 3.5 && nt > 300) { st.outL.push(o); return; } } }   /* ⚡ дребните подробни модели (бусове, пейки…) — в 1:500 са милиметри, а са десетки хиляди триъгълници; ?xrdetail=1 ги връща */
        if (o.isInstancedMesh) return;
        SPH.copy(g.boundingSphere).applyMatrix4(o.matrixWorld); const c = SPH.center, r = SPH.radius; if (r > 4 * R) return;   // огромните (земя, море) — остават, изрязват се
        if (c.x + r < x0 || c.x - r > x1 || c.z + r < z0 || c.z - r > z1) st.outL.push(o); }); st.outN = st.outL.length; }
    if (!window.__xrOutOn) for (const o of st.outL) if (o.visible) { spr.push(o); o.visible = false; }   // ⚡ само каквото е на масата: всичко извън квадрата — не се рисува (изрязването само скрива пикселите)
    if (!window.__xrSprites) for (const o of st.sprL) if (o.visible) { spr.push(o); o.visible = false; }   /* + планините на хоризонта (пръстен около главата) */   // надписите над града (спрайтове) — огромни пред очите на великана
    }
    const bg = scene.background; scene.background = st.mode === 'mr' ? null : ROOM; for (const o of saved.hidden) o.visible = false;   // MR: без небето — отзад е стаята (обектът на фона остава за денонощието)
    const fg = scene.fog, fn = fg && fg.near, ff = fg && fg.far; if (fg && fg.isFog) { fg.near = 1e7; fg.far = 2e7; }   // мъглата е в единиците на града — над макета би покрила всичко
    const r0 = performance.now(); noSpr = !window.__xrSprites; try { render0(scene, xrCam); } finally { noSpr = false; } st.calls = renderer.info.render.calls; st.tris = renderer.info.render.triangles; st.ci = { calls: st.calls, tris: st.tris };
    { updProps(); const ac = renderer.autoClear, cp = renderer.clippingPlanes; renderer.autoClear = false; renderer.clippingPlanes = []; render0(props, xrCam); renderer.autoClear = ac; renderer.clippingPlanes = cp; }
    brk.render(render0, xrCam);   // 🛑 vr-break: таблото над макета
    st.rMs = (st.rMs || 0) + performance.now() - r0; st.rN = (st.rN || 0) + 1;
    if (window.__xrShot) { const f = window.__xrShot; window.__xrShot = null; f(eyeShot()); }   // тестът (емулатор): лявото око — в отделен буфер
    if (fg && fg.isFog) { fg.near = fn; fg.far = ff; }
    for (const o of spr) o.visible = true;
    dioG.visible = false;
    scene.background = bg; for (const o of saved.hidden) o.visible = true;
    const xc = xr.getCamera(); xc.matrixWorld.decompose(camera.position, camera.quaternion, Sv);   // главата → `camera` (за LOD, небето, отрязването)
    if (!window.__xrNear) { T.subVectors(camera.position, st.C); const d = T.length(); if (d < 450) camera.position.copy(st.C).addScaledVector(d > 1 ? T.divideScalar(d) : UP, 450); }   // за играта главата е поне на 450 м: винаги „отдалеч“ — без хората, дърветата, сенките (Quest: 9 700 → ~100 рисувания)
    controls.target.copy(st.C); camera.updateMatrixWorld(true);
  };
  function eyeShot(W = 640, H = 640) {   // само за тестовете: гледката на лявото око → JPEG (data URL)
    const e = xr.getCamera().cameras[0]; if (!e) return null; const c = new THREE.PerspectiveCamera(); c.matrixAutoUpdate = false; c.matrix.copy(e.matrixWorld); c.matrixWorld.copy(e.matrixWorld); c.matrixWorldInverse.copy(e.matrixWorld).invert(); c.projectionMatrix.copy(e.projectionMatrix); c.projectionMatrixInverse.copy(e.projectionMatrix).invert();
    const rt = new THREE.WebGLRenderTarget(W, H, { colorSpace: THREE.SRGBColorSpace }), px = new Uint8Array(W * H * 4), was = xr.enabled, oldRT = renderer.getRenderTarget();
    xr.enabled = false; c.updateMatrixWorld = () => { }; renderer.setRenderTarget(rt); noSpr = true; render0(scene, c); noSpr = false; { const ac = renderer.autoClear, cp = renderer.clippingPlanes; renderer.autoClear = false; renderer.clippingPlanes = []; render0(props, c); renderer.autoClear = ac; renderer.clippingPlanes = cp; } brk.render(render0, c); renderer.readRenderTargetPixels(rt, 0, 0, W, H, px); renderer.setRenderTarget(oldRT); xr.enabled = was; rt.dispose();
    const cv2 = document.createElement('canvas'); cv2.width = W; cv2.height = H; const g = cv2.getContext('2d'), im = g.createImageData(W, H);
    for (let y = 0; y < H; y++) im.data.set(px.subarray((H - 1 - y) * W * 4, (H - y) * W * 4), y * W * 4); g.putImageData(im, 0, 0); return cv2.toDataURL('image/jpeg', 0.85); }
  if (postFx && postFx.render) { const pr0 = postFx.render.bind(postFx); postFx.render = (...a) => st.on && xr.isPresenting ? renderer.render(scene, camera) : pr0(...a); }
  renderer.setPixelRatio = v => { if (!xr.isPresenting) setPR0(v); };
  controls.update = (...a) => st.on ? false : upd0(...a);
  // ---- палките и бутоните
  const prevBtn = {};
  const input = dt => {
    for (const src of (st.sess && st.sess.inputSources) || []) { const g = src.gamepad; if (!g) continue; const hand = src.handedness, ax = g.axes, bx = ax[2] || 0, by = ax[3] || 0, dz = v => Math.abs(v) < 0.15 ? 0 : v;
      if (hand === 'left') { const k = st.S * 0.9 * dt; T.set(dz(bx), 0, dz(by)).applyQuaternion(Rq.setFromAxisAngle(UP, st.yaw)); st.C.addScaledVector(T, k); }
      if (hand === 'right') { st.yaw -= dz(bx) * 1.6 * dt; st.S = THREE.MathUtils.clamp(st.S * Math.exp(dz(by) * 1.3 * dt), 20, 8000); }
      const trig = g.buttons[0] && g.buttons[0].value || 0; if (trig > 0.1) st.h = THREE.MathUtils.clamp(st.h + (hand === 'right' ? 1 : -1) * trig * 0.4 * dt, 0.2, 1.8);
      const pressed = i => { const k = hand + i, v = !!(g.buttons[i] && g.buttons[i].pressed), was = prevBtn[k]; prevBtn[k] = v; return v && !was; };
      if (hand === 'right' && pressed(4)) { st.shadows = !st.shadows; st.shadowOnce = true; }   // A
      if (hand === 'right' && pressed(5)) { st.hud = !st.hud; hud.visible = st.hud; }   // B
      if (hand === 'left' && pressed(4) && setSpeed && spd() !== '?') { const s = [1, 2, 4], i = s.indexOf(spd()); try { setSpeed(s[(i + 1) % s.length]); } catch (e) { } }   // X
      if (hand === 'left' && pressed(5)) st.sess.end();   // Y
    }
    updClip();
  };
  const perfNow = () => { try { const p = window.__perf && window.__perf.stats(); return p && Object.fromEntries(Object.entries(p).map(([k, v]) => [k, +(+v).toFixed(1)])); } catch (e) { return null; } };
  // ---- кадърът на очилата
  const loop = (time) => { const t = time || performance.now(); if (t === st.lastT) return;
    const dt = st.lastT ? Math.min(0.1, (t - st.lastT) / 1000) : 1 / 72, ms = st.lastT ? t - st.lastT : 0; st.lastT = t;
    st.fr++; st.frT += dt; if (ms > st.worst) st.worst = ms; st.ms.push(ms);
    if (st.frT >= 1) { st.fps = st.fr / st.frT; if (st.hud) drawHud(); st.fr = 0; st.frT = 0; }
    if (!st.logT) st.logT = t; if (t - st.logT >= 3000 && st.ms.length) { st.logT = t; const a = st.ms.slice().sort((p, q) => p - q), i = st.ci || renderer.info.render; log('fps', { mode: st.mode, fps: +(1000 / (a.reduce((p, q) => p + q, 0) / a.length)).toFixed(1), p95: +a[Math.floor(a.length * 0.95)].toFixed(1), max: +a[a.length - 1].toFixed(1), calls: i.calls, tris: i.triangles, S: Math.round(st.S), shadows: st.shadows, high: camera.position.distanceTo(st.C) > 230, out: st.outN, map: !!(document.getElementById('mapScreen') && !document.getElementById('mapScreen').classList.contains('hidden')), ov: window.__overlay3d || 0, mem: renderer.info.memory, perf: perfNow(), xrRender: st.rN ? +(st.rMs / st.rN).toFixed(1) : null }); st.ms = []; st.worst = 0; st.rMs = 0; st.rN = 0; }
    if (!brk.update()) input(dt);   // 🛑 vr-break: докато таблото е отворено — играта на пауза, палките не местят макета
    const q = rq; rq = new Map(); for (const cb of q.values()) try { cb(t); } catch (e) { console.error(e); log('err', { msg: String(e && e.message || e) }); }
  };
  async function start(mode) {
    if (st.sess) return;
    const type = mode === 'mr' ? 'immersive-ar' : 'immersive-vr';
    let sess; try { sess = await navigator.xr.requestSession(type, { optionalFeatures: ['local-floor'] }); } catch (e) { log('err', { msg: 'requestSession ' + type + ': ' + e.message }); alertBox('Не тръгна: ' + e.message); return; }
    try { const ms = document.getElementById('mapScreen'); if (ms && !ms.classList.contains('hidden') && showMap) showMap(false); } catch (e) { log('err', { msg: 'showMap ' + e.message }); }
    st.sess = sess; st.mode = mode; st.C.copy(controls.target); st.C.y = 0; st.yaw = 0; st.lastT = 0; st.shadowOnce = true;
    saved.clip = renderer.clippingPlanes; saved.near = camera.near; saved.far = camera.far; saved.fov = camera.fov; saved.aspect = camera.aspect; saved.pos = camera.position.clone(); saved.q = camera.quaternion.clone(); saved.hidden = [];
    if (mode === 'mr') renderer.setClearColor(0x000000, 0); scene.traverse(o => { if (o.renderOrder < 0 && o.material && o.material.depthTest === false) saved.hidden.push(o); });   // небето/звездите — скриват се само за рисуването (render): в MR отзад е стаята, във VR — тъмна стая с маса
    renderer.clippingPlanes = clip; camera.fov = 100; camera.aspect = 1; camera.updateProjectionMatrix();
    scene.add(rig);
    if (Q.get('xrdio') !== '0') { dioClear(); scene.add(dioG); st.dioFit = false; st.dioGen = dioBuild(); }   // 🏙️ макетът се строи на порции в първите кадри
    xr.enabled = true; xr.setReferenceSpaceType('local-floor'); xr.setFramebufferScaleFactor(+(Q.get('xrscale') || 0.8)); if (xr.setFoveation) xr.setFoveation(1);
    const emu = !!window.XRDEV; if (!emu) { window.requestAnimationFrame = rafXr; window.cancelAnimationFrame = cafXr; for (const [id, cb] of pend) { cafOrig(id); rq.set(++rid, cb); } pend.clear(); } st.on = true;   // емулаторът (iwer) сам ползва window.requestAnimationFrame — там кадърът на играта си върви отделно
    await xr.setSession(sess); renderer.setAnimationLoop(loop);
    log('start', { mode, S: st.S, C: st.C.toArray().map(Math.round), gl: renderer.capabilities.isWebGL2, fbScale: +(Q.get('xrscale') || 0.8) });
    sess.addEventListener('end', () => {
      renderer.setAnimationLoop(null); st.on = false; st.sess = null; xr.enabled = false; scene.remove(rig); dioClear();
      const emu2 = !!window.XRDEV; window.requestAnimationFrame = emu2 ? rafOrig : rafWin; window.cancelAnimationFrame = emu2 ? cafOrig : cafWin; const q = rq; rq = new Map(); for (const cb of q.values()) window.requestAnimationFrame(cb);
      renderer.clippingPlanes = saved.clip || []; renderer.setClearColor(0x000000, 1);
      camera.fov = saved.fov; camera.near = saved.near; camera.far = saved.far; camera.aspect = innerWidth / innerHeight; camera.updateProjectionMatrix(); camera.position.copy(saved.pos); camera.quaternion.copy(saved.q);
      renderer.setSize(innerWidth, innerHeight); log('end', {});
    });
  }
  function alertBox(msg) { const d = document.createElement('div'); d.textContent = msg; d.style.cssText = 'position:fixed;left:50%;top:20px;transform:translateX(-50%);z-index:99999;background:#3a1418;color:#fff;padding:10px 16px;border-radius:10px;font:15px system-ui'; document.body.appendChild(d); setTimeout(() => d.remove(), 6000); }
  // ---- бутоните на страницата
  const bar = document.createElement('div'); bar.id = 'xrBar'; bar.style.cssText = 'position:fixed;left:50%;bottom:18px;transform:translateX(-50%);z-index:9000;display:flex;gap:10px';
  { const iv = setInterval(() => { if (st.ready || st.on) { clearInterval(iv); return; } try { const ms = document.getElementById('mapScreen'); if (ms && !ms.classList.contains('hidden') && showMap) { showMap(false); log('info', { msg: 'map closed' }); } } catch (e) { } }, 2000); }   // картата на света отворена → градът не се строи; затваряме я сами (рано хвърля — просто опитваме пак)
  setTimeout(() => { if (!st.ready) { st.ready = true; readyBtns(); log('ready', { how: 'timeout', map: !!(document.getElementById('mapScreen') && !document.getElementById('mapScreen').classList.contains('hidden')), cityFr: st.cityFr || 0 }); } }, 40000);   // резервно: след 40 s бутоните се отключват каквото и да е
  const btns = []; function readyBtns() { for (const [b, txt] of btns) { b.disabled = false; b.style.opacity = '1'; b.textContent = txt; } }
  const mk = (txt, mode) => { const b = document.createElement('button'); btns.push([b, txt]); b.textContent = st.ready ? txt : '⏳ Зарежда града…'; b.disabled = !st.ready; if (!st.ready) b.style.opacity = '.55'; b.style.cssText = 'font:700 18px system-ui;padding:12px 20px;border-radius:12px;border:0;background:#2f6fe0;color:#fff;cursor:pointer;box-shadow:0 4px 16px rgba(0,0,0,.4)'; b.onclick = () => { if (st.ready && !st.sess) start(mode); }; bar.appendChild(b); return b; };
  Promise.all([navigator.xr.isSessionSupported('immersive-vr').catch(() => false), navigator.xr.isSessionSupported('immersive-ar').catch(() => false)]).then(([vr, ar]) => {
    log('info', { vr, ar, ua: navigator.userAgent });
    if (vr) mk('🥽 VR — градът като макет', 'vr'); if (ar) mk('🪑 MR — градът на масата', 'mr');
    if (vr || ar) document.body.appendChild(bar);
  });
  window.__xr = { st, start, rig, scene, camera, renderer }; window.__xrEyeCam = () => { const e = xr.getCamera().cameras[0]; const c = new THREE.PerspectiveCamera(); c.matrixWorld.copy(e.matrixWorld); c.matrixWorldInverse.copy(e.matrixWorld).invert(); c.projectionMatrix.copy(e.projectionMatrix); c.projectionMatrixInverse.copy(e.projectionMatrix).invert(); return c; }; window.__xrcam = () => { const x = xr.getCamera(); return { xr: x.matrixWorld.elements.slice(12, 15).map(Math.round), eyes: x.cameras.map(c => c.matrixWorld.elements.slice(12, 15).map(Math.round)), eyeScale: x.cameras.map(c => +c.matrixWorld.elements[0].toFixed(2)), user: xrCam.matrixWorld.elements.slice(12, 15).map(Math.round), par: xrCam.parent && xrCam.parent.name, rigPar: rig.parent && rig.parent.type, mine: st.mine, other: st.other, pres: xr.isPresenting, local: xrCam.position.toArray().map(v => +v.toFixed(2)) }; };
  return { st, start };
}
