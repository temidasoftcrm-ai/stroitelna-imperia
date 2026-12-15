// ledger.js — чистите сметки на договора и прехода на парцела (SI-25: без DOM, WebGL и глобално състояние).
// game.js и economy.js ги ползват; tests/ledger.test.mjs ги проверява с node.
export const ADV_SHARE = 0.3;
// цената на офертата при множител m (закръглена до 500 €) — същата за бутона, аванса и договора
export const offerPrice = (reward, m = 1) => Math.round(reward * m / 500) * 500;
// аванс при приемане (закръглен до 100 €) от договорената цена
export const advanceOf = price => price > 0 ? Math.round(price * ADV_SHARE / 100) * 100 : 0;
// плащане при завършване: бонус за предсрочно (2+ дни), глоба за закъснение (мин. 60%), промяна на репутацията
export function payoutOf(project, day) {
  const late = day - project.deadlineDay;
  let amount = project.reward, repDelta, note;
  if (late > 0) { amount = Math.round(project.reward * Math.max(0.6, 1 - 0.05 * late)); repDelta = late <= 1 ? 0 : -Math.round(Math.min(0.15, 0.02 * (late - 1) + (project.reward >= 150000 ? 0.03 : 0.01)) * 100) / 100; note = `закъснение ${late} ${late === 1 ? 'ден' : 'дни'}`; }   // 1 ден гратис за звездите
  else if (late <= -2) { amount = Math.round(project.reward * 1.1); repDelta = project.repGain * 1.5; note = 'предсрочно (+10%)'; }
  else { repDelta = project.repGain; note = 'навреме'; }
  return { amount, repDelta, note };
}
// целият договор: цена → аванс → остатък при завършване в даден ден
export function settleContract({ reward, m = 1, deadlineDay, repGain = 0, advance = true }, day) {
  const price = offerPrice(reward, m), adv = advance ? advanceOf(price) : 0;
  const pay = payoutOf({ reward: price, deadlineDay, repGain }, day);
  return { price, adv, rest: Math.max(0, pay.amount - adv), total: Math.max(pay.amount, adv), repDelta: pay.repDelta, note: pay.note };
}
// ---- парцел: est = { land: [id…] }, rolling — дали за него се върти „🎲 Строй“
export function landSellBlock(est, id, rolling = false) {
  if (rolling) return 'rolling';
  if (!est || !est.land || !est.land.includes(id)) return 'not-owned';
  return null;
}
export const landBuildOk = (est, id) => !!(est && est.land && est.land.includes(id));
// продажба: { land, landPrice, landDay } без мутация на входа
export function sellLandState(est, prices, id) {
  return { land: est.land.filter(x => x !== id), landPrice: prices.landPrice ? Object.fromEntries(Object.entries(prices.landPrice).filter(([k]) => +k !== id)) : prices.landPrice,
    landDay: prices.landDay ? Object.fromEntries(Object.entries(prices.landDay).filter(([k]) => +k !== id)) : prices.landDay };
}
