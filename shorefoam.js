// shorefoam.js — 🌊 shore-foam: прибойна пяна по бреговата линия (крайморските градове — seaside.js, летният курорт — resortview.js).
// Една лента-мрежа покрай брега (следва кривата на плана v2 или правата линия), ~8 м навътре в морето + ~3 м върху мокрия пясък.
// Шейдър без текстури: процедурен шум → накъсана пяна; три вълни се търкалят към брега, разливат се по пясъка и се оттеглят,
// по дължината фазата и плътността се менят (не е еднакво). Без светлина — цветът следва нощта (параметър от update), не свети.
// Едно рисуване на град; анимацията е само една униформа (времето) — без пипане на върховете.
import * as THREE from 'three';

const ROWS = [-3, -2, -1, -0.3, 0.4, 1.2, 2.2, 3.5, 5, 6.6, 8.6];   // отстъпите от брега (м): − суша, + море
const STEP = 2.5;   // крачка по дължината на брега (м)
const PERIOD = 7;   // секунди за една вълна (и трите — разминати с 1/3)

const VS = `
attribute vec3 aSD;   // s — метри по брега, d — метри от брега към морето, fade — избледняване (краища, пристанище)
varying vec3 vSD;
#include <common>
#include <fog_pars_vertex>
#include <logdepthbuf_pars_vertex>
void main() {
  vSD = aSD;
  vec4 mvPosition = modelViewMatrix * vec4(position, 1.0);
  gl_Position = projectionMatrix * mvPosition;
  #include <logdepthbuf_vertex>
  #include <fog_vertex>
}`;

const FS = `
uniform float uT;
uniform vec3 uCol;
varying vec3 vSD;
#include <common>
#include <fog_pars_fragment>
#include <logdepthbuf_pars_fragment>
float h21(vec2 p) { p = fract(p * vec2(123.34, 456.21)); p += dot(p, p + 45.32); return fract(p.x * p.y); }
float vn(vec2 p) { vec2 i = floor(p), f = fract(p); f = f * f * (3.0 - 2.0 * f);
  return mix(mix(h21(i), h21(i + vec2(1.0, 0.0)), f.x), mix(h21(i + vec2(0.0, 1.0)), h21(i + vec2(1.0, 1.0)), f.x), f.y); }
float fbm(vec2 p) { return vn(p) * 0.5 + vn(p * 2.03 + 7.1) * 0.3 + vn(p * 4.11 + 3.7) * 0.2; }
void main() {
  #include <logdepthbuf_fragment>
  float s = vSD.x, d = vSD.y, fade = vSD.z;
  if (fade < 0.01) discard;
  float n1 = vn(vec2(s * 0.017, 3.1)), n2 = vn(vec2(s * 0.071, 9.7));   // бавната и бързата промяна по дължината — фронтът на вълната е извит, не по линийка
  float foam = 0.0;
  for (int k = 0; k < 3; k++) {
    float fk = float(k), w = uT / ${PERIOD.toFixed(1)} + fk / 3.0 + n1 * 0.7 + n2 * 0.12, ph = fract(w), id = floor(w);   // id — коя поред е вълната (всяка — своя сила и разлив)
    float runup = 1.0 + 1.8 * vn(vec2(s * 0.045 + fk * 5.3, id * 1.7));   // колко навътре по пясъка се разлива
    float dens = (0.45 + 0.55 * vn(vec2(s * 0.028 + fk * 13.7, id * 0.37))) * (0.6 + 0.4 * vn(vec2(s * 0.11 + fk * 3.1, id * 0.91)));  // по-силни и по-слаби места
    float dc, amp, back = 1.5, sheet = 0.0;
    if (ph < 0.72) { float u = ph / 0.72; dc = mix(8.5, 0.0, u * (0.7 + 0.3 * u)); amp = smoothstep(0.05, 0.45, u); }   // идва към брега и се пени все повече
    else if (ph < 0.86) { float u = (ph - 0.72) / 0.14; dc = -runup * sin(u * 1.5708); amp = 1.0; back = 4.0;          // разлива се по пясъка
      sheet = 0.6 * (1.0 - smoothstep(0.6, 3.0, d)); }
    else { float u = (ph - 0.86) / 0.14; dc = mix(-runup, 0.5, u); amp = 1.0 - u; back = 3.0;                           // оттегля се и изтънява
      sheet = 0.45 * (1.0 - u) * (1.0 - smoothstep(0.3, 2.0, d)); }
    float x = d - dc;
    float band = x < 0.0 ? exp(-x * x / 0.3) : exp(-x * x / back);   // предният ръб — остър, отзад — диря от пяна
    if (sheet > 0.0) band = max(band, sheet * step(dc, d));           // тънък пенест слой там, където водата се е разляла
    foam = max(foam, band * amp * dens);
  }
  foam = max(foam, 0.55 * exp(-(d - 0.5) * (d - 0.5) / 1.2) * (0.55 + 0.45 * n2));   // постоянната ивица пяна на водната линия
  float L = fbm(vec2(s * 0.8, d * 1.1) + vec2(uT * 0.05, -uT * 0.11)) * 0.65 + fbm(vec2(s * 1.35 + 17.0, d * 2.2) - vec2(uT * 0.08, uT * 0.04)) * 0.35;
  float th = 1.0 - foam * 0.85;
  float a = smoothstep(th - 0.12, th + 0.08, L) * smoothstep(0.0, 0.15, foam);   // накъсано: силната пяна — плътна с дупки, слабата — петна
  a *= smoothstep(8.6, 6.4, d) * smoothstep(-3.0, -2.3, d) * fade;
  gl_FragColor = vec4(uCol * (0.88 + 0.12 * L), a * 0.92);
  #include <tonemapping_fragment>
  #include <colorspace_fragment>
  #include <fog_fragment>
}`;

const DAY = new THREE.Color(0.97, 0.99, 1.0), NIGHT = new THREE.Color(0.15, 0.18, 0.25);

// o: { coast: x → z (брегът; морето е на −z) | null, z0 (правият бряг, ако няма coast), x0, x1, y (височина), avoid: [[xa, xb], …] (без пяна — кей, пристанище) }
export function createShoreFoam(o) {
  const x0 = o.x0, x1 = o.x1, CO = o.coast || (() => o.z0), y = o.y ?? 0.12, avoid = o.avoid || [], sh = o.shift || 0;   // shift — с колко метра видимият воден ръб е навътре в морето от coast (пясъчната ивица на плана застъпва водата)
  // 1) брегът — гъсто по x, после равни отсечки по дължината (при стръмен бряг крачката не се разтяга)
  const P = []; let acc = 0, px = x0, pz = CO(x0);
  for (let x = x0; x <= x1 + 1e-6; x += 0.5) { const z = CO(x); acc += Math.hypot(x - px, z - pz); P.push([x, z, acc]); px = x; pz = z; }
  const total = acc, n = Math.max(2, Math.round(total / STEP) + 1), S = [];
  for (let i = 0, j = 0; i < n; i++) {
    const s = total * i / (n - 1); while (j < P.length - 2 && P[j + 1][2] < s) j++;
    const a = P[j], b = P[j + 1] || a, u = b[2] > a[2] ? (s - a[2]) / (b[2] - a[2]) : 0;
    S.push([a[0] + (b[0] - a[0]) * u, a[1] + (b[1] - a[1]) * u, s]);
  }
  // 2) мрежата: ред по ред навътре в морето по нормалата
  const R = ROWS.length, pos = new Float32Array(n * R * 3), sd = new Float32Array(n * R * 3);
  const fadeAt = (x, s) => { let f = Math.min(1, s / 40, (total - s) / 40); for (const [a, b] of avoid) { const out = Math.max(a - x, x - b); f = Math.min(f, Math.max(0, Math.min(1, out / 18))); } return Math.max(0, f); };
  for (let i = 0; i < n; i++) {
    const [x, z, s] = S[i], A = S[Math.max(0, i - 1)], B = S[Math.min(n - 1, i + 1)];
    let tx = B[0] - A[0], tz = B[1] - A[1]; const l = Math.hypot(tx, tz) || 1; tx /= l; tz /= l;
    let nx = tz, nz = -tx; if (nz > 0) { nx = -nx; nz = -nz; }   // нормалата — към морето (−z)
    const f = fadeAt(x, s);
    for (let r = 0; r < R; r++) { const d = ROWS[r], k = (i * R + r) * 3; pos[k] = x + nx * (d + sh); pos[k + 1] = y; pos[k + 2] = z + nz * (d + sh); sd[k] = s; sd[k + 1] = d; sd[k + 2] = f; }
  }
  const idx = [];
  for (let i = 0; i + 1 < n; i++) for (let r = 0; r + 1 < R; r++) { const a = i * R + r, b = a + R; idx.push(a, b, a + 1, a + 1, b, b + 1); }
  const geo = new THREE.BufferGeometry();
  geo.setAttribute('position', new THREE.BufferAttribute(pos, 3)); geo.setAttribute('aSD', new THREE.BufferAttribute(sd, 3)); geo.setIndex(idx); geo.computeBoundingSphere();
  const mat = new THREE.ShaderMaterial({
    uniforms: THREE.UniformsUtils.merge([THREE.UniformsLib.fog, { uT: { value: 0 }, uCol: { value: DAY.clone() } }]),
    vertexShader: VS, fragmentShader: FS, transparent: true, depthWrite: false, fog: true, side: THREE.DoubleSide,
    polygonOffset: true, polygonOffsetFactor: -2, polygonOffsetUnits: -4,
  });
  const mesh = new THREE.Mesh(geo, mat); mesh.name = 'shore-foam'; mesh.renderOrder = 3; mesh.frustumCulled = true; mesh.castShadow = mesh.receiveShadow = false;
  let lastN = -1;
  // t — секунди; night — 0 (ден) … 1 (нощ)
  function update(t, night = 0) {
    mat.uniforms.uT.value = t % (PERIOD * 100);   // точно 100 вълни — без скок във фазата; шумът не губи точност при дълга игра
    if (night !== lastN) { lastN = night; mat.uniforms.uCol.value.copy(DAY).lerp(NIGHT, Math.max(0, Math.min(1, night))); }
  }
  return { mesh, update };
}
