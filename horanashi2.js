// horanashi2.js — 👷 nashi_hora2 (14.12, ТОП — по подразбиране; ?nashi_hora2=0 — старите): НАШИТЕ работници, униформи, плаж и борд
// (Темида библиотеката ~/3D_biblioteka/nashi/hora/si/{rabotnici,uniformi,plazh,bord}; всички — нашият аватар v2, риг mixamorig 52 кости,
// метри, Y нагоре, лице +Z, стъпалата на y = 0; клиповете — вградени, само въртенията + Hips.position, ходенето е на място).
// Копията — в assets/nashi/hora2/: работниците и униформите — _lod1 (~8 хил. △, пресгънат с meshopt; много копия на екрана),
// плажът — _poza_web (статичните пози, инстансирани) и _web (разхождащите се), бордът — _web + klipove_bord (24 клипа, ретаргет).
// Вместо: people/worker-build|worker-hivis (game.js/factory.js), riot/riot-cop + ops/firefighter + inc/paramedic (incidents2.js, opskit.js,
// ops3d.js), beach/beach_* (beachpeople.js), directors/*.glb + clips.glb (directors3d.js).
import * as THREE from 'three';
import { GLTFLoader } from 'three/addons/loaders/GLTFLoader.js';
import { MeshoptDecoder } from 'three/addons/libs/meshopt_decoder.module.js';
import { clone as cloneSkinned } from 'three/addons/utils/SkeletonUtils.js';
import { HN_K, hnAnims, hnPeds } from './horanashi.js';

const Q = new URLSearchParams(location.search);
export const HN2_ON = Q.get('nashi_hora2') !== '0';   // ТОП 14.12 — по подразбиране
export const HN2_BASE = new URL('./assets/nashi/hora2/', import.meta.url).href;
let ldr = null;
export const hn2Loader = () => ldr || (ldr = new GLTFLoader().setMeshoptDecoder(MeshoptDecoder));
// ръстът с обувките (м) — от .json до всеки модел
const H = { rabotnik_m_34: 1.849, rabotnichka_z_29: 1.719, paramedik_m_38: 1.827, pozharnikar_m_42: 1.888, policai_m_31: 1.907 };
const fit = h => h > 1.82 ? 1.82 / h + (h - 1.82) / h * 0.4 : 1;   // както horanashi.js — високите леко свити
const prep = s => s.traverse(o => { if (o.isMesh) { o.castShadow = true; o.frustumCulled = false; } });
const ren = (n, c, k = 1) => new THREE.AnimationClip(n, c.duration * k, k === 1 ? c.tracks : c.tracks.map(t => t.clone().scale(k)));

// ---- 👷 работниците (индустриалната зона): worker-build → rabotnik_m_34, worker-hivis → rabotnichka_z_29.
// Кодът (factory.js, game.js) приема, че моделите гледат към −z → нашият (+Z) е завъртян на π вътре в обвивка.
// Клиповете са със същите имена (walk, idle, work, carry; + carry_idle, pick_up, put_down); ходенето ускорено ×1/0,8 (~1,2 м/с — като скоростите в двора).
const HN2_V2 = { rabotnichka_z_29: '_v2' };   // 👷‍♀️ v2 (ТОП 14.12): лентата на жилетката без зигзаг
export const HN2_WORKER = { 'worker-build': 'rabotnik_m_34', 'worker-hivis': 'rabotnichka_z_29' };
const wP = {};
export function hn2Worker(k) {
  const nm = HN2_WORKER[k]; if (!nm) return Promise.reject(new Error('nashi_hora2: няма работник ' + k));
  return wP[k] || (wP[k] = hn2Loader().loadAsync(HN2_BASE + 'rabotnici/' + nm + (HN2_V2[nm] || '') + '_lod1.glb').then(g => {
    prep(g.scene); g.scene.rotation.y = Math.PI; const w = new THREE.Group(); w.name = nm; w.add(g.scene);
    const anims = g.animations.map(c => c.name === 'walk' ? ren('walk', c, 0.8) : c);
    return { scene: w, animations: anims, nashi2: 'worker', name: nm };
  }));
}
// чукът — в mixamorigRightHand (костта: +Y — към пръстите, +Z — към палеца, +X — гърбът на дланта); дръжката минава през юмрука
// по Z (от страната на кутрето към палеца), главата — отвъд палеца, напречно по Y (удря с кокалчетата напред)
let hamG = null;
export function hn2Hammer(obj) {
  const hd = obj.getObjectByName('mixamorigRightHand'); if (!hd) return false;
  if (!hamG) hamG = { sh: new THREE.CylinderGeometry(0.018, 0.018, 0.42, 6).rotateX(Math.PI / 2).translate(-0.03, 0.08, 0.1), he: new THREE.BoxGeometry(0.06, 0.15, 0.06).translate(-0.03, 0.08, 0.3),
    st: new THREE.MeshStandardMaterial({ color: 0x6b4a2b }), hm: new THREE.MeshStandardMaterial({ color: 0x555a60, metalness: 0.6, roughness: 0.4 }) };
  const g = new THREE.Group(); g.name = 'chuk'; const a = new THREE.Mesh(hamG.sh, hamG.st), b = new THREE.Mesh(hamG.he, hamG.hm); a.castShadow = b.castShadow = true; g.add(a, b); hd.add(g); return true;
}

// ---- 🚓🚒🚑 униформите: cop → policai_m_31 (щитът — възел shtit на LeftForeArm, скрит; показва се само при силите на реда),
// ff → pozharnikar_m_42, medic → paramedik_m_38. Обектът е като на нашите минувачи (horanashi.js): nashi = true, k — мащабът,
// clips — по старите (Mixamo) имена → hnClip() работи. Клипове: idle, walk, run, look_around, arms_crossed, crouch_idle, wave, phone (+ fight_idle, block);
// седнало / пуши / спори — от общите клипове на хората (hnAnims — същият скелет).
const U = { cop: 'policai_m_31', ff: 'pozharnikar_m_42', medic: 'paramedik_m_38' };
const UMAP = { idle: ['Ped_Idle', 'Idle', 'Idle_Standing', 'Idle_Breathing', 'Smoking'], walk: ['Ped_Walk_Brief', 'Walk'], run: ['Run'], look_around: ['Look_Around'], phone: ['Phone_Talk_M', 'Phone_Talk_F'],
  arms_crossed: ['Talk_General', 'Agree_Yes'], wave: ['Waving'], crouch_idle: ['Crouch', 'Crouch_Idle'], fight_idle: ['Fight_Idle'], block: ['Block'] };
const uP = {};
export function hn2Uniform(kind) {
  const nm = U[kind]; if (!nm) return Promise.reject(new Error('nashi_hora2: няма униформа ' + kind));
  return uP[kind] || (uP[kind] = Promise.all([hn2Loader().loadAsync(HN2_BASE + 'uniformi/' + nm + '_lod1.glb'), hnAnims().catch(() => ({ animations: [] })), hn2Klipove().catch(() => ({})), hn2Props().catch(() => null)]).then(([g, ha, KV]) => {
    prep(g.scene); const sh = g.scene.getObjectByName('shtit'); if (sh) sh.visible = false;
    const by = {}; for (const c of g.animations) by[c.name] = c; if (by.walk) by.walk = ren('walk', by.walk, 0.85);   // ходенето — както на минувачите (HN_WALK_V)
    const C = {}; for (const c of ha.animations || []) C[c.name] = c;   // общите (Sit_Breathing, Smoking, Talk_Arguing, …)
    for (const [k, names] of Object.entries(UMAP)) if (by[k]) for (const n of names) C[n] = ren(n, by[k]);
    if (kind === 'medic' && by.crouch_idle) C.Ped_Idle = ren('Ped_Idle', by.crouch_idle);   // парамедикът до пострадалия — клекнал
    if (KV.sedi_uniforma) { const sit = kind === 'cop' ? hideShtit(KV.sedi_uniforma) : KV.sedi_uniforma; for (const n of ['Sit_Breathing', 'Sit_Table_Idle', 'Sit']) C[n] = ren(n, sit); }   // 🪑 седи (седалка 0,45 м); полицаят — без щита
    if (KV.gasi_markuch) { C.Gasi = ren('Gasi', KV.gasi_markuch); g.gasiI = ren('Interact_Gasi', KV.gasi_markuch); }   // 🧯 гаси с маркуча (предметът — hn2Prop(обект, 'markuch'))
    const walk = C.Ped_Walk_Brief, idle = C.Ped_Idle;
    g.animations = [walk, idle].filter(Boolean); g.clips = { Walk: walk, ...C }; g.nashi = true; g.nashi2 = kind; g.fem = false; g.hm = H[nm]; g.k = HN_K * fit(H[nm]); g.name = nm;
    return g;
  }));
}
// щитът на нашия полицай (вграденият възел shtit) — показва/скрива в клонинга
export function hn2Shield(obj, on) { const s = obj.getObjectByName('shtit'); if (s) s.visible = !!on; return !!s; }

// ---- 🏖️ плажът: старите ключове (beachpeople.js) → нашите файлове (статичните пози; разхождащите се — със своите walking/standing_idle, female_walk/happy_idle)
export const HN2_BEACH = { beach_lie_w1: 'plazh_lezhi_z_31_poza', beach_lie_m1: 'plazh_lezhi_m_35_poza', beach_sit: 'plazh_sedi_m_28_poza', beach_kneel: 'plazh_kolene_z_26_v2_poza',
  beach_swim: 'plazh_pluva_m_30_poza', beach_walk_m1: 'plazh_hodi_m_40', beach_walk_w2: 'plazh_hodi_z_24_v2' };   // v2 (ТОП 14.12): горнището — копие на кожата, не се къса
// meshopt + KHR_mesh_quantization: позициите са i16_norm (деквантуването е в мащаба на възела) → преди applyMatrix4 (полагането в beachpeople.js)
// позициите и нормалите — в Float32, иначе всичко извън [−1, 1] се отрязва
export function hn2Float(geo) {
  for (const k of ['position', 'normal']) { const a = geo.getAttribute(k); if (!a || (a.array instanceof Float32Array && !a.normalized)) continue;
    const f = new Float32Array(a.count * a.itemSize); const G = [a.getX, a.getY, a.getZ, a.getW]; for (let i = 0; i < a.count; i++) for (let j = 0; j < a.itemSize; j++) f[i * a.itemSize + j] = G[j].call(a, i);   // getX… — с денормализирането
    geo.setAttribute(k, new THREE.BufferAttribute(f, a.itemSize)); }
  return geo;
}
export const HN2_BEACH_V = 0.95;   // м/с — нашето ходене е на място (stripRoot дава ~0) → постоянна скорост като на минувачите

// ---- 🏗️ работниците на строежите (game.js makeWorker; вместо Kenney worker_male / worker_male_alt): същите двама работници, но с лице +Z
// (там кодът върти модела по посоката) и клиповете под имената, които търси: Walk, Interact / Punch_Right / Sword_Slash (WORK_CLIPS) → pick_up, work, put_down
const sP = {};
export function hn2SiteWorker(i) {
  const nm = ['rabotnik_m_34', 'rabotnichka_z_29'][i ? 1 : 0];
  return sP[nm] || (sP[nm] = Promise.all([hn2Loader().loadAsync(HN2_BASE + 'rabotnici/' + nm + (HN2_V2[nm] || '') + '_lod1.glb'), hn2Klipove().catch(() => ({})), hn2Props().catch(() => null)]).then(([g, KV]) => {
    prep(g.scene); const by = { ...KV }; for (const c of g.animations) by[c.name] = c;
    const M = [['Walk', 'walk', 0.85], ['Interact', 'pick_up'], ['Punch_Right', 'work'], ['Sword_Slash', 'put_down'], ['Idle', 'idle'], ['Kopae', 'kopae_lopata'], ['Buta', 'buta_kolichka', 0.8]];
    return { scene: g.scene, animations: M.filter(([, k]) => by[k]).map(([n, k, t]) => ren(n, by[k], t || 1)), nashi2: 'site', k: HN_K * fit(H[nm]), name: nm };
  }));
}
// ---- 🧍 групичките по тротоарите / площадите / курортите (вместо people/people.glb → A['sf-person-0…5'], Sketchfab „Lowpoly People“):
// 6 наши аватара (hnPeds) в неподвижна поза (кадър от idle / телефон / ръце на кръст / оглежда се), „изпечени“ в обикновена мрежа
// (без скелет → както старите: височина 1, основа в 0, център в 0; кодът ги мащабира 1,8–2,1 и ги клонира свободно). 1 мрежа, 1 материал (атласът).
const FIG = [[1, 'Ped_Idle', 1.1], [9, 'Phone_Talk_F', 2.3], [3, 'Talk_General', 1.7], [11, 'Look_Around', 0.8], [5, 'Smoking', 2.9], [13, 'Ped_Idle', 3.1]];
function bakeStatic(src, clip, t) {
  const o = cloneSkinned(src.scene); if (clip) { const mx = new THREE.AnimationMixer(o); mx.clipAction(clip).play(); mx.update(Math.min(t, clip.duration * 0.9)); }
  o.updateMatrixWorld(true); const out = [], P = new THREE.Vector3(), N = new THREE.Vector3(), Q = new THREE.Vector3(), nm3 = new THREE.Matrix3();
  o.traverse(m => { if (!m.isMesh) return; const geo = m.geometry, pos = geo.attributes.position, nor = geo.attributes.normal, n = pos.count, fp = new Float32Array(n * 3), fn = new Float32Array(n * 3); nm3.getNormalMatrix(m.matrixWorld);
    for (let i = 0; i < n; i++) { P.fromBufferAttribute(pos, i); if (nor) N.fromBufferAttribute(nor, i).normalize(); else N.set(0, 1, 0);
      if (m.isSkinnedMesh) { Q.copy(P).addScaledVector(N, 0.01); m.applyBoneTransform(i, P); m.applyBoneTransform(i, Q); N.subVectors(Q, P); }
      P.applyMatrix4(m.matrixWorld); N.applyMatrix3(nm3).normalize(); fp.set([P.x, P.y, P.z], i * 3); fn.set([N.x, N.y, N.z], i * 3); }
    const g = new THREE.BufferGeometry(); g.setAttribute('position', new THREE.BufferAttribute(fp, 3)); g.setAttribute('normal', new THREE.BufferAttribute(fn, 3));
    if (geo.attributes.uv) g.setAttribute('uv', geo.attributes.uv); if (geo.index) g.setIndex(geo.index); out.push(new THREE.Mesh(g, m.material)); });
  const grp = new THREE.Group(); for (const m of out) grp.add(m);
  const b = new THREE.Box3().setFromObject(grp), h = (b.max.y - b.min.y) || 1, cx = (b.min.x + b.max.x) / 2, cz = (b.min.z + b.max.z) / 2;
  for (const m of out) { m.geometry.translate(-cx, -b.min.y, -cz); m.geometry.scale(1 / h, 1 / h, 1 / h); m.geometry.computeBoundingBox(); m.geometry.computeBoundingSphere(); }
  grp.name = 'hn2fig-' + (src.name || ''); return grp;
}
let fP = null;
export const hn2Figures = () => fP || (fP = hnPeds().then(L => { if (!L.length) throw new Error('nashi_hora2: няма аватари');
  return FIG.map(([i, cn, t]) => { const src = L[i % L.length], c = src.clips && (src.clips[cn] || src.clips.Ped_Idle); return bakeStatic(src, c, t); }); }));

// ---- 🧯⛏️🛒 клиповете v2 и предметите (ТОП 14.12; библиотеката hora/si/klipove/klipove_si_v2 + hora/si/predmeti/{markuch,lopata,kolichka}, _web → assets/nashi/hora2/)
// gasi_markuch 3 с, kopae_lopata 2,4 с, buta_kolichka 1,333 с (на място), sedi_uniforma 4 с — същият скелет (52 кости) → важат за всички наши.
// Котвите (klipove_si_v2.json → kotvi): маркучът и лопатата — под mixamorigRightHand, количката — под корена на скелета (родителя на mixamorigHips).
const KOTVI = {
  markuch: { bone: 'mixamorigRightHand', t: [-0.01371, 0.08314, 0.0051], r: [-0.057458, 0.206415, 0.922145, 0.322088], s: [0.9816, 0.98159, 0.9816] },
  lopata: { bone: 'mixamorigRightHand', t: [-0.01371, 0.08314, 0.0051], r: [0.050478, 0.240113, 0.924883, 0.290499], s: [0.9816, 0.9816, 0.98159] },
  kolichka: { bone: null, t: [0.00104, 0.93567, 0.33288], r: [0, 0, 0, 1], s: [0.98159, 0.98159, 0.98159] } };
let kvP = null;
export const hn2Klipove = () => kvP || (kvP = hn2Loader().loadAsync(HN2_BASE + 'klipove/klipove_si_v2.glb').then(g => { const C = {}; for (const c of g.animations) C[c.name] = c; return C; }));
// полицаят седи без щита: към клипа — пътечка shtit.scale = 0 (булевата .visible миксерът не записва, ако съвпада с началния буфер);
// щом клипът спре, миксерът връща оригиналния мащаб → щитът се връща сам
const hideShtit = c => new THREE.AnimationClip(c.name, c.duration, [...c.tracks, new THREE.VectorKeyframeTrack('shtit.scale', [0], [0, 0, 0])]);
const PROP = {}; let prP = null;
export const hn2Props = () => prP || (prP = Promise.all(Object.keys(KOTVI).map(n => hn2Loader().loadAsync(HN2_BASE + 'predmeti/' + n + '.glb').then(g => { prep(g.scene); PROP[n] = g.scene; }))));
// колелото на количката (възел kolelo, R 0,19 м): върти се по изминатия път (световната позиция между кадрите)
function spin(w) { const a = new THREE.Vector3(), b = new THREE.Vector3(), c = new THREE.Vector3();   // R в света = световният мащаб на възела (мрежата е нормирана до 1 — квантуването)
  let has = false, f = -1; const m = w.isMesh ? w : w.children.find(c => c.isMesh); if (!m) return;   // възелът може да е група (гума + джанта) → куката е на първата мрежа
  m.onBeforeRender = (r) => { if (r.info.render.frame === f) return; f = r.info.render.frame;   // веднъж на кадър (сенките също рисуват)
 w.getWorldPosition(b); if (has) { const d = b.distanceTo(a); if (d > 1e-4 && d < 2) w.rotation.x += d / Math.max(0.05, w.getWorldScale(c).y); } a.copy(b); has = true; }; }
// закача предмета n в обекта (клонинг на героя); сапьорът има вградени празни котви lopata / kolichka. Синхронно — предметите са заредени заедно с героя.
export function hn2Prop(obj, n) {
  const P = PROP[n], K = KOTVI[n]; if (!P || !K || !obj) return null;
  let par = obj.getObjectByName(n);
  if (!par || par.isMesh) { const hips = obj.getObjectByName('mixamorigHips'), host = K.bone ? obj.getObjectByName(K.bone) : hips && hips.parent; if (!host) return null;
    par = new THREE.Object3D(); par.name = n; par.position.fromArray(K.t); par.quaternion.fromArray(K.r); par.scale.fromArray(K.s); host.add(par); }
  if (par.userData.hn2p) return par.userData.hn2p;
  const c = P.clone(true); c.traverse(o => { if (o.isMesh) { o.castShadow = true; o.frustumCulled = false; } }); par.add(c); par.userData.hn2p = c; par.visible = true;
  if (n === 'kolichka') { const w = c.getObjectByName('kolelo'); if (w) spin(w); }
  return c;
}
// 🏗️ ролята на работника на строежа (game.js makeWorker): ~¼ копаят с лопата, ~¼ бутат количка, останалите — с чука
export function hn2SiteRole(m) {
  const r = Math.random();
  if (r < 0.25 && hn2Prop(m, 'lopata')) return 'dig';
  if (r < 0.5 && hn2Prop(m, 'kolichka')) return 'cart';
  hn2Hammer(m); return 'ham';
}
// w.play на работника: копачът — ходи с лопатата и копае на място; с количката — бута, докато върви, спрял — стои на дръжките (клипът спрян)
export function hn2SiteWrap(w, role) {
  if (role === 'ham') return; const pl = w.play;
  w.play = n => { if (role === 'dig') return pl(n === 'Walk' ? 'Walk' : 'Kopae'); pl('Buta'); if (w.acts.Buta) w.acts.Buta.timeScale = n === 'Walk' ? 1 : 0; };
}
// 🧯 firesim (skinned('worker_male')): нашият пожарникар — с маркуча и клипа gasi (името съдържа Interact → firesim го пуска)
export function hn2FireFF(b, F) { hn2Prop(b, 'markuch'); return F.gasiI ? [F.gasiI] : F.animations; }

// ---- 🦺 сапьорът (sapyor_rabotnik_m_45, оранжев гащеризон; opsrebuild.js вместо пожарникарите): 9 вградени клипа
// (walk, idle, carry, carry_idle, pick_up, put_down, work, kopae_lopata, buta_kolichka); котвите lopata / kolichka — вградени (празни)
let sapP = null;
export const hn2Sapper = () => sapP || (sapP = Promise.all([hn2Loader().loadAsync(HN2_BASE + 'rabotnici/sapyor_rabotnik_m_45_lod1.glb'), hn2Props().catch(() => null)]).then(([g]) => {
  prep(g.scene); const by = {}; for (const c of g.animations) by[c.name] = c;
  const C = {}, MP = { walk: ['Walk', 'Ped_Walk_Brief'], idle: ['Idle', 'Ped_Idle', 'Idle_Standing'], work: ['Work', 'Punch_Right'], kopae_lopata: ['Kopae'], buta_kolichka: ['Buta'], carry: ['Carry'], pick_up: ['Interact'] };
  for (const [k, names] of Object.entries(MP)) if (by[k]) for (const n of names) C[n] = ren(n, by[k], k === 'walk' ? 0.85 : k === 'buta_kolichka' ? 0.8 : 1);
  g.animations = [C.Walk, C.Idle].filter(Boolean); g.clips = C; g.nashi = true; g.nashi2 = 'sapper'; g.fem = false; g.hm = 1.865; g.k = HN_K * fit(1.865); g.name = 'sapyor_rabotnik_m_45';
  return g;
}));
