// nashigrad.js — 🏙️ nashi-grad (2.12): НАШИТЕ градски сгради (blender/nash_gradski.py), модерни небостъргачи (nash_neboster.py) и арт деко
// за Ню Йорк (nash_artdeko.py) вместо свалените (assets/heavy/blocks2, sky, ny). Подмяната е при ЗАРЕЖДАНЕТО: щом играта поиска сваления файл,
// получава наша сграда със същото име — всичко останало (размери SKY_H, избор, парцели) остава както е. Без флага — свалените.
// Всяка група — 1 материал (атлас + нощна карта); нощем: прозорците гаснат постепенно с часа (alpha на нощната карта = група 0–1,
// 1 = свети винаги: корони, лоби, неон), авиационните светлини avia_* мигат, стъклото на небостъргачите отразява небето (orm карта).
import * as THREE from 'three';

const P = new URLSearchParams(location.search);
export const NG_ON = P.get('nashi_grad') !== '0';
export const NG_T3 = NG_ON && P.get('nashi_t3') !== '0';
export const NG_T4 = NG_ON && P.get('nashi_t4') !== '0';
export const NG_T5 = NG_ON && P.get('nashi_t5') !== '0';   // т.5 (хотели/курорти, стадиони, летища) — одобрено 2.12, по подразбиране; ?nashi_t5=0 — свалените
export const NG_FIRMA = NG_ON && P.get('nashi_firma') !== '0';   // офисът на фирмата по нива (ofis_l1…l10) — одобрено 2.12, по подразбиране; ?nashi_firma=0 — свалените
export const NG_GARI = NG_ON && P.get('nashi_gari') !== '0';   // гарите (5 етапа) — одобрено 2.12, по подразбиране; ?nashi_gari=0 — свалените
// 🧱 nashi_blk (13.12, ТОП ★ — по подразбиране; ?nashi_blk=0 — свалените): останалите свалени блокове (heavy/blocks — Sketchfab, heavy/mid — Meshy) → нашите градски сгради
// (gradski: тухлени жилищни, офиси, средни/високи). panel12/soviet не са тук — в БГ вече са нашите панелки (nashisgradi.js), извън БГ — следваща партида.
// ☕🏛️ nashi_kafe (13.12, ТОП ★ 14.12 — по подразбиране): група gradski2 (blender/nash_gradski2.py) — ъгловото кафене, ниското кафене, сталинската кула
// вместо свалените shops/cafe-corner(2), shops/cafe-prosa, blocks/stalin (zamenya в gradski2.json); свалените са в heavy/ (не в _svaleni)
export const NG_KAF = NG_ON && P.get('nashi_kafe') !== '0';   // ТОП ★ 14.12 (220948_q) — по подразбиране; ?nashi_kafe=0 — свалените
export const NG_BLK = NG_ON && P.get('nashi_blk') !== '0';   // ТОП ★ 13.12 (194825_q) — по подразбиране; ?nashi_blk=0 — свалените
const BLK_ZA = { 'blocks/richmond': 'walkup_us_01', 'blocks/dbrick': 'zhilishtna_eu_01', 'blocks/brick': 'zhilishtna_eu_02', 'blocks/oldbld': 'gradska_kashta_eu_01',
  'blocks/gamecity': 'ofis_01', 'blocks/modoffice': 'ofis_02', 'blocks/asian': 'sredna_02', 'blocks/jade': 'sredna_01', 'mid/midwhite2': 'visoka_01', 'mid/midwhite': 'visoka_01', 'mid/midglass': 'visoka_02' };   // по ръста: jade 27 м → 28, asian 35 → 47, midwhite 47 → 50, midglass 46 → 76 (единствената по-висока)
// 🏛️ nashi_lib (14.12, трета вълна — по подразбиране; ?nashi_lib=0 — свалените): хотелите на курортите (resortview.js sf-hotel-*) → нашите от sgradi/hoteli
// (свалените остават в heavy/, не в _svaleni). Останалото от вълната — nashilib.js.
const NG_LIB = NG_ON && P.get('nashi_lib') !== '0';
// 🌙 nl_win (14.12): нощните прозорци на нашите кули (група neboster, neb_*) — топли и разредени като старите: в света клетка ~3,2 м × етаж 3,5 м свети или не по хеш,
// делът пада с часа (ngK), тон топло жълтеникав, сила ~0,6 (беше 1,4 и почти всички прозорци → бели блокове). ?nl_win=0 — както преди; свалените не се пипат.
const NL_WIN = NG_LIB && P.get('nl_win') !== '0';
const LIB_ZA = { 'people/hotel-skihotel': 'grand_hotel', 'people/hotel-villa': 'shale', 'people/hotel-marina': 'morski_hotel', 'people/hotel-miami': 'hotel_kula', 'people/hotel-hirise': 'hotel_kazino' };
const NG_TF = { 3: NG_T3, 4: NG_T4, 5: NG_T5, f: NG_FIRMA, g: NG_GARI, k: NG_KAF };   // k — nashi_kafe
const BASE = 'assets/nashi/';
const GROUPS = {
  gradski: { json: 'gradski.json', atlas: 'atlas_gradski', winK: 0.95, key: 'zamenya' },
  neboster: { json: 'neboster.json', atlas: 'atlas_neboster', winK: 1.4, orm: true, soft: 0.7 },   // soft — nl_win (сила нощем)
  artdeko: { json: 'artdeko.json', atlas: 'atlas_artdeko', winK: 1.4, key: 'zamenq' },
  obshtestveni: { json: 'obshtestveni.json', atlas: 'atlas_obshtestveni', winK: 1.2, rel: true, t: 3 },   // т.3: кметство, съд, музей, опера, театри, училище, служби по размер
  hramove: { json: 'hramove.json', atlas: 'atlas_hramove', winK: 1.3, rel: true, t: 3 },
  pristanishte: { json: 'pristanishte.json', atlas: 'atlas_pristanishte', winK: 1.2, rel: true, t: 4 },   // т.4: кранове STS/козлов, страдъл, зърнен терминал, фар, склад на кея
  promishleni: { json: 'promishleni.json', atlas: 'atlas_promishleni', winK: 1.2, rel: true, t: 4 },
  hoteli: { json: 'hoteli.json', atlas: 'atlas_hoteli', winK: 1.2, rel: true, t: 5 },   // т.5: градски хотели и курорти (забележителностите остават)
  stadioni: { json: 'stadioni.json', atlas: 'atlas_stadioni', winK: 1.3, rel: true, t: 5 },
  letishte: { json: 'letishte.json', atlas: 'atlas_letishte', winK: 1.2, rel: true, t: 5 },
  ofis: { json: 'ofis.json', atlas: 'atlas_ofis', winK: 1.3, rel: true, t: 'f' },
  gradski2: { json: 'gradski2.json', atlas: 'atlas_gradski2', winK: 1.2, rel: true, t: 'k' },   // ☕🏛️ nashi_kafe
  gari: { json: 'gari.json', atlas: 'atlas_gari', winK: 1.2, rel: true, t: 'g' },   // ЖП гарите: спирка → централна (blender/nash_gari.py)   // офисът на фирмата на играча, 10 нива (blender/nash_ofis.py)
};
// неботстъргачите: кой свален файл → коя наша (по роля; от доклада на генератора)
const NEB_ZA = { 'sky-blue': 'neb_sin', gold: 'neb_zlato', gold2: 'neb_zlato', 'sky-white': 'neb_srebro', 'sky-violet': 'neb_violet', 'sky-warm': 'neb_toplo',
  bluespire: 'neb_shpil', blue: 'neb_shpil', twin: 'neb_dvoini', ny256: 'neb_stapala', skyspire: 'neb_usukana', skyspire2: 'neb_usukana', cocoon: 'neb_usukana',
  usb: 'neb_korona', nightres: 'neb_jilishte', sing: 'neb_jilishte', rand: 'neb_rebra', night: 'neb_rebra' };
export const NG_U = { k: { value: 1 }, t: { value: 0 }, n: { value: 0 } };   // n — нощта 0…1 (светенето идва от шейдъра — копията на материала в сливанията на играта светят също)   // k — каква част от прозорците още свети (по часа); t — време (мигането)
const hash = s => { let h = 2166136261; for (let i = 0; i < s.length; i++) { h ^= s.charCodeAt(i); h = Math.imul(h, 16777619); } return h >>> 0; };
let ENV = null; export function ngSetEnv(tex) { ENV = tex; for (const g in MATS) if (GROUPS[g].orm && MATS[g]) { MATS[g].envMap = tex; MATS[g].needsUpdate = true; } }
const MATS = {}, AVIA = new THREE.MeshBasicMaterial({ name: 'ng_avia', color: 0xff2a1a });
AVIA.onBeforeCompile = sh => { sh.uniforms.ngT = NG_U.t; sh.fragmentShader = 'uniform float ngT;\n' + sh.fragmentShader.replace('#include <opaque_fragment>', 'outgoingLight *= 0.25 + 0.75 * step(0.55, fract(ngT * 0.8));\n#include <opaque_fragment>'); };
AVIA.customProgramCacheKey = () => 'ng_avia';
const HOOKS = []; export function ngOnMat(f) { HOOKS.push(f); for (const g in MATS) f(MATS[g]); }   // играта: нощем — dayNight.winMats (и за материалите, създадени по-късно)
export function ngMat(g) {
  if (MATS[g]) return MATS[g];
  const G = GROUPS[g], tl = new THREE.TextureLoader(), map = tl.load(BASE + g + '/' + G.atlas + '.webp'), em = tl.load(BASE + g + '/' + G.atlas + '_nosht.webp');
  for (const t of [map, em]) { t.flipY = false; t.colorSpace = THREE.SRGBColorSpace; t.anisotropy = 4; }
  const m = new THREE.MeshStandardMaterial({ name: 'nash_' + g, map, emissiveMap: em, emissive: 0xffffff, emissiveIntensity: 1, roughness: 0.85, metalness: 0 });   // emissiveIntensity > 0 — иначе three махa емисията от шейдъра; силата идва от ngN
  if (G.orm) { const o = tl.load(BASE + g + '/' + G.atlas + '_orm.webp'); o.flipY = false; m.roughnessMap = m.metalnessMap = o; m.roughness = 1; m.metalness = 1; m.envMapIntensity = 0.9; if (ENV) m.envMap = ENV; }
  const SOFT = NL_WIN && G.soft;
  m.onBeforeCompile = sh => {   // гасене с часа: прозорецът свети, докато alpha на нощната карта ≥ 1 − k
    sh.uniforms.ngK = NG_U.k; sh.uniforms.ngN = NG_U.n;
    if (SOFT) {   // nl_win: световната позиция → клетката прозорец/етаж
      sh.vertexShader = 'varying vec3 vNgW;\n' + sh.vertexShader.replace('#include <project_vertex>', '#include <project_vertex>\n vec4 ngW = vec4( transformed, 1.0 );\n#ifdef USE_INSTANCING\n ngW = instanceMatrix * ngW;\n#endif\n vNgW = ( modelMatrix * ngW ).xyz;');
      sh.fragmentShader = 'varying vec3 vNgW;\n' + sh.fragmentShader;
    }
    sh.fragmentShader = 'uniform float ngK;\nuniform float ngN;\n' + sh.fragmentShader.replace('#include <emissivemap_fragment>',
      SOFT ? '#ifdef USE_EMISSIVEMAP\n vec4 ngE = texture2D( emissiveMap, vEmissiveMapUv );\n vec3 ngC = mod( floor( vec3( vNgW.x / 3.2, vNgW.y / 3.5, vNgW.z / 3.2 ) ), 89.0 );\n float ngH = fract( sin( dot( ngC, vec3( 12.9898, 78.233, 37.719 ) ) ) * 43758.5453 );\n float ngL = dot( ngE.rgb, vec3( 0.3, 0.59, 0.11 ) );\n vec3 ngT = mix( vec3( 1.0, 0.6, 0.26 ), vec3( 1.0, 0.78, 0.48 ), fract( ngH * 7.13 ) ) * min( ngL * 1.2, 1.0 );\n totalEmissiveRadiance = mix( ngE.rgb, ngT, 0.92 ) * step( 1.0 - ngK, ngE.a ) * step( ngH, 0.3 + 0.45 * ngK ) * ngN * ' + G.soft.toFixed(2) + ';\n#endif'
      : '#ifdef USE_EMISSIVEMAP\n vec4 ngE = texture2D( emissiveMap, vEmissiveMapUv );\n totalEmissiveRadiance = ngE.rgb * step( 1.0 - ngK, ngE.a ) * ngN * ' + G.winK.toFixed(2) + ';\n#endif').replace('#include <lights_fragment_maps>', '#include <lights_fragment_maps>\n radiance *= 1.0 - 0.88 * ngN; iblIrradiance *= 1.0 - 0.8 * ngN;');   // нощем стъклото не отразява дневното небе
  };
  m.customProgramCacheKey = () => 'nash_grad_' + g + (SOFT ? '_soft' : '');
  m.userData.winK = G.winK;
  MATS[g] = m; for (const f of HOOKS) f(m);
  return m;
}
const LIST = {}, MAPS = new Map();   // MAPS: относителният път на сваления файл → [група, име]
async function list(g) { if (!LIST[g]) LIST[g] = fetch(BASE + g + '/' + GROUPS[g].json, { cache: 'no-store' }).then(r => r.json()).catch(() => []); return LIST[g]; }
export async function ngPrepare() {   // таблицата на подмените (преди зареждането на моделите); без флага — само за пътя към _svaleni
  const [gr, , ad] = await Promise.all([list('gradski'), list('neboster'), list('artdeko')]);
  const cand = new Map(); const add = (old, g, n) => { if (!cand.has(old)) cand.set(old, []); cand.get(old).push([g, n]); };
  for (const b of gr) for (const o of [].concat(b.zamenya || [])) add('blocks2/' + o, 'gradski', b.name);
  for (const [o, n] of Object.entries(NEB_ZA)) add('sky/' + o, 'neboster', n);
  for (const b of ad) for (const o of [].concat(b.zamenq || [])) { const k = String(o).replace(/\.glb$/, ''); add(k.includes('/') ? k : (/^tenement/.test(k) ? 'ny/' : 'sky/') + k, 'artdeko', b.name); }
  for (const g of Object.keys(GROUPS).filter(g => GROUPS[g].rel)) for (const b of await list(g)) for (const o of [].concat(b.zamenya || [])) add(String(o).replace(/\.glb$/, ''), g, b.name);   // zamenya — относителни пътища на свалените
  for (const b of await list('hramove')) if (!cand.has('churches/' + b.name)) add('churches/' + b.name, 'hramove', b.name);   // новите храмове (католическа, протестантска, джамия) — по своето име
  for (const [old, L] of cand) MAPS.set(old, L[hash(old) % L.length]);
  for (const [old, n] of Object.entries(BLK_ZA)) MAPS.set(old, ['gradski', n]);   // 🧱 nashi_blk
  for (const [old, n] of Object.entries(LIB_ZA)) MAPS.set(old, ['hoteli', n]);   // 🏛️ nashi_lib: курортните хотели
  if (!MAPS.has('ny/tenement-4')) for (const k of ['tenement-4', 'tenement-5', 'tenement-6']) { const L = ad.filter(b => b.rol === 'ulichna'); if (L.length) MAPS.set('ny/' + k, ['artdeko', L[hash(k) % L.length].name]); }
}
const rel = url => { const m = /assets\/(?:heavy|_svaleni)\/(.+)\.glb$/.exec(url); return m ? m[1] : null; };
export const ngHas = url => { const r = rel(url), m = MAPS.get(r); if (m && BLK_ZA[r]) return NG_BLK; if (m && LIB_ZA[r]) return NG_LIB;   /* 🏛️ nashi_lib */   /* 🧱 nashi_blk: само с флага */ return !!m && NG_ON && (!GROUPS[m[0]].t || NG_TF[GROUPS[m[0]].t]); };   // групите на т.3 — и по ?nashi_t3
export const ngOld = url => MAPS.has(rel(url)) && !BLK_ZA[rel(url)] && !LIB_ZA[rel(url)] && GROUPS[MAPS.get(rel(url))[0]].t !== 'k' && !ngHas(url) ? url.replace('assets/heavy/', 'assets/_svaleni/') : url;   // ?nashi_grad=0 / ?nashi_t3=0: свалените са в _svaleni
const BASEG = new Map();
// ⚡ авиационните светлини: всички avia_* на сградата → 1 обект (1 рисуване вместо до 10); в далечния LOD — махнати
function aviaMerge(s) {
  const L = []; s.updateMatrixWorld(true); s.traverse(o => { if (o.isMesh && /^avia/.test(o.name)) L.push(o); });
  if (L.length < 2) return s;
  const inv = new THREE.Matrix4().copy(s.matrixWorld).invert(), gs = L.map(o => { const q = new THREE.BufferGeometry(); q.setAttribute('position', o.geometry.attributes.position.clone()); if (o.geometry.index) q.setIndex(o.geometry.index.clone()); q.applyMatrix4(new THREE.Matrix4().multiplyMatrices(inv, o.matrixWorld)); return q.index ? q.toNonIndexed() : q; });
  const n = gs.reduce((a, q) => a + q.attributes.position.count, 0), pos = new Float32Array(n * 3); let k = 0; for (const q of gs) { pos.set(q.attributes.position.array, k); k += q.attributes.position.array.length; }
  const geo = new THREE.BufferGeometry(); geo.setAttribute('position', new THREE.BufferAttribute(pos, 3)); geo.computeBoundingSphere();
  for (const o of L) o.removeFromParent();
  const m = new THREE.Mesh(geo, AVIA); m.name = 'avia_all'; m.castShadow = m.receiveShadow = false; s.add(m); return s;
}
function aviaDrop(s) { const L = []; s.traverse(o => { if (o.isMesh && /^avia/.test(o.name)) L.push(o); }); for (const o of L) o.removeFromParent(); return s; }
function loadOurs(g, n, load0) {   // нашата сграда: LOD0 + LOD1 в THREE.LOD, един материал; avia_* — мигащи
  if (BASEG.has(g + n)) return BASEG.get(g + n);
  const p = Promise.all([load0(BASE + g + '/' + n + '.glb'), load0(BASE + g + '/' + n + '_lod1.glb').catch(() => null)]).then(([a, b]) => {
    const mat = ngMat(g), root = new THREE.Group(), lod = new THREE.LOD();
    const prep = s => { s.traverse(o => { if (!o.isMesh) return; if (/^avia/.test(o.name)) { o.material = AVIA; o.castShadow = false; } else { o.material = mat; o.castShadow = o.receiveShadow = true; } }); return s; };
    const l0 = aviaMerge(prep(a.scene)); lod.addLevel(l0, 0); if (b) lod.addLevel(aviaDrop(prep(b.scene)), g === 'gradski' ? 220 : 600);   // ⚡ avia: отблизо — 1 слят обект, отдалеч — без тях (по-малко рисувания)
    lod.userData.keep = true; root.add(lod); root.userData.nashiGrad = g; return root;
  });
  BASEG.set(g + n, p); return p;
}
// load0 — истинският зареждач на играта; връща gltf-подобен { scene } с копие на нашата сграда
let LOAD0 = null; export const ngSetLoader = f => { LOAD0 = f; };   // зареждачът на играта (с meshopt) — за модулите със свой GLTFLoader (civic3d)
export function ngLoad(url, load0 = LOAD0) {
  const [g, n] = MAPS.get(rel(url));
  return loadOurs(g, n, load0).then(s => { const c = s.clone(true); c.userData = { ...s.userData, url, nashiGrad: g, ngName: n }; return { scene: c, animations: [] }; });
}
export const ngMats = () => Object.values(MATS);
export const ngLoadNamed = (g, n, l0 = LOAD0) => loadOurs(g, n, l0 || LOAD0).then(s => { const c = s.clone(true); c.userData = { ...s.userData, nashiGrad: g, ngName: n }; return c; });   // наша сграда по име (industry.js)
// часът → каква част от прозорците свети: 18–20 ч — всички, към 23 ч ~65 %, 2–4 ч ~30 %, сутрин пак повече
export function ngTick(hour, t, night = 0) {
  NG_U.n.value = night;
  const h = ((hour % 24) + 24) % 24, k = h >= 18 ? 1 - Math.max(0, h - 20) * 0.09 : h < 5 ? Math.max(0.3, 0.64 - h * 0.11) : h < 8 ? 0.3 + (h - 5) * 0.2 : 1;
  NG_U.k.value = Math.max(0.3, Math.min(1, k)); NG_U.t.value = t;
}
