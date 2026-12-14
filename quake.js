// quake.js — 🌍 ЗЕМЕТРЕСЕНИЕ (флаг 'quake' в Лабораторията; за тест в играта — ?quake=1). Без флага — нищо (createQuake връща празни функции).
// 1) Трусът: рядко (~1 път на 1–2 игрови години) и само в сеизмичните градове (SEISMIC); сила 4,5–7 по Рихтер. Камерата се клати 3–6 s
//    (по-силно при по-голяма сила), тътен (Web Audio: нискочестотен шум + суб-тон + дрънчене; гръм при срутването), прах (спрайтове).
// 2) Падат 3–8 ЧУЖДИ сгради (фоновите квартали по плана — InstancedMesh, cityplan2-3d.js hideBlocks с ключ 'quake') около епицентъра;
//    сградите на играча (парцелите с обект, централата) — никога. На мястото им — руина (ВРЕМЕННО: изгорелите v2 „прашасани“ — zemetrnashi.js).
// 3) Спешна карта „Земетресение — X по Рихтер“ (opsquake.js, по модела на ops мисиите: opskit.js + KINDS.quake, регистриран тук):
//    екипи 🦺 спасители с кучета, 🚑 линейки, 🚜 сапьори и багери, 🏗️ автокран, 🚒 пожарникари (теч на газ). Таймерът: всяка минута
//    под руините намалява шанса — колкото по-бързо, толкова повече спасени. Общината плаща за спасяването (по спасените и бързината).
// 4) После — поръчка за възстановяване на всяка паднала сграда (собствениците / общината): приемаш → опашка (по една на бригада),
//    материалите се плащат етап по етап, наградата — при предаването; бонус за бързина, неустойка за закъснение. Отказаната — градът
//    я разчиства сам след няколко дни (без пари за теб), както при fire-ruins.
// Записът: S.quake = { act: мисия | null, next: ден, done: [{ city, mag, saved, lost, pay, d }], recs: [руина/поръчка], seq }
//   руина: { id, q (мисия), city, x, z, h, wid, half, yaw, k, t0, own, st: 'rescue'|'offer'|'queue'|'work'|'done'|'declined', reward, mat, days, … }
// deps: { S(), cityId(), cityName(id?), day(), pv(), lots(), hq(), toast(t, kind, onClick), modal(t, html, buttons), fly(x, z), save(),
//         econ(), crews() → брой бригади, lv(), Sound, muted(), target() → Vector3, addXp(n), addRep(d), region() → 'eu'|'us' }
import * as THREE from 'three';
import { GLTFLoader } from 'three/addons/loaders/GLTFLoader.js';
import { feature } from './lab/feature.js';
import { KINDS } from './opskinds.js';
import { fitRuin, ruinKind } from './firesim.js';
import { ZM, zmRuin, zmTemp, zmDust, zmFoot, zmFit, zmParts, zmKup, zmMast, zmCone, zmAim, zmGlow, zmLampOn, zmHeads } from './zemetrnashi.js';   // нашите срутени (ТОП 14.12): мащаб по отпечатъка, етапи ostatak / kup
import { t as tr } from './i18n.js';
import { playSiren } from './vehmodels.js';   // 🚓🚒🚑 градските служби: сирената според разстоянието до камерата (общото ограничение с incidents.js)
import { S3_ON, s3Ping } from './sfx3.js';   // 🔊 sfx-batch3: хидравличният чук при разчистването на руината (тихо, само отблизо)

export const QZ_ON = feature('quake') || new URLSearchParams(location.search).get('quake') === '1';

// сеизмичност: [колко често (1 ≈ веднъж на ~1,4 г.), най-голямата сила]. Неизброените — почти никога (0,02); Берлин, Лондон, Амстердам — 0,005.
export const SEISMIC = {
  tokyo: [1, 7], losangeles: [1, 7], mexicocity: [1, 7], istanbul: [1, 7], athens: [0.9, 6.8], skopje: [0.8, 6.6], ankara: [0.6, 6.6], izmir: [0.9, 6.8],
  bucharest: [0.8, 6.8], constanta: [0.4, 6], sofia: [0.65, 6.5], pernik: [0.6, 6.2], blg: [0.55, 6.3], plovdiv: [0.4, 6], stz: [0.3, 5.8], sliven: [0.25, 5.6], haskovo: [0.25, 5.6], kardzhali: [0.25, 5.6],
  rome: [0.55, 6.2], milan: [0.15, 5.4], thessaloniki: [0.6, 6.4], nis: [0.3, 5.8], belgrade: [0.25, 5.6], edirne: [0.3, 5.8], antalya: [0.5, 6.2], bodrum: [0.6, 6.4], marmaris: [0.5, 6.2],
  santorini: [0.6, 6.4], mykonos: [0.4, 6], dubrovnik: [0.45, 6.2], amalfi: [0.4, 6], lima: [0.9, 7], santiago: [0.9, 7], bogota: [0.6, 6.6], quito: [0.8, 6.8], tehran: [0.8, 6.8],
  seoul: [0.15, 5.4], beijing: [0.3, 6], shanghai: [0.12, 5.2], hongkong: [0.12, 5.2], taipei: [0.9, 7], manila: [0.8, 6.8], jakarta: [0.7, 6.6], sydney: [0.05, 5], vegasstrip: [0.2, 5.6],
  berlin: [0.005, 4.8], london: [0.005, 4.8], amsterdam: [0.005, 4.8], hague: [0.005, 4.8], rotterdam: [0.005, 4.8], paris: [0.01, 4.8],
};
const seis = id => SEISMIC[id] || [0.02, 5];

// ---------- логиката на мисията (KINDS.quake — opskit.js рисува панела по нея) ----------
const TEAMS0 = {
  svc: { ico: '🚓', nm: 'Градски служби — на място', job: 'полиция, пожарна и линейка на града — безплатно; полицията отцепва района: екипите стигат с 10% по-бързо', k: 0, eta: 0 },   // идват сами, още при труса
  sar: { ico: '🦺', nm: 'Спасители с кучета', job: 'търсят затрупаните — кучетата душат и лаят, екипът копае на ръка', k: 0.16, eta: 0.1 },
  med: { ico: '🚑', nm: 'Линейки', job: 'първа помощ на място и болница за извадените', k: 0.12, eta: 0.08 },
  dig: { ico: '🚜', nm: 'Сапьори и багери', job: 'разчистват развалините и стигат до дълбоко затрупаните', k: 0.18, eta: 0.18 },
  crane: { ico: '🏗️', nm: 'Автокран', job: 'вдига тежките плочи — бързо до хората под тях', k: 0.2, eta: 0.25 },
  fire: { ico: '🚒', nm: 'Пожарникари', job: 'затварят газта и гасят пожарите след труса', k: 0.1, eta: 0.07 },
  light: { ico: '💡', nm: 'Прожектори', job: 'осветителни кули и камион с прожектори — светват при здрач; без тях нощем спасяването е с 30% по-бавно', k: 0.06, eta: 0.12 },
};
// 🌙 нощта на мястото: часът при труса (m.h0; 0 = полунощ) + изминалото време. 0 — ден, 1 — нощ; здрачът 18:30–20:00, зората 5:00–6:30
export const qzHour = m => ((m.h0 ?? 12) + m.t * (m.hpd || 24)) % 24;   // hpd — часове на игрови ден (денонощието трае CYCLE_DAYS дни → 24 / CYCLE_DAYS)
export const qzNight = m => { const h = qzHour(m); return h >= 20 || h < 5 ? 1 : h >= 18.5 ? (h - 18.5) / 1.5 : h < 6.5 ? (6.5 - h) / 1.5 : 0; };
export const qzLit = m => m.teams.light && m.teams.light.st === 'onsite' && qzNight(m) > 0.3;   // прожекторите светят
const WINDOW = 2.6, FADE = 4.5, KEEP = 0.3;   // дни: след WINDOW под руините не остава жив; FADE — без решение; KEEP — картата стои след края
export const QUAKE_KIND = {
  nm: 'Земетресение', ico: '🌍', area: 'Срутени сгради', fade: FADE,
  teams: Object.fromEntries(Object.entries(TEAMS0).map(([k, T]) => [k, { ...T, cost: 0 }])),   // цените — по мисията (api.teamsOf)
  choices: {
    report: { ico: '📋', nm: 'Предай операцията на общината', k: 0, out: 'deal' },
    tents: { ico: '⛺', nm: 'Предай — и палатки, храна и вода за семействата', k: 0.06, out: 'deal' },
  },
  decisions: [
    { id: 'order', ico: '🐕', title: 'Къде да търсят първо?', pick: true, when: m => m.teams.sar.st === 'onsite' && m.buried > 0.5,
      opts: [{ k: 'near', ico: '📍', nm: 'Най-близо до повърхността', txt: 'най-много хора за час, дълбоките чакат' },
        { k: 'voices', ico: '🔊', nm: 'Където се чуват гласове', txt: 'кучетата и тишината — средно бързо, по-малко загубени' },
        { k: 'deep', ico: '🧱', nm: 'Под тежките плочи', txt: 'бавно без багери и кран — с тях спасява най-застрашените' }] },
    { id: 'gas', ev: true, ico: '🔥', title: 'Теч на газ в руините!', when: m => m.event && m.event.id === 'gas', txt: m => m.teams.fire.st === 'onsite' ? 'Пожарникарите са на място.' : 'Пожарникарите не са на място — може да пламне.',
      opts: [{ k: 'shut', ico: '🛑', nm: 'Спри газта за целия квартал', costK: 0.04, txt: 'опасността изчезва веднага; кварталът — без газ', apply: m => { m.gas = 'off'; } },
        { k: 'wait', ico: '🚒', nm: 'Пожарникарите да затворят крана', txt: 'безплатно — ако са на място; иначе рискуваш пожар', apply: m => { m.gasWait = true; if (m.teams.fire.st === 'onsite') m.gas = 'off'; } }] },
    { id: 'after', ev: true, ico: '〰️', title: 'Вторичен трус!', when: m => m.event && m.event.id === 'after', txt: () => 'Руините се свличат. Екипите са върху тях.',
      opts: [{ k: 'pull', ico: '↩️', nm: 'Изтегли екипите за малко', txt: 'безопасно; търсенето спира за ~3 часа', apply: m => { m.pauseTill = m.t + 0.13; } },
        { k: 'keep', ico: '💪', nm: 'Продължавайте', txt: 'няма загубено време, но спасител може да пострада', apply: m => { if (Math.random() < 0.5) { m.hurt = (m.hurt || 0) + 1; m.log.unshift({ t: m.t, txt: '🩹 Спасител е ранен от свличането — откаран е с линейка.' }); } } }] },
  ],
  phases: { calm: '🌍 Трусът мина — хора под руините', active: '🦺 Спасителна операция', resolved: '✅ Операцията приключи' },
  stats(m, B) {
    const under = m.buried + m.found, sec = Math.max(0, WINDOW - m.t), hrs = Math.round(sec * (m.hpd || 24));
    return [['🧱 Под руините', under / Math.max(1, m.total) * 100, under > m.total * 0.5 ? '#ff6b6b' : under > 0.5 ? '#ffd54a' : '#5fe39a'],
      `${tr('🌍 Сила: <b>{0}</b> по Рихтер · 🏚️ срутени сгради: {1}', [m.mag.toFixed(1), m.n])}`,
      `${tr('🆘 Под руините: <b>{0}</b> (открити: {1}) · ✅ спасени: {2} · ✖️ загинали: {3}', [Math.round(under), Math.round(m.found), Math.round(m.rescued), Math.round(m.lost)])}`,
      m.recov ? tr('⏱️ Търсенето приключи на {0}-ия час', [Math.round(m.recovT * (m.hpd || 24))]) : tr('⏱️ Още ~{0} ч, докато има шанс за затрупаните', [hrs]),
      `${{ none: '🟢 Газ: няма теч', leak: '🟠 Газ: ТЕЧ!', fire: '🔴 Газ: ПОЖАР в руините', off: '🟢 Газ: спряна', out: '🟢 Газ: пожарът е угасен' }[m.gas]} · 🚜 ${tr('разчистено {0}%', [Math.round(m.clear)])}`,
      qzNight(m) > 0.3 ? (qzLit(m) ? tr('💡 Нощ ({0} ч) — прожекторите светят', [Math.floor(qzHour(m))]) : tr('🌙 Нощ ({0} ч) без прожектори — спасяването е по-бавно (−30%)', [Math.floor(qzHour(m))])) : tr('☀️ Часът на мястото: {0} ч', [Math.floor(qzHour(m))]),
      tr('💶 Общината плаща: до <b>{0}</b> (по спасените и бързината)', [B(m.fee * 1.25)])];
  },
};
KINDS.quake = QUAKE_KIND;   // opskit.js взима K = KINDS[m.k] (ico, stats, phases, decisions, choices) — регистрираме отвън, без да пипаме opskinds.js

// сумите: спасяването ~ (30 хил. + 20 хил. × ниво) × силата; възстановяването на сграда ~ (35 хил. + 3,5 хил. × височината) — съразмерни с пожарите (fire-fair)
export const qzFee = (lv, mag) => Math.round((30000 + 20000 * Math.min(lv, 25)) * (1 + (mag - 4.5) * 0.3) / 1000) * 1000;
const STAGES = [['🚜 Разчистване', 0.3, 0.2], ['🏗️ Конструкция', 0.5, 0.55], ['🎨 Фасада', 0.2, 0.25]];   // [име, дял от дните, дял от материалите]
const OWNERS = ['Етажната собственост на блок {0}', 'Собствениците на блок {0}', 'Общината (блок {0})', 'Жилищната кооперация „{0}“'];
const fmt = n => Math.round(n).toLocaleString('bg-BG');
const NOOP = { update() {}, shake() {}, unshake() {}, dbg() { console.warn('🌍 земетресението е зад флага quake — добави ?quake=1'); return null; }, look() {}, open() {}, orders() {}, api: null };

export function createQuake(deps) {
  if (!QZ_ON) return NOOP;
  const st = () => { const S = deps.S(); if (!S) return null; return S.quake = S.quake || { act: null, next: 0, done: [], recs: [], seq: 0 }; };
  const act = () => st()?.act || null;
  const day = () => deps.day();
  let viewing = false;
  const log = (m, txt) => { m.log.unshift({ t: m.t, txt }); m.log.length = Math.min(m.log.length, 14); };

  // ---------- мисията: ops-подобно api (opskit.js: active, teamsOf, step, setViewing, dispatch, decide, choose, ready) ----------
  const teamsOf = m => { if (!m) return {}; if (m._T) return m._T; const T = {}; for (const [k, t] of Object.entries(TEAMS0)) T[k] = { ...t, cost: Math.round(m.fee * t.k / 1000) * 1000 };
    Object.defineProperty(m, '_T', { value: T, enumerable: false, configurable: true }); return T; };   // не се записва в S
  function startMission(mag, recs, cid) {
    const O = st(), fee = qzFee(deps.lv ? deps.lv() : 1, mag), n = recs.length;
    const total = Math.max(4, Math.round(n * (3.5 + (mag - 4.5) * 2.6))), deep = Math.min(0.7, 0.3 + (mag - 4.5) * 0.12), bD = Math.round(total * deep);
    const m = O.act = { id: ++O.seq, k: 'quake', city: deps.cityName(cid), cid, mag, n, kinds: recs.map(r => r.k), t: 0, phase: 'calm', fee, budget: Math.round(fee * 0.95), spent: 0,
      total, buriedS: total - bD, buriedD: bD, fS: 0, fD: 0, rescued: 0, cared: 0, lost: 0, clear: 0, gas: 'none', dec: {}, event: null, out: null, outT: 0, recov: false, log: [],
      reg: deps.region ? deps.region() : 'eu', h0: deps.hour ? deps.hour() : (((day() % 1) * 24) + 6) % 24, hpd: deps.hpd ? deps.hpd() : 24, /* часовникът на играта (todF) */ teams: Object.fromEntries(Object.keys(TEAMS0).map(k => [k, k === 'svc' ? { st: 'onsite', t0: 0, eta: 0 } : { st: 'ready' }])) };   // svc — градските служби: на място веднага
    Object.defineProperty(m, 'buried', { get() { return this.buriedS + this.buriedD; }, enumerable: false, configurable: true });
    Object.defineProperty(m, 'found', { get() { return this.fS + this.fD; }, enumerable: false, configurable: true });
    m.gasAt = mag >= 5.2 && Math.random() < 0.75 ? 0.12 + Math.random() * 0.2 : null; m.afterAt = mag >= 5.5 && Math.random() < 0.7 ? 0.45 + Math.random() * 0.5 : null;
    log(m, tr('🌍 Трус {0} по Рихтер. Срутени сгради: {1}. Под руините — около {2} души.', [mag.toFixed(1), n, total]));
    log(m, tr('🚓🚒🚑 Градските служби пристигат — полицията отцепва района'));
    return m;
  }
  // записът след зареждане: getter-ите не се пазят в JSON → наново
  const fix = m => { if (m && m.teams && !m.teams.light) m.teams.light = { st: 'ready' }; if (m && m.teams && !m.teams.svc) m.teams.svc = { st: m.out ? 'back' : 'onsite', t0: 0, eta: 0 };   // записи отпреди прожекторите
    if (m && !Object.getOwnPropertyDescriptor(m, 'buried')) { Object.defineProperty(m, 'buried', { get() { return this.buriedS + this.buriedD; }, configurable: true }); Object.defineProperty(m, 'found', { get() { return this.fS + this.fD; }, configurable: true }); } return m; };
  function dispatch(k) {
    const m = fix(act()), T = m && teamsOf(m)[k]; if (!m || !T || m.out || m.teams[k].st !== 'ready') return false;
    if (m.budget - m.spent < T.cost) { deps.toast(tr('Аварийният фонд на общината не стига.'), 'bad'); return false; }
    m.spent += T.cost; Object.assign(m.teams[k], { st: 'enroute', t0: m.t, eta: T.eta * (m.teams.svc && m.teams.svc.st === 'onsite' ? 0.9 : 1) });   // 🚓 кордонът на полицията: −10% до мястото log(m, tr('{0} {1} — на път (~{2} ч).', [T.ico, T.nm, Math.max(1, Math.round(T.eta * (m.hpd || 24)))])); deps.save(); return true;
  }
  function decide(id, k) {
    const m = fix(act()), D = m && QUAKE_KIND.decisions.find(x => x.id === id); if (!D || m.out) return false;
    const O = D.opts.find(x => x.k === k); if (!O || !(D.when ? D.when(m) : true)) return false; if (D.pick && m.dec[id] === k) return false;
    const cost = O.costK ? Math.round(m.fee * O.costK / 1000) * 1000 : 0; if (m.budget - m.spent < cost) { deps.toast(tr('Аварийният фонд на общината не стига.'), 'bad'); return false; }
    m.spent += cost; if (!D.ev) m.dec[id] = k; O.apply && O.apply(m); if (D.ev) m.event = null; log(m, `${D.ico} ${tr(D.title)}: ${O.ico} ${tr(O.nm)}.`); deps.save(); return true;
  }
  const ready = () => { const m = act(); return !!(m && !m.out && m.recov); };
  function choose(c) {
    const m = fix(act()), C = QUAKE_KIND.choices[c]; if (!m || !C || !ready()) return false;
    const cost = Math.round(m.budget * C.k); if (m.budget - m.spent < cost) { deps.toast(tr('Аварийният фонд на общината не стига за това.'), 'bad'); return false; }
    m.spent += cost; m.choice = c; finishMission(m, c === 'tents'); return true;
  }
  // плащането: по спасените (дял) × бързината (кога свърши търсенето) − ранените спасители
  function payOf(m) { const share = m.rescued / Math.max(1, m.total), tt = m.recovT ?? m.t, speed = tt <= 1 ? 1.25 : tt <= 1.6 ? 1.1 : tt <= 2.2 ? 1 : 0.85;
    return { pay: Math.round(m.fee * Math.pow(share, 0.9) * speed * (1 - 0.08 * (m.hurt || 0)) / 500) * 500, speed }; }
  function finishMission(m, tents, faded) {
    const { pay, speed } = payOf(m), p = faded ? Math.round(pay * 0.6 / 500) * 500 : pay;
    m.out = faded ? 'partial' : 'deal'; m.outT = m.t; m.phase = 'resolved'; m.pay = p;
    for (const tm of Object.values(m.teams)) if (tm.st === 'onsite' || tm.st === 'enroute') { tm.st = 'back'; tm.t0 = m.t; }
    const txt = tr('✅ Спасени {0} от {1}. Общината плаща {2} €{3}.', [Math.round(m.rescued), m.total, fmt(p), speed > 1 ? tr(' (с бонус за бързина ×{0})', [speed]) : speed < 1 ? tr(' (закъсняхте — ×{0})', [speed]) : '']);
    log(m, txt); if (p > 0) deps.econ().earn(p, 'обект', tr('Спасителна операция след земетресението в {0}', [m.city]));
    deps.addXp && deps.addXp(600 + Math.round(m.rescued) * 20); if (deps.addRep) deps.addRep((m.rescued >= m.total * 0.7 ? 0.08 : m.rescued >= m.total * 0.4 ? 0.03 : -0.03) + (tents ? 0.05 : 0));
    deps.toast(`🌍 ${m.city}: ${txt}`, p > 0 ? 'good' : ''); deps.Sound && deps.Sound.play && deps.Sound.play(m.rescued >= m.total * 0.6 ? 'levelup' : 'coin');
    const O = st(); O.done.unshift({ city: m.cid, mag: m.mag, saved: Math.round(m.rescued), lost: Math.round(m.lost), pay: p, d: deps.S().day }); O.done.length = Math.min(O.done.length, 12);
    makeOffers(m); deps.save();
  }
  function step(dt) {
    const m = fix(act()); if (!m || dt <= 0) return; dt = Math.min(dt, 0.5); m.t += dt;
    const TT = teamsOf(m); for (const [k, tm] of Object.entries(m.teams)) if (tm.st === 'enroute' && m.t >= tm.t0 + tm.eta) { tm.st = 'onsite'; log(m, tr('{0} {1} — на място.', [TT[k].ico, TT[k].nm])); if (k === 'fire' && m.gasWait && (m.gas === 'leak')) { m.gas = 'off'; log(m, tr('🚒 Пожарникарите затвориха крана на газта.')); } }
    if (m.out) { if (m.t - m.outT > KEEP && !viewing) archive(); return; }
    const on = k => m.teams[k].st === 'onsite', sar = on('sar'), med = on('med'), dig = on('dig'), crane = on('crane'), fire = on('fire');
    if (m.phase === 'calm' && Object.values(m.teams).some(t => t.st === 'onsite')) m.phase = 'active';
    // 🔥 газта: теч → без отговор за ~8 ч пламва; пожарникарите гасят за ~5 ч
    if (m.gasAt != null && m.gas === 'none' && m.t >= m.gasAt && !m.recov) { m.gas = 'leak'; m.gasT = m.t; m.event = { id: 'gas' }; log(m, tr('🔥 Мирише на газ — спукана тръба в руините.')); if (fire) { m.gas = 'off'; m.event = null; log(m, tr('🚒 Пожарникарите затвориха крана на газта.')); } }
    if (m.gas === 'leak' && m.t - m.gasT > 0.33) { m.gas = 'fire'; m.fireT = m.t; m.event = null; log(m, tr('🔥 Газта пламна — пожар в руините!')); }
    if (m.gas === 'fire' && fire && m.t - Math.max(m.fireT, m.teams.fire.t0 + m.teams.fire.eta) > 0.2) { m.gas = 'out'; log(m, tr('🚒 Пожарът в руините е угасен.')); }
    // 〰️ вторичен трус: свлича руините (+затрупани), събитие за решение
    if (m.afterAt != null && !m.afterDone && m.t >= m.afterAt && !m.recov) { m.afterDone = true; const add = 1 + Math.round(Math.random() * 2); m.buriedS += add; m.total += add; m.event = m.event || { id: 'after' }; log(m, tr('〰️ Вторичен трус — руините се свличат, още {0} души са затрупани.', [add])); aftershock(m); }
    // ⏱️ оцеляването: всеки час под руините намалява шанса (по-бързо след първите ~12 ч; огънят — много по-бързо)
    const hz = (0.04 + 0.3 * Math.pow(Math.max(0, m.t - 0.6), 1.25)) * (m.gas === 'fire' ? 2.2 : 1) * (m.teams.sar.st === 'onsite' && m.dec.order === 'voices' ? 0.8 : 1) * dt, under = m.buried + m.found;
    if (under > 0) { const die = Math.min(under, under * hz); const k = die / under; m.lost += die; m.buriedS -= m.buriedS * k; m.buriedD -= m.buriedD * k; m.fS -= m.fS * k; m.fD -= m.fD * k; }
    // 🐕 търсенето: спасителите с кучетата (без тях — съседите намират малко от плитко затрупаните)
    const paused = m.pauseTill > m.t, ord = m.dec.order || 'near', rk = (0.6 + m.n * 0.15) * (1 - 0.3 * qzNight(m) * (qzLit(m) ? 0 : 1));   // 🌙 нощем без прожектори — до −30%   // rk — по-голямата операция (повече срутени) има и повече хора в екипите
    const F = (sar ? (ord === 'voices' ? 12 : ord === 'deep' ? 9 : 15) * rk : 1.2 * (1 - 0.3 * qzNight(m))) * (paused ? 0 : 1) * dt;
    if (F > 0 && m.buried > 0) { const wd = !sar ? 0 : ord === 'deep' ? 0.75 : ord === 'voices' ? 0.4 : 0.15, gD = Math.min(m.buriedD, F * wd), gS = Math.min(m.buriedS, F - gD);
      m.buriedD -= gD; m.buriedS -= gS; m.fD += gD; m.fS += gS; }
    // 🧱 изваждането: плитките — на ръка (спасителите); дълбоките — багерите и кранът (по-бързо с разчистването)
    const exS = Math.min(m.fS, (sar ? 11 * rk : 1.5) * (paused ? 0.3 : 1) * dt), exD = Math.min(m.fD, ((dig ? 5 : 0) + (crane ? 7 : 0)) * rk * (1 + m.clear / 120) * (paused ? 0.3 : 1) * dt);
    const got = exS + exD; if (got > 0) { m.fS -= exS; m.fD -= exD; if (med) { m.rescued += got; m.cared += got; } else { m.rescued += got * 0.8; m.lost += got * 0.2; } }   // без линейки — част от извадените не оцеляват
    if (dig) m.clear = Math.min(100, m.clear + 24 * dt); if (crane) m.clear = Math.min(100, m.clear + 10 * dt);
    // край на търсенето: всички извадени или времето изтече (останалите — загинали)
    if (!m.recov && (m.buried + m.found < 0.5 || m.t >= WINDOW)) { const left = m.buried + m.found; if (left > 0) m.lost += left; m.buriedS = m.buriedD = m.fS = m.fD = 0; m.recov = true; m.recovT = m.t; m.event = null;
      log(m, left > 0.5 ? tr('⏱️ Времето изтече — {0} души не можаха да бъдат извадени живи. Твоят ход: предай операцията на общината.', [Math.round(left)]) : tr('🙌 Всички затрупани са извадени. Твоят ход: предай операцията на общината.'));
      deps.toast(tr('🌍 {0}: търсенето приключи — предай операцията (🚨 картата), за да получиш плащането.', [m.city]), 'good', () => open()); }
    if (m.recov && m.t >= FADE) finishMission(m, false, true);   // без решение — общината плаща по-малко
  }
  function archive() { const O = st(); if (O && O.act) { O.act = null; deps.save(); } }
  const costs = m => { if (m) for (const D of QUAKE_KIND.decisions) for (const o of D.opts) if (o.costK) o.cost = Math.round(m.fee * o.costK / 1000) * 1000; return m; };   // цената на решенията — по мисията (opskit.js показва O.cost)
  const api = { active: () => costs(fix(act())), teamsOf, step, setViewing: v => { viewing = !!v; }, viewing: () => viewing, dispatch, decide, choose, ready, state: st };
  // отваряне на 3D картата (opsquake.js)
  function open() { const m = act(); if (!m) { orders(); return; } import('./opsquake.js').then(M => M.openOpsQuake(api, { muted: deps.muted, onClose: () => badge(true) })).catch(e => console.warn('opsquake', e)); }

  // ---------- руините в града ----------
  const pvB = () => { const pv = deps.pv(); return (pv && pv.userData.blocks) || []; };
  const off = () => { const pv = deps.pv(); return pv ? [pv.position.x, pv.position.z] : [0, 0]; };
  const half = o => { const c = Math.abs(Math.sin(o.rot || 0)), s = Math.abs(Math.cos(o.rot || 0)); return [(o.d * c + o.w * s) / 2, (o.d * s + o.w * c) / 2]; };
  const obb = o => { const p = new THREE.Vector3(), q = new THREE.Quaternion(), sc = new THREE.Vector3(); o.M.decompose(p, q, sc); const y = new THREE.Euler().setFromQuaternion(q, 'YXZ').y; return { x: p.x, z: p.z, c: Math.cos(y), s: Math.sin(y), hx: sc.x / 2, hz: sc.z / 2 }; };
  const inObb = (B, px, pz) => { const dx = px - B.x, dz = pz - B.z, lx = dx * B.c - dz * B.s, lz = dx * B.s + dz * B.c; return Math.abs(lx) < B.hx && Math.abs(lz) < B.hz; };
  const covered = (b, L) => { const B = obb(b), O = L.filter(o => o !== b && o.M && Math.hypot(o.x - b.x, o.z - b.z) < 45).map(obb); let n = 0; for (const fx of [-0.4, -0.2, 0, 0.2, 0.4]) for (const fz of [-0.4, -0.2, 0, 0.2, 0.4]) { const lx = fx * 2 * B.hx, lz = fz * 2 * B.hz, px = B.x + lx * B.c + lz * B.s, pz = B.z - lx * B.s + lz * B.c; if (O.some(o => inObb(o, px, pz))) n++; } return n > 4; };
  const blockAt = (wx, wz) => { const [ox, oz] = off(), x = wx - ox, z = wz - oz; let best = null, bd = 2.5 * 2.5; for (const b of pvB()) { const d = (b.x - x) ** 2 + (b.z - z) ** 2; if (d < bd) { bd = d; best = b; } } return best; };
  const frame = b => { const p = new THREE.Vector3(), q = new THREE.Quaternion(), s = new THREE.Vector3(); b.M.decompose(p, q, s); const yaw = new THREE.Euler().setFromQuaternion(q, 'YXZ').y; const [ox, oz] = off(); return { yaw, wid: s.x, half: s.z, h: b.h, x: b.x + ox, z: b.z + oz }; };
  // 🛡️ сградите на играча НЕ падат: никоя близо до парцел с обект (нашите построени, общинските) и до централата; без високите (кули/забележителности, ≥ 70 м)
  function okBlock(b, L) {
    if (!b.M || !(b.h > 3) || b.h >= 70) return false; const [ox, oz] = off(), x = b.x + ox, z = b.z + oz, [hx, hz] = half(b), r = Math.max(hx, hz);
    const hq = deps.hq && deps.hq(); if (hq && Math.hypot(hq.x - x, hq.z - z) < 45 + r) return false;
    for (const l of deps.lots() || []) if (l && l.obj && Math.hypot(l.x - x, l.z - z) < 12 + r) return false;
    const O = st(); if (O.recs.some(q => q.city === deps.cityId() && q.st !== 'done' && Math.hypot(q.x - x, q.z - z) < 2)) return false;
    return !covered(b, L);
  }
  // епицентърът и падналите: n сгради около него (най-близките подходящи в ~110 м)
  function pickFall(n, at) {
    const L = pvB(); if (L.length < 12) return null; const [ox, oz] = off();
    const pool = L.filter(b => b.M && b.h > 3 && b.h < 70); if (!pool.length) return null;
    for (let tries = 0; tries < 14; tries++) {
      let b0; if (at && tries < 6) { const near = pool.filter(b => Math.hypot(b.x + ox - at.x, b.z + oz - at.z) < 160 + tries * 60); b0 = near[(Math.random() * near.length) | 0]; } else b0 = pool[(Math.random() * pool.length) | 0];
      if (!b0) continue; const ex = b0.x + ox, ez = b0.z + oz;
      const near = pool.filter(b => Math.hypot(b.x + ox - ex, b.z + oz - ez) < 110).sort((a, c) => Math.hypot(a.x + ox - ex, a.z + oz - ez) - Math.hypot(c.x + ox - ex, c.z + oz - ez));
      const out = []; for (const b of near) { if (out.length >= n) break; if (okBlock(b, L)) out.push(b); }
      if (out.length >= Math.min(n, 3)) return { ex, ez, list: out };
    }
    return null;
  }
  const vis = new Map();   // rec.id → { b, g, ruin, dust[], ground, scaf, fallAt }
  const ruinSrc = {}, ldr = new GLTFLoader();
  const loadR = k => { const u = zmRuin(k); return ruinSrc[u] = ruinSrc[u] || ldr.loadAsync(u).then(g => { g.scene.traverse(o => { if (o.isMesh) o.castShadow = o.receiveShadow = true; }); if (zmTemp(k)) zmDust(g.scene, THREE); return g.scene; }).catch(e => { console.warn('quake руина', u, e && e.message); return null; }); };
  // 💡 osvet_kula26: позата „вдигната“ (краят на razgavane) се записва в източника → копията я наследяват; рамката към +Z (руината), наклон LIGHT_TILT
  let towP = null; const towLens = new Set();
  const loadTower = () => towP || (towP = ldr.loadAsync(ZM.LIGHT_TOWER).then(g => { const sc = g.scene, a = g.animations.find(c => c.name === 'razgavane'); sc.traverse(o => { if (o.isMesh) o.castShadow = o.receiveShadow = true; for (const mm of o.material ? [].concat(o.material) : []) if (mm.name === 'prozhektor_svetlina') towLens.add(mm); });
    if (a) { const M = new THREE.AnimationMixer(sc), x = M.clipAction(a); x.setLoop(THREE.LoopOnce, 1); x.clampWhenFinished = true; x.play(); M.update(a.duration + 0.01); }
    const rk = sc.getObjectByName('ramka'); if (rk) rk.rotation.y = 0; zmHeads(sc).forEach(h => { h.rotation.x = ZM.LIGHT_TILT; }); return sc; }).catch(e => { console.warn('quake кула', e && e.message); return null; }));
  let rubP = null; const loadRub = () => rubP || (rubP = ldr.loadAsync(ZM.RUBBLE).then(g => g.scene).catch(e => { console.warn('quake развалини', e && e.message); return null; }));
  let dustT = null, puffT = null, scafT = null;
  const canvas = (n, draw) => { const c = document.createElement('canvas'); c.width = c.height = n; draw(c.getContext('2d'), n); const t = new THREE.CanvasTexture(c); t.colorSpace = THREE.SRGBColorSpace; return t; };
  const dustTex = () => dustT || (dustT = canvas(128, (x, n) => { const g = x.createRadialGradient(64, 64, 6, 64, 64, 63); g.addColorStop(0, 'rgba(150,142,130,0.85)'); g.addColorStop(0.6, 'rgba(160,152,140,0.55)'); g.addColorStop(1, 'rgba(170,162,150,0)'); x.fillStyle = g; x.fillRect(0, 0, n, n); for (let i = 0; i < 300; i++) { x.fillStyle = `rgba(${110 + (i % 5) * 12},${104 + (i % 5) * 11},${96 + (i % 5) * 10},${Math.random() * 0.4})`; const a = Math.random() * 6.28, r = Math.random() * 58; x.fillRect(64 + Math.cos(a) * r, 64 + Math.sin(a) * r, 1 + Math.random() * 3, 1 + Math.random() * 3); } }));
  const puffTex = () => puffT || (puffT = canvas(64, (x, n) => { const g = x.createRadialGradient(32, 32, 2, 32, 32, 31); g.addColorStop(0, 'rgba(255,255,255,1)'); g.addColorStop(0.5, 'rgba(255,255,255,0.6)'); g.addColorStop(1, 'rgba(255,255,255,0)'); x.fillStyle = g; x.fillRect(0, 0, n, n); }));
  const scafTex = () => scafT || (scafT = (() => { const t = canvas(128, (x, n) => { x.clearRect(0, 0, n, n); x.strokeStyle = 'rgba(205,180,120,0.95)'; x.lineWidth = 5; for (let i = 0; i <= n; i += 32) { x.beginPath(); x.moveTo(i, 0); x.lineTo(i, n); x.stroke(); x.beginPath(); x.moveTo(0, i); x.lineTo(n, i); x.stroke(); } x.lineWidth = 2; x.beginPath(); x.moveTo(0, 0); x.lineTo(n, n); x.stroke(); x.fillStyle = 'rgba(40,120,60,0.25)'; x.fillRect(0, 0, n, n); }); t.wrapS = t.wrapT = THREE.RepeatWrapping; return t; })());
  const W = r => ({ wid: r.wid, half: r.half, h: r.h, top: r.h, ctr: new THREE.Vector3(r.x, r.h / 2, r.z) });
  function build(r) {
    const grp = deps.group ? deps.group() : null, pv = deps.pv(); const par = grp || (pv && pv.parent); if (!par) return null;
    const g = new THREE.Group(); par.add(g);
    const ground = new THREE.Mesh(new THREE.PlaneGeometry(r.wid * 1.7 + 8, r.half * 1.7 + 8), new THREE.MeshStandardMaterial({ map: dustTex(), transparent: true, depthWrite: false, roughness: 1, polygonOffset: true, polygonOffsetFactor: -2 }));
    ground.rotation.set(-Math.PI / 2, 0, r.yaw); ground.position.set(r.x, 0.07, r.z); g.add(ground);
    const dust = []; for (let i = 0; i < 12; i++) { const s = new THREE.Sprite(new THREE.SpriteMaterial({ map: puffTex(), color: 0xbdb3a4, transparent: true, depthWrite: false, opacity: 0 })); s.userData = { ph: i / 12, dx: (Math.random() - 0.5) * r.wid, dz: (Math.random() - 0.5) * r.half }; s.renderOrder = 2; s.visible = false; g.add(s); dust.push(s); }
    const sT = scafTex().clone(); sT.needsUpdate = true; const scaf = new THREE.Mesh(new THREE.BoxGeometry(r.wid * 1.04, 1, r.half * 1.04), new THREE.MeshStandardMaterial({ map: sT, transparent: true, alphaTest: 0.05, side: THREE.DoubleSide, roughness: 0.8 }));
    scaf.rotation.y = r.yaw; scaf.visible = false; g.add(scaf);
    const v = { b: blockAt(r.x, r.z), g, ruin: null, ground, dust, scaf, t: 0, fallAt: r.fresh ? performance.now() + r.fresh : 0 };
    // 💡 прожекторът при руината (нощем, щом екипът „Прожектори“ е на място): мачта отстрани, конус към руината, ярки петна (без истинска светлина — нова светлина прекомпилира града)
    { const c = Math.cos(r.yaw), sn = Math.sin(r.yaw), lx = r.wid / 2 + 5, lz = r.half / 2 + 5; v.lamp = { g: zmMast(THREE), cone: zmCone(THREE), glows: [zmGlow(THREE), zmGlow(THREE)] };
      v.lamp.g.position.set(r.x + lx * c + lz * sn, 0, r.z - lx * sn + lz * c); v.lamp.g.lookAt(r.x, 0, r.z); v.lamp.g.visible = false; g.add(v.lamp.g, v.lamp.cone, ...v.lamp.glows); v.lamp.heads = v.lamp.g.userData.heads;
      if (ZM.LIGHT_TOWER) loadTower().then(T => { if (!T || vis.get(r.id) !== v) return; const o = v.lamp.g, c = T.clone(true); c.position.copy(o.position); c.quaternion.copy(o.quaternion); c.visible = o.visible; g.remove(o); g.add(c); v.lamp.g = c; v.lamp.heads = zmHeads(c); }); }   // 💡 нашата кула (osvet_kula26) вместо временната мачта — вдигната
    loadR(r.k).then(src => { if (!src || vis.get(r.id) !== v) return; const foot = zmFoot(r.k);
      v.ruin = foot ? zmFit(src, W(r), r.yaw, foot, THREE) : fitRuin(src, W(r), r.yaw); v.parts = foot ? v.ruin.userData.parts : null;   // нашите — по отпечатъка (купчината прелива); временните — както firesim
      if (v.parts && v.fallAt) { zmKup(v.parts, 0.2); if (v.parts.ost) v.parts.ost.visible = false; v.burst = 0; }   // ще падне: купът — нисък, стоящата част — скрита
      v.ruin.visible = !v.fallAt; g.add(v.ruin); });
    if (ZM.RUBBLE) loadRub().then(src => { if (!src || vis.get(r.id) !== v) return; v.rub = zmFit(src, W(r), r.yaw, ZM.FOOT.rubble, THREE); v.rub.visible = false; g.add(v.rub); });   // след разчистването
    vis.set(r.id, v); return v;
  }
  function drop(id) { const v = vis.get(id); if (!v) return; v.g.parent && v.g.parent.remove(v.g); v.ground.geometry.dispose(); v.ground.material.dispose(); v.dust.forEach(s => s.material.dispose()); v.scaf.geometry.dispose(); v.scaf.material.map.dispose(); v.scaf.material.dispose(); vis.delete(id); }
  // скритите блокове: падналите (без тези, които още „чакат“ труса) и строящите се; завършените — пак се виждат
  function hideAll() { const pv = deps.pv(); if (!pv || !pv.userData.hideBlocks) return; const set = new Set(); for (const [id, v] of vis) { if (v.fallAt) continue; const b = blockAt(...xzOf(id)); if (b) { v.b = b; set.add(b); } } pv.userData.hideBlocks(set.size ? set : null, 'quake'); }
  const xzOf = id => { const r = st().recs.find(q => q.id === id); return r ? [r.x, r.z] : [1e9, 1e9]; };
  const live = r => r.city === deps.cityId() && r.st !== 'done' && !(r.auto && day() >= r.auto);
  function sync() { for (const id of [...vis.keys()]) drop(id); const O = st(); if (!O) return; for (const r of O.recs) if (live(r)) build(r); hideAll(); }

  // ---------- трусът: камерата, звукът, прахът ----------
  let shk = null; const shOff = new THREE.Vector3();
  function rumble(dur, mag) {
    const S0 = deps.Sound; if (!S0 || (deps.muted && deps.muted())) return; try { S0.init && S0.init(); } catch { }
    const ctx = S0.ctx; if (!ctx || !S0.noise) return; const out = S0.master || ctx.destination, t0 = ctx.currentTime, v = 0.35 + (mag - 4.5) * 0.14, end = t0 + dur + 1.8;
    const env = (g, peak) => { g.gain.setValueAtTime(0.0001, t0); g.gain.exponentialRampToValueAtTime(peak, t0 + 0.7); g.gain.setValueAtTime(peak, t0 + dur * 0.65); g.gain.exponentialRampToValueAtTime(0.0001, end); };
    const src = ctx.createBufferSource(); src.buffer = S0.noise; src.loop = true; const lp = ctx.createBiquadFilter(); lp.type = 'lowpass'; lp.frequency.value = 75 + (mag - 4.5) * 12; lp.Q.value = 1.4; const g = ctx.createGain(); env(g, v); src.connect(lp); lp.connect(g); g.connect(out); src.start(t0); src.stop(end);
    const o = ctx.createOscillator(); o.type = 'sine'; o.frequency.setValueAtTime(38, t0); o.frequency.linearRampToValueAtTime(29, end); const og = ctx.createGain(); env(og, v * 0.7); o.connect(og); og.connect(out); o.start(t0); o.stop(end);
    const lfo = ctx.createOscillator(); lfo.frequency.value = 7; const lg = ctx.createGain(); lg.gain.value = 18; lfo.connect(lg); lg.connect(lp.frequency); lfo.start(t0); lfo.stop(end);   // „вълните“ на тътена
    const s2 = ctx.createBufferSource(); s2.buffer = S0.noise; s2.loop = true; const bp = ctx.createBiquadFilter(); bp.type = 'bandpass'; bp.frequency.value = 1400; bp.Q.value = 3; const g2 = ctx.createGain(); env(g2, v * 0.12);   // дрънченето на прозорците
    const tr2 = ctx.createOscillator(); tr2.frequency.value = 13; const tg = ctx.createGain(); tg.gain.value = v * 0.1; tr2.connect(tg); tg.connect(g2.gain); s2.connect(bp); bp.connect(g2); g2.connect(out); s2.start(t0); s2.stop(end); tr2.start(t0); tr2.stop(end);
    try { S0.file && S0.file('assets/sfx/quake-rumble.mp3', Math.min(1, 0.5 + (mag - 4.5) * 0.18))   /* 🔊 Pixabay „Earthquake loop“ (freesound_community), Pixabay Content License */; } catch { }
  }
  function startShake(mag, dur) { shk = { t: 0, dur, mag, ph: Math.random() * 10 }; rumble(dur, mag); }
  function shake(camera, rdt) {
    shOff.set(0, 0, 0); if (!shk) return; shk.t += rdt; const { t, dur, mag, ph } = shk; if (t >= dur) { shk = null; return; }
    const e = Math.min(1, t / 0.35) * (t > dur - 1.4 ? Math.max(0, (dur - t) / 1.4) : 1), dist = deps.target ? camera.position.distanceTo(deps.target()) : 150;
    const a = dist * (0.0035 + (mag - 4.5) * 0.0026) * e * (0.8 + 0.4 * Math.sin(t * 1.7));
    shOff.set(Math.sin(t * 23 + ph) * 0.6 + Math.sin(t * 37.3) * 0.4, (Math.sin(t * 29.1 + ph * 2) * 0.5 + Math.sin(t * 17.7) * 0.3) * 0.6, Math.sin(t * 19.3 + ph * 3) * 0.6 + Math.sin(t * 41.9) * 0.4).multiplyScalar(a);
    camera.position.add(shOff);
  }
  const unshake = camera => { if (shOff.lengthSq()) camera.position.sub(shOff); shOff.set(0, 0, 0); };
  function aftershock(m) { if (m.cid === deps.cityId() && !viewing) startShake(Math.max(4.5, m.mag - 1.4), 2.2); if (viewing && window.__qzScene) window.__qzScene.after(); }

  // ---------- трусът (от случайността или __dbg.quake) ----------
  function quake(mag, opts = {}) {
    const O = st(); if (!O) return null; const cid = deps.cityId();
    mag = Math.max(4.5, Math.min(7, mag ?? (4.5 + Math.random() * (seis(cid)[1] - 4.5))));
    const dur = 3 + (mag - 4.5) / 2.5 * 3, n = Math.max(3, Math.min(8, Math.round(3 + (mag - 4.5) / 2.5 * 5 + (Math.random() - 0.5) * 1.6)));
    startShake(mag, dur);
    if (O.act && !O.act.out) { deps.toast(tr('🌍 Трус {0} по Рихтер — операцията от предишния трус още тече.', [mag.toFixed(1)]), 'bad'); return null; }
    const P = pickFall(n, opts.at || (deps.target && deps.target()));
    if (!P) { deps.toast(tr('🌍 Трус {0} по Рихтер в {1} — без срутени сгради.', [mag.toFixed(1), deps.cityName(cid)]), ''); O.next = deps.S().day + 120; deps.save(); return { mag, n: 0 }; }
    const now = day(), recs = P.list.map((b, i) => { const f = frame(b), k = ruinKind({ h: f.h, wid: f.wid, half: f.half }), bl = 1 + ((Math.random() * 40) | 0);
      return { id: `q${O.seq + 1}-${i}`, q: O.seq + 1, city: cid, x: f.x, z: f.z, h: f.h, wid: f.wid, half: f.half, yaw: f.yaw, k, t0: now, st: 'rescue', own: OWNERS[i % OWNERS.length].replace('{0}', String(bl)), fresh: dur * 1000 * (0.35 + i * 0.06) }; });
    O.recs.push(...recs); O.epi = { city: cid, x: P.ex, z: P.ez, mag }; O.next = deps.S().day + 200;
    for (const r of recs) build(r); for (const r of recs) delete r.fresh;
    const m = startMission(mag, recs, cid); m.ex = P.ex; m.ez = P.ez;
    deps.toast(tr('🌍 ЗЕМЕТРЕСЕНИЕ {0} по Рихтер в {1}! Срутени сгради: {2}. Хора под руините — изпрати спасители (натисни тук).', [mag.toFixed(1), deps.cityName(cid), recs.length]), 'bad', () => open());
    deps.save(); badge(true); return { mag, n: recs.length, at: [Math.round(P.ex), Math.round(P.ez)] };
  }

  // ---------- поръчките за възстановяване ----------
  function makeOffers(m) {
    const O = st(), lvK = Math.min(1, (deps.lv ? deps.lv() : 8) / 8), now = day();
    for (const r of O.recs) if (r.q === m.id && r.st === 'rescue') {
      const reward = Math.round((35000 + r.h * 3500) * (0.55 + 0.45 * lvK) / 1000) * 1000;
      Object.assign(r, { st: 'offer', reward, mat: Math.round(reward * 0.45 / 500) * 500, days: 6 + Math.round(r.h / 4), offerTill: now + 6, prog: 0, stage: -1, paid: 0 });
    }
    const n = O.recs.filter(r => r.q === m.id && r.st === 'offer').length;
    if (n) setTimeout(() => { if (!viewing) orders(); else deps.toast(tr('🏗️ {0} поръчки за възстановяване чакат отговор (🌍 бутона горе).', [n]), 'good', () => orders()); }, 600);
  }
  const accept = id => { const r = st().recs.find(q => q.id === id); if (!r || r.st !== 'offer') return; r.st = 'queue'; r.acc = day(); r.deadline = day() + r.days + 4; deps.toast(tr('🏗️ Приета: {0}. Бригадата поема по ред.', [r.own]), 'good'); deps.save(); };
  const decline = id => { const r = st().recs.find(q => q.id === id); if (!r || r.st !== 'offer') return; r.st = 'declined'; r.auto = day() + 4; deps.save(); };
  // опашката: по една поръчка на бригада; материалите — в началото на всеки етап (няма ли пари — строежът стои); наградата — при предаването
  function ordersTick() {
    const O = st(), now = day(); let changed = false;
    for (const r of O.recs) if (r.st === 'offer' && now > r.offerTill) { r.st = 'declined'; r.auto = now + 4; changed = true; deps.toast(tr('⌛ Офертата за {0} изтече — градът ще разчисти сам.', [r.own]), ''); }
    const cap = Math.max(1, deps.crews ? deps.crews() : 1), work = O.recs.filter(r => r.st === 'work');
    for (const r of O.recs.filter(q => q.st === 'queue').sort((a, b) => a.acc - b.acc)) { if (work.length >= cap) break; r.st = 'work'; r.tw = now; r.wt = 0; r.stage = -1; work.push(r); changed = true; deps.toast(tr('🏗️ Започва възстановяването: {0}.', [r.own]), 'good', () => deps.fly(r.x, r.z)); }
    for (const r of work) {
      const want = STAGES.findIndex((s, i) => r.prog < STAGES.slice(0, i + 1).reduce((a, q) => a + q[1], 0) - 1e-9), si = want < 0 ? STAGES.length - 1 : want;
      if (si > r.stage) { const c = Math.round(r.mat * STAGES[si][2]); if (!deps.econ().canAfford(c)) { r.last = now; if (!r.stall) { r.stall = 1; deps.toast(tr('🏗️ {0}: няма {1} € за материалите — строежът стои.', [r.own, fmt(c)]), 'bad'); } continue; }
        deps.econ().spend(c, 'обект', tr('Материали: възстановяване след земетресението ({0})', [STAGES[si][0]])); r.paid += c; r.stage = si; r.stall = 0; changed = true; }
      const dd = Math.max(0, now - (r.last ?? now)); r.last = now; r.prog = Math.min(1, r.prog + dd / r.days);
      if (r.prog >= 1) finishOrder(r), changed = true;
    }
    for (const r of O.recs) if (r.st === 'declined' && now >= r.auto) { r.st = 'done'; r.auto = now; changed = true; if (r.city === deps.cityId()) { drop(r.id); deps.toast(tr('🏘️ Градът разчисти руината и построи наново.'), ''); } }
    if (changed) { O.recs = O.recs.filter(r => r.st !== 'done' || now - (r.fin ?? r.auto ?? now) < 1); if (deps.cityId()) hideAll(); deps.save(); }
  }
  function finishOrder(r) {
    const now = day(), late = Math.max(0, now - r.deadline), early = r.deadline - now;
    const k = late > 0 ? Math.max(0.5, 1 - 0.08 * Math.ceil(late)) : early >= 3 ? 1.15 : 1, pay = Math.round(r.reward * k / 500) * 500;
    r.st = 'done'; r.fin = now; deps.econ().earn(pay, 'обект', tr('Възстановяване след земетресението: {0}', [r.own])); deps.addXp && deps.addXp(800);
    deps.toast(tr('✅ {0} — възстановена. +{1} €{2}', [r.own, fmt(pay), k > 1 ? tr(' (бонус за бързина +15%)') : k < 1 ? tr(' (неустойка за закъснение)') : '']), 'good', () => deps.fly(r.x, r.z));
    if (r.city === deps.cityId()) drop(r.id); deps.Sound && deps.Sound.play && deps.Sound.play('coin');
  }
  function orders() {
    const O = st(); if (!O) return; const L = O.recs.filter(r => ['offer', 'queue', 'work'].includes(r.st)), now = day();
    if (!L.length) { deps.modal(tr('🏗️ Възстановяване след земетресението'), tr('Няма чакащи поръчки.'), [[tr('Затвори'), null]]); return; }
    const row = r => `<div style="border:1px solid #3a4660;border-radius:10px;padding:8px;margin:6px 0;text-align:left">
      <b>🏚️ ${r.own}</b> · ${deps.cityName(r.city)} · ${tr('{0} м', [Math.round(r.h)])}<br>
      <span style="opacity:.85">${tr('Възнаграждение: <b>{0} €</b> · материали ~{1} € (по етапи) · срок {2} дни', [fmt(r.reward), fmt(r.mat), r.days + 4])}</span><br>
      ${r.st === 'offer' ? `<span style="opacity:.75">${tr('⏳ Офертата важи още {0} дни · бонус +15% при предаване 3+ дни преди срока', [Math.max(0, Math.ceil(r.offerTill - now))])}</span><br>
        <button class="btn" data-qz-acc="${r.id}">✅ ${tr('Приеми')}</button> <button class="btn2" data-qz-dec="${r.id}">✖ ${tr('Откажи')}</button> <button class="btn2" data-qz-fly="${r.id}">📍 ${tr('Покажи')}</button>`
      : r.st === 'queue' ? `📋 ${tr('На опашка — чака свободна бригада')} <button class="btn2" data-qz-fly="${r.id}">📍</button>`
      : `🏗️ ${(STAGES[Math.max(0, r.stage)] || STAGES[0])[0]} · ${Math.round(r.prog * 100)}%${r.stall ? ' · ⛔ ' + tr('няма пари за материали') : ''} · ${tr('до ден {0}', [Math.ceil(r.deadline)])} <button class="btn2" data-qz-fly="${r.id}">📍</button>`}</div>`;
    const offers = L.filter(r => r.st === 'offer');
    deps.modal(tr('🏗️ Възстановяване след земетресението'), `${tr('Собствениците на падналите блокове и общината ти възлагат възстановяването. Приетите отиват на опашка — по една на свободна бригада.')}<div style="max-height:52vh;overflow:auto">${L.map(row).join('')}</div>`,
      [[tr('Затвори'), null], ...(offers.length > 1 ? [[tr('✅ Приеми всички ({0})', [offers.length]), () => { offers.forEach(r => accept(r.id)); }]] : [])]);
  }
  document.addEventListener('click', e => { const b = e.target.closest && e.target.closest('[data-qz-acc],[data-qz-dec],[data-qz-fly]'); if (!b) return;
    if (b.dataset.qzAcc) { accept(b.dataset.qzAcc); orders(); } else if (b.dataset.qzDec) { decline(b.dataset.qzDec); orders(); } else { const r = st().recs.find(q => q.id === b.dataset.qzFly); if (r) { document.getElementById('modal')?.classList.add('hidden'); deps.fly(r.x, r.z); } } });

  // ---------- бутонът горе: операцията / поръчките ----------
  let bEl = null, bT = 0;
  function badge(force) {
    const O = st(), m = fix(O && O.act), nO = O ? O.recs.filter(r => r.st === 'offer').length : 0, nW = O ? O.recs.filter(r => r.st === 'work' || r.st === 'queue').length : 0;
    const txt = m && !m.out ? `🌍 ${tr('Земетресение')} ${m.mag.toFixed(1)} — ${m.recov ? tr('предай операцията') : tr('{0} под руините', [Math.round(m.buried + m.found)])}` : nO ? `🏗️ ${tr('{0} поръчки за възстановяване', [nO])}` : nW ? `🏗️ ${tr('Възстановяване: {0}', [nW])}` : '';
    if (!txt) { if (bEl) bEl.style.display = 'none'; return; }
    if (!bEl) { bEl = document.createElement('button'); bEl.id = 'quakeBtn'; bEl.style.cssText = 'position:fixed;top:64px;left:50%;transform:translateX(-50%);z-index:60;padding:7px 14px;border-radius:999px;border:1px solid #ff8a65;background:#3a1d14ee;color:#fff;font:700 14px system-ui,sans-serif;cursor:pointer;box-shadow:0 4px 14px #0008';
      bEl.onclick = () => { const a = act(); if (a && !a.out) open(); else orders(); }; document.body.appendChild(bEl); }
    bEl.style.display = ''; if (bEl.textContent !== txt) bEl.textContent = txt; bEl.style.borderColor = m && !m.out ? '#ff8a65' : '#ffd54a'; bEl.style.background = m && !m.out ? '#3a1d14ee' : '#2a2412ee';
  }

  // ---------- всеки кадър (dd — игрови дни, rdt — реални секунди) ----------
  let pvAt = null, lastDay = null, ordT = 0, lit = 0; const _lp = new THREE.Vector3(), _la = new THREE.Vector3();
  function update(dd, rdt = 0) {
    const O = st(); if (!O) return; const now = day(), pv = deps.pv();
    if (pv && pv !== pvAt && pv.userData.done) { pvAt = pv; sync(); }
    // 🎲 случайният трус: веднъж на игрови ден, само в сеизмичните градове (≈ 1 път на 1–2 години при сеизмичност 1)
    const dN = Math.floor(now); if (lastDay == null) lastDay = dN;
    if (dN > lastDay) { const k = dN - lastDay; lastDay = dN; const [f] = seis(deps.cityId()), S = deps.S();
      if (!O.act && S.day >= 30 && S.day >= (O.next || 0) && pvB().length > 20 && Math.random() < 1 - Math.pow(1 - f / 500, k)) quake(null); }
    if (O.act && !viewing) step(dd);
    if ((ordT -= rdt) <= 0) { ordT = 0.5; ordersTick(); badge(); }
    // визуалното: срутването по време на труса (прах), прахът първите часове, руината се снишава при разчистването, скеле при строежа
    let hid = false;
    for (const [id, v] of vis) { const r = O.recs.find(q => q.id === id); if (!r) { drop(id); continue; } v.t += rdt;
      if (v.fallAt && performance.now() >= v.fallAt) { v.fallAt = 0; v.burst = 0; hid = true; if (v.ruin) v.ruin.visible = true; try { deps.Sound && deps.Sound.file && !(deps.muted && deps.muted()) && deps.Sound.file('assets/sfx/quake-hit.mp3', 0.6)   /* 🔊 Pixabay „Earthquake Rumble & Cracking“ (themediaguy) — срутването */; } catch { } }
      if (v.fallAt) continue; if (v.ruin && !v.ruin.visible && r.st !== 'work') v.ruin.visible = true; v.burst = (v.burst ?? 99) + rdt;
      const age = Math.max(0, now - r.t0), dusty = age < 0.7 || v.burst < 6 || (r.st === 'work' && r.stage === 0);
      const top = v.ruin ? v.ruin.userData.h * v.ruin.scale.y / v.ruin.userData.s : 4, burst = Math.max(0, 1 - v.burst / 6);
      v.dust.forEach(s => { s.visible = dusty; if (!dusty) return; const ph = (v.t * (0.05 + burst * 0.1) + s.userData.ph) % 1; s.position.set(r.x + s.userData.dx * (1 + burst + ph), top * 0.5 + ph * (8 + burst * 14), r.z + s.userData.dz * (1 + burst + ph));
        s.scale.setScalar((5 + burst * 10) + ph * (10 + Math.max(r.wid, r.half) * 0.6)); s.material.opacity = Math.min(1, 0.75 * Math.max(burst, Math.max(0, 1 - age / 0.7), r.st === 'work' ? 0.5 : 0) + burst * 0.3) * (1 - ph * ph); });
      const P = v.parts;
      if (S3_ON && dd > 0 && r.st === 'work' && r.prog < STAGES[0][1]) s3Ping('c.breaker', 'quake-breaker', r.x, 2, r.z, { vol: 0.12, near: 25, r: 130 });   // 🔊 sfx-batch3: разчистването — чукът, само при близка камера
      // нашите срутени — етапите: 1) при труса купът расте 0,2 → 1 с праха (~3 s); 2) после се показва стоящата част; 3) разчистване — тя се скрива, купът се свива до 0,3; 4) развалините (zemetr_razvalini) под скелето
      if (P && r.st !== 'work' && !(r.st === 'declined' && r.auto && r.auto - now < 1)) { const g0 = Math.min(1, v.burst / 3); zmKup(P, 0.2 + 0.8 * g0); if (P.ost) P.ost.visible = g0 >= 1; }
      if (P && r.st === 'work') { const s0 = STAGES[0][1], p0 = Math.min(1, r.prog / s0), pb = Math.max(0, (r.prog - s0) / (1 - s0));
        if (P.ost) P.ost.visible = false; zmKup(P, 1 - 0.7 * p0); if (v.ruin) v.ruin.visible = p0 < 1; if (v.rub) v.rub.visible = p0 >= 1 && pb < 0.98;
        v.scaf.visible = pb > 0; if (pb > 0) { const h = Math.max(1, r.h * pb); v.scaf.scale.y = h; v.scaf.position.set(r.x, h / 2, r.z); v.scaf.material.map.repeat.set(Math.max(1, r.wid / 3), Math.max(1, h / 3)); }
        v.ground.material.opacity = 1 - pb; }
      else if (P && r.st === 'declined' && r.auto) { const left = r.auto - now; if (left < 1) { if (P.ost) P.ost.visible = false; zmKup(P, Math.max(0.3, left)); } }
      else if (r.st === 'work') { const s0 = STAGES[0][1], p0 = Math.min(1, r.prog / s0), pb = Math.max(0, (r.prog - s0) / (1 - s0));
        if (v.ruin) { v.ruin.visible = p0 < 1; v.ruin.scale.y = v.ruin.userData.s * Math.max(0.05, 1 - p0 * 0.95); }
        v.scaf.visible = pb > 0; if (pb > 0) { const h = Math.max(1, r.h * pb); v.scaf.scale.y = h; v.scaf.position.set(r.x, h / 2, r.z); v.scaf.material.map.repeat.set(Math.max(1, r.wid / 3), Math.max(1, h / 3)); }
        v.ground.material.opacity = 1 - pb; }
      else if (!P && r.st === 'declined' && r.auto) { const left = r.auto - now; if (v.ruin && left < 1) v.ruin.scale.y = v.ruin.userData.s * Math.max(0.05, left); } }
    // 💡 прожекторите в града: нощем, докато тече спасяването и екипът е на място
    { const lm = fix(act()), on = !!(lm && !lm.out && lm.cid === deps.cityId() && qzLit(lm)); lit += ((on ? 1 : 0) - lit) * Math.min(1, rdt * 1.5); zmLampOn(THREE, lit); for (const q of towLens) q.emissiveIntensity = 6 * lit;
      for (const [id, v] of vis) { const L = v.lamp; if (!L) continue; const r = O.recs.find(q => q.id === id), show = lit > 0.02 && r && r.st === 'rescue'; L.g.visible = show; L.cone.visible = show; L.glows.forEach(q => { q.visible = show; }); if (!show) continue;
        L.g.updateMatrixWorld(true); L.heads[0].getWorldPosition(_lp); zmAim(L.cone, _lp, _la.set(r.x, Math.min(6, r.h * 0.3), r.z), Math.max(r.wid, r.half) * 0.45);
        L.glows.forEach((q, j) => { L.heads[j ? L.heads.length - 1 : 0].getWorldPosition(q.position); q.scale.setScalar(ZM.LIGHT_TOWER ? 1.4 : 3.2); q.material.opacity = lit; }); } }
    svTick(rdt);
    if (hid) hideAll();
  }
  // ---------- 🚓🚒🚑 градските служби в града: идват сами 1–2 игрови часа след труса (сирени, буркани), полицията — кордон и патрулка напреки; тръгват си, щом спасяването свърши ----------
  const SV = new Map(), SV_K = [['Police_Sedan', 'police', 3], ['Firetruck', 'fire', 11], ['Ambulance', 'ambulance', 19]], SV_SPD = 14, SV_LANE = 1.9;   // [модел, сирена, на колко м преди мястото спира]
  let tapeT = null, svS = 0, svI = 0;
  const tape = () => tapeT || (tapeT = canvas(64, (x, n) => { for (let i = 0; i < 8; i++) { x.fillStyle = i % 2 ? '#ffffff' : '#d81e1e'; x.fillRect(i * 8, 0, 8, n); } }));
  function svCordon(r) {   // проста лента: стълбчета през ~3 м около руината (докато дойде нашият модел)
    const g = new THREE.Group(), hw = r.wid / 2 + 4, hd = r.half / 2 + 4, P = [[-hw, -hd], [hw, -hd], [hw, hd], [-hw, hd]], pm = new THREE.MeshStandardMaterial({ color: 0xc81e1e, roughness: 0.6 }), pg = new THREE.CylinderGeometry(0.05, 0.05, 1, 6).translate(0, 0.5, 0);
    for (let i = 0; i < 4; i++) { const a = P[i], b = P[(i + 1) % 4], L = Math.hypot(b[0] - a[0], b[1] - a[1]), n = Math.max(1, Math.round(L / 3));
      for (let k = 0; k < n; k++) { const p = new THREE.Mesh(pg, pm); p.position.set(a[0] + (b[0] - a[0]) * k / n, 0, a[1] + (b[1] - a[1]) * k / n); g.add(p); }
      const t = tape().clone(); t.wrapS = THREE.RepeatWrapping; t.repeat.set(L / 0.8, 1); t.needsUpdate = true;
      const s = new THREE.Mesh(new THREE.PlaneGeometry(L, 0.09), new THREE.MeshStandardMaterial({ map: t, side: THREE.DoubleSide, roughness: 0.7 })); s.position.set((a[0] + b[0]) / 2, 0.95, (a[1] + b[1]) / 2); s.rotation.y = Math.atan2(-(b[1] - a[1]), b[0] - a[0]); g.add(s); }
    g.position.set(r.x, 0, r.z); g.rotation.y = r.yaw; g.visible = false; return g; }
  function svFrom(r) { let best = null, bs = -1; for (let k = 0; k < 24; k++) { const p = deps.point(); if (!p) continue; const d = Math.hypot(p.x - r.x, p.z - r.z), s = d < 120 ? d : d > 300 ? 600 - d : 300; if (s > bs) { bs = s; best = p; } } return best; }
  function svPath(x0, z0, r, back) {   // пътят по улиците; спира back м преди мястото (колите — една зад друга)
    const p = (deps.route(x0, z0, r.x, r.z) || []).map(q => ({ x: q.x, z: q.z, ln: q.ln })); if (p.length < 2) return null;
    let rem = back; while (rem > 0 && p.length > 2) { const a = p[p.length - 2], b = p[p.length - 1], l = Math.hypot(b.x - a.x, b.z - a.z); if (l > rem) { const t = rem / l; p[p.length - 1] = { x: b.x + (a.x - b.x) * t, z: b.z + (a.z - b.z) * t }; break; } rem -= l; p.pop(); }
    return p; }
  function svMove(c, dt) { let s = SV_SPD * dt;
    while (c.path && s > 1e-4) { const w = c.path[c.pi]; let x2 = w.x, z2 = w.z;
      if (c.pi > 0 && !c.path[0].ln) { const pv = c.path[c.pi - 1], dx = w.x - pv.x, dz = w.z - pv.z, l = Math.hypot(dx, dz) || 1; x2 += -dz / l * SV_LANE; z2 += dx / l * SV_LANE; }
      const dx = x2 - c.x, dz = z2 - c.z, d = Math.hypot(dx, dz);
      if (d <= s) { c.x = x2; c.z = z2; s -= d; if (++c.pi >= c.path.length) c.path = null; } else { c.x += dx / d * s; c.z += dz / d * s; s = 0; let dy = Math.atan2(dx, dz) - c.yaw; dy = Math.atan2(Math.sin(dy), Math.cos(dy)); c.yaw += dy * Math.min(1, dt * 8); } }
    c.o.position.set(c.x, 0, c.z); c.o.rotation.y = c.yaw; }
  function svSpawn(e, now) {   // now — пристигат ли направо (записът след зареждане / отдавна е минал трусът)
    const r = e.r, sc = deps.scene(), st0 = svFrom(r); e.cars = []; if (!st0) return;
    SV_K.forEach(([k, kind, back], i) => { const nm = 'sf-car-' + k; if (deps.has && !deps.has(nm)) return; const path = svPath(st0.x, st0.z, r, back); if (!path) return;
      const o = deps.model(nm, 1); o.userData.beaconsOn = 1; o.userData.noSiren = 1; o.visible = false; sc.add(o);
      const c = { o, x: st0.x, z: st0.z, yaw: 0, path, pi: 0, stage: 'go', delay: now ? 0 : i * (1.5 + Math.random() * 2.5), kind, k, hold: 0 };
      if (now) { const a = path[path.length - 2], b = path[path.length - 1]; c.x = b.x; c.z = b.z; c.yaw = Math.atan2(b.x - a.x, b.z - a.z); c.path = null; c.stage = 'hold'; c.hold = 99; if (kind === 'police') c.yaw += Math.PI / 2; c.o.visible = true; c.o.position.set(c.x, 0, c.z); c.o.rotation.y = c.yaw; }
      e.cars.push(c); });
    if (now && e.cord) e.cord.visible = true; }
  function svKill(id) { const e = SV.get(id); if (!e) return; for (const c of e.cars || []) c.o.parent && c.o.parent.remove(c.o); if (e.cord) e.cord.parent && e.cord.parent.remove(e.cord); SV.delete(id); }
  function svTick(rdt) {
    if (!deps.model || !deps.route || !deps.scene || !deps.point) return; const O = st(), m = O.act, cid = deps.cityId(), now = day(), dt = Math.min(rdt, 0.1);
    for (const id of [...SV.keys()]) { const e = SV.get(id); if (vis.get(id) !== e.v || e.r.city !== cid || !O.recs.includes(e.r)) svKill(id); }   // sync() строи руините наново — и службите наново
    if (m && !m.out && m.cid === cid) for (const r of O.recs) if (r.q === m.id && r.st === 'rescue' && vis.has(r.id) && !SV.has(r.id)) {
      const e = { r, v: vis.get(r.id), at: r.t0 + (1 + Math.random()) / (deps.hpd ? deps.hpd() : 24), cars: null, cord: svCordon(r) }; vis.get(r.id).g.add(e.cord); SV.set(r.id, e); if (now - r.t0 > 2.5 / (deps.hpd ? deps.hpd() : 24)) svSpawn(e, true); }   // 1–2 игрови часа след труса
    const cam = deps.cam && deps.cam(), on = [];
    for (const [id, e] of SV) { const r = e.r, stay = !!(m && !m.out && r.q === m.id && r.st === 'rescue');
      if (!e.cars) { if (!stay) { svKill(id); continue; } if (now >= e.at) svSpawn(e, false); continue; }
      if (!stay && !e.leave) { e.leave = true; if (e.cord) e.cord.visible = false; const p = svFrom(r); e.cars.forEach((c, i) => { c.stage = 'leave'; c.wait = i * (1 + Math.random() * 2); c.pi = 0; c.path = p ? (deps.route(c.x, c.z, p.x, p.z) || []).map(q => ({ x: q.x, z: q.z, ln: q.ln })) : null; if (!c.path || c.path.length < 2) c.path = null; }); }
      let gone = 0;
      for (const c of e.cars) {
        if (c.stage === 'go') { if (c.delay > 0) { c.delay -= rdt; continue; } c.o.visible = true; if (c.path) svMove(c, dt); else { c.stage = 'hold'; if (c.kind === 'police') { c.yaw += Math.PI / 2; c.o.rotation.y = c.yaw; if (e.cord) e.cord.visible = true; } } }   // патрулката — напреки на улицата
        else if (c.stage === 'hold') c.hold += rdt;
        else if (c.stage === 'leave') { c.o.userData.beaconsOn = 0; if (c.wait > 0) c.wait -= rdt; else if (c.path) svMove(c, dt); else { c.stage = 'gone'; c.o.parent && c.o.parent.remove(c.o); } }
        if (c.stage === 'gone') gone++; else if (c.o.visible && (c.stage === 'go' || (c.stage === 'hold' && c.hold < 15))) on.push(c); }   // сирена — докато идват и първите ~15 s на място
      if (e.leave && gone === e.cars.length) svKill(id); }
    if (on.length && cam && (svS -= rdt) <= 0 && !(deps.muted && deps.muted())) { const c = on[svI++ % on.length]; svS = playSiren(c.kind, c.o, Math.hypot(c.x - cam.x, c.z - cam.z, cam.y), 5) ? 7 : 1; }   // далеч от камерата (> 220 м) — тихо
  }
  // ---------- __dbg ----------
  function dbg(mag = 6.2, cityId) {
    if (cityId && cityId !== deps.cityId()) { if (deps.goCity) { deps.goCity(cityId); return tr('🌍 Смених града на {0} — пусни пак __dbg.quake({1}), щом се зареди.', [cityId, mag]); } return 'друг град — влез първо в него'; }
    const O = st(); if (O && O.act) { if (!O.act.out) finishMission(fix(O.act), false, true); archive(); } if (O) O.next = 0;   // тест: старата операция се приключва (с намаленото плащане)
    return quake(mag, { at: deps.target && deps.target() });
  }
  function look() { const O = st(), e = O && O.epi; if (!e) return null; deps.fly(e.x, e.z); return [Math.round(e.x), Math.round(e.z)]; }
  const Q = { update, shake, unshake, dbg, look, open, orders, api, state: st, quake, svc: () => [...SV.values()].map(e => ({ id: e.r.id, cars: e.cars && e.cars.map(c => [c.k, c.stage, Math.round(c.x), Math.round(c.z)]), cord: !!(e.cord && e.cord.visible) })),   // svc — за проверка: градските служби
    _start: (mag, n = 5) => startMission(mag, Array.from({ length: n }, () => ({ k: 'wood' })), deps.cityId()) };   // _start — само мисията (без руини), за проверка на сметките
  window.__quake = Q; return Q;
}
