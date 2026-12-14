// dekor4nashi.js — 🧺 nashi_dekor4 (14.12, ТОП ★ — по подразбиране; ?nashi_dekor4=0 — старите): НАШИТЕ модели от Темида библиотеката вместо свалените
//   В10 сергиите на пазара (markets.js): stall-a → sergia_tenta, stall-b → sergia_darvena ← dekor/grad/sergii
//   Д12 дворът на склада (whmats.js): тухли/керамични блокове, цимент, дъски, стомана, пясък/чакъл (биг-бег), кашон ← dekor/stroitelstvo
//   Е1 планините (mtn.js → курортът, магистралата, пейзажът): peak → planina_vrah, far1 → planina_hrebet_1, far2 → planina_hrebet_2 ← priroda/planini
// Файловете: assets/nashi/dekor4/*_web.glb (EXT_meshopt_compression + KHR_mesh_quantization → MeshoptDecoder; config.js го закача глобално на GLTFLoader).
// Всички — Y нагоре, лицето към +Z, метри (истински размер), основата y = 0, центърът в (0, 0).
import * as THREE from 'three';
export const DK4_ON = new URLSearchParams(location.search).get('nashi_dekor4') !== '0';   // ТОП ★ 14.12 — по подразбиране; ?nashi_dekor4=0 — старите
const DIR = 'assets/nashi/dekor4/';

// ---------------- В10 сергиите ----------------
// 3,3 × 2,5 × 2,1 м (тента, раиран навес + дини) и 3,24 × 2,78 × 2,41 м (дървена, двускатно покривче); без текстури → market-bake ги слива
export const DK4_STALL = { 'stall-a.glb': DIR + 'sergia_tenta_web.glb', 'stall-b.glb': DIR + 'sergia_darvena_web.glb' };

// ---------------- Д12 складът ----------------
export const DK4_WH = {
  bricks: DIR + 'palet_tuhli_web.glb',               // 1,0 × 1,04 × 1,2 м
  bricks2: DIR + 'palet_keramichni_blokove_web.glb', // 1,0 × 1,1 × 1,2 м (през палет с тухлите)
  cement: DIR + 'palet_cement_chuvali_web.glb',      // 1,0 × 0,86 × 1,2 м
  wood: DIR + 'paket_daski_3m_web.glb',              // 0,97 × 0,5 × 3,05 м
  steel: DIR + 'paket_stomana_profili_web.glb',      // 0,48 × 0,46 × 6,0 м
  sand: DIR + 'bigbag_pyasak_web.glb',               // 1,03 × 1,34 × 1,2 м; пясъкът отгоре — възел pyasak (чакълът: оцвети само него)
  box: DIR + 'kashon_mebeli_web.glb',                // 1,0 × 0,7 × 0,8 м
};

// ---------------- Е1 планините ----------------
// един меш teren, затворен с дъно, цвят във върховете (COLOR_0), ръбът на y = 0
export const DK4_MTN = { peak: DIR + 'planina_vrah_web.glb', far1: DIR + 'planina_hrebet_1_web.glb', far2: DIR + 'planina_hrebet_2_web.glb' };

// KHR_mesh_quantization: позициите/нормалите са Int16/Int8 normalized — applyMatrix4 върху тях ги реже до ±1. Преди печене → Float32.
const GETC = ['getX', 'getY', 'getZ', 'getW'];
export function dk4Dequant(geo) {
  for (const n of Object.keys(geo.attributes)) { const a = geo.attributes[n];
    if (!a.isInterleavedBufferAttribute && !a.normalized && a.array instanceof Float32Array) continue;
    const f = new Float32Array(a.count * a.itemSize); for (let i = 0; i < a.count; i++) for (let c = 0; c < a.itemSize; c++) f[i * a.itemSize + c] = a[GETC[c]](i);
    geo.setAttribute(n, new THREE.BufferAttribute(f, a.itemSize)); }
  return geo;
}
