/* vr-break.js — почивка във VR за всички игри на ТЕМИДАСОФТ (30.11.2026)
 *
 * 30 мин в очилата → пауза с „Време е за почивка“ (продължаваш с бутон).
 * 60 мин          → записва и излиза от VR („Почини си 10 минути“).
 * 10 мин извън очилата → броенето започва отначало. След излизане на 60-ата
 * минута, ако влезеш пак без почивка, следващото излизане е след още 30 мин.
 * Показва се само в „безопасен“ момент (canPause), не насред бой; ако такъв
 * не дойде до 3 минути — показва се така или иначе.
 *
 * Обикновен скрипт (без export) — работи и с <script src>, и с import './vr-break.js'.
 * ГЛАВНОТО КОПИЕ е ~/Documents/Games/shared/vr-break.js; в игрите са копия.
 *
 *   const brk = createVRBreak({ THREE, renderer, scene, camera,
 *     canPause: () => state === 'between-levels',   // по желание
 *     onPause: () => game.pause(),      // таблото се отваря: истинската пауза на играта
 *     onResume: () => game.resume(),    // само след „още малко“; след излизане играта
 *                                       // остава на своята пауза (onResume не се вика)
 *     onExit: () => save() });          // записва преди излизане от VR
 *   scene е сцената, която се рисува във VR (без мащаб — таблото е 1,2 × 0,6 м).
 *   // във всеки кадър (и в VR цикъла):
 *   if (brk.update(dt)) return;   // true = таблото е отворено, играта стои
 *
 * Ръце без контролери (hand tracking): няма gamepad, затова таблото за 30 мин
 * се затваря и с щипване (selectstart на сесията), и само след 8 с.
 *
 * Проба: ?vrbreak=fast — 30 с / 60 с вместо 30 / 60 мин;
 *        ?vrbreak=show — държи се като в очилата и на компютъра (таблото пред camera).
 */
(function () {
  'use strict';
  const QS = new URLSearchParams(location.search);
  const FAST = QS.get('vrbreak') === 'fast' || QS.get('vrbreak') === 'show';
  const SIM = QS.get('vrbreak') === 'show';
  const MIN = FAST ? 1 : 60;                       // секунди в „минута“
  const REMIND = 30 * MIN, STOP = 60 * MIN, REST = (FAST ? 0.5 : 10) * 60, GRACE = 3 * MIN;
  const KEY = 'temida.vrbreak';
  const BG = /^bg\b/i.test(navigator.language || '');
  const TX = BG ? {
    t1: 'ВРЕМЕ Е ЗА ПОЧИВКА', s1: 'Играеш от 30 минути. Свали очилата за малко,\nпогледни надалеч и пийни вода.',
    b1: 'Натисни спусъка за още малко', w1: 'Изчакай…', h1: 'Щипни с пръсти за още малко',
    t2: 'ПОЧИНИ СИ 10 МИНУТИ', s2: 'Играеш от цял час. Напредъкът е записан.\nИзлизаме от VR след', b2: 'Натисни спусъка, за да излезеш веднага', h2: 'Щипни с пръсти, за да излезеш веднага',
  } : {
    t1: 'TIME FOR A BREAK', s1: 'You have played for 30 minutes. Take the headset off\nfor a moment, look into the distance, drink some water.',
    b1: 'Pull the trigger to keep playing', w1: 'Wait…', h1: 'Pinch to keep playing',
    t2: 'TAKE A 10-MINUTE BREAK', s2: 'You have played for a full hour. Your progress is saved.\nLeaving VR in', b2: 'Pull the trigger to leave now', h2: 'Pinch to leave now',
  };

  function load() { try { return JSON.parse(localStorage.getItem(KEY)) || {}; } catch (e) { return {}; } }
  function save(o) { try { localStorage.setItem(KEY, JSON.stringify(o)); } catch (e) {} }

  globalThis.createVRBreak = function (o) {
    const { THREE, renderer } = o;
    const canPause = o.canPause || (() => true);
    let st = load();
    // почивал ли е достатъчно от последния път
    const rested = () => !st.end || (Date.now() - st.end) / 1000 >= REST;
    if (rested()) st = { used: 0, stopAt: STOP, reminded: false };
    let presenting = false, mode = null, open = 0, waitSafe = 0, count = 0, trigWas = true, exitAt = 0;
    let pinched = false, handsOnly = false;          // ръце без gamepad: щипване / само след 8 с
    const HANDS_AUTO = 8;

    // ---- таблото: платно → текстура пред погледа ----
    const cv = document.createElement('canvas'); cv.width = 1024; cv.height = 512;
    const cx = cv.getContext('2d');
    const tex = new THREE.CanvasTexture(cv);
    if ('colorSpace' in tex && THREE.SRGBColorSpace) tex.colorSpace = THREE.SRGBColorSpace;
    const mat = new THREE.MeshBasicMaterial({ map: tex, transparent: true, depthTest: false, depthWrite: false, toneMapped: false, fog: false });
    mat.userData.noBend = true;                    // POP!: без огъването на сцената
    const panel = new THREE.Mesh(new THREE.PlaneGeometry(1.2, 0.6), mat);
    panel.renderOrder = 10000; panel.visible = false; panel.frustumCulled = false;
    panel.name = 'vr-break';
    (o.scene || o.camera).add(panel);
    const _p = new THREE.Vector3(), _q = new THREE.Quaternion(), _f = new THREE.Vector3(), _s = new THREE.Vector3();
    let placed = false;

    function paint() {
      const W = cv.width, H = cv.height;
      cx.clearRect(0, 0, W, H);
      cx.fillStyle = 'rgba(8,12,30,.92)'; roundRect(8, 8, W - 16, H - 16, 36); cx.fill();
      cx.strokeStyle = mode === 'stop' ? '#ff8a5c' : '#7fd4ff'; cx.lineWidth = 6; cx.stroke();
      cx.textAlign = 'center'; cx.textBaseline = 'middle';
      cx.fillStyle = mode === 'stop' ? '#ffb38a' : '#bfe9ff';
      cx.font = 'bold 64px system-ui, sans-serif';
      cx.fillText(mode === 'stop' ? TX.t2 : TX.t1, W / 2, 110);
      cx.fillStyle = '#e8ecf8'; cx.font = '34px system-ui, sans-serif';
      const lines = (mode === 'stop' ? TX.s2 + ' ' + Math.max(0, Math.ceil(count)) + (BG ? ' с' : ' s') : TX.s1).split('\n');
      lines.forEach((l, i) => cx.fillText(l, W / 2, 220 + i * 50));
      const ready = open >= (mode === 'stop' ? 1 : 3);
      cx.fillStyle = ready ? '#ffd76a' : '#8a93b0'; cx.font = 'bold 36px system-ui, sans-serif';
      const rb = handsOnly ? TX.h1 + ' (' + Math.max(0, Math.ceil(HANDS_AUTO - open)) + ')' : TX.b1;
      cx.fillText(mode === 'stop' ? (handsOnly ? TX.h2 : TX.b2) : (ready ? rb : TX.w1), W / 2, 410);
      tex.needsUpdate = true;
    }
    function roundRect(x, y, w, h, r) {
      cx.beginPath(); cx.moveTo(x + r, y); cx.arcTo(x + w, y, x + w, y + h, r); cx.arcTo(x + w, y + h, x, y + h, r);
      cx.arcTo(x, y + h, x, y, r); cx.arcTo(x, y, x + w, y, r); cx.closePath();
    }
    // таблото стои на 1,4 м пред очите и меко следва погледа
    function place(k) {
      const cam = (renderer.xr && renderer.xr.isPresenting) ? renderer.xr.getCamera() : o.camera;
      if (!cam) return;
      cam.updateMatrixWorld(true);
      cam.matrixWorld.decompose(_p, _q, _s);
      _f.set(0, 0, -1).applyQuaternion(_q);
      const tgt = _p.clone().addScaledVector(_f, 1.4);
      const par = panel.parent; par.updateMatrixWorld(true);
      par.worldToLocal(tgt);
      if (!placed || k >= 1) panel.position.copy(tgt); else panel.position.lerp(tgt, k);
      placed = true;
      panel.lookAt(_p);                          // с лице към очите
    }
    function trigger() {
      const ses = renderer.xr && renderer.xr.getSession && renderer.xr.getSession();
      if (!ses) return false;
      if (pinched) { pinched = false; return true; }   // selectstart (щипване или спусък)
      let pads = 0;
      for (const src of ses.inputSources) if (src.gamepad && src.gamepad.buttons && src.gamepad.buttons.length) pads++;
      handsOnly = pads === 0;
      for (const src of ses.inputSources) {
        const gp = src.gamepad; if (!gp) continue;
        if ((gp.buttons[0] && gp.buttons[0].pressed) || (gp.buttons[4] && gp.buttons[4].pressed)) return true;
      }
      return false;
    }
    function show(m) {
      mode = m; open = 0; placed = false; trigWas = true; count = 10; pinched = false;
      panel.visible = true;
      if (o.onPause) o.onPause();
      if (m === 'stop' && o.onExit) { try { o.onExit(); } catch (e) { console.warn('vr-break onExit', e); } }
      paint();
    }
    function hide() {
      panel.visible = false;
      const m = mode; mode = null;
      if (m === 'remind' && o.onResume) o.onResume();
    }
    function leave() {
      st.end = Date.now(); st.used = Math.max(st.used, STOP); st.stopAt = st.used + 30 * MIN; save(st);
      hide();
      const ses = renderer.xr && renderer.xr.getSession && renderer.xr.getSession();
      if (ses) ses.end().catch(() => {});
      else if (SIM) { presenting = false; }
      // onResume НЕ се вика: играта остава на своята пауза извън VR
    }

    if (renderer.xr && renderer.xr.addEventListener) {
      renderer.xr.addEventListener('sessionstart', () => {
        st = load();
        if (rested()) st = { used: 0, stopAt: STOP, reminded: false };
        st.end = 0; save(st);
        presenting = true;
        const ses = renderer.xr.getSession && renderer.xr.getSession();
        if (ses) ses.addEventListener('selectstart', () => { if (mode) pinched = true; });
      });
      renderer.xr.addEventListener('sessionend', () => {
        presenting = false; st.end = Date.now(); save(st);
        if (mode) { panel.visible = false; mode = null; }
      });
    }
    if (SIM) presenting = true;
    let saveT = 0;

    return (globalThis.__vrBreak = {
      /** във всеки кадър; true — таблото е отворено и играта трябва да стои */
      update(dt) {
        if (!presenting) return false;
        dt = Math.min(dt || 0, 0.25);
        if (!mode) {
          st.used += dt;
          if ((saveT += dt) > 5) { saveT = 0; save(st); }
          const due = st.used >= st.stopAt ? 'stop' : (!st.reminded && st.used >= REMIND ? 'remind' : null);
          if (due) {
            waitSafe += dt;
            if (canPause() || waitSafe > GRACE) { waitSafe = 0; if (due === 'remind') st.reminded = true; save(st); show(due); }
          } else waitSafe = 0;
          return false;
        }
        open += dt;
        place(open < 0.05 ? 1 : 1 - Math.exp(-dt * 2.5));
        const trig = trigger() || (SIM && mode === 'remind' && open > 4);
        if (mode === 'stop') {
          count -= dt; paint();
          if (count <= 0 || (open >= 1 && trig && !trigWas)) leave();
        } else {
          if (Math.floor(open * 4) !== Math.floor((open - dt) * 4)) paint();
          if ((open >= 3 && trig && !trigWas) || (handsOnly && open >= HANDS_AUTO)) hide();
        }
        trigWas = trig;
        return true;
      },
      /** колко минути е играл в тази серия (за проба) */
      get minutes() { return st.used / MIN; },
      get open() { return !!mode; },
      panel,
    });
  };
})();
