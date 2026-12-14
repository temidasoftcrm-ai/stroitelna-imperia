// zalinashi.js — 🏟️🪑 nashi_zali (14.12, ТОП — по подразбиране; ?nashi_zali=0 — старите Sketchfab): НАШИТЕ модели от Темида библиотеката
// (sgradi/stadioni_si, dekor/zali_si, dekor/mebeli) вместо свалените — _web.glb (meshopt; атласите/текстурите са вградени):
//   • стадионите на световното и търговете (stadiums.js STADIUMS, tender3d.js campnou/olympia) → assets/nashi/stadioni/stadion_<град>_nash_web.glb;
//     нощем — вградената нощна карта (emissiveMap; emissiveFactor в GLB е 0 → тук emissive = бяло, силата ≈ 1,3 × нощта, tender3d update);
//   • седалковият лифт (liftmodel.js loadLift) — възлите със старите имена (St Bois, St Plateforme Bas, Pil Haut, 06);
//   • залата за пресконференции / Кабинетът / срещата на върха (presrooms.js loadPR): вързаната завеса, мраморната камина, знамето на стойка,
//     райската птица (и в Директорската зала — directors3d.js);
//   • столовете на борда (directors3d.js CHAIRS, coopsummit.js) — всички гледат към +Z (ry 0), без drop;
//   • трезорът и бонусът (money3d.js) — пачка „100 империала“, златно кюлче, купчини.
// Наградите (статуетките на директорите) НЕ са тук — остават оригиналните.
import * as THREE from 'three';
import { GLTFLoader } from 'three/addons/loaders/GLTFLoader.js';
import { MeshoptDecoder } from 'three/addons/libs/meshopt_decoder.module.js';

export const ZN_ON = new URLSearchParams(location.search).get('nashi_zali') !== '0';
let ldr = null;
// зареждач с meshopt — чете и нашите (_web), и старите (без компресия) файлове
// квантуваните (нашите _web) → Float32 веднага след зареждането: кодът на играта „пече“ и слива геометрии (directors3d mergeStatic,
// liftmodel, money3d) — с нормирани/преплетени атрибути сливането пада, а печенето реже до [−1, 1]
export const znLoader = () => ldr || (ldr = new GLTFLoader().setMeshoptDecoder(MeshoptDecoder).register(parser => ({ name: 'zn_deq',
  afterRoot(res) { if (!(parser.json.extensionsUsed || []).includes('KHR_mesh_quantization')) return null; const seen = new Set();
    for (const sc of res.scenes || [res.scene]) sc.traverse(o => { if (o.isMesh && !seen.has(o.geometry)) { seen.add(o.geometry); znDeq(o.geometry); } }); return null; } })));
const Z = 'assets/nashi/zali/', S = 'assets/nashi/stadioni/';

// стар файл → наш (само с флага)
const MAP = {
  'assets/heavy/stadium2/sf-bernabeu.glb': S + 'stadion_madrid_nash_web.glb',
  'assets/heavy/stadium2/sf-stadefrance.glb': S + 'stadion_pariz_nash_web.glb',
  'assets/heavy/stadium2/sf-maracana.glb': S + 'stadion_rio_nash_web.glb',
  'assets/heavy/stadium2/sf-bombonera.glb': S + 'stadion_buenosayres_nash_web.glb',
  'assets/heavy/stadium2/sf-azteca.glb': S + 'stadion_meksiko_nash_web.glb',
  'assets/heavy/stadium/campnou.glb': S + 'stadion_barselona_nash_web.glb',
  'assets/heavy/stadium/olympia.glb': S + 'stadion_berlin_nash_web.glb',
  'assets/heavy/lift/lift.glb': Z + 'lift_sedalkov_web.glb',
  'assets/heavy/presroom/curtain-tied.glb': Z + 'zavesa_vurzana_web.glb',
  'assets/heavy/presroom/fireplace.glb': Z + 'kamina_mramor_web.glb',
  'assets/heavy/presroom/flag-ru.glb': Z + 'zname_stoyka_web.glb',
  'assets/heavy/plants/paradise.glb': Z + 'saksia_rayska_ptica_web.glb',
  'assets/heavy/chairs/sf-ch-renend.glb': Z + 'stol_kozhen_cheren_web.glb',
  'assets/heavy/chairs/sf-ch-tsawodi.glb': Z + 'stol_ofis_kafyav_web.glb',
  'assets/heavy/chairs/sf-ch-tufted.glb': Z + 'stol_kapitoniran_web.glb',
  'assets/heavy/chairs/sf-ch-grey.glb': Z + 'stol_09_ofis_na_kolelca.glb',   // библиотечният офис стол на колелца (без _web)
  'assets/heavy/chairs/sf-ch-baroque.glb': Z + 'stol_barokov_byal_web.glb',
  'assets/heavy/chairs/sf-ch-throne.glb': Z + 'tron_rezban_web.glb',
  'assets/heavy/money/money-bundle.glb': Z + 'pari_pachka_web.glb',
  'assets/heavy/money/gold-bar.glb': Z + 'zlatno_kyulche_web.glb',
  'assets/heavy/money/money-stacks.glb': Z + 'pari_kupchini_web.glb',
};
export const znUrl = url => (ZN_ON && MAP[url]) || url;
export const znIs = url => ZN_ON && !!MAP[url];
export const ZN_MAP = MAP;   // за проверки (__dbg / grep)

// directors3d.js CHAIRS: нашите гледат към +Z (ry 0), без излишни части (drop); авторът — Темида
export function znChairs(CHAIRS) {
  if (!ZN_ON) return;
  for (const C of Object.values(CHAIRS)) { C.ry = 0; delete C.drop; C.by = 'Темида'; }
}
// стадион (tender3d.js placeGlb each): нашият материал носи нощната карта → бяла емисия, силата — по нощта (znStadNight)
export function znStadMat(m, set) {
  const M = m.material; if (!M || !M.emissiveMap || !/^stadion_.*_nash$/.test(M.name || '')) return;
  M.emissive.set(0xffffff); M.emissiveIntensity = 0; set.add(M);
}
export function znStadNight(set, night) { for (const M of set) M.emissiveIntensity = 1.3 * night; }
// лифтът: горната станция при liftPart('top', 24) излизаше ~38 м широка (14 × 8,9 м в модела) — по-широка от пистата (26 м);
// с ограничение 28 м по хоризонталата горната и долната станция са в един мащаб (~×2)
export const ZN_LIFT_MAXW = 28;
// нашите _web са квантувани (KHR_mesh_quantization: позициите — нормирани int16, мащабът е във възела). Кодът, който „пече“
// matrixWorld в геометрията (liftmodel collect, money3d one), би отрязал стойностите до [−1, 1] → преди това — към Float32
export function znDeq(geo) {
  const G = ['getX', 'getY', 'getZ', 'getW'];
  for (const k of Object.keys(geo.attributes)) {
    const a = geo.attributes[k]; if (!a.isInterleavedBufferAttribute && !a.normalized && a.array instanceof Float32Array) continue;
    const n = a.count, s = a.itemSize, f = new Float32Array(n * s);
    for (let i = 0; i < n; i++) for (let c = 0; c < s; c++) f[i * s + c] = a[G[c]](i);   // getX… връщат денормираните стойности (и за преплетените)
    geo.setAttribute(k, new THREE.BufferAttribute(f, s));
  }
  return geo;
}
