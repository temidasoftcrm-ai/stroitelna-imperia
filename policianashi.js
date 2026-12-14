// policianashi.js — 🚓 nashi_policia (ТОП ★ 14.12, ПО ПОДРАЗБИРАНЕ; ?nashi_policia=0 — старите pol-* / car-polsuv):
// полицейските коли → НАШИТЕ от Темида библиотеката (~/3D_biblioteka/nashi/prevozni/sluzhebni/policia, само четене; копията — assets/nashi/policia/, LOD2 _web)
//   • strazh22 — патрулка ЕС/БГ (сини буркани) · dozor22 — РУ (червено/синьо) · patrul22 — САЩ black & white (червено/синьо + бял siren_C)
//   • трафикът (vehmodels.js EMERG Police_Sedan + Police_SUV) — по региона на града (userData.polReg → game.js polVariants)
//   • паркингът пред участъка (services3d.js SVC_CARS) · оперативните карти (ops3d.js / opskit.js — пътищата cars/pol-*, car-polsuv)
// Механизмът — като линейките (nashiind.js): шаблонът веднъж, всеки път копие; тялото се слива (tehnikanashi.js bake) — без siren_* / lamp_* / lampa_drl,
// те остават отделни: сирените мига vehmodels.js realSirens (siren_L/L1 ↔ siren_R/R1, цветовете — от glTF extras col), фаровете/стоповете — истинските lamp_*.
import { GLTFLoader } from 'three/addons/loaders/GLTFLoader.js';
import { bake } from './tehnikanashi.js';

export const NP_ON = new URLSearchParams(location.search).get('nashi_policia') !== '0';
const D = 'assets/nashi/policia/';
// ключ → [файл, дължина (м) — merki_model.L от .json]
export const NP_CAR = { strazh22: [D + 'strazh22_lod2_web.glb', 4.753], dozor22: [D + 'dozor22_lod2_web.glb', 4.753], patrul22: [D + 'patrul22_lod2_web.glb', 4.836] };
// регионите (carRegion в game.js: bg | eu | ru | am | xx); останалите — strazh22
export const NP_REG = { strazh22: ['bg', 'eu', 'xx'], dozor22: ['ru'], patrul22: ['am'] };
export const NP_SVC = { am: ['patrul22'], ru: ['dozor22'], eu: ['strazh22'], bg: ['strazh22'], xx: ['strazh22'] };
// старите файлове → нашите (ops карти)
export const NP_MAP = { 'pol-logan': 'strazh22', 'pol-duster': 'dozor22', 'pol-vaz': 'dozor22', 'pol-volga': 'dozor22', 'pol-charger': 'patrul22', 'pol-nypd': 'patrul22', 'pol-suburban': 'patrul22', 'pol-belasco': 'patrul22', 'pol-interceptor': 'patrul22', 'pol-crownvic': 'patrul22', 'car-polsuv': 'patrul22' };
export const npUse = k => NP_ON && !!NP_CAR[k];
// път към стар модел (assets/heavy/cars/[sirens/]pol-*.glb) → ключът на нашия или null
export const npKeyOf = url => { if (!NP_ON) return null; const m = /assets\/heavy\/cars\/(?:sirens\/)?([\w-]+)\.glb$/.exec(url || ''); return m && NP_MAP[m[1]] || null; };

// сливане: всичко освен сирените, фаровете/стоповете/мигачите и дневните светлини → няколко общи материала (36 меша → ~6 + лампите)
const KEEP = /^(siren_|lamp_|lampa_drl)/;
function npPrep(sc) {
  const keep = []; sc.traverse(o => { if (KEEP.test(o.name) && !keep.some(([q]) => q === o.parent)) keep.push([o, o.parent]); });   // възлите са деца на корена „strazh22“ (не на сцената)
  for (const [o] of keep) o.removeFromParent();
  bake(sc, [], {});
  for (const [o, par] of keep) par.add(o);
  sc.traverse(m => { if (m.isMesh) m.castShadow = false; });
  sc.userData.nashiPol = 1; return sc;
}
const L = new GLTFLoader(), CACHE = {};   // config.js закача meshopt на всеки GLTFLoader
export function npLoad(k) {
  const f = NP_CAR[k]; if (!f) return Promise.reject(new Error('nashi_policia: няма ' + k));
  const p = CACHE[k] || (CACHE[k] = L.loadAsync(f[0]).then(g => npPrep(g.scene)));
  return p.then(sc => ({ scene: sc.clone(true), animations: [] }));
}
// за ops картите: нашият вместо стария файл (или null — тогава старият)
export const npLoadUrl = url => { const k = npKeyOf(url); return k ? npLoad(k) : null; };
