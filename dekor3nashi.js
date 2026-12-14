// dekor3nashi.js — 🛢️ nashi_dekor3 (14.12, ТОП ★ — по подразбиране; ?nashi_dekor3=0 — старите): НАШИТЕ модели от Темида библиотеката вместо свалените
//   В9 мините/нефтът (mine3d.js): помпата „магарешка глава“ (вместо heavy/gear/pumpjack), рафинерията, двата резервоара, кариерата
//      (вместо heavy/mines/refinery, tanks, quarry) ← dekor/industria/neft_mina
//   Д7 билбордовете (billboards3d.js BB_KIT): малък/среден/голям/мега + въртящият се тривижън ← dekor/grad/bilbordove
//   Д8 3D емблемите на марките над офиса (game.js logoLoad, brand-logo3d / logo-glow) ← dekor/grad/emblemi
// Файловете: assets/nashi/dekor3/*_web.glb (EXT_meshopt_compression → MeshoptDecoder; config.js го закача и глобално на GLTFLoader).
// Всички — Y нагоре, лицето към +Z, метри (истински размер), основата y = 0, центърът в (0, 0).
export const DK3_ON = new URLSearchParams(location.search).get('nashi_dekor3') !== '0';   // ТОП ★ 14.12 — по подразбиране; ?nashi_dekor3=0 — старите
const DIR = 'assets/nashi/dekor3/';

// ---------------- В9 мините/нефтът ----------------
// помпата: празни възли-пивоти beam (−0,6; 5; 0), crank (0,9; 2; 0), pitman (0,9; 5; 0), uzda (−3,65; 1,95; 0); 8,45 м дълга → мащаб 1
export const DK3_JACK = DIR + 'pompa_magareshka_web.glb';
export const DK3_MINES = {
  refinery: DIR + 'rafineria_web.glb',          // 13,84 × 18,6 × 10,4 м; факелът — горелката на (5,8; 18,6; 4,3)
  tankBig: DIR + 'rezervoar_golyam_web.glb',    // Ø 14 × 10 м (16,2 × 11,3 × 15,6 с парапета)
  tankSmall: DIR + 'rezervoar_malak_web.glb',   // Ø 5 × 6 м (6,95 × 7,14 × 6,44)
  quarry: DIR + 'kariera_web.glb',              // 32,4 × 5,4 × 30,1 м; основата y = −0,2
};
export const DK3_FLARE = [5.8, 18.6, 4.3];   // горелката на факела на рафинерията (в метрите на модела)

// ---------------- Д7 билбордовете ----------------
// face/hide — мрежата на платното `reklama` (лице + гръб, UV 0–1); без sink (стълбът стои на земята); slatW — стъпката на ламелите (1 м)
export const DK3_BB_KIT = {
  small: { url: DIR + 'bilbord_malak_web.glb', face: 'reklama', hide: ['reklama'], axis: 'z', faceW: 1.4 },
  medium: { url: DIR + 'bilbord_sreden_web.glb', face: 'reklama', hide: ['reklama'], axis: 'z', faceW: 6 },
  large: { url: DIR + 'bilbord_golyam_web.glb', face: 'reklama', hide: ['reklama'], axis: 'z', faceW: 12 },
  mega: { url: DIR + 'bilbord_mega_web.glb', face: 'reklama', hide: ['reklama'], axis: 'z', faceW: 24, surface: true },
  rotating: { url: DIR + 'bilbord_vartyasht_web.glb', slats: true, slatW: 1, axis: 'z', faceW: 9 },   // ламели 1…9 (лица <i>_0/1/2), анимация vartene
};

// ---------------- Д8 емблемите ----------------
// industrial / titan / atlas / horizon / imperial / custom; материалът svetlina_<марка> е с emissiveTexture → logo-glow го пали нощем
export const dk3LogoUrl = k => `${DIR}emblema_${k}_web.glb`;
