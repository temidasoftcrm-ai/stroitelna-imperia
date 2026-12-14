// nashiind.js — 🏭🚑 nashi_ind (14.12, САМО с ?nashi_ind=1; без флага — старите свалени/Meshy модели, нищо не се променя):
// индустрията и служебните машини → НАШИТЕ от Темида библиотеката (~/3D_biblioteka/nashi, само четене; копията — assets/nashi/ind/ и assets/nashi/tehnika/).
//   • кранът в двора на завода (ind/crane-yellow, Meshy) → avtokran24_l2 (Титан 50) с вдигната стрела (поза от клипа „raise“); slew → Slew (factory.js го върти)
//   • строежите (construct.js): truck-dump-red/green (gear/dump, Sketchfab) → samosval24_l2 · truck-concrete-red (construct/sf-mixer) → betonovoz24_lod2
//   • линейките (cars/sirens/amb-*) → lineika23 (тип C, всички региони) + puls24_bial / puls24_bat (SUV за бързо реагиране, Европа)
//     ↳ 14.12 ТОП: линейките са ПО ПОДРАЗБИРАНЕ (без ?nashi_ind=1) — lineika23 = „Зора 23“ v3b (LOD2 за трафика); ?nashi_lineika=0 — старите amb-*
//   • пожарните (cars/sirens/fire-*) → pozharna24 навсякъде (вкл. Америка и мегаполисите) · fire-airport → pozharna_letishte (ARFF 6×6)
//   • падналият мотор при инцидент (inc/moto, Sketchfab) → motor_enduro_v1
// Сините лампи → siren_L / siren_R (tehnikanashi.js bake — сливането, sirens-real ги прави мигащи), фаровете/стоповете — светещите материали.
import * as THREE from 'three';
import { GLTFLoader } from 'three/addons/loaders/GLTFLoader.js';
import { bake } from './tehnikanashi.js';
import { lampsReal } from './vehmodels.js';   // фаровете/стоповете светят нощем (като техниката в tehnikanashi.js)

export const NI_ON = new URLSearchParams(location.search).get('nashi_ind') === '1';
export const NI_KRAN = new URLSearchParams(location.search).get('nashi_kran') !== '0' || NI_ON;   // 🏗️ ТОП ★ 14.12 (073043_2q ✓) — нашият автокран в индустриалния двор, по подразбиране; ?nashi_kran=0 — Meshy
export const NI_AMB = new URLSearchParams(location.search).get('nashi_lineika') !== '0';   // 🚑 ТОП 14.12: „Зора 23“ v3b (lineika23 + puls24 SUV-овете) — ПО ПОДРАЗБИРАНЕ, и без ?nashi_ind=1; ?nashi_lineika=0 — старите amb-*
// 🚛🚒🏍️ третата вълна (14.12, потребителят: „да“) — ПО ПОДРАЗБИРАНЕ и без ?nashi_ind=1; =0 връща старите:
//   ?nashi_pozharni=0 — пожарните (трафик, пред пожарната в services3d.js): pozharna24 (Европа, Русия, другите, мегаполисите), pozharna_us (ретро водоноска, Америка), pozharna_letishte
//   ?nashi_stroezh=0  — самосвалите и бетоновозът на строежите (construct.js → магистралите, курортите, сервизите) и минният самосвал (mine3d.js)
//   ?nashi_motori=0   — падналият мотор при инцидент (incidents2.js) — motor_enduro_v1 (и моторите в трафика — prevozninashi.js)
const QS = new URLSearchParams(location.search);
export const NI_FIRE = QS.get('nashi_pozharni') !== '0' || NI_ON, NI_STROEZH = QS.get('nashi_stroezh') !== '0' || NI_ON, NI_MOTO_ON = QS.get('nashi_motori') !== '0' || NI_ON;
// дали служебната кола k идва от нашите: линейките (NI_AMB_REG) — щом NI_AMB; пожарните (NI_FIRE_REG) — щом NI_FIRE; другите — само с ?nashi_ind=1
export const niUse = k => !!NI_CAR[k] && (NI_ON || (NI_AMB && !!NI_AMB_REG[k]) || (NI_FIRE && !!NI_FIRE_REG[k]));
const D = 'assets/nashi/ind/', T = 'assets/nashi/tehnika/';
// служебните: ключ → [файл, дължина (м)]
export const NI_CAR = {
  lineika23: [D + 'lineika23_lod2.glb', 6.01] /* v3b: 6,01×2,57×2,58 м, LOD2 9 050 △ */, lineika23_bg: [D + 'lineika23_bg_lod2.glb', 6.01], lineika23_us: [D + 'lineika23_us_lod2.glb', 6.01], lineika23_eu: [D + 'lineika23_eu_lod2.glb', 6.01] /* 14.12 ливреите (ТОП): същата геометрия и възли, тъмно стъкло на салона */, puls24_bial: [D + 'puls24_bial_web.glb', 4.55], puls24_bat: [D + 'puls24_bat_web.glb', 4.55],
  pozharna24: [T + 'pozharna24_l2.glb', 8.2], pozharna_letishte: [D + 'pozharna_letishte_web.glb', 11.42],
  pozharna_us: ['assets/nashi/sluzhebni/pozharna_us_lod1.glb', 9.24] /* ретро водоноската (sluzhebni/pozharna, LOD1 25 хил. △, 9,24×2,72 м с огледалата) — Америка */,
};
// регионите (vehmodels.js polReg / fireReg; services3d.js SVC_CARS)
export const NI_AMB_REG = { lineika23: ['bg', 'eu', 'ru', 'am', 'xx'], lineika23_bg: ['bg'], lineika23_eu: ['eu'], lineika23_us: ['am'], puls24_bial: ['bg', 'eu', 'ru', 'xx'], puls24_bat: ['eu'] };
export const NI_FIRE_REG = { pozharna24: ['bg', 'eu', 'ru', 'xx', 'cyber'], pozharna_us: ['am'], pozharna_letishte: ['airport'] };
export const NI_SVC = { ambulance: { am: ['lineika23_us', 'lineika23'], ru: ['lineika23', 'puls24_bial'], eu: ['lineika23', 'lineika23_eu', 'puls24_bat', 'puls24_bial'], bg: ['lineika23', 'lineika23_bg', 'puls24_bial'], xx: ['lineika23', 'puls24_bial'] },
  fire: { am: ['pozharna_us'], ru: ['pozharna24'], eu: ['pozharna24'], bg: ['pozharna24'], xx: ['pozharna24'] } };
export const NI_MOTO = D + 'motor_enduro_v1_lod1.glb';
export const NI_CONSTRUCT = { 'truck-dump-red': T + 'samosval24_l2.glb', 'truck-dump-green': T + 'samosval24_l2.glb', 'truck-concrete-red': D + 'betonovoz24_lod2.glb' };

// сливане на служебна кола: сигналните групи (lampa_signal_1/2) → lampa_sinya_1/2 (bake ги прави siren_L / siren_R)
export function niPrep(sc) {
  if (sc.userData.niBaked) return sc;
  sc.traverse(o => { const m = /^lampa_signal_(\d)/.exec(o.name); if (m) o.name = 'lampa_sinya_' + m[1]; else if (/^lampa_bur_cherven/.test(o.name)) o.name = 'lampa_sinya_1'; });   // ретро водоноската: червените буркани → siren_L
  bake(sc, [], { sirens: 1 }); sc.userData.niBaked = 1; return sc;
}
// слятата сирена (bake) е с начало в корена (на земята, в средата) → ореолът на realSirens (vehmodels.js) седеше под колата.
// Началото — в горната група лещи (лентата на покрива), геометрията се отмества обратно: изглежда същото, ореолът е горе.
function niSirenPivot(m) {
  const p = m.geometry.attributes.position; let top = -1e9; for (let i = 0; i < p.count; i++) top = Math.max(top, p.getY(i));
  const c = new THREE.Vector3(); let n = 0; for (let i = 0; i < p.count; i++) if (p.getY(i) > top - 0.35) { c.x += p.getX(i); c.y += p.getY(i); c.z += p.getZ(i); n++; }
  if (!n) return; c.divideScalar(n); m.geometry.translate(-c.x, -c.y, -c.z); m.position.add(c);
}
const L = new GLTFLoader(), CACHE = {};   // config.js закача meshopt на всеки GLTFLoader
// шаблонът — веднъж; всеки път ново копие (vehmodels.js / services3d.js местят и чистят сцената)
export function niLoadCar(k) {
  const f = NI_CAR[k]; if (!f) return Promise.reject(new Error('nashi_ind: няма ' + k));
  const p = CACHE[k] || (CACHE[k] = L.loadAsync(f[0]).then(g => niPrep(g.scene)).then(sc => { if (NI_AMB_REG[k]) sc.traverse(o => { if (/^siren_[LR]$/.test(o.name) && o.isMesh) { o.userData.col = 'blue'; niSirenPivot(o); } }); return sc; }));   // 🚑 линейките: и двете страни сини (led_sin) — vehmodels.js realSirens иначе дава лявата червена
  return p.then(sc => ({ scene: sc.clone(true), animations: [] }));
}
// строителните коли (construct.js): слети (без клипове) — по-малко рисувания; partOf/fitTo ги нагласят в кутията на старите
export const niConstructPrep = sc => { bake(sc, [], {}); lampsReal(sc); return sc; };

// кранът в двора на завода: стрелата вдигната и опорите спуснати (краят на „raise“), горната част (slew) и шасито — слети поотделно
export function niCrane(load) {
  return load(T + 'avtokran24_l2.glb').then(g => {
    const sc = g.scene, mx = new THREE.AnimationMixer(sc), c = g.animations.find(a => a.name === 'raise');
    if (c) { const a = mx.clipAction(c); a.setLoop(THREE.LoopOnce, 1); a.clampWhenFinished = true; a.play(); mx.update(c.duration + 1); }
    sc.updateMatrixWorld(true);
    const slew = sc.getObjectByName('slew');
    if (slew) { const par = slew.parent; par.remove(slew); bake(sc, [], {}); bake(slew, [], {}); par.add(slew); slew.name = 'Slew'; }   // горната част се върти около своята ос (factory.js: Slew.rotation.y)
    else bake(sc, [], {});
    lampsReal(sc); sc.traverse(m => { if (m.isMesh && !/^lamp/.test(m.name)) m.castShadow = m.receiveShadow = true; });
    const w = new THREE.Group(); w.name = 'indCrane'; w.add(sc); w.userData.nashiInd = 'avtokran24';
    return { scene: w, animations: [] };
  });
}
