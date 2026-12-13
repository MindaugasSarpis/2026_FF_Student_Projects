(function (root) {
  'use strict';
  const K = 0.01720209895;
  const G = K * K;
  const CBRT2 = Math.cbrt(2);
  const W1 = 1 / (2 - CBRT2);
  const W0 = -CBRT2 / (2 - CBRT2);
  const EVALS = { euler: 1, leapfrog: 1, rk4: 4, yoshida4: 3 };

  function accel(n, m, x, a) {
    a.fill(0);
    for (let i = 0; i < n; i++) {
      const xi = x[3 * i], yi = x[3 * i + 1], zi = x[3 * i + 2];
      for (let j = i + 1; j < n; j++) {
        const dx = x[3 * j] - xi, dy = x[3 * j + 1] - yi, dz = x[3 * j + 2] - zi;
        const r2 = dx * dx + dy * dy + dz * dz;
        const inv = 1 / (r2 * Math.sqrt(r2));
        const fi = G * m[j] * inv, fj = G * m[i] * inv;
        a[3 * i] += fi * dx; a[3 * i + 1] += fi * dy; a[3 * i + 2] += fi * dz;
        a[3 * j] -= fj * dx; a[3 * j + 1] -= fj * dy; a[3 * j + 2] -= fj * dz;
      }
    }
  }

  class System {
    constructor(masses, pos, vel) {
      this.n = masses.length;
      this.m = Float64Array.from(masses);
      this.x = Float64Array.from(pos.flat());
      this.v = Float64Array.from(vel.flat());
      this.a = new Float64Array(3 * this.n);
      this.t = 0;
      this.evals = 0;
      const k = 3 * this.n;
      this.tmp = Array.from({ length: 9 }, () => new Float64Array(k));
      this.refresh();
    }

    refresh() { accel(this.n, this.m, this.x, this.a); this.evals++; }

    recenter() {
      let M = 0; const R = [0, 0, 0], V = [0, 0, 0];
      for (let i = 0; i < this.n; i++) {
        M += this.m[i];
        for (let d = 0; d < 3; d++) { R[d] += this.m[i] * this.x[3 * i + d]; V[d] += this.m[i] * this.v[3 * i + d]; }
      }
      for (let i = 0; i < this.n; i++) {
        for (let d = 0; d < 3; d++) { this.x[3 * i + d] -= R[d] / M; this.v[3 * i + d] -= V[d] / M; }
      }
      this.refresh();
    }

    energy() {
      let e = 0;
      for (let i = 0; i < this.n; i++) {
        const vx = this.v[3 * i], vy = this.v[3 * i + 1], vz = this.v[3 * i + 2];
        e += 0.5 * this.m[i] * (vx * vx + vy * vy + vz * vz);
        for (let j = i + 1; j < this.n; j++) {
          const dx = this.x[3 * j] - this.x[3 * i], dy = this.x[3 * j + 1] - this.x[3 * i + 1], dz = this.x[3 * j + 2] - this.x[3 * i + 2];
          e -= G * this.m[i] * this.m[j] / Math.sqrt(dx * dx + dy * dy + dz * dz);
        }
      }
      return e;
    }

    leapfrog(dt) {
      const { x, v, a } = this, k = x.length;
      for (let i = 0; i < k; i++) { v[i] += 0.5 * dt * a[i]; x[i] += dt * v[i]; }
      this.refresh();
      for (let i = 0; i < k; i++) v[i] += 0.5 * dt * a[i];
    }

    euler(dt) {
      const { x, v, a } = this, k = x.length;
      for (let i = 0; i < k; i++) { x[i] += dt * v[i]; v[i] += dt * a[i]; }
      this.refresh();
    }

    rk4(dt) {
      const { x, v, a, n, m } = this, k = x.length;
      const [p2, v2, a2, p3, v3, a3, p4, v4, a4] = this.tmp;
      for (let i = 0; i < k; i++) { p2[i] = x[i] + 0.5 * dt * v[i]; v2[i] = v[i] + 0.5 * dt * a[i]; }
      accel(n, m, p2, a2);
      for (let i = 0; i < k; i++) { p3[i] = x[i] + 0.5 * dt * v2[i]; v3[i] = v[i] + 0.5 * dt * a2[i]; }
      accel(n, m, p3, a3);
      for (let i = 0; i < k; i++) { p4[i] = x[i] + dt * v3[i]; v4[i] = v[i] + dt * a3[i]; }
      accel(n, m, p4, a4);
      for (let i = 0; i < k; i++) {
        x[i] += dt / 6 * (v[i] + 2 * v2[i] + 2 * v3[i] + v4[i]);
        v[i] += dt / 6 * (a[i] + 2 * a2[i] + 2 * a3[i] + a4[i]);
      }
      this.evals += 3;
      this.refresh();
    }

    yoshida4(dt) { this.leapfrog(W1 * dt); this.leapfrog(W0 * dt); this.leapfrog(W1 * dt); }

    step(method, dt) { this[method](dt); this.t += dt; }

    helio(i) { return [this.x[3 * i] - this.x[0], this.x[3 * i + 1] - this.x[1]]; }

    finite() { for (const q of this.x) if (!Number.isFinite(q)) return false; return true; }
  }

  const Physics = { G, System, EVALS };
  if (typeof module !== 'undefined' && module.exports) module.exports = Physics;
  else root.Physics = Physics;
})(this);
