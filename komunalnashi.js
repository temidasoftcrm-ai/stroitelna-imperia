// komunalnashi.js — 🚜🚛 nashi_komunal (14.12, ТОП ★ — по подразбиране; ?nashi_komunal=0 — старите Meshy модели):
// НАШИТЕ комунални машини от Темида библиотеката (~/3D_biblioteka/nashi/prevozni/sluzhebni/komunalni, само четене) вместо свалените:
//   • мотокарът в двора на завода (heavy/ind/forklift.glb, factory.js — forklift-real + ind-workers) → motokar26_v2 (3,25 м, телескопична мачта)
//   • сметосъбирачът (heavy/vans/garbage.glb, garbage.js — garbage-truck) → smet26_v2 (9,27 м, 2,50 м без огледалата — БЕЗ garbageNarrow, само hubWheels)
// Файловете: assets/nashi/komunal/*_web.glb (EXT_meshopt_compression → MeshoptDecoder; config.js го закача глобално на GLTFLoader).
// И двата: Y нагоре, предницата (вилиците) към +Z, метри, земя y = 0. Механизмите — раздел „mehanizam“ в .json до моделите.
import { hubWheels } from './wheelspin.js';

export const KN_ON = new URLSearchParams(location.search).get('nashi_komunal') !== '0';   // ТОП ★ 14.12 — по подразбиране
const DIR = 'assets/nashi/komunal/';
export const KN_FORK = DIR + 'motokar26_v2_web.glb';   // 27 к△ LOD0 → web 230 КБ
export const KN_SMET = DIR + 'smet26_v2_web.glb';      // web 390 КБ

// колелата с по няколко материала са група wheel_X с деца wheel_X_1…; spinWheels (/^wheel_/) иначе върти и децата отделно (двойно, с грешен радиус) → преименуваме децата
const wheelKids = root => root.traverse(o => { if (/^wheel_/.test(o.name) && !o.isMesh) for (const c of o.children) if (/^wheel_/.test(c.name)) c.name = 'kolelo_' + c.name.slice(6); });
const MAST = ['forks', 'machta_vatreshna', 'machta_butalo', 'veriga_pred', 'veriga_zad'];
// веднъж, на заредения модел: покойните y на мачтата (userData.y0 — числа, минават през clone()); знак „наш“ (factory.js/garbage.js)
export function knForkPrep(root) {
  root.userData.nashiKomunal = 'motokar'; wheelKids(root);
  for (const n of MAST) { const o = root.getObjectByName(n); if (o) o.userData.y0 = o.position.y; }
}
export function knSmetPrep(root) {
  root.userData.nashiKomunal = 'smet'; wheelKids(root); hubWheels(root);
}

const REF = new WeakMap();   // корен → възлите (за да не търсим всеки кадър)
const refs = (root, names) => { let r = REF.get(root); if (!r) { r = {}; for (const n of names) r[n] = root.getObjectByName(n) || null; REF.set(root, r); } return r; };

// мачтата: h — височина на вилиците над покоя (м), 0 … 2,9; първо свободният ход (само каретката), после вътрешната секция
const FREE = 1.35, I_MAX = 1.55, LF0 = 0.76, LR0 = 0.74;
export function knMast(root, h) {
  const r = refs(root, MAST); if (!r.forks) return;
  h = Math.min(Math.max(h, 0), FREE + I_MAX);
  const f = Math.min(h, FREE), i = Math.min(Math.max(h - FREE, 0), I_MAX), y0 = o => o.userData.y0 ?? o.position.y;
  r.forks.position.y = y0(r.forks) + h;
  if (r.machta_vatreshna) r.machta_vatreshna.position.y = y0(r.machta_vatreshna) + i;
  if (r.machta_butalo) r.machta_butalo.position.y = y0(r.machta_butalo) + i + f / 2;
  if (r.veriga_pred) { r.veriga_pred.position.y = y0(r.veriga_pred) + h; r.veriga_pred.scale.y = (LF0 - f / 2) / LF0; }
  if (r.veriga_zad) { r.veriga_zad.position.y = y0(r.veriga_zad) + i; r.veriga_zad.scale.y = (LR0 + f / 2) / LR0; }
}

// капакът: след Lift.rotation.x — цилиндрите отстрани (корпусът kapak_cil_* е на Body, буталото kapak_but_* — на Lift) се прицелват по A → B(θ)
const PV = { y: 3.47, z: -2.69 }, A = { y: 1.42, z: -1.81 }, B0 = { y: 2.45, z: -3.16 }, PHI0 = -0.919050;
const LIFT = ['Lift', 'kapak_cil_L', 'kapak_cil_R', 'kapak_but_L', 'kapak_but_R'];
export function knLift(root) {
  const r = refs(root, LIFT); if (!r.Lift) return;
  const th = r.Lift.rotation.x, by = B0.y - PV.y, bz = B0.z - PV.z;
  const By = PV.y + by * Math.cos(th) - bz * Math.sin(th), Bz = PV.z + by * Math.sin(th) + bz * Math.cos(th);
  const d = Math.atan2(Bz - A.z, By - A.y) - PHI0;
  if (r.kapak_cil_L) r.kapak_cil_L.rotation.x = d; if (r.kapak_cil_R) r.kapak_cil_R.rotation.x = d;
  if (r.kapak_but_L) r.kapak_but_L.rotation.x = d - th; if (r.kapak_but_R) r.kapak_but_R.rotation.x = d - th;
}
