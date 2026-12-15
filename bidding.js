// bidding.js — наддаване за поръчки: вместо просто „Приеми“, предлагаш цена. По-ниската цена печели по-често;
// репутацията и предсрочните обекти помагат. Ако има конкурент (o.rival от rivals.js), състезаваш се с неговата цена.

export const BID_STEPS = [0.85, 0.9, 0.95, 1, 1.05, 1.1, 1.2];

// шанс да спечелиш при множител m спрямо бюджета на клиента (o.reward); rep = звезди 0–5
export function winChance(o, m, rep = 0) {
  const rivalM = o.rival && o.rival.bid ? o.rival.bid / o.reward : 1;   // конкурентът предлага rivalM × бюджета
  // базово: при m = цената на конкурента ~55%, всеки 5% по-евтино +17%, по-скъпо −20%; репутацията дава до +15%
  const diff = (rivalM - m) / 0.05;
  const p = 0.55 + diff * (diff > 0 ? 0.17 : 0.2) + rep * 0.03;
  return Math.max(0.03, Math.min(0.98, p));
}
// решава офертата: { win, price, rivalNm }
import { offerPrice, advanceOf } from './ledger.js';
export const bidPrice = (o, m) => offerPrice(o.reward, m);   // SI-11: една сума за офертата, аванса и договора (ledger.js)
export const bidAdvance = (o, m) => advanceOf(bidPrice(o, m));
export function resolveBid(o, m, rep = 0) {
  const price = bidPrice(o, m);
  return { win: Math.random() < winChance(o, m, rep), price, rivalNm: o.rival ? o.rival.nm : 'конкурентна фирма' };
}
// HTML за картата на офертата: бутони за цената и шанс; selected = избраният множител
export function bidHtml(o, selected, rep, fmt, sure = false) {   // sure — 🎯 first-sure: първата поръчка на новия играч печели винаги (first-steps) — шансът е 100%
  const m = selected || 1, ch = sure ? 1 : winChance(o, m, rep);
  return `<div class="bidrow" style="margin-top:8px">
    <div class="meta" style="margin:0 0 4px">💬 Твоята оферта: <b style="color:var(--txt)">${fmt(bidPrice(o, m))} €</b>
      · шанс <b style="color:${ch > 0.6 ? 'var(--ok)' : ch > 0.35 ? 'var(--acc)' : 'var(--bad)'}">${Math.round(ch * 100)}%</b>${sure ? ' — първата поръчка е сигурна' : ''}
      ${o.rival ? ` · ${o.rival.nm} предлага ~${fmt(o.rival.bid)} €` : ''}</div>
    ${globalThis.__adv30 ? `<div class="meta" style="margin:0 0 4px">💶 Аванс 30% при приемане: <b style="color:var(--ok)">${fmt(bidAdvance(o, m))} €</b> · остават 70% при завършване</div>` : ''}
    <div style="display:flex;gap:4px;flex-wrap:wrap">${BID_STEPS.map(s => `<button class="btn2" data-bid="${o.id}:${s}" style="padding:6px 9px;font-size:13px;${s === m ? 'background:var(--acc);color:#1a1200;border-color:var(--acc)' : ''}">${s < 1 ? '−' : s > 1 ? '+' : ''}${Math.round(Math.abs(s - 1) * 100)}%</button>`).join('')}</div>
  </div>`;
}
