// sfx3.js — 🔊 sfx-batch3: записаните звуци на спешните сцени и изненадите (Pixabay, assets/sfx/CREDITS-pixabay.txt).
//   земетресението (opsquake.js / quake.js): кучето (quake-dog), хидравличният чук (quake-breaker), багерът и автокранът (quake-excavator),
//     генераторът на прожекторите (light-generator); пожарите (opsfire.js, firesim.js, incidents2.js): водната струя (fire-hose);
//   НЛО-то във Вегас (ufo.js — ufo-hum); коледният керван и шоуто (xmasconvoy.js / xmasshow.js — xmas-bells, xmas-horn);
//   наводнението (opsflood.js): моторите на спасителните лодки (boat-motor).
// Как: източникът вика s3Ping(канал, файл, x, y, z, опции) ВСЕКИ кадър, докато звучи (струята тече, багерът копае…). Каналът е един
// безшевен цикъл (Web Audio, буферът — кеширан по файл, декодира се веднъж); силата му — най-силният източник от последния кадър,
// по разстоянието до камерата (и стерео по дясната ѝ ос). Спрат ли пинговете (обектът изчезна, сцената се затвори, пауза) — заглъхва
// за ~0,3 s, а след 4 s тишина източникът се спира и разкача. s3Shot — еднократен звук (лай, клаксон), също по разстоянието.
// Каналите „o.*“ са на оперативните 3D карти (своя камера — opts.cam; през „Ефекти“); останалите — в града (Sound.cam3 от game.js;
// през „Град“; мълчат на картата и докато е отворена 3D карта — window.__overlay3d). 🔇 (Sound.muted) — всичко мълчи.
// Флагът: sfx-batch3 (Лабораторията; одобрен като другите звукови). ?sfx3=0 — изключва го за едно зареждане.
import * as THREE from 'three';
import { Sound } from './sound.js';
import { feature } from './lab/feature.js';

export const S3_ON = feature('sfx-batch3') && new URLSearchParams(location.search).get('sfx3') !== '0';
const DIR = 'assets/sfx/', bufs = {}, loading = {}, CH = {}, lastShot = {}, _r = new THREE.Vector3(), _c = new THREE.Vector3();
const clamp = v => v < 0 ? 0 : v > 1 ? 1 : v;
let raf = 0, prevT = 0;
export const s3Stats = { pings: {}, shots: {}, lv: {} };   // за проверка (__dbg / конзолата: import('./sfx3.js').then(m => m.s3Stats))
const get = n => { if (bufs[n]) return bufs[n]; const ctx = Sound.ctx; if (!loading[n] && ctx) { loading[n] = true; fetch(DIR + n + '.mp3').then(r => r.arrayBuffer()).then(a => ctx.decodeAudioData(a)).then(b => { bufs[n] = b; }).catch(() => { loading[n] = false; }); } return null; };
const mapOn = () => { const m = document.getElementById('mapScreen'); return !!m && !m.classList.contains('hidden'); };
const gate = ops => !Sound.ctx || Sound.muted || (!ops && ((window.__overlay3d || 0) > 0 || mapOn()));
// сила по разстоянието от камерата: 1 до near м, 0 от r м нагоре (floor — най-малко, напр. в оперативните карти); стерео по дясната ос
function att(x, y, z, o) {
  const cam = o.cam || (Sound.cam3 && Sound.cam3.camera); if (!cam) return [o.floor ?? 0.5, 0];
  const d = cam.position.distanceTo(_c.set(x, y, z)), near = o.near ?? 10, r = o.r ?? 150;
  const k = Math.max(o.floor || 0, clamp(1 - (d - near) / Math.max(1, r - near)) ** 1.6);
  _r.set(1, 0, 0).applyQuaternion(cam.quaternion); const pan = Math.max(-0.8, Math.min(0.8, ((x - cam.position.x) * _r.x + (z - cam.position.z) * _r.z) / (d + 8)));
  return [k, pan];
}
// ⟳ канал (цикъл): opts { vol, r, near, floor, cam, rate }
export function s3Ping(ch, file, x, y, z, o = {}) {
  if (!S3_ON || gate(ch.startsWith('o.'))) return;
  const [k, pan] = att(x, y, z, o), v = (o.vol ?? 0.2) * k; s3Stats.pings[ch] = (s3Stats.pings[ch] || 0) + 1;
  let c = CH[ch]; if (!c) c = CH[ch] = { file, acc: 0, prev: 0, pan: 0, node: null, quiet: 0, rate: o.rate || 1 };
  if (v >= c.acc) { c.acc = v; c.pan = pan; }
  if (!raf) { prevT = performance.now(); raf = requestAnimationFrame(tick); }
}
function tick(now) {
  raf = 0; const dt = Math.min(0.25, (now - prevT) / 1000); prevT = now; const ctx = Sound.ctx; let any = false;
  for (const [n, c] of Object.entries(CH)) {
    const want = gate(n.startsWith('o.')) ? 0 : Math.max(c.acc, c.prev); c.prev = c.acc; c.acc = 0; s3Stats.lv[n] = +want.toFixed(3);
    if (!c.node && want > 0.003 && ctx) { const b = get(c.file); if (b) { const s = ctx.createBufferSource(), g = ctx.createGain(), p = ctx.createStereoPanner ? ctx.createStereoPanner() : null; s.buffer = b; s.loop = true; s.playbackRate.value = c.rate; g.gain.value = 0;
      s.connect(g); let out = g; if (p) { g.connect(p); out = p; } out.connect(n.startsWith('o.') ? Sound.master : (Sound.cityBus || Sound.master)); s.start(0, Math.random() * b.duration); c.node = { s, g, p, out }; } }
    if (c.node) { const t = ctx.currentTime; c.node.g.gain.setTargetAtTime(want, t, want > c.node.v ? 0.25 : 0.12); c.node.v = want; if (c.node.p) c.node.p.pan.setTargetAtTime(c.pan, t, 0.2);
      if (want < 0.003) { if ((c.quiet += dt) > 4) { drop(n); continue; } } else c.quiet = 0; }
    else if (want < 0.003 && (c.quiet += dt) > 4) { delete CH[n]; continue; }
    any = true;
  }
  if (any) raf = requestAnimationFrame(tick);
}
function drop(n) { const c = CH[n]; if (!c) return; if (c.node) { try { c.node.s.stop(); } catch { } c.node.s.disconnect(); c.node.g.disconnect(); if (c.node.p) c.node.p.disconnect(); } delete CH[n]; }
// спира веднага всички канали с тази представка (напр. 'o.' при затваряне на оперативната карта)
export function s3Stop(prefix = '') { for (const n of Object.keys(CH)) if (n.startsWith(prefix)) drop(n); }
// ♪ еднократен: opts { vol, r, near, floor, cam, gap (s между два), rate, off, dur, ops }
export function s3Shot(file, x, y, z, o = {}) {
  if (!S3_ON || gate(!!o.ops)) return false; const ctx = Sound.ctx, b = get(file); if (!b) return false;
  const t = ctx.currentTime, key = o.key || file; if (o.gap && t < (lastShot[key] || -1e9) + o.gap) return false;
  const [k, pan] = att(x, y, z, o), v = (o.vol ?? 0.3) * k; if (v < 0.004) return false; lastShot[key] = t; s3Stats.shots[file] = (s3Stats.shots[file] || 0) + 1;
  const s = ctx.createBufferSource(), g = ctx.createGain(); s.buffer = b; s.playbackRate.value = o.rate || 1; g.gain.value = v; s.connect(g); let out = g;
  if (ctx.createStereoPanner) { const p = ctx.createStereoPanner(); p.pan.value = pan; g.connect(p); out = p; }
  if (o.dur) { g.gain.setValueAtTime(v, t + Math.max(0, o.dur - 0.25)); g.gain.linearRampToValueAtTime(0, t + o.dur); }
  out.connect(o.ops ? Sound.master : (Sound.cityBus || Sound.master)); s.onended = () => { s.disconnect(); g.disconnect(); if (out !== g) out.disconnect(); };
  s.start(t, o.off || 0, o.dur || undefined); return true;
}
// 🎄 керванът (xmasconvoy.js) и шоуто (xmasshow.js): звънчетата — цикъл от камионите; клаксонът — на старта и на завой (не по-често от 9 s)
// st — обектът на кервана (тук се пазят ъгълът и времето); pts — [{ x, z, yaw }] на видимите камиони (първият — водачът)
export function s3Convoy(st, pts, dt, o = {}) {
  if (!S3_ON || !pts.length || !(dt > 0)) return;   // пауза — мълчи
  for (const p of pts) s3Ping('xmas-bells', 'xmas-bells', p.x, 3, p.z, { vol: o.bells ?? 0.22, r: o.r ?? 190, near: 15, cam: o.cam });   /* беше в коментара на горния ред — звънчетата не звучаха */
  const L = pts[0]; st.s3t = (st.s3t || 0) + dt;
  if (!st.s3h && st.s3t > 1) { if (s3Shot('xmas-horn', L.x, 3, L.z, { vol: o.horn ?? 0.32, r: 260, near: 20, cam: o.cam, gap: 3 }) || st.s3t > 8) { st.s3h = 1; st.s3last = st.s3t; } }   /* първият клаксон — когато буферът е зареден (първото викане само почва тегленето); до 8 s */
  if (st.s3yaw != null) { let d = L.yaw - st.s3yaw; d = Math.atan2(Math.sin(d), Math.cos(d)); st.s3turn = (st.s3turn || 0) * Math.max(0, 1 - dt / 1.5) + Math.abs(d); }
  st.s3yaw = L.yaw;
  if (st.s3turn > 0.9 && st.s3t - (st.s3last || 0) > 9) { st.s3turn = 0; st.s3last = st.s3t; s3Shot('xmas-horn', L.x, 3, L.z, { vol: (o.horn ?? 0.32) * 0.8, r: 220, near: 20, cam: o.cam, rate: 0.97 + Math.random() * 0.06 }); }
}
