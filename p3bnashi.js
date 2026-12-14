// p3bnashi.js — 🏛️🚇🏖️ П3б (ТОП 14.12, потребителят — ПО ПОДРАЗБИРАНЕ; ?nashi_p3b=0 — старите, свалените): НАШИТЕ сгради от Темида библиотеката
// (~/3D_biblioteka/nashi/sgradi/{rim_si,metro_si,kurort_si}, само четене; копията _web (meshopt) — assets/nashi/{rim,metro,kurort}).
// В метри, Y нагоре, лицето към +Z, опора долу в средата; атлас ден/нощ (нощта — emissiveMap).
//   Рим (romenear.js ROME_FILES/IT_FILES): 7-те италиански сгради → rim_*; romePrep() не ги пребоядисва (p3bOurs)
//   Метрото (tender3d.js buildMetro): входът metro/entrance → metro_vhod (×1,07; нощем светят табелите/навесът)
//   Курортът (resortview.js RESORT_LM.dubrovnik): Дубровник → kurort_star_grad, рифовете/фарът → kurort_far
// Джиповете (cv-uaz / cv-wrangler) — под nashi_koli2 (prevozninashi.js PN_CV).
export const P3B_ON = new URLSearchParams(location.search).get('nashi_p3b') !== '0';
const D = 'assets/nashi/';
// ключ в romenear.js → пълен път (romenear/game.js зареждат пълните пътища направо — u.startsWith('assets/'))
export const P3B_RIM = P3B_ON ? { 'it-sf-hotel': D + 'rim/rim_hotel_web.glb', 'it-sf-palazzo3': D + 'rim/rim_palazzo_tesen_web.glb', 'it-sf-store': D + 'rim/rim_magazin_web.glb',
  'it-corner-shop': D + 'rim/rim_aglov_magazin_web.glb', 'it-palazzo-big': D + 'rim/rim_palazzo_golyam_web.glb', 'it-palazzo-small': D + 'rim/rim_palazzo_malak_web.glb',
  'it-townhouse-terracotta': D + 'rim/rim_kashta_terakota_web.glb' } : {};
// само подмяна на съществуващите ключове (ROME_FILES няма ъгловия магазин и големия палацо — да не се теглят излишно в Рим)
export const p3bOver = F => { for (const k in F) if (P3B_RIM[k]) F[k] = P3B_RIM[k]; return F; };
export const p3bOurs = k => !!P3B_RIM[String(k).replace(/#\d$/, '')];
export const P3B_METRO = P3B_ON ? D + 'metro/metro_vhod_web.glb' : null;   // 9,3 м → ×1,07 спрямо стария
export const P3B_KURORT = P3B_ON ? { dubrovnik: D + 'kurort/kurort_star_grad_web.glb', grebeni: D + 'kurort/kurort_far_web.glb' } : {};
