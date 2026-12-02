// 🚗 nashi-koli v18: регистрационните номера — различни по сийд на колата (измислени, в български формат:
// код на областта (1–2 латински букви, които съвпадат с кирилските) + 4 цифри + 2 букви; синя ивица „BG“ отляво).
// Материалите са пул (PL_N на брой) — колата взема един по сийда си; номерът е отделна част 'nomer_F' / 'nomer_R' в нашите GLB.
const OBL = ['A', 'B', 'BH', 'BP', 'BT', 'CA', 'CB', 'C', 'CH', 'CM', 'CO', 'CC', 'CT', 'E', 'EB', 'EH', 'H', 'K', 'KH', 'M', 'OB', 'P', 'PA', 'PB', 'PK', 'PP', 'T', 'TX', 'X', 'Y'];
const BUK = 'ABEKMHOPCTYX';
export const PL_N = 24;
const pool = [];
const rnd = s => () => { s = (s * 1664525 + 1013904223) >>> 0; return s / 4294967296; };
export function plateText(seed) {
  const r = rnd((seed * 2654435761) >>> 0); r();
  const o = OBL[Math.floor(r() * OBL.length)], n = String(1000 + Math.floor(r() * 9000)), b = BUK[Math.floor(r() * BUK.length)] + BUK[Math.floor(r() * BUK.length)];
  return `${o} ${n} ${b}`;
}
export function plateMat(THREE, seed) {
  const k = ((seed % PL_N) + PL_N) % PL_N;
  if (pool[k]) return pool[k];
  const c = document.createElement('canvas'); c.width = 256; c.height = 56; const g = c.getContext('2d');
  g.fillStyle = '#f4f4f0'; g.fillRect(0, 0, 256, 56); g.strokeStyle = '#222'; g.lineWidth = 3; g.strokeRect(1.5, 1.5, 253, 53);
  g.fillStyle = '#1d3f9a'; g.fillRect(3, 3, 26, 50); g.fillStyle = '#ffd21e'; g.beginPath(); g.arc(16, 18, 7, 0, Math.PI * 2); g.fill();
  g.fillStyle = '#fff'; g.font = 'bold 13px sans-serif'; g.textAlign = 'center'; g.fillText('BG', 16, 46);
  g.fillStyle = '#111'; g.font = 'bold 34px "DejaVu Sans Condensed", Arial Narrow, sans-serif'; g.textBaseline = 'middle'; g.fillText(plateText(k + 1), 143, 30, 216);
  const t = new THREE.CanvasTexture(c); t.colorSpace = THREE.SRGBColorSpace; t.anisotropy = 4; t.flipY = false;
  return (pool[k] = new THREE.MeshStandardMaterial({ name: 'nomer', map: t, roughness: 0.6, emissive: 0xffffff, emissiveMap: t, emissiveIntensity: 0.18 })   /* леко осветен номер (нощем се чете) */);
}
// всички номера на колата → номерът по сийда (предният и задният — еднакви)
export function setPlates(THREE, root, seed) { root.traverse(o => { if (o.isMesh && o.material && o.material.name === 'nomer') o.material = plateMat(THREE, seed); }); }
