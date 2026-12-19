(function () {
  'use strict';
  const D = window.SIM_DATA;
  if (!D) return;
  const A = D.analysis;

  const COLORS = {
    yoshida4: '#ff7a59', rk4: '#7fd6c8', leapfrog: '#c6bff0', euler: '#8b85a8',
    Mercury: '#b9b3aa', Venus: '#f0d29a', Earth: '#5aa7ff', Mars: '#ff6a4a',
    Jupiter: '#e0b48a', Saturn: '#f3dc9a', Uranus: '#9ee7ec', Neptune: '#8a95ff',
  };
  const NAMES = { yoshida4: 'Yoshida 4', rk4: 'RK4', leapfrog: 'Leapfrog', euler: 'Euler' };
  const SUP = { '-': '⁻', 0: '⁰', 1: '¹', 2: '²', 3: '³', 4: '⁴', 5: '⁵', 6: '⁶', 7: '⁷', 8: '⁸', 9: '⁹' };
  const esc = s => String(s).replace(/[&<>"']/g, c => ({ '&': '&amp;', '<': '&lt;', '>': '&gt;', '"': '&quot;', "'": '&#39;' }[c]));
  const pow10 = e => '10' + String(e).split('').map(c => SUP[c]).join('');
  const $ = id => document.getElementById(id);

  function sci(v, digits = 2) {
    if (v == null || !isFinite(v)) return '-';
    if (v === 0) return '0';
    const e = Math.floor(Math.log10(Math.abs(v)));
    if (e >= -2 && e <= 4) return Number(v.toPrecision(digits + 1)).toLocaleString('en-US');
    const m = v / 10 ** e;
    return `${m.toFixed(digits - 1)}×${pow10(e)}`;
  }
  const km = v => v >= 1e5 ? `${sci(v, 2)} km` : `${Math.round(v).toLocaleString('en-US')} km`;
  const angle = s => s >= 3600 ? `${(s / 3600).toFixed(1)}°` : s >= 60 ? `${(s / 60).toFixed(1)}′` : `${s.toFixed(s < 10 ? 1 : 0)}″`;
  window.Fmt = { sci, km, angle, esc, COLORS, NAMES };

  function niceLinear(lo, hi, n) {
    const step0 = (hi - lo) / n, mag = 10 ** Math.floor(Math.log10(step0));
    const step = [1, 2, 5, 10].map(k => k * mag).find(s => s >= step0);
    const out = [];
    for (let v = Math.ceil(lo / step) * step; v <= hi + 1e-9; v += step) out.push(+v.toFixed(10));
    return out;
  }

  function chart(svg, opt) {
    const draw = () => {
      const W = svg.clientWidth, H = svg.clientHeight;
      if (!W || !H) return;
      const narrow = W < 520;
      const m = { l: 54, r: opt.labels === false ? 14 : (narrow ? 74 : 92), t: 10, b: 40 };
      const all = opt.series.flatMap(s => s.pts).filter(p => p[1] != null && (!opt.ylog || p[1] > 0) && (!opt.xlog || p[0] > 0));
      const ext = (i, log) => {
        let lo = Math.min(...all.map(p => p[i])), hi = Math.max(...all.map(p => p[i]));
        if (log) { lo = Math.floor(Math.log10(lo)); hi = Math.ceil(Math.log10(hi)); }
        return [lo, hi];
      };
      let [x0, x1] = opt.xRange || ext(0, opt.xlog);
      let [y0, y1] = opt.yRange || ext(1, opt.ylog);
      if (!opt.xlog && !opt.xRange) x0 = Math.min(0, x0);
      const X = v => m.l + ((opt.xlog ? Math.log10(v) : v) - x0) / (x1 - x0) * (W - m.l - m.r);
      const Y = v => H - m.b - ((opt.ylog ? Math.log10(v) : v) - y0) / (y1 - y0) * (H - m.t - m.b);
      let g = '';
      const yt = opt.ylog ? Array.from({ length: y1 - y0 + 1 }, (_, i) => y0 + i) : niceLinear(y0, y1, 4);
      const ystep = opt.ylog ? Math.max(1, Math.ceil(yt.length / (narrow ? 4 : 7))) : 1;
      yt.forEach((t, i) => {
        if (i % ystep) return;
        const y = opt.ylog ? Y(10 ** t) : Y(t);
        g += `<line class="grid" x1="${m.l}" x2="${W - m.r}" y1="${y}" y2="${y}"/>`;
        g += `<text x="${m.l - 8}" y="${y + 4}" text-anchor="end">${opt.ylog ? pow10(t) : t}</text>`;
      });
      const xt = opt.xlog
        ? Array.from({ length: Math.max(0, Math.floor(x1) - Math.ceil(x0) + 1) }, (_, i) => Math.ceil(x0) + i)
        : niceLinear(x0, x1, narrow ? 3 : 5);
      xt.forEach(t => {
        const x = opt.xlog ? X(10 ** t) : X(t);
        g += `<text x="${x}" y="${H - m.b + 20}" text-anchor="middle">${opt.xlog ? (opt.xTick ? opt.xTick(10 ** t) : pow10(t)) : t}</text>`;
      });
      (opt.xExtra || []).forEach(t => {
        g += `<text x="${X(t)}" y="${H - m.b + 20}" text-anchor="middle">${opt.xTick ? opt.xTick(t) : t}</text>`;
      });
      g += `<line class="ax" x1="${m.l}" x2="${W - m.r}" y1="${H - m.b}" y2="${H - m.b}"/>`;
      g += `<text x="${(m.l + W - m.r) / 2}" y="${H - 4}" text-anchor="middle">${esc(opt.xLabel)}</text>`;
      if (opt.hline) {
        const y = Y(opt.hline.y);
        g += `<line x1="${m.l}" x2="${W - m.r}" y1="${y}" y2="${y}" stroke="var(--muted)" stroke-dasharray="1 3"/>`;
        g += `<text x="${m.l + 6}" y="${y - 6}">${esc(opt.hline.text)}</text>`;
      }
      const ends = [];
      opt.series.forEach(s => {
        const pts = s.pts.filter(p => p[1] != null && (!opt.ylog || p[1] > 0));
        if (!pts.length) return;
        if (s.points) {
          pts.forEach(p => { g += `<circle cx="${X(p[0])}" cy="${Y(p[1])}" r="${s.r || 4}" fill="${s.color}"/>`; });
        } else {
          const d = pts.map((p, i) => `${i ? 'L' : 'M'}${X(p[0]).toFixed(1)},${Y(p[1]).toFixed(1)}`).join('');
          g += `<path d="${d}" fill="none" stroke="${s.color}" stroke-width="${s.width || 1.6}" ${s.dash ? `stroke-dasharray="${s.dash}"` : ''} stroke-linejoin="round"/>`;
        }
        if (s.label !== false && opt.labels !== false) {
          const last = pts[pts.length - 1];
          ends.push({ y: Y(last[1]), x: X(last[0]), text: s.short && narrow ? s.short : s.name, color: s.color });
        }
      });
      ends.sort((a, b) => a.y - b.y);
      for (let i = 1; i < ends.length; i++) if (ends[i].y - ends[i - 1].y < 15) ends[i].y = ends[i - 1].y + 15;
      const over = ends.length ? ends[ends.length - 1].y - (H - m.b) : 0;
      if (over > 0) ends.forEach(e => { e.y -= over; });
      ends.forEach(e => { g += `<text class="lbl" x="${W - m.r + 6}" y="${e.y + 4}" style="fill:${e.color}">${esc(e.text)}</text>`; });
      (opt.annotate || []).forEach(a => {
        g += `<text class="lbl" x="${X(a.x) + (a.dx || 8)}" y="${Y(a.y) + (a.dy || 4)}" text-anchor="${a.anchor || 'start'}" style="fill:${a.color || 'var(--ink)'}">${esc(a.text)}</text>`;
      });
      svg.innerHTML = g;
    };
    const ro = new ResizeObserver(draw);
    ro.observe(svg);
    draw();
  }

  const cons = A.conservation, conv = A.convergence, longt = A.longterm;
  const consBy = Object.fromEntries(cons.summary.map(r => [r.integrator, r]));
  const orderBy = Object.fromEntries(conv.orders.map(r => [r.integrator, r]));
  const longBy = Object.fromEntries(longt.map(r => [r.integrator, r]));
  const order = ['yoshida4', 'rk4', 'leapfrog', 'euler'].filter(k => consBy[k]);
  const style = k => ({ color: COLORS[k], width: k === 'yoshida4' ? 2.4 : 1.4, dash: k === 'euler' ? '5 4' : '' });

  const y4 = consBy.yoshida4, eu = consBy.euler;
  $('int-title').textContent = `Yoshida 4 holds energy to ${sci(y4.max_rel_energy_error, 2)} for a century; Euler loses ${Math.round(eu.max_rel_energy_error * 100)}%`;
  const lt = longBy.yoshida4, lr = longBy.rk4;
  $('int-lede').innerHTML = `Four ways to step the equations of motion forward, all run from the same starting data. RK4 is the most accurate over a single year, but its energy error keeps growing. Over ${esc(lt.years)} years at a ${esc(lt.dt_days)}-day step, Yoshida 4 ends ${km(lt.max_position_error_km)} from the reference and RK4 ${km(lr.max_position_error_km)}, with ${Math.round(100 * (1 - lt.force_evals / lr.force_evals))}% fewer force calculations. That is why the production run uses <b>Yoshida 4</b>.`;
  $('energy-note').textContent = `Relative energy error |ΔE/E₀| (peak in each time window), ${cons.summary[0].dt_days}-day step, ${cons.summary[0].years} years.`;

  chart($('chart-energy'), {
    ylog: true, xLabel: 'years',
    series: order.map(k => {
      const s = cons.series[k];
      return { name: NAMES[k], ...style(k), pts: s.t_years.map((t, i) => [t, s.rel_energy_error[i]]).slice(1) };
    }),
  });
  chart($('chart-conv'), {
    xlog: true, ylog: true, xLabel: 'time step (days)', xRange: [Math.log10(0.2), Math.log10(5)],
    xTick: v => String(v), xExtra: [0.25, 0.5, 2, 4],
    series: order.map(k => ({
      name: `${NAMES[k]} ${orderBy[k].note ? '' : '≈ ' + orderBy[k].measured_order.toFixed(1)}`.trim(), short: NAMES[k], ...style(k),
      pts: conv.rows.filter(r => r.integrator === k).map(r => [r.dt_days, r.max_position_error_km]),
    })),
  });
  const heads = ['Method', 'Order (theory)', 'Order (measured)', 'Force calcs / step', `Max energy error, ${cons.summary[0].years} y`, `Error after ${lt.years} y`];
  const td = (i, v) => `<td class="num" data-l="${esc(heads[i])}">${v}</td>`;
  $('table-int').classList.add('stack');
  $('table-int').innerHTML = `<thead><tr>${heads.map(h => `<th>${esc(h)}</th>`).join('')}</tr></thead><tbody>` +
    order.map(k => `<tr class="${k === D.meta.integrator ? 'pick' : ''}"><td><span class="dot" style="background:${COLORS[k]}"></span>${NAMES[k]}${k === D.meta.integrator ? ' (used)' : ''}</td>${td(1, orderBy[k].theoretical_order)}${td(2, orderBy[k].note ? 'saturated' : orderBy[k].measured_order.toFixed(2))}${td(3, consBy[k].force_evals_per_step)}${td(4, sci(consBy[k].max_rel_energy_error, 2))}${td(5, longBy[k] ? km(longBy[k].max_position_error_km) : 'not run')}</tr>`).join('') + '</tbody>';

  const K = A.kepler, fit = K.fit;
  $('kep-title').textContent = `Kepler's third law emerges on its own: slope ${fit.slope.toFixed(4)}, expected 1.5`;
  const worst = K.rows.reduce((a, b) => Math.abs(b.period_error_pct) > Math.abs(a.period_error_pct) ? b : a);
  $('kep-lede').innerHTML = `Nothing in the code knows Kepler's laws: it only computes forces between pairs of bodies. Fitting the simulated periods against orbit size gives P ∝ a<sup>${fit.slope.toFixed(4)}</sup> with R² = ${fit.r2.toFixed(6)}. The inner planets match NASA's periods to a few parts per million. The largest gap is ${esc(worst.body)} at ${worst.period_error_pct.toFixed(2)}%: over ${Math.round(D.meta.years)} years it covers only ${worst.orbits_simulated.toFixed(1)} orbits, and the giant planets tug each other faster and slower over cycles lasting centuries, so a short window gives a slightly different average than NASA's long-term value.`;
  const a1 = Math.min(...K.rows.map(r => r.a_au)) * 0.8, a2 = Math.max(...K.rows.map(r => r.a_au)) * 1.25;
  chart($('chart-kepler'), {
    xlog: true, ylog: true, xLabel: 'semi-major axis a (AU)', labels: false,
    xRange: [Math.log10(a1), Math.log10(a2)], yRange: [-1, 3],
    xTick: v => (v >= 1 ? v : v.toFixed(1)).toString(), xExtra: [],
    series: [
      { name: 'fit', color: 'var(--muted)', width: 1, dash: '4 4', pts: [a1, a2].map(a => [a, 10 ** fit.intercept * a ** fit.slope]) },
      ...K.rows.map(r => ({ name: r.body, color: COLORS[r.body], points: true, r: 5.5, pts: [[r.a_au, r.period_sim_days / 365.25]] })),
    ],
    annotate: K.rows.map((r, i) => ({ x: r.a_au, y: r.period_sim_days / 365.25, text: r.body, color: COLORS[r.body], dx: i % 2 ? -10 : 10, dy: i % 2 ? -8 : 16, anchor: i % 2 ? 'end' : 'start' })),
  });
  $('table-kep').innerHTML = '<thead><tr><th>Planet</th><th>a (AU)</th><th>Simulated (days)</th><th>NASA (days)</th><th>Diff.</th></tr></thead><tbody>' +
    K.rows.map(r => `<tr><td><span class="dot" style="background:${COLORS[r.body]}"></span>${esc(r.body)}</td><td class="num">${r.a_au.toFixed(3)}</td><td class="num">${r.period_sim_days.toLocaleString('en-US', { maximumFractionDigits: r.period_sim_days < 1000 ? 2 : 0 })}</td><td class="num">${r.period_nasa_days.toLocaleString('en-US')}</td><td class="num">${r.period_error_pct >= 0 ? '+' : ''}${Math.abs(r.period_error_pct) < 0.01 ? r.period_error_pct.toFixed(4) : r.period_error_pct.toFixed(2)}%</td></tr>`).join('') + '</tbody>';

  const V = A.validation;
  const checks = [...new Set(V.rows.map(r => r.years))].filter(y => [1, 10, 50].includes(y));
  const at = (b, y) => (V.rows.find(r => r.body === b && r.years === y) || {}).angle_error_arcsec;
  const bodies = Object.keys(V.series);
  const tenYear = bodies.map(b => at(b, 10)).filter(v => v != null);
  const medianTen = tenYear.sort((a, b) => a - b)[Math.floor(tenYear.length / 2)];
  if (D.meta.source === 'horizons') {
    $('val-title').textContent = `After ten years the planets sit within ${angle(medianTen)} of NASA's ephemeris (median)`;
    $('val-lede').textContent = "The reference is JPL's DE441 ephemeris from the Horizons system, which also includes relativity, the Moon, asteroids and spacecraft-tracking data. The small remaining gap comes from those extra effects and from the time step.";
  } else {
    $('val-title').textContent = `Against JPL's simplified orbit model the gap grows to arcminutes within decades`;
    $('val-lede').textContent = "This build used the offline data source: JPL's published orbital elements, which describe smoothed average orbits and are only rated for 1800-2050. The N-body simulation follows the true, wobbling orbits, so the two drift apart by design; the Jupiter-Saturn interaction is the main source. Run the pipeline with internet access to validate against the full DE441 ephemeris instead.";
  }
  $('val-note').textContent = `Angle between simulated and ${D.meta.source === 'horizons' ? 'Horizons' : 'elements-model'} position, seen from the Sun.`;
  chart($('chart-val'), {
    ylog: true, xLabel: 'years after epoch', hline: { y: 60, text: '1 arcminute' },
    series: bodies.map(b => ({ name: b, color: COLORS[b], width: 1.3, pts: V.series[b].t_years.map((t, i) => [t, Math.max(V.series[b].angle_arcsec[i], 0.01)]).slice(1) })),
  });
  $('table-val').innerHTML = `<thead><tr><th>Planet</th>${checks.map(y => `<th>${y} yr</th>`).join('')}</tr></thead><tbody>` +
    bodies.map(b => `<tr><td><span class="dot" style="background:${COLORS[b]}"></span>${esc(b)}</td>${checks.map(y => `<td class="num">${at(b, y) == null ? '-' : angle(at(b, y))}</td>`).join('')}</tr>`).join('') + '</tbody>';

  const M = D.meta;
  $('flow-sim').textContent = `${NAMES[M.integrator]}, ${M.dt_days}-day step, ${M.years} years.`;
  const facts = [
    ['Data source', M.source === 'horizons' ? 'JPL Horizons (DE441)' : 'JPL orbital elements (offline)'],
    ['Start date (epoch)', M.epoch],
    ['Integrator', `${NAMES[M.integrator]}, dt = ${M.dt_days} d`],
    ['Simulated span', `${M.years} years`],
    ['Settings fingerprint', M.settings_hash],
    ['Code version', `planetsim ${M.planetsim_version}`],
  ];
  $('facts').innerHTML = facts.map(([k, v]) => `<div><dt>${esc(k)}</dt><dd class="mono">${esc(v)}</dd></div>`).join('');
  $('copy').addEventListener('click', async () => {
    try { await navigator.clipboard.writeText($('cmd').textContent); $('copy').textContent = 'Copied'; }
    catch (e) { $('copy').textContent = 'Select the text to copy'; }
    setTimeout(() => { $('copy').textContent = 'Copy'; }, 1800);
  });
})();
