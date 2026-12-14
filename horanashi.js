// horanashi.js — 🚶 nashi_hora (14.12, ТОП — по подразбиране; ?nashi_hora=0 — старите): НАШИТЕ минувачи вместо свалените Mixamo
// (assets/heavy/people/peds/ped-*.glb + peds-anims.glb). Аватарите са от Темида библиотеката (~/3D_biblioteka/nashi/hora/avatari,
// MPFB CC0 + риг mixamorig, 52 кости; _lod1 (~4,6 хил. върха; тук пресгънат с meshopt, атласът webp) — 1 меш, 1 материал → 1 рисуване на човек;
// _web (12–14 хил. върха) отблизо не се различава, а 100 души струват ~20 % кадри повече — затова lod1), клиповете — от
// hora/animacii (наши, само скелетът mixamorig): assets/nashi/hora/animacii_hora.glb = 9 клипа, само въртенията + Hips.position
// (бележката в SPISAK.tsv: „в Three.js филтър: само quaternion + Hips.position“; ходенето е на място).
// Подмяната е при ЗАРЕЖДАНЕТО: модулите искат „минувач“ и получават обект като glTF на стария ({ scene, animations, k }) — с клипове,
// преименувани на имената, които кодът търси (Ped_Walk_Brief / Ped_Walk_Female / Ped_Idle, Phone_Talk_M, Talk_General, …).
// ВНИМАНИЕ: костите на Mixamo и нашите са с различни основни ориентации (напр. стъпалото) → клиповете НЕ се разменят между ригове:
// полицаят / пожарникарят / парамедикът (Mixamo) остават със своите клипове от peds-anims; нашите хора — само с нашите (hnClip).
import * as THREE from 'three';
import { GLTFLoader } from 'three/addons/loaders/GLTFLoader.js';
import { MeshoptDecoder } from 'three/addons/libs/meshopt_decoder.module.js';

const Q = new URLSearchParams(location.search);
export const HN_ON = Q.get('nashi_hora') !== '0';   // ТОП 14.12 (143941_q) — по подразбиране
const BASE = new URL('./assets/nashi/hora/', import.meta.url).href;
// [име, жена, ръст с обувките (м) — от .json на аватара]; възрастни 8 + 8 (с двама тийнейджъри), децата — отделно (училищният автобус)
const ADULTS = [['avatar_m_22_09', 0, 1.838], ['avatar_v2_m_26', 0, 1.857], ['avatar_m_30', 0, 1.806], ['avatar_m_36_17', 0, 1.909], ['avatar_m_40_19', 0, 1.797],
  ['avatar_m_45', 0, 1.88], ['avatar_m_55_23', 0, 1.839], ['avatar_m_17_05', 0, 1.809],
  ['avatar_z_20', 1, 1.687], ['avatar_z_22_08', 1, 1.744], ['avatar_v2_z_24', 1, 1.73], ['avatar_v2_z_27', 1, 1.747], ['avatar_z_33_14', 1, 1.67],
  ['avatar_z_45', 1, 1.71], ['avatar_z_55_24', 1, 1.687], ['avatar_z_17_06', 1, 1.681]];
const KIDS = [['avatar_m_10', 0, 1.43], ['avatar_z_10', 1, 1.432], ['avatar_m_12_03', 0, 1.533], ['avatar_z_12_04', 1, 1.545]];
// мащаб: старите минувачи (1,75 м) са ~1,9 в играта → нашите в метри × 1,9/1,75; ръстът над 1,82 м се свива леко (на екрана изпъкваха)
export const HN_K = 1.9 / 1.75;
// ходенето: нашият walk е ~0,95 м/с (106 крачки/мин) — по-къса крачка от Mixamo (~1,37 м/с); ускорен ×1/0,85 → ~1,12 м/с, 125 крачки/мин
// (по-малко плъзгане и там, където скоростта е за старите; уличните минувачи в game.js се донастройват с timeScale по HN_WALK_V)
const WALK_K = 0.85;
export const HN_WALK_V = 0.95 / WALK_K;
const fit = h => h > 1.82 ? 1.82 / h + (h - 1.82) / h * 0.4 : 1;   // 1,91 м → ~1,86 м
// наш клип → имената, които търсят модулите (стари Mixamo имена); ролите: ходене, стоене, телефон, „говори“, „спори“, пуши (уморен), оглежда се, маха, седи
const ROLE = { idle: ['Ped_Idle', 'Idle', 'Idle_Standing', 'Idle_Breathing'], idle_phone: ['Phone_Talk_M', 'Phone_Talk_F'], idle_arms_crossed: ['Talk_General', 'Agree_Yes'],
  idle_impatient: ['Talk_Arguing'], idle_tired: ['Smoking'], idle_look_around: ['Look_Around'], wave: ['Waving'], sit_idle: ['Sit_Breathing', 'Sit_Table_Idle'] };

let ldr = null, animP = null, pedP = null, kidP = null;
const loader = () => ldr || (ldr = new GLTFLoader().setMeshoptDecoder(MeshoptDecoder));
function base() {
  return animP || (animP = loader().loadAsync(BASE + 'animacii_hora.glb').then(g => {
    const by = {}; for (const c of g.animations) by[c.name] = c;
    if (by.walk) by.walk = new THREE.AnimationClip('walk', by.walk.duration * WALK_K, by.walk.tracks.map(t => t.clone().scale(WALK_K)));
    const extra = []; for (const [k, names] of Object.entries(ROLE)) if (by[k]) for (const n of names) extra.push(new THREE.AnimationClip(n, by[k].duration, by[k].tracks));
    return { by, extra };
  }));
}
// клиповете само за нашите хора (вместо peds-anims.glb): { animations: [...] } с Mixamo имената
export const hnAnims = () => base().then(b => ({ animations: b.extra, nashi: true }));
function one([nm, fem, h], b) {
  return loader().loadAsync(BASE + nm + '_lod1.glb').then(g => {
    g.scene.traverse(o => { if (o.isMesh) { o.castShadow = true; o.frustumCulled = false; } });
    const walk = new THREE.AnimationClip(fem ? 'Ped_Walk_Female' : 'Ped_Walk_Brief', b.by.walk.duration, b.by.walk.tracks), idle = new THREE.AnimationClip('Ped_Idle', b.by.idle.duration, b.by.idle.tracks);
    g.animations = [walk, idle]; g.nashi = true; g.fem = !!fem; g.hm = h; g.k = HN_K * fit(h); g.name = nm;
    g.clips = { Walk: walk }; for (const c of [walk, idle, ...b.extra]) g.clips[c.name] = c;
    return g;
  }).catch(e => { console.warn('nashi_hora', nm, e && e.message); return null; });
}
const many = L => base().then(b => Promise.all(L.map(a => one(a, b)))).then(a => a.filter(Boolean)).catch(e => { console.warn('nashi_hora', e && e.message); return []; });
// всички възрастни (Promise<[gltf]>) — веднъж; децата — отделно
export const hnPeds = () => pedP || (pedP = many(ADULTS));
export const hnKids = () => kidP || (kidP = many(KIDS));
// клип по старото име за НАШ човек: точно име → ходене (/Walk/) → седнал (/^Sit/) → стоене; никога Mixamo (другият риг)
export function hnClip(src, n) {
  const C = src.clips; if (!n) return C.Ped_Idle;
  return C[n] || (/Walk/i.test(n) ? src.animations[0] : /^Sit/.test(n) ? C.Sit_Breathing : /Phone/.test(n) ? C.Phone_Talk_M : /Talk|Argu/.test(n) ? C.Talk_General : C.Ped_Idle);
}
