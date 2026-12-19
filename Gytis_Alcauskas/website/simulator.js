(function () {
  'use strict';
  const D = window.SIM_DATA, P = window.Physics, F = window.Fmt;
  const $ = id => document.getElementById(id);
  if (!D || !P) { $('date').textContent = 'No data yet: run python run_all.py'; return; }

  const DAY = 864e5;
  const names = D.bodies.map(b => b.name);
  const JUP = names.indexOf('Jupiter');
  const baseMass = D.bodies.map(b => b.mass);
  const color = n => (n === 'Sun' ? '#ffd27a' : F.COLORS[n]);
  const [ey, em, ed] = D.meta.epoch.split('-').map(Number);
  const epochMs = Date.UTC(ey, em - 1, ed);
  const reduced = window.matchMedia('(prefers-reduced-motion: reduce)').matches;

  const st = {
    method: D.meta.integrator, dt: D.meta.dt_days, speed: 30, playing: !reduced,
    trails: true, jup: 1, view: 1.8, target: 1.8, broken: false,
  };
  let sys, E0, steps = 0;
  let trail = [], lastPush = [];
  let shown = 0, prevT = 0, prev = new Float64Array(2 * names.length);

  function masses() { return baseMass.map((m, i) => (i === JUP ? m * st.jup : m)); }
  function baseline() { E0 = sys.energy(); }
  function clearTrails() { trail = names.map(() => []); lastPush = names.map(() => -Infinity); }

  function todayDays() {
    const now = new Date();
    return Math.round((Date.UTC(now.getFullYear(), now.getMonth(), now.getDate()) - epochMs) / DAY);
  }

  function reset(toDays) {
    sys = new P.System(masses(), D.initial.pos, D.initial.vel);
    if (st.jup !== 1) sys.recenter();
    const h = 0.5 * Math.sign(toDays || 1), n = Math.round(Math.abs(toDays) / 0.5);
    for (let i = 0; i < n; i++) sys.step('yoshida4', h);
    sys.t = toDays; steps = 0; st.broken = false;
    shown = toDays; remember();
    $('alert').classList.remove('on');
    baseline(); clearTrails(); pushTrails(true);
  }

  function remember() {
    for (let i = 0; i < names.length; i++) { const [x, y] = sys.helio(i); prev[2 * i] = x; prev[2 * i + 1] = y; }
    prevT = sys.t;
  }

  function shownPos(i) {
    const [x1, y1] = sys.helio(i);
    const span = sys.t - prevT;
    if (span <= 0) return [x1, y1];
    const a = Math.min(1, Math.max(0, (shown - prevT) / span));
    const x0 = prev[2 * i], y0 = prev[2 * i + 1];
    const r0 = Math.hypot(x0, y0), r1 = Math.hypot(x1, y1);
    const t0 = Math.atan2(y0, x0);
    let turn = Math.atan2(y1, x1) - t0;
    if (turn > Math.PI) turn -= 2 * Math.PI;
    if (turn < -Math.PI) turn += 2 * Math.PI;
    const r = r0 + (r1 - r0) * a, ang = t0 + turn * a;
    return [r * Math.cos(ang), r * Math.sin(ang)];
  }

  function pushTrails(force) {
    for (let i = 1; i < names.length; i++) {
      const per = D.bodies[i].period_nasa_days;
      if (force || sys.t - lastPush[i] >= per / 150) {
        const t = trail[i]; t.push([...sys.helio(i), sys.t]); if (t.length > 140) t.shift();
        lastPush[i] = sys.t;
      }
    }
  }

  function brokeDown() {
    if (!sys.finite()) return true;
    for (let i = 1; i < names.length; i++) {
      const [x, y] = sys.helio(i), r = Math.hypot(x, y);
      if (r > 300 || r < 0.004) return true;
    }
    return false;
  }

  const sky = $('sky'), cv = $('canvas'), ctx = cv.getContext('2d');
  let W = 0, H = 0, dpr = 1, stars = null;
  function resize() {
    const r = sky.getBoundingClientRect();
    dpr = Math.min(2, window.devicePixelRatio || 1); W = r.width; H = r.height;
    cv.width = Math.round(W * dpr); cv.height = Math.round(H * dpr);
    stars = document.createElement('canvas'); stars.width = cv.width; stars.height = cv.height;
    const g = stars.getContext('2d'); let seed = 7;
    const rnd = () => (seed = seed * 16807 % 2147483647) / 2147483647;
    for (let i = 0, n = Math.round(W * H / 1400); i < n; i++) {
      g.globalAlpha = 0.15 + 0.6 * rnd() ** 3; g.fillStyle = rnd() > 0.85 ? '#ffd9c7' : '#dcd8ff';
      g.beginPath(); g.arc(rnd() * stars.width, rnd() * stars.height, (0.4 + rnd() * 0.9) * dpr, 0, 7); g.fill();
    }
  }
  const sizeRO = new ResizeObserver(resize); sizeRO.observe(sky);

  function render() {
    if (!W) return;
    ctx.setTransform(1, 0, 0, 1, 0, 0); ctx.clearRect(0, 0, cv.width, cv.height);
    ctx.drawImage(stars, 0, 0);
    ctx.setTransform(dpr, 0, 0, dpr, 0, 0);
    const s = Math.min(W, H) / 2 * 0.9 / st.view, cx = W / 2, cy = H / 2;
    const X = x => cx + x * s, Y = y => cy - y * s;

    for (let i = 1; i < names.length; i++) {
      const o = D.orbits[names[i]]; if (!o) continue;
      ctx.beginPath(); o.forEach((p, k) => (k ? ctx.lineTo(X(p[0]), Y(p[1])) : ctx.moveTo(X(p[0]), Y(p[1]))));
      ctx.strokeStyle = color(names[i]); ctx.globalAlpha = 0.18; ctx.lineWidth = 1; ctx.stroke();
    }
    const at = names.map((_, i) => (i ? shownPos(i) : [0, 0]));
    if (st.trails) {
      for (let i = 1; i < names.length; i++) {
        const t = trail[i].filter(p => p[2] <= shown).concat([at[i]]);
        if (t.length < 2) continue;
        ctx.strokeStyle = color(names[i]); ctx.lineWidth = 1.6;
        for (let k = 1; k < t.length; k++) {
          ctx.globalAlpha = 0.75 * k / t.length;
          ctx.beginPath(); ctx.moveTo(X(t[k - 1][0]), Y(t[k - 1][1])); ctx.lineTo(X(t[k][0]), Y(t[k][1])); ctx.stroke();
        }
      }
    }
    ctx.globalAlpha = 1;
    const glow = ctx.createRadialGradient(cx, cy, 0, cx, cy, 26);
    glow.addColorStop(0, 'rgba(255,236,190,1)'); glow.addColorStop(0.25, 'rgba(255,190,110,.85)'); glow.addColorStop(1, 'rgba(255,122,89,0)');
    ctx.fillStyle = glow; ctx.beginPath(); ctx.arc(cx, cy, 26, 0, 7); ctx.fill();

    const boxes = [[cx - 14, cy - 14, 28, 28]];
    ctx.font = '600 13px "Instrument Sans", system-ui, sans-serif';
    for (let i = 1; i < names.length; i++) {
      const [hx, hy] = at[i], px = X(hx), py = Y(hy);
      if (px < -20 || py < -20 || px > W + 20 || py > H + 20) continue;
      const r = 2.5 + 1.8 * Math.log10(D.bodies[i].radius_km / 1000);
      if (names[i] === 'Saturn') {
        ctx.strokeStyle = color('Saturn'); ctx.globalAlpha = 0.7; ctx.lineWidth = 1.2;
        ctx.beginPath(); ctx.ellipse(px, py, r * 2.1, r * 0.75, -0.4, 0, 7); ctx.stroke(); ctx.globalAlpha = 1;
      }
      ctx.fillStyle = color(names[i]); ctx.beginPath(); ctx.arc(px, py, r, 0, 7); ctx.fill();
      if (Math.hypot(px - cx, py - cy) < 22) continue;
      const w = ctx.measureText(names[i]).width;
      const spots = [[px + r + 5, py - 8], [px - r - 5 - w, py - 8], [px - w / 2, py - r - 20], [px - w / 2, py + r + 4]];
      const hit = (bx, by) => boxes.some(b => bx < b[0] + b[2] && bx + w > b[0] && by < b[1] + b[3] && by + 16 > b[1]);
      const spot = spots.find(([bx, by]) => !hit(bx, by));
      if (!spot) continue;
      const [bx, by] = spot;
      boxes.push([bx, by, w, 16]);
      ctx.lineWidth = 4; ctx.strokeStyle = 'rgba(12,10,28,.85)'; ctx.strokeText(names[i], bx, by + 12);
      ctx.fillStyle = '#efecf9'; ctx.fillText(names[i], bx, by + 12);
    }
    const len = [0.1, 0.2, 0.5, 1, 2, 5, 10, 20, 50].filter(a => a * s <= 120).pop() || 0.1;
    $('scalebar').style.width = `${len * s}px`;
    $('scaletext').textContent = `${len} AU`;
  }

  const fmtDate = ms => new Date(ms).toLocaleDateString('en-GB', { day: 'numeric', month: 'short', year: 'numeric', timeZone: 'UTC' });
  function readouts() {
    const now = epochMs + Math.floor(shown + 1e-9) * DAY;
    $('date').textContent = fmtDate(now);
    const yrs = shown / 365.25;
    $('elapsed').textContent = Math.floor(shown + 1e-9) === todayDays() ? 'today'
      : `${yrs >= 0 ? '+' : ''}${Math.abs(yrs) < 10 ? yrs.toFixed(2) : yrs.toFixed(0)} years from the ${fmtDate(epochMs)} data`;
    const dE = Math.abs((sys.energy() - E0) / E0);
    const e = $('energy');
    e.textContent = F.sci(dE, 2);
    e.style.color = dE < 1e-6 ? 'var(--good)' : dE < 1e-3 ? 'var(--warn)' : 'var(--bad)';
    $('steps').textContent = steps.toLocaleString('en-US');
  }

  let last = performance.now();
  function frame(now) {
    const sec = Math.min(0.05, (now - last) / 1000); last = now;
    if (st.playing && !st.broken) {
      shown += st.speed * sec;
      let n = 0;
      while (sys.t < shown && n < 20000) {
        remember(); sys.step(st.method, st.dt); steps++; n++; pushTrails(false);
      }
      if (sys.t < shown) shown = sys.t;
      if (brokeDown()) { st.broken = true; $('alert').classList.add('on'); }
    }
    st.view += (st.target - st.view) * (reduced ? 1 : 0.15);
    if (!st.broken) render();
    readouts();
    requestAnimationFrame(frame);
  }

  const speedFromSlider = v => 10 ** (v / 100 * 3.5);
  function setSpeed() {
    st.speed = speedFromSlider(+$('speed').value);
    $('speedout').textContent = st.speed >= 365 ? `${(st.speed / 365.25).toFixed(1)} years/s` : `${st.speed < 10 ? st.speed.toFixed(1) : Math.round(st.speed)} days/s`;
  }
  function setCost() { $('cost').textContent = (P.EVALS[st.method] / st.dt).toLocaleString('en-US'); }
  function segment(id, apply) {
    $(id).addEventListener('click', ev => {
      const b = ev.target.closest('button'); if (!b) return;
      for (const o of $(id).querySelectorAll('button')) o.setAttribute('aria-pressed', String(o === b));
      apply(b.dataset.v); baseline(); setCost();
    });
  }
  segment('method', v => { st.method = v; });
  segment('dt', v => { st.dt = +v; $('dtout').textContent = `${v} day${+v === 1 ? '' : 's'}`; });
  $('speed').addEventListener('input', setSpeed);
  $('jup').addEventListener('input', () => {
    st.jup = +$('jup').value;
    $('jupout').textContent = st.jup === 1 ? '1× (real)' : st.jup === 0 ? '0× (removed)' : `${st.jup}×`;
    sys.m[JUP] = baseMass[JUP] * st.jup; sys.recenter(); baseline();
  });
  $('trails').addEventListener('change', e => { st.trails = e.target.checked; });
  $('play').addEventListener('click', () => { st.playing = !st.playing; $('play').textContent = st.playing ? 'Pause' : 'Play'; });
  $('today').addEventListener('click', () => reset(todayDays()));
  $('reset').addEventListener('click', () => reset(0));
  $('alertreset').addEventListener('click', () => reset(todayDays()));
  const zoom = f => { st.target = Math.min(80, Math.max(0.3, st.target * f)); };
  $('zin').addEventListener('click', () => { st.target = 1.8; });
  $('zout').addEventListener('click', () => { st.target = 32; });
  $('zplus').addEventListener('click', () => zoom(1 / 1.5));
  $('zminus').addEventListener('click', () => zoom(1.5));
  sky.addEventListener('wheel', e => { e.preventDefault(); zoom(Math.exp(e.deltaY * 0.0015)); }, { passive: false });
  const touches = new Map(); let pinch = 0;
  sky.addEventListener('pointerdown', e => { touches.set(e.pointerId, e); });
  sky.addEventListener('pointermove', e => {
    if (!touches.has(e.pointerId)) return; touches.set(e.pointerId, e);
    if (touches.size === 2) {
      const [a, b] = [...touches.values()], d = Math.hypot(a.clientX - b.clientX, a.clientY - b.clientY);
      if (pinch) { st.target = Math.min(80, Math.max(0.3, st.target * pinch / d)); st.view = st.target; }
      pinch = d;
    }
  });
  const lift = e => { touches.delete(e.pointerId); pinch = 0; };
  ['pointerup', 'pointercancel', 'pointerleave'].forEach(t => sky.addEventListener(t, lift));

  setSpeed(); setCost();
  $('play').textContent = st.playing ? 'Pause' : 'Play';
  reset(todayDays());
  resize();
  requestAnimationFrame(frame);
})();
