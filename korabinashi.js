// korabinashi.js — 🚢 НАШИТЕ кораби и лодки (Кораби v1, ТОП 10.12 — ~/3D_biblioteka/nashi/prevozni/korabi) вместо свалените (Sketchfab/Meshy:
// assets/heavy/ships, assets/heavy/boats, assets/heavy/marina/sailboat). САМО с ?nashi_korabi=1 — без флага всичко е както преди.
// Копията (_web — сгъстени с meshopt; платноходките — от magistrala/nash_plazh.py) са в assets/nashi/korabi/.
// Подмяната е при ЗАРЕЖДАНЕТО: GLTFLoader.load сменя адреса (както nashigrad.js при сградите) — всички модули (game.js load0, shipmodels.js,
// opskit.js, portreal.js, cityplan2-3d.js) получават нашия модел със старото място в речника; останалото знае само за газенето:
// нашите са с y = 0 водолинията (нос +Z, метри) → scene.userData.nkDraft = каква част от височината е под водата (вместо твърдите 0,16 / 0,3 …).
// ⚡ Рисуванията: всеки кораб е 5–20 материала → при зареждането се слива в ≤ 5 общи (боя/матово/метал/стъкло) + светлините (lampa_*).
// 🌙 Нощ: светлините (light_window — прозорците/кабините, light_nav_* — навигационните) светят с нощта на играта (NG_U.n от nashigrad.js) —
// старите нощни кърпежи (cruise: emissiveMap = map, floodMats) за нашите се пропускат (userData.flood / nashiKorabi).
import * as THREE from 'three';
import { GLTFLoader } from 'three/addons/loaders/GLTFLoader.js';
import { mergeGeometries } from 'three/addons/utils/BufferGeometryUtils.js';
import { NG_U } from './nashigrad.js';
import { MN_ON, MN_YACHT } from './morenashi.js';   // 🌊 nashi_more: яхтите v2

export const NK_ON = new URLSearchParams(location.search).get('nashi_korabi') !== '0';   // 🚢 ТОП ★ 14.12 (073043_q) — по подразбиране; ?nashi_korabi=0 — старите
const DIR = 'assets/nashi/korabi/';
// свален файл (спрямо assets/heavy/ или assets/_svaleni/) → наш
export const NK_MAP = {
  'ships/container': 'kontejnerovoz', 'ships/msc-irina': 'kontejnerovoz', 'ships/tanker': 'tanker',
  'ships/cruise': 'kruizen', 'ships/cruise-majesty': 'kruizen', 'ships/ferry-bandirma': 'feribot',
  'boats/sf-sailboat': 'lodka_platno_0', 'boats/sf-yacht': 'motorna_lodka', 'boats/sf-fisherboat': 'ribarski', 'boats/sf-fishship': 'ribarski', 'boats/sf-buoy': 'shamandura',
  'marina/sailboat': 'lodka_platno_1',
  // яхтите на пристанището (marina/motoryacht, sportyacht, superyacht) — 🌊 nashi_more (14.12): нашите яхти v2 (_lod1), ?nashi_more=0 — свалените
  ...(MN_ON ? MN_YACHT : {}),
};
const rel = url => { const m = /assets\/(?:heavy|_svaleni)\/(.+)\.glb(?:\?.*)?$/.exec(url); return m ? m[1] : null; };
export const nkUrl = url => { if (!NK_ON || typeof url !== 'string') return url; const n = NK_MAP[rel(url)]; return n ? DIR + n + '.glb' : url; };
export const nkPath = n => DIR + n + '.glb';   // наш модел по име (напр. фрегатата в opshormuz.js)

// ---- сливане по материал (без кости; подвижните radar_*/vitlo_* остават неподвижни)
const MATS = {};
const bucket = k => MATS[k] || (MATS[k] = Object.assign(
  k === 'P' ? new THREE.MeshStandardMaterial({ name: 'nk_boya', vertexColors: true, roughness: 0.32, metalness: 0.05 })
  : k === 'M' ? new THREE.MeshStandardMaterial({ name: 'nk_metal', vertexColors: true, roughness: 0.5, metalness: 0.3 })   // без огледална среда металът излиза черен
  : k === 'T' ? new THREE.MeshStandardMaterial({ name: 'nk_steklo', vertexColors: true, roughness: 0.05, metalness: 0.1, transparent: true, opacity: 0.5, depthWrite: false })
  : new THREE.MeshStandardMaterial({ name: 'nk_mat', vertexColors: true, roughness: 0.8, metalness: 0 }), { userData: { flood: 1, nashiKorabi: 1 } }));
// светлините: прозорците — тъмни денем, топли нощем; навигационните — слабо денем, силно нощем
const LIGHT = {}, LIT = { light_window: [0, 1.5, 0xffc77a] };
function lightMat(src) {
  if (LIGHT[src.name]) return LIGHT[src.name];
  const [a, b, col] = LIT[src.name] || [0.5, 2.2, null], m = src.clone(); m.name = 'nk_' + src.name;
  if (col != null) m.emissive = new THREE.Color(col); m.emissiveIntensity = 1; m.userData = { flood: 1, nashiKorabi: 1 };
  m.onBeforeCompile = sh => { sh.uniforms.nkN = NG_U.n; sh.fragmentShader = 'uniform float nkN;\n' + sh.fragmentShader.replace('#include <emissivemap_fragment>', '#include <emissivemap_fragment>\n totalEmissiveRadiance *= ' + a.toFixed(2) + ' + ' + b.toFixed(2) + ' * nkN;'); };
  m.customProgramCacheKey = () => 'nk_' + src.name;
  return (LIGHT[src.name] = m);
}
function plain(src, M, col) {   // копие в пространството на корена: position, normal, color (цветът на материала × цвета по върховете); квантизираните → Float32
  const P = src.attributes.position, N = src.attributes.normal, C = src.attributes.color, n = P.count, g = new THREE.BufferGeometry();
  const p = new Float32Array(n * 3), q = new Float32Array(n * 3), c = new Float32Array(n * 3);
  for (let i = 0; i < n; i++) { p[i * 3] = P.getX(i); p[i * 3 + 1] = P.getY(i); p[i * 3 + 2] = P.getZ(i); if (N) { q[i * 3] = N.getX(i); q[i * 3 + 1] = N.getY(i); q[i * 3 + 2] = N.getZ(i); }
    c[i * 3] = col.r * (C ? C.getX(i) : 1); c[i * 3 + 1] = col.g * (C ? C.getY(i) : 1); c[i * 3 + 2] = col.b * (C ? C.getZ(i) : 1); }
  g.setAttribute('position', new THREE.BufferAttribute(p, 3)); g.setAttribute('normal', new THREE.BufferAttribute(q, 3)); g.setAttribute('color', new THREE.BufferAttribute(c, 3));
  const ix = src.index ? Uint32Array.from({ length: src.index.count }, (_, i) => src.index.getX(i)) : Uint32Array.from({ length: n }, (_, i) => i); g.setIndex(new THREE.BufferAttribute(ix, 1));
  g.applyMatrix4(M); if (!N) g.computeVertexNormals();
  return g;
}
function bake(root) {
  root.updateMatrixWorld(true);
  const inv = new THREE.Matrix4().copy(root.matrixWorld).invert(), M = new THREE.Matrix4(), groups = new Map(), meshes = [];
  root.traverse(m => { if (m.isMesh && m.geometry && m.material && !Array.isArray(m.material)) meshes.push(m); });
  for (const m of meshes) {
    const mt = m.material, lit = /^light_/.test(mt.name || '');
    const k = lit ? 'E:' + mt.name : mt.transparent || (mt.opacity ?? 1) < 0.99 ? 'T' : mt.metalness >= 0.5 ? 'M' : mt.roughness <= 0.36 ? 'P' : 'D';
    M.multiplyMatrices(inv, m.matrixWorld);
    (groups.get(k) || groups.set(k, { mt, list: [] }).get(k)).list.push(plain(m.geometry, M, lit ? new THREE.Color(1, 1, 1) : mt.color));
  }
  for (const ch of [...root.children]) root.remove(ch);
  for (const [k, { mt, list }] of groups) {
    const geo = mergeGeometries(list, false); for (const g of list) g.dispose(); if (!geo) continue;
    const mesh = new THREE.Mesh(geo, k[0] === 'E' ? lightMat(mt) : bucket(k)); mesh.name = k[0] === 'E' ? 'lampa_' + mt.name : 'nk_' + k;
    if (k[0] === 'E') { mesh.material.vertexColors = false; mesh.castShadow = false; } else mesh.castShadow = k !== 'T';
    mesh.receiveShadow = true; if (k === 'T') mesh.renderOrder = 2; root.add(mesh);
  }
  return groups.size;
}
// при зареждането: сливане + газенето + знак „наш“ (копията на сцената го носят — userData се копира)
export const nkStat = {};
function prep(scene, name) {
  if (scene.userData.nashiKorabi) return scene;
  const draws = bake(scene), b = new THREE.Box3().setFromObject(scene), h = (b.max.y - b.min.y) || 1;
  scene.userData.nashiKorabi = name; scene.userData.nkDraft = Math.max(0, Math.min(0.6, -b.min.y / h)); scene.userData.nkTop = b.max.y;
  nkStat[name] = { draws, len: +(b.max.z - b.min.z).toFixed(1), h: +h.toFixed(1), draft: +scene.userData.nkDraft.toFixed(3) };
  return scene;
}
// корабът ни ли е (самият обект или някой вътре — game.js model() го обвива): → { name, draft (част от височината под водата), top }
export function nkInfo(o) {
  let r = null; if (o) o.traverse(q => { if (!r && q.userData && q.userData.nashiKorabi && q.userData.nkDraft != null) r = { name: q.userData.nashiKorabi, draft: q.userData.nkDraft, top: q.userData.nkTop }; });
  return r;
}
// opskit.js fitTo (основата на y = 0) → нашият сяда във водата до водолинията
export function nkSink(hold) {
  const i = nkInfo(hold); if (!i || !hold.userData.sz) return hold;
  hold.children[0].position.y -= i.draft * hold.userData.sz.y; return hold;
}

if (NK_ON) {
  const load0 = GLTFLoader.prototype.load;
  GLTFLoader.prototype.load = function (url, onLoad, ...rest) {
    const u = nkUrl(url), m = /assets\/nashi\/korabi\/([^/?]+)\.glb/.exec(u);
    if (!m || typeof onLoad !== 'function') return load0.call(this, u, onLoad, ...rest);
    return load0.call(this, u, gltf => { try { prep(gltf.scene, m[1]); } catch (e) { console.warn('korabinashi', m[1], e); } onLoad(gltf); }, ...rest);
  };
  window.__korabi = nkStat;   // пробата: кои са заредени, рисувания, дължина, газене
}
