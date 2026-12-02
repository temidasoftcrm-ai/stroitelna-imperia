// skele3d.js — 🏗️ skele-3d (2.12): истинско скеле около всяка строяща се сграда (къщи, блокове, офиси, магазини) вместо жълтите линии.
// Общо — по кутията на сградата: два реда вертикални тръби (вътрешен и външен, 0,8 м един от друг) през ~2,4 м, хоризонтали през 2 м,
// диагонали по външната страна, дъсчени платформи на всяко ниво, перила, стълба в единия ъгъл, кофи/торби/палет с тухли по платформите.
// Всичко е InstancedMesh (по 1 рисуване на вид) и следва равнината на изрязване на строежа (clip) — расте и се маха като старото скеле.
//   import { skele3d } from './skele3d.js';
//   const s = skele3d({ x, z, w, d, y0, h, clip, seed });   // x, z — центърът; w, d — външните размери на сградата; y0…h — от/до
import * as THREE from 'three';

let woodTex = null;
function planks() {   // дъските: светло дърво с тъмни фуги (1 повторение ≈ 1 м)
  if (woodTex) return woodTex;
  const c = document.createElement('canvas'); c.width = 64; c.height = 64; const g = c.getContext('2d');
  g.fillStyle = '#b48a55'; g.fillRect(0, 0, 64, 64);
  for (let i = 0; i < 64; i += 16) { g.fillStyle = i % 32 ? '#a27a48' : '#bf955e'; g.fillRect(0, i, 64, 14); g.fillStyle = '#6e5232'; g.fillRect(0, i + 14, 64, 2); }
  for (let i = 0; i < 40; i++) { g.fillStyle = 'rgba(80,55,30,0.25)'; g.fillRect((i * 37) % 64, (i * 23) % 64, 6, 1); }
  woodTex = new THREE.CanvasTexture(c); woodTex.wrapS = woodTex.wrapT = THREE.RepeatWrapping; woodTex.colorSpace = THREE.SRGBColorSpace; woodTex.anisotropy = 4;
  return woodTex;
}
const MATS = new Map();
function mat(kind, clip) {   // материалите — споделени по равнина (всяка площадка има своя clip)
  const key = kind + ':' + (clip ? clip.uuid || (clip.uuid = THREE.MathUtils.generateUUID()) : '-');
  if (MATS.has(key)) return MATS.get(key);
  const cp = clip ? [clip] : null; let m;
  if (kind === 'tube') m = new THREE.MeshStandardMaterial({ color: 0xc9cdd2, metalness: 0.6, roughness: 0.4 });
  else if (kind === 'tubeY') m = new THREE.MeshStandardMaterial({ color: 0xe0a12a, metalness: 0.3, roughness: 0.5 });   // жълтите перила/диагонали — видими отвисоко
  else if (kind === 'deck') m = new THREE.MeshStandardMaterial({ map: planks(), roughness: 0.85 });
  else if (kind === 'toe') m = new THREE.MeshStandardMaterial({ color: 0xd9832b, roughness: 0.8 });
  else if (kind === 'bucket') m = new THREE.MeshStandardMaterial({ color: 0x2f6fb8, roughness: 0.6 });
  else if (kind === 'bag') m = new THREE.MeshStandardMaterial({ color: 0xd8d2c2, roughness: 0.95 });
  else m = new THREE.MeshStandardMaterial({ color: 0xa8482f, roughness: 0.9 });   // тухли
  if (cp) { m.clippingPlanes = cp; m.clipShadows = true; }
  MATS.set(key, m); return m;
}
const GEO = {
  tube: new THREE.CylinderGeometry(0.05, 0.05, 1, 6),   // по-дебели от истинските (4,8 см), за да се виждат отвисоко
  box: new THREE.BoxGeometry(1, 1, 1),
  bucket: new THREE.CylinderGeometry(0.16, 0.13, 0.32, 8),
};
function rnd(seed) { let s = (seed | 0) * 2654435761 >>> 0 || 1; return () => ((s = (s * 1664525 + 1013904223) >>> 0) / 4294967296); }

export function skele3d({ x = 0, z = 0, w, d, y0 = 0, h, clip = null, seed = 1 }) {
  const g = new THREE.Group(); g.name = 'skele3d';
  const R = rnd(seed), GAP = 0.35, DEP = 0.8, LIFT = 2.0;   // отстояние от стената, ширина на скелето, височина на ниво
  const hw = w / 2 + GAP, hd = d / 2 + GAP;   // вътрешният ред
  const tubes = [], yel = [], decks = [], toes = [], buckets = [], bags = [], bricks = [];
  const M = new THREE.Matrix4(), Q = new THREE.Quaternion(), S = new THREE.Vector3(), P = new THREE.Vector3(), UP = new THREE.Vector3(0, 1, 0);
  const seg = (list, a, b) => { const v = new THREE.Vector3().subVectors(b, a), L = v.length(); if (L < 1e-3) return; Q.setFromUnitVectors(UP, v.divideScalar(L)); list.push(M.compose(P.addVectors(a, b).multiplyScalar(0.5), Q, S.set(1, L, 1)).clone()); };
  const lifts = []; for (let y = y0 + LIFT; y <= h + 0.01; y += LIFT) lifts.push(y);
  if (!lifts.length || lifts[lifts.length - 1] < h - 0.6) lifts.push(h);
  const top = h + 1.0;   // тръбите стърчат над последното ниво (перила)
  // четирите страни: (начало, посока по страната, дължина, нормала навън)
  const sides = [[new THREE.Vector3(-hw, 0, hd), new THREE.Vector3(1, 0, 0), 2 * hw, new THREE.Vector3(0, 0, 1)], [new THREE.Vector3(hw, 0, hd), new THREE.Vector3(0, 0, -1), 2 * hd, new THREE.Vector3(1, 0, 0)],
                 [new THREE.Vector3(hw, 0, -hd), new THREE.Vector3(-1, 0, 0), 2 * hw, new THREE.Vector3(0, 0, -1)], [new THREE.Vector3(-hw, 0, -hd), new THREE.Vector3(0, 0, 1), 2 * hd, new THREE.Vector3(-1, 0, 0)]];
  sides.forEach(([o, t, L, n], si) => {
    const nb = Math.max(1, Math.round(L / 2.4)), bay = L / nb;
    for (const off of [0, DEP]) {   // вътрешен и външен ред
      const base = o.clone().addScaledVector(n, off);
      for (let i = 0; i <= nb; i++) { const p = base.clone().addScaledVector(t, i * bay); seg(tubes, new THREE.Vector3(p.x, y0, p.z), new THREE.Vector3(p.x, top, p.z)); }
      for (const y of lifts) seg(tubes, new THREE.Vector3(base.x, y, base.z), base.clone().addScaledVector(t, L).setY(y));   // хоризонталите
    }
    const ob = o.clone().addScaledVector(n, DEP);
    for (const y of lifts) {   // перила (външно, +1 м) и бордова дъска
      seg(yel, ob.clone().setY(y + 1.0), ob.clone().addScaledVector(t, L).setY(y + 1.0));
      const c = o.clone().addScaledVector(n, DEP / 2).addScaledVector(t, L / 2);
      const rot = Math.atan2(t.x, t.z);
      decks.push(M.compose(new THREE.Vector3(c.x, y, c.z), Q.setFromAxisAngle(UP, rot), S.set(DEP, 0.05, L)).clone());
      toes.push(M.compose(ob.clone().addScaledVector(t, L / 2).setY(y + 0.1), Q.setFromAxisAngle(UP, rot), S.set(0.03, 0.15, L)).clone());
      // по платформите: кофа, торба, палет с тухли (по сийда)
      if (R() < 0.55) { const q = c.clone().addScaledVector(t, (R() - 0.5) * L * 0.8); buckets.push(M.compose(q.setY(y + 0.19), Q.identity(), S.set(1, 1, 1)).clone()); }
      if (R() < 0.35) { const q = c.clone().addScaledVector(t, (R() - 0.5) * L * 0.8); bags.push(M.compose(q.setY(y + 0.11), Q.setFromAxisAngle(UP, R() * 3), S.set(0.45, 0.16, 0.7)).clone()); }
      if (R() < 0.25) { const q = c.clone().addScaledVector(t, (R() - 0.5) * L * 0.7); bricks.push(M.compose(q.setY(y + 0.25), Q.setFromAxisAngle(UP, rot), S.set(0.6, 0.4, 0.9)).clone()); }
    }
    for (let i = 0; i < nb; i++) {   // диагоналите по външната страна — зиг-заг през нивата
      let ya = y0;
      for (const y of lifts) { const a = ob.clone().addScaledVector(t, (i + ((lifts.indexOf(y) + i) % 2)) * bay).setY(ya), b = ob.clone().addScaledVector(t, (i + 1 - ((lifts.indexOf(y) + i) % 2)) * bay).setY(y); if (i % 2 === 0) seg(yel, a, b); ya = y; }
    }
    if (si === 0) {   // стълба в ъгъла: две рамена + стъпала през 0,3 м
      const a = o.clone().addScaledVector(n, DEP + 0.25).addScaledVector(t, 0.3), b = a.clone().addScaledVector(t, 0.45);
      seg(yel, a.clone().setY(y0), a.clone().setY(top)); seg(yel, b.clone().setY(y0), b.clone().setY(top));
      for (let y = y0 + 0.3; y < top; y += 0.3) seg(tubes, a.clone().setY(y), b.clone().setY(y));
    }
  });
  const inst = (geo, kind, list, shadow = true) => { if (!list.length) return; const im = new THREE.InstancedMesh(geo, mat(kind, clip), list.length); list.forEach((m, i) => im.setMatrixAt(i, m)); im.instanceMatrix.needsUpdate = true; im.castShadow = shadow; im.receiveShadow = true; im.frustumCulled = false; g.add(im); };
  inst(GEO.tube, 'tube', tubes); inst(GEO.tube, 'tubeY', yel); inst(GEO.box, 'deck', decks); inst(GEO.box, 'toe', toes, false);
  inst(GEO.bucket, 'bucket', buckets, false); inst(GEO.box, 'bag', bags, false); inst(GEO.box, 'brick', bricks);
  g.position.set(x, 0, z);
  g.userData.skele3d = { tubes: tubes.length + yel.length, decks: decks.length };
  return g;
}
