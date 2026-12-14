// nashiheli.js — 🚁 nashi_heli (14.12, САМО с ?nashi_heli=1; без флага — старите Meshy/Sketchfab хеликоптери, нищо не се променя):
// хеликоптерите → НАШИТЕ от Темида библиотеката (~/3D_biblioteka/nashi/prevozni/helikopteri_civilni, само четене; копията — assets/nashi/heli/).
//   • aircity.js: полицейският (ops/heli-pol.glb / ops/heli.glb, боядисан в синьо) → heli_policeyski (POLICE, LZ-HPA)
//                  спасителният при инцидент с линейка (ops/heli-med.glb) → heli_medicinski (TEMIDA AIR RESCUE, LZ-HMA)
//   • оперативните карти (ops/heli.glb, AS350 от Sketchfab): пожар и наводнение → медицинският (спасителен, с лебедка), Ормуз (наблюдатели) → полицейският
//   • services3d.js: голямата болница — паркиран медицински хеликоптер на хеликоптерната площадка (досега площадката беше празна)
// Моделите: метри, Y нагоре, носът към +Z, ските на y = 0. Старите в играта гледат с носа към −Z (fit/fitTo в aircity.js и opskit.js) →
// нашият се обръща на 180° вътре в обвивката. Витлата (vitlo_1 — главният ротор, vitlo_2 — фенестронът) се въртят около ЛОКАЛНАТА си ос X
// (виж json-а до модела) → слагаме ги в обвивка със същото положение и тогава rotation.x на самото витло е точно оста на вала —
// старият код (rot.push([q, ось]); q.rotation[ось] += dt·40) работи без промяна.
// Лампите lampa_*: маяците (beacon) проблясват, полицейските сини/червени мигалки се редуват, навигационните светят постоянно,
// фаровете за кацане и прожекторът — по-силно нощем (nhTick).
import * as THREE from 'three';
import { GLTFLoader } from 'three/addons/loaders/GLTFLoader.js';

export const NH_ON = new URLSearchParams(location.search).get('nashi_heli') !== '0';   // 14.12: одобрени (ТОП в библиотеката) и „вкл. ги в играта“ — по подразбиране; ?nashi_heli=0 — старите
const D = 'assets/nashi/heli/';
export const NH_MED = D + 'heli_medicinski_web.glb', NH_POL = D + 'heli_policeyski_web.glb';   // _web = LOD0 с EXT_meshopt_compression (config.js закача декодера)
export const NH_LEN = 11;   // като старите (fit(…, 11) / { len: 11 }) — нашият е 12,44 м с опашката → ~0,88

// обвивката от fit()/fitTo() (hold → inner → модел): обръщаме вътрешната на 180° (носът −Z, както очаква старият код), витлата → rot
export function nhFix(hold, rot) {
  const inner = hold.children[0]; if (inner) inner.rotation.y += Math.PI;
  const spin = []; hold.traverse(o => { if (/^vitlo_[12]$/.test(o.name) && !o.userData.nhSpin) spin.push(o); });
  for (const o of spin) {
    const p = o.parent, w = new THREE.Group(); w.name = o.name + '_os';
    w.position.copy(o.position); w.quaternion.copy(o.quaternion); w.scale.copy(o.scale);
    p.add(w); p.remove(o); w.add(o); o.position.set(0, 0, 0); o.quaternion.identity(); o.scale.set(1, 1, 1);
    o.userData.nhSpin = 1; rot && rot.push([o, 'x']);
  }
  hold.userData.nashiHeli = 1;
  return hold;
}

// лампите — веднъж (материалите се клонират за това копие), после всеки кадър
function lamps(v) {
  if (v.userData.nhL) return v.userData.nhL;
  const L = [];
  v.traverse(o => {
    const m = /^lampa_(.+)$/.exec(o.name); if (!m) return;
    const kind = /^beacon/.test(m[1]) ? 'beacon' : /migalka_sinya/.test(m[1]) ? 'blue' : /migalka_chervena/.test(m[1]) ? 'red' : /^nav/.test(m[1]) ? 'nav' : 'far';
    o.traverse(q => { if (!q.isMesh || q.userData.nhLamp) return; q.userData.nhLamp = 1;
      q.material = Array.isArray(q.material) ? q.material.map(x => x.clone()) : q.material.clone();
      for (const mt of [].concat(q.material)) if (mt.emissive) L.push({ mt, kind, base: mt.emissiveIntensity || 1, off: kind === 'beacon' && /dolu/.test(m[1]) ? 0.5 : 0 }); });
  });
  return (v.userData.nhL = L);
}
// t — секунди (симулационно или реално време), night 0…1
export function nhTick(v, t, night = 0) {
  if (!v) return;
  for (const l of lamps(v)) {
    let k = 1;
    if (l.kind === 'beacon') k = ((t + l.off) % 1.1) < 0.12 ? 1 : 0.04;   // кратко проблясване ~1 път в секунда (горният и долният — разминати)
    else if (l.kind === 'blue') k = Math.sin(t * 9) > 0 ? 1 : 0.05;     // полицейските — редуват се
    else if (l.kind === 'red') k = Math.sin(t * 9) > 0 ? 0.05 : 1;
    else if (l.kind === 'far') k = 0.25 + 0.75 * night;
    l.mt.emissiveIntensity = l.base * k;
  }
}

// покривът с площадката: лъчи отгоре по мрежа 1,5 м върху сградата → най-високото равно ниво с поне ~60 м² (кулата с „H“);
// връща центъра му в координатите на parent (или null — тогава хеликоптер няма). Веднъж при строежа на болницата.
export function nhRoofSpot(obj, parent) {
  parent.updateMatrixWorld(true); const b = new THREE.Box3().setFromObject(obj); if (b.isEmpty()) return null;
  const rc = new THREE.Raycaster(), dn = new THREE.Vector3(0, -1, 0), o = new THREE.Vector3(), lv = new Map(), st = 1.5;
  for (let x = b.min.x + st / 2; x < b.max.x; x += st) for (let z = b.min.z + st / 2; z < b.max.z; z += st) {
    o.set(x, b.max.y + 5, z); rc.set(o, dn); const h = rc.intersectObject(obj, true)[0]; if (!h || h.point.y < b.min.y + 3) continue;
    const k = Math.round(h.point.y * 4) / 4; let e = lv.get(k); if (!e) lv.set(k, e = { n: 0, x: 0, z: 0, y: h.point.y }); e.n++; e.x += x; e.z += z; }
  const best = [...lv.values()].filter(e => e.n * st * st >= 60).sort((p, q) => q.y - p.y)[0]; if (!best) return null;
  return parent.worldToLocal(new THREE.Vector3(best.x / best.n, best.y, best.z / best.n));
}
// паркираният (площадката на болницата): шаблонът — веднъж, всяко копие — clone(true)
const loader = new GLTFLoader(), CACHE = {};
export const nhLoad = p => CACHE[p] || (CACHE[p] = loader.loadAsync(p).then(g => g.scene));
