// darvetanashi.js — 🌳 darveta_nashi (13.12, ТОП ★ — по подразбиране; ?darveta_nashi=0 — старите): НАШИТЕ дървета от Темида библиотеката (~/3D_biblioteka/nashi/priroda/darveta,
// процедурните от „Клетва от пепел“ — дъб, бук, бреза, върба, бор, смърч, кипарис + 6 палми) вместо свалените (Sketchfab CC-BY) и Meshy дърветата.
// Копията — assets/nashi/darveta/: <вид>_<N>.glb = _lod2 (1,4–2,5 хил. △ — колкото Meshy, ~3 хил.), палмите — LOD0 (под 1 хил. △).
// GLB-тата са без вградени текстури: материалът носи extras.baseColor (<вид>_kora_c.webp / <вид>_lista_c.webp, flipY = false) — зарежда се тук;
// листата — alphaTest 0,45, двустранни. (darvo_buk_5 НЕ — в библиотеката е без листа: голо зимно дърво.) Нормалите (_n) не се ползват (градът се гледа отдалеч — пести ~3 MB).
// Заместват същите ключове A['sf-…'] (unitTree: височина 1) → niceTree/plan2Trees/курортите не знаят разликата; броят ключове остава същият.
import * as THREE from 'three';
export const DN_ON = new URLSearchParams(location.search).get('darveta_nashi') !== '0';   // ТОП ★ 13.12 (Дъската) — по подразбиране; ?darveta_nashi=0 — старите
const DIR = 'assets/nashi/darveta/';
const SETS = {
  tree: ['darvo_dab_0', 'darvo_buk_1', 'darvo_breza_2', 'darvo_dab_4', 'darvo_varba_0', 'darvo_buk_6', 'darvo_breza_5', 'darvo_dab_7', 'darvo_buk_3', 'darvo_varba_3'],
  pine: ['darvo_bor_0', 'darvo_bor_2', 'darvo_bor_4', 'darvo_bor_6'],
  pinesnow: ['darvo_smarch_0', 'darvo_smarch_2', 'darvo_smarch_4', 'darvo_smarch_6'],
  palm: ['palma_1', 'palma_2', 'palma_3', 'palma_4', 'palma_5', 'palma_6'],
  cypress: ['darvo_kiparis_0'],
};
const setOf = k => k === 'sf-cypress-0' ? 'cypress' : /^sf-pinesnow-/.test(k) ? 'pinesnow' : /^sf-pine-/.test(k) ? 'pine' : /^sf-palm-/.test(k) ? 'palm' : /^sf-tree-/.test(k) ? 'tree' : null;
const TEX = new Map(), TL = new THREE.TextureLoader();
function tex(f) { let t = TEX.get(f); if (!t) { t = TL.load(DIR + f); t.flipY = false; t.colorSpace = THREE.SRGBColorSpace; t.wrapS = t.wrapT = THREE.RepeatWrapping; TEX.set(f, t); } return t; }
const MATS = new Map();
function dress(sc) {
  sc.traverse(m => { if (!m.isMesh) return; const src = m.material, bc = src?.userData?.baseColor; if (!bc) return;
    let mt = MATS.get(src.name); if (!mt) { mt = src.clone(); mt.map = tex(bc); if (/_lista$/.test(src.name)) { mt.alphaTest = 0.45; mt.transparent = false; mt.side = THREE.DoubleSide; } mt.needsUpdate = true; MATS.set(src.name, mt); }
    m.material = mt; });
  return sc;
}
export const dnDress = sc => dress(sc);   // 🏛️ nashi_lib (nashilib.js): курортните/празничните дървета — същите материали
// load(url) → Promise<gltf> (с MeshoptDecoder); unitTree/ttTree — от game.js. Вика се след всички модели (замества готовите ключове).
export function loadDarvetaNashi(load, A, unitTree, ttTree) {
  const keys = Object.keys(A).filter(setOf), n = {}, cache = new Map();
  // играта има само 4–6 ключа на вид → още ключове (sf-tree-nK, sf-pine-nK, sf-palm-nK), за да влязат всичките наши варианти в пуловете (niceTree: startsWith)
  for (const s of ['tree', 'pine', 'palm']) { const have = keys.filter(k => setOf(k) === s).length; for (let i = have; i < SETS[s].length; i++) keys.push(`sf-${s}-n${i}`); }
  const get = f => cache.get(f) || cache.set(f, load(DIR + f + '.glb').then(g => dress(g.scene))).get(f);
  return Promise.all(keys.map(k => { const s = setOf(k), L = SETS[s], f = L[(n[s] = (n[s] ?? -1) + 1) % L.length];
    return get(f).then(sc => { const tk = s === 'pinesnow' || s === 'cypress' ? null : s === 'palm' ? 'palm' : s === 'pine' ? 'pine' : 'tree';
      const t = unitTree(sc.clone(true)); A[k] = { scene: tk ? ttTree(t, tk) : t }; }).catch(e => console.warn('darveta_nashi', k, e && e.message)); }));
}
