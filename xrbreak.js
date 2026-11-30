// xrbreak.js — 🛑 vr-break (30.11): почивка във VR върху макета на xrview.js. Включено винаги, когато е включен VR изгледът.
// Общият модул е vr-break.js (копие от ~/Documents/Games/shared/vr-break.js — не се пипа тук): 30 мин → „Време е за почивка“
// (продължава със спусъка), 60 мин → запис и изход от VR. Проба: ?vrbreak=fast (30 с / 60 с).
// Защо обвивка: в xrview светът НЕ е в метри (камерата на очилата е в rig, увеличен S пъти), а vr-break слага таблото
// на 1,4 „единици“ пред камерата. Затова таблото живее в своя малка сцена в метрите на rig: при поставянето групата е без
// преобразуване, а камерата е главата в rig (xrCam.matrix); при рисуването групата получава rig.matrix — като макета (props).
import * as THREE from 'three';
import './vr-break.js';

export function createXrBreak({ renderer, rig, xrCam, setSpeed, getSpeed, save, busy }) {
  const xr = renderer.xr;
  const scene = new THREE.Scene(), g = new THREE.Group(); g.matrixAutoUpdate = false; scene.add(g);
  const head = new THREE.Object3D(); head.matrixAutoUpdate = false;
  // vr-break гледа renderer.xr: сесията (спусъка, началото/края) е истинската, но „isPresenting“ е false → поставя спрямо `head`
  const fake = { xr: { get isPresenting() { return false; }, getSession: () => xr.getSession(), addEventListener: (t, f) => xr.addEventListener(t, f) } };
  let sp0 = null, lastT = 0;
  const brk = globalThis.createVRBreak({ THREE, renderer: fake, scene: g, camera: head,
    canPause: () => !(busy && busy()),   // градът е само за гледане — безопасно е винаги, освен докато макетът се строи
    onPause: () => { try { const s = getSpeed(); if (typeof s === 'number' && s > 0) { sp0 = s; setSpeed(0); } } catch (e) { } },   // скорост 0 = пауза на играта
    onResume: () => { if (sp0 != null) try { setSpeed(sp0); } catch (e) { } sp0 = null; },
    onExit: () => { if (save) save(); else dispatchEvent(new Event('pagehide')); } });   // pagehide → save(true) в game.js (+ cloud/devlevel)
  xr.addEventListener('sessionstart', () => { lastT = 0; });
  return {
    /** във всеки кадър на очилата; true — таблото е отворено (без палките/бутоните на макета) */
    update() {   // своят часовник: времето на кадъра в xrview идва от два източника (на емулатора dt става отрицателно)
      const now = performance.now(), dt = lastT ? Math.max(0, (now - lastT) / 1000) : 0; lastT = now;
      head.matrix.copy(xrCam.matrix); head.matrixWorldNeedsUpdate = true; return brk.update(dt); },
    /** след макета: таблото над всичко, в метрите на rig */
    render(render0, cam) {
      if (!brk.panel.visible) return;
      g.matrix.copy(rig.matrix); g.matrixWorldNeedsUpdate = true;
      const ac = renderer.autoClear, cp = renderer.clippingPlanes; renderer.autoClear = false; renderer.clippingPlanes = [];
      try { render0(scene, cam); } finally { renderer.autoClear = ac; renderer.clippingPlanes = cp; g.matrix.identity(); g.updateMatrixWorld(true); }
    },
    get open() { return brk.open; },
    brk,
  };
}
