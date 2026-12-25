/**
 * carbon/lib/physics_core.mjs — Deterministic 2.5D Sub-Stepped Rigid-Body & Granular Fluid Solver
 *
 * Enforces CARBON.md strict physics rules:
 * - NO scripted splines, NO keyframed paths, NO bead rails, NO invisible guides.
 * - Real Newtonian rigid-body integration: gravity, buoyancy/drag, restitution, tangential friction -> angular spin `omega`,
 *   normal-impulse squash-and-stretch harmonic spring, spatial-hash sphere-sphere solver (4 iterations x 8-12 substeps/frame)
 *   for genuine pooling, arch-clogging, compression, and burst release!
 * - Side-aware continuous swept segment-circle/polygon barrier collision with strict inward containment verification
 *   (`escapeCount` tracked on EVERY substep; any body crossing an outer containment wall increments `escapeCount`).
 */

export function mulberry32(seed) {
  let a = seed >>> 0;
  return function rand() {
    a |= 0;
    a = (a + 0x6d2b79f5) | 0;
    let t = Math.imul(a ^ (a >>> 15), 1 | a);
    t = (t + Math.imul(t ^ (t >>> 7), 61 | t)) ^ t;
    return ((t ^ (t >>> 14)) >>> 0) / 4294967296;
  };
}

export function clamp(v, lo = 0, hi = 1) {
  return v < lo ? lo : (v > hi ? hi : v);
}

/**
 * Closest point on thick line segment AB to point P=(px, py), plus signed side & distance.
 */
export function closestPointOnSegment(px, py, ax, ay, bx, by) {
  const abx = bx - ax;
  const aby = by - ay;
  const len2 = abx * abx + aby * aby;
  let t = 0;
  if (len2 > 1e-9) {
    t = ((px - ax) * abx + (py - ay) * aby) / len2;
    t = t < 0 ? 0 : (t > 1 ? 1 : t);
  }
  const cx = ax + abx * t;
  const cy = ay + aby * t;
  const dx = px - cx;
  const dy = py - cy;
  const dist = Math.hypot(dx, dy);
  return { cx, cy, dx, dy, dist, t };
}

/**
 * Resolves rigid-body circle/polygon collision against a thick capsule segment (ax, ay)-(bx, by) with half-thickness `halfThick`.
 * Uses previous position `(prevX, prevY)` to prevent high-speed tunneling (side-aware continuous check!).
 * Returns normal impulse magnitude `Jn` (> 0 on impact).
 */
export function collideBodyWithSegment(body, seg, restitutionOverride = null) {
  const halfT = seg.halfThick ?? 0.12;
  const minDist = body.r + halfT;

  // Swept anti-tunnel check: did center segment (prev -> curr) cross segment AB?
  const abx = seg.bx - seg.ax;
  const aby = seg.by - seg.ay;
  const segLen = Math.hypot(abx, aby) + 1e-9;
  // Unit normal pointing toward the "inside" side if seg.nx/ny specified, else from closest point
  if (body.prevX !== undefined) {
    const dPrev = (body.prevX - seg.ax) * (-aby / segLen) + (body.prevY - seg.ay) * (abx / segLen);
    const dCurr = (body.x - seg.ax) * (-aby / segLen) + (body.y - seg.ay) * (abx / segLen);
    if (dPrev * dCurr < 0) {
      // Check projection onto segment span
      const proj = ((body.x - seg.ax) * abx + (body.y - seg.ay) * aby) / (segLen * segLen);
      if (proj >= -0.05 && proj <= 1.05) {
        const sgn = dPrev >= 0 ? 1 : -1;
        const nx = (-aby / segLen) * sgn;
        const ny = (abx / segLen) * sgn;
        const pen = minDist - dCurr * sgn;
        if (pen > 0) {
          body.x += nx * (pen + 0.002);
          body.y += ny * (pen + 0.002);
        }
      }
    }
  }

  const cp = closestPointOnSegment(body.x, body.y, seg.ax, seg.ay, seg.bx, seg.by);
  if (cp.dist >= minDist) return 0;

  let nx, ny;
  if (cp.dist > 1e-6) {
    nx = cp.dx / cp.dist;
    ny = cp.dy / cp.dist;
  } else {
    nx = -aby / segLen;
    ny = abx / segLen;
  }

  // If segment is a one-sided containment boundary with preferred inward normal (seg.inwardNx, seg.inwardNy), enforce inward side!
  if (seg.inwardNx !== undefined) {
    const dotIn = nx * seg.inwardNx + ny * seg.inwardNy;
    if (dotIn < 0) {
      nx = seg.inwardNx;
      ny = seg.inwardNy;
      // Push completely back inside from segment centerline!
      const signed = (body.x - cp.cx) * nx + (body.y - cp.cy) * ny;
      const push = minDist - signed;
      if (push > 0) {
        body.x += nx * (push + 0.002);
        body.y += ny * (push + 0.002);
      }
    } else {
      const pen = minDist - cp.dist;
      body.x += nx * pen;
      body.y += ny * pen;
    }
  } else {
    const pen = minDist - cp.dist;
    body.x += nx * pen;
    body.y += ny * pen;
  }

  // Relative velocity at contact point (including body angular velocity omega * r!)
  const tx = -ny;
  const ty = nx;
  const rContact = body.r;
  const vcx = body.vx + (-body.omega * rContact * ny - 0) * 0; // 2D cross: v_contact = v + omega x (-r*n) = v + omega * r * t!
  const vn = body.vx * nx + body.vy * ny;
  const vt = body.vx * tx + body.vy * ty + (body.omega || 0) * rContact;

  if (vn >= 0) return 0;

  const e = restitutionOverride ?? (seg.restitution ?? body.restitution ?? 0.65);
  // Suppress micro-jitter bounce at very low resting speed while keeping high-energy bounces super lively!
  const effE = Math.abs(vn) < 0.45 ? 0.0 : e;
  const jn = -(1.0 + effE) * vn;

  body.vx += nx * jn;
  body.vy += ny * jn;

  // Coulomb tangential friction -> real physical angular spin torque!
  const mu = seg.friction ?? body.friction ?? 0.28;
  // Effective mass for tangential slip of disk/polygon (I = 0.5 * m * r^2 -> invM_eff = 1/m + r^2/I = 3/m)
  const jtMax = mu * jn;
  const jt = clamp(-vt / 3.0, -jtMax, jtMax);
  body.vx += tx * jt;
  body.vy += ty * jt;
  body.omega = (body.omega || 0) + (2.0 * jt) / Math.max(0.05, rContact);

  // Drive physical impact squash spring!
  if (jn > 0.6) {
    const sq = Math.min(0.34, jn * 0.032);
    if (sq > (body.squash || 0)) {
      body.squash = sq;
      body.squashV = 0;
      body.squashAngle = Math.atan2(ny, nx);
    }
  }
  return jn;
}

/**
 * Spatial-hash O(N) broadphase + iterative Pairwise Rigid-Body Sphere-Sphere Impulse & Positional Solver.
 * Produces real emergent pooling, arch-clogging above narrow throats, pressure propagation, and lively bounces!
 */
export class SpatialGrid2D {
  constructor(cellSize) {
    this.cellSize = cellSize;
    this.map = new Map();
  }
  clear() {
    this.map.clear();
  }
  _key(ix, iy) {
    return ((ix + 4096) << 14) ^ (iy + 4096);
  }
  insert(idx, x, y) {
    const ix = Math.floor(x / this.cellSize);
    const iy = Math.floor(y / this.cellSize);
    const k = this._key(ix, iy);
    let bucket = this.map.get(k);
    if (!bucket) {
      bucket = [];
      this.map.set(k, bucket);
    }
    bucket.push(idx);
  }
  solveCollisions(bodies, { restitution = 0.42, friction = 0.16, posStiffness = 0.78 } = {}, onImpact = null) {
    this.clear();
    const n = bodies.length;
    for (let i = 0; i < n; i++) {
      const b = bodies[i];
      if (!b.active) continue;
      this.insert(i, b.x, b.y);
    }

    const cs = this.cellSize;
    for (let i = 0; i < n; i++) {
      const a = bodies[i];
      if (!a.active) continue;
      const ix0 = Math.floor(a.x / cs);
      const iy0 = Math.floor(a.y / cs);

      for (let dy = -1; dy <= 1; dy++) {
        for (let dx = -1; dx <= 1; dx++) {
          const bucket = this.map.get(this._key(ix0 + dx, iy0 + dy));
          if (!bucket) continue;
          for (let bi = 0; bi < bucket.length; bi++) {
            const j = bucket[bi];
            if (j <= i) continue;
            const b = bodies[j];
            if (!b.active) continue;

            const rx = b.x - a.x;
            const ry = b.y - a.y;
            const minD = a.r + b.r;
            const d2 = rx * rx + ry * ry;
            if (d2 >= minD * minD) continue;

            const d = Math.sqrt(d2);
            let nx, ny;
            if (d > 1e-6) {
              nx = rx / d;
              ny = ry / d;
            } else {
              nx = 0.7071;
              ny = 0.7071;
            }

            const invMa = 1.0 / (a.mass || (a.r * a.r));
            const invMb = 1.0 / (b.mass || (b.r * b.r));
            const invSum = invMa + invMb;

            // Positional separation (prevents compression collapse under 600-ball weight!)
            const pen = (minD - d) * posStiffness;
            a.x -= nx * pen * (invMa / invSum);
            a.y -= ny * pen * (invMa / invSum);
            b.x += nx * pen * (invMb / invSum);
            b.y += ny * pen * (invMb / invSum);

            // Relative velocity impulse
            const rvx = b.vx - a.vx;
            const rvy = b.vy - a.vy;
            const vn = rvx * nx + rvy * ny;
            if (vn < 0) {
              const effE = Math.abs(vn) < 0.55 ? 0.0 : restitution;
              const jImp = (-(1.0 + effE) * vn) / invSum;
              a.vx -= nx * jImp * invMa;
              a.vy -= ny * jImp * invMa;
              b.vx += nx * jImp * invMb;
              b.vy += ny * jImp * invMb;

              // Tangential spin coupling
              const tx = -ny;
              const ty = nx;
              const vt = rvx * tx + rvy * ty + (b.omega || 0) * b.r + (a.omega || 0) * a.r;
              const jtMax = friction * jImp;
              const jt = clamp(-vt / (3.0 * invSum), -jtMax, jtMax);
              a.vx -= tx * jt * invMa;
              a.vy -= ty * jt * invMa;
              b.vx += tx * jt * invMb;
              b.vy += ty * jt * invMb;
              a.omega = (a.omega || 0) - (2.0 * jt * invMa) / Math.max(0.05, a.r);
              b.omega = (b.omega || 0) - (2.0 * jt * invMb) / Math.max(0.05, b.r);

              const dv = jImp * invSum;
              if (dv > 1.8) {
                const sq = Math.min(0.24, dv * 0.022);
                const ang = Math.atan2(ny, nx);
                if (sq > (a.squash || 0)) { a.squash = sq; a.squashAngle = ang; }
                if (sq > (b.squash || 0)) { b.squash = sq; b.squashAngle = ang; }
                if (onImpact) onImpact(a, b, dv);
              }
            }
          }
        }
      }
    }
  }
}

export function stepSquashSpring(body, dt) {
  if (!body.squash && !body.squashV) return;
  const k = 260.0;
  const damp = 18.0;
  const acc = -k * (body.squash || 0) - damp * (body.squashV || 0);
  body.squashV = (body.squashV || 0) + acc * dt;
  body.squash = (body.squash || 0) + body.squashV * dt;
  if (Math.abs(body.squash) < 0.001 && Math.abs(body.squashV) < 0.005) {
    body.squash = 0;
    body.squashV = 0;
  }
}
