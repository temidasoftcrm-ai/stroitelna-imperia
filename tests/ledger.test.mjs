// SI-25: един договор и една продажба на парцел — без DOM и WebGL.  Пускане: node tests/ledger.test.mjs
import assert from 'node:assert/strict';
import { offerPrice, advanceOf, payoutOf, settleContract, landSellBlock, landBuildOk, sellLandState } from '../ledger.js';
let n = 0; const t = (nm, f) => { f(); n++; console.log('✓', nm); };
t('оферта +20% от 26 500 → 32 000, аванс 9 600 (SI-11)', () => { assert.equal(offerPrice(26500, 1.2), 32000); assert.equal(advanceOf(32000), 9600); });
t('всички 7 стъпки: аванс = 30% от същата цена', () => { for (const m of [0.85, 0.9, 0.95, 1, 1.05, 1.1, 1.2]) { const p = offerPrice(26500, m); assert.equal(advanceOf(p), Math.round(p * 0.3 / 100) * 100); } });
t('навреме / предсрочно / закъснение', () => {
  const P = { reward: 100000, deadlineDay: 20, repGain: 0.4 };
  assert.deepEqual(payoutOf(P, 20), { amount: 100000, repDelta: 0.4, note: 'навреме' });
  assert.equal(payoutOf(P, 18).amount, 110000);
  assert.equal(payoutOf(P, 23).amount, 85000);
  assert.equal(payoutOf(P, 40).amount, 60000);   // долна граница 60%
});
t('договор: аванс + остатък = плащането', () => { const c = settleContract({ reward: 26500, m: 1.2, deadlineDay: 11, repGain: 0.3 }, 11); assert.equal(c.adv + c.rest, 32000); assert.equal(c.rest, 22400); });
t('продажба на парцел: блок при въртене и чужд парцел (SI-01)', () => {
  const E = { land: [5, 7] };
  assert.equal(landSellBlock(E, 5, true), 'rolling'); assert.equal(landSellBlock(E, 9), 'not-owned'); assert.equal(landSellBlock(E, 5), null);
  const r = sellLandState(E, { landPrice: { 5: 37500, 7: 1 }, landDay: { 5: 3 } }, 5);
  assert.deepEqual(r.land, [7]); assert.equal(r.landPrice[5], undefined); assert.equal(r.landPrice[7], 1); assert.deepEqual(E.land, [5, 7]);   // входът не се пипа
  assert.equal(landBuildOk({ land: r.land }, 5), false);
});
console.log(`\n${n} теста — всички минаха`);
