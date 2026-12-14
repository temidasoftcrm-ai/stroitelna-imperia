// jpnashi.js — 🇯🇵🏡 nashi_jp (ТОП 14.12 — по подразбиране; ?nashi_jp=0 — старите): НАШИТЕ японски сгради (tokyo-look / dubai-look / sg-look) и вилата (luxury-villa)
// Копията — assets/nashi/yaponia/ (от ~/3D_biblioteka/nashi/sgradi/yaponia_si) и assets/nashi/vili/ (от sgradi/vili_si):
//   jp-trad → yap_tradicionna, jp-home1/2/3 → yap_kashta_1/2/3, jp-modern → yap_moderna, jp-narrow → yap_tesna, jp-neon → yap_neon (табелите tabela_1..8)
//   dream-villa → vila_lux (20,8 × 12 × 20,1 м; лицето/входът към +Z)
// Нашите са в метри, Y нагоре, лицето към +Z, опора долу в средата; 1 материал — атлас (ден) + нощна карта (emissiveTexture). JP_H / REAL_BLD остават (вписват височината).
// _web.glb са с meshopt — config.js закача MeshoptDecoder на всеки GLTFLoader.
export const JPN_ON = new URLSearchParams(location.search).get('nashi_jp') !== '0';
const D = 'assets/nashi/yaponia/';
const JP = { 'jp-trad': 'yap_tradicionna', 'jp-home1': 'yap_kashta_1', 'jp-home2': 'yap_kashta_2', 'jp-home3': 'yap_kashta_3', 'jp-modern': 'yap_moderna', 'jp-narrow': 'yap_tesna', 'jp-neon': 'yap_neon' };
// пътят на японската сграда по ключа (без флага — старият)
export const jpnUrl = n => JPN_ON && JP[n] ? D + JP[n] + '_web.glb' : `assets/heavy/asia/${n}.glb`;
export const jpnVillaUrl = () => JPN_ON ? 'assets/nashi/vili/vila_lux_web.glb' : 'assets/heavy/houses/dream-villa.glb';
// маркира нашата сцена (prepNightFloors и др. „кърпежи“ я прескачат: userData.nashiGrad)
export function jpnMark(root, grp) { if (JPN_ON && root) root.userData.nashiGrad = grp; return !!(JPN_ON && root); }
// нощта — като nnyNight(): нощната карта светва (emissive бяло, сила 0 — играта я вдига: winMats → нощ × winK)
export function jpnNight(root, onMat, winK = 0.9) {
  const seen = new Set(); root.traverse(o => { if (!o.isMesh) return;
    for (const m of [].concat(o.material)) { if (!m || seen.has(m) || !m.emissiveMap) continue; seen.add(m); m.emissive.setRGB(1, 1, 1); m.emissiveIntensity = 0; m.userData.winK = winK; m.userData.jpn = 1; if (onMat) onMat(m); } });
  return [...seen];
}
// villaGlow() е в мерките на стария модел (височина ≈ 0,94 ед.; 1 ед. ≈ 11,5 м): за нашата (в метри) кутията се свива с s = H / 0,94 —
// лампите/петната се строят в старите мерки, после групата им се мащабира × s (b.s) — всички числа излизат × s
export function jpnVillaBox(b, root) {
  b.s = 1; if (!(JPN_ON && root.userData.nashiGrad)) return b;
  const s = (b.max.y - b.min.y) / 0.94; if (!(s > 0)) return b; b.min.divideScalar(s); b.max.divideScalar(s); b.s = s; return b;
}
