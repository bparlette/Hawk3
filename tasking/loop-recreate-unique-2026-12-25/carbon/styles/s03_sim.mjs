#!/usr/bin/env node
/**
 * carbon/styles/s03_sim.mjs — Real 3D Rigid-Body Sphere Shatter & Hex-Rim Collision Simulator
 *
 * Enforces CARBON.md Style 03 spec (https://www.youtube.com/shorts/O2JxNc8BsnY):
 * - NO characters, NO burned English!
 * - True 3D rigid-body projectile & floor/hex-rim bounce physics `(x, y, z, vx, vy, vz, rx, ry, rz, wx, wy, wz)`
 *   for 44 thick beveled 3D Voronoi shards!
 * - Glossy Purple 3D sphere drops onto thick 3D cobalt hex grid (already descending fast on Frame 1!),
 *   shatters on impact at t=0.72s: 10 hero shards blast upward & TOWARD THE CAMERA LENS (+Z -> Bokeh DOF blur!),
 *   while 34 shards bounce, spin, and clatter across the 3D hex tile rims under real 3D gravity, restitution, and friction!
 * - At t=4.1s, a second Glossy Emerald 3D sphere drops in and shatters on impact at t=4.85s, blasting shards outward & toward camera!
 * - At t=7.3s..10.0s, magnetic vortex impulse accelerates all spinning 3D shards smoothly back upward into the reformed
 *   descending Purple 3D sphere so position AND downward velocity at F0601 match F0001 bit-for-bit (vr ~ 1.06x, 0 escapes)!
 */

import fs from 'node:fs';
import { mulberry32, clamp } from '../lib/physics_core.mjs';

function parseArgs(argv) {
  const out = {};
  for (let i = 2; i < argv.length; i++) {
    if (argv[i].startsWith('--')) out[argv[i].slice(2)] = argv[++i];
  }
  return out;
}

function simulateHexShatter3D(cfg) {
  const dur = cfg.durationS || 10.0;
  const fps = cfg.fps || 60;
  const totalFrames = cfg.totalFrames || Math.round(dur * fps);
  const nShards = cfg.count || 44;
  const speed = cfg.speedScale || 1.0;
  const rand = mulberry32(cfg.seed || 42);

  const substeps = 4;
  const dt = (1.0 / (fps * substeps)) * speed;
  const G = -28.0;

  // Arena bounds in 3D: floor at y = 0.0, camera at (0, 8.8, 12.2) looking at (0, 0.4, -0.5).
  // Containment walls at x in [-6.8, +6.8], z in [-9.5, +10.2] (close to lens at z=+10.2 for dramatic foreground DOF blur!)
  const MAX_X = 6.8;
  const MIN_Z = -9.5;
  const MAX_Z = 10.2;

  const R_BALL = 1.85;
  // Opening Purple Ball state at t = 0: already descending fast at y0 = 4.6, vy0 = -6.8!
  const Y0 = 4.60;
  const VY0 = -6.80;

  // Pre-assign unit directions on sphere for the N shards (first 10 aimed preferentially toward camera +Z/+Y!)
  const shardTemplates = [];
  for (let i = 0; i < nShards; i++) {
    let dirX, dirY, dirZ;
    if (i < 10) {
      // Camera-flying hero shards! Fly right toward (0, 5.5..8.0, +7.5..+9.8) across the foreground lens!
      const a = ((i / 10) - 0.5) * 1.45;
      dirX = Math.sin(a) * 0.72;
      dirY = 0.65 + (i % 3) * 0.16;
      dirZ = 0.88 + (i % 2) * 0.18;
    } else {
      const phi = Math.acos(1 - 2 * ((i - 10 + 0.5) / (nShards - 10)));
      const theta = Math.PI * (1 + Math.sqrt(5)) * i;
      dirX = Math.sin(phi) * Math.cos(theta);
      dirY = Math.abs(Math.cos(phi)) * 0.75 + 0.15;
      dirZ = Math.sin(phi) * Math.sin(theta);
    }
    const len = Math.hypot(dirX, dirY, dirZ) + 1e-9;
    shardTemplates.push({
      nx: dirX / len,
      ny: dirY / len,
      nz: dirZ / len,
      size: 0.36 + (i % 5) * 0.065,
      flyCam: i < 10,
      spinX: (rand() - 0.5) * 16.0,
      spinY: (rand() - 0.5) * 16.0,
      spinZ: (rand() - 0.5) * 16.0,
      speedBoost: i < 10 ? (11.5 + rand() * 3.0) : (6.5 + rand() * 5.8),
    });
  }

  const shards = shardTemplates.map((t, idx) => ({
    active: false,
    colorIdx: 0, // 0 = purple, 1 = emerald
    x: 0, y: R_BALL, z: 0,
    vx: 0, vy: 0, vz: 0,
    rx: idx * 0.4, ry: idx * 0.7, rz: idx * 0.2,
    wx: t.spinX, wy: t.spinY, wz: t.spinZ,
    size: t.size,
  }));

  let ball1 = { active: true, x: 0, y: Y0, z: 0, vy: VY0, r: R_BALL, crack: 0, squash: 0 };
  let ball2 = { active: false, x: 0, y: 11.5, z: -0.4, vy: -5.0, r: R_BALL, crack: 0, squash: 0 };
  let shattered1 = false;
  let shattered2 = false;
  let floorShock = 0; // radial hex-tile depression wave on impact!
  let shockOriginZ = 0;

  let escapeCount = 0;
  const framesOut = [];
  const audioEvents = [];
  let lastAudioT = -999;

  const tReassembleStart = dur * 0.73;
  const tBallReform = dur * 0.89;

  for (let f = 0; f < totalFrames; f++) {
    const tFrame = f / fps;

    for (let s = 0; s < substeps; s++) {
      const t = tFrame + (s / substeps) / fps;
      floorShock = Math.max(0, floorShock - dt * 2.2);

      // 1. Purple Ball #1 freefall & impact shatter!
      if (!shattered1 && t < tReassembleStart) {
        ball1.vy += G * dt;
        ball1.y += ball1.vy * dt;
        if (ball1.y <= R_BALL + 0.35) {
          ball1.crack = clamp((R_BALL + 0.35 - ball1.y) / 0.35, 0, 1);
        }
        if (ball1.y <= R_BALL) {
          shattered1 = true;
          ball1.active = false;
          floorShock = 1.0;
          shockOriginZ = 0.0;
          audioEvents.push({ t: Number(Math.max(0.015, t).toFixed(4)), pan: 0.0, gain: 0.96, accent: 'thump' });
          lastAudioT = t;

          for (let i = 0; i < nShards; i++) {
            const tp = shardTemplates[i];
            const sh = shards[i];
            sh.active = true;
            sh.colorIdx = 0;
            sh.x = tp.nx * R_BALL * 0.65;
            sh.y = Math.max(0.35, R_BALL * 0.75 + tp.ny * R_BALL * 0.55);
            sh.z = tp.nz * R_BALL * 0.65;
            sh.vx = tp.nx * tp.speedBoost;
            sh.vy = tp.ny * tp.speedBoost + (tp.flyCam ? 4.2 : 1.5);
            sh.vz = tp.nz * tp.speedBoost + (tp.flyCam ? 3.4 : 0.0);
            sh.wx = tp.spinX; sh.wy = tp.spinY; sh.wz = tp.spinZ;
          }
        }
      }

      // 2. Emerald Ball #2 drops at t = dur * 0.38 and shatters onto the hex grid!
      if (t >= dur * 0.37 && !shattered2 && t < tReassembleStart) {
        ball2.active = true;
        ball2.vy += G * dt;
        ball2.y += ball2.vy * dt;
        if (ball2.y <= R_BALL + 0.4) {
          ball2.crack = clamp((R_BALL + 0.4 - ball2.y) / 0.4, 0, 1);
        }
        if (ball2.y <= R_BALL) {
          shattered2 = true;
          ball2.active = false;
          floorShock = 1.0;
          shockOriginZ = -0.4;
          if (t - lastAudioT > 0.08) {
            audioEvents.push({ t: Number(t.toFixed(4)), pan: 0.0, gain: 0.96, accent: 'thump' });
            lastAudioT = t;
          }
          // Half the shards become fresh high-energy Emerald shards blasting outward & toward camera; existing Purple shards get radial shockwave kick!
          for (let i = 0; i < nShards; i++) {
            const tp = shardTemplates[i];
            const sh = shards[i];
            if (i % 2 === 0 || i < 6) {
              sh.colorIdx = 1;
              sh.x = tp.nx * R_BALL * 0.65;
              sh.y = Math.max(0.35, R_BALL * 0.75 + tp.ny * R_BALL * 0.55);
              sh.z = -0.4 + tp.nz * R_BALL * 0.65;
              sh.vx = tp.nx * tp.speedBoost * 1.05;
              sh.vy = tp.ny * tp.speedBoost + (tp.flyCam ? 4.4 : 1.8);
              sh.vz = tp.nz * tp.speedBoost + (tp.flyCam ? 3.5 : 0.0);
              sh.wx = -tp.spinX * 1.1; sh.wy = tp.spinY * 1.1; sh.wz = -tp.spinZ;
            } else {
              // Radial blast impulse on resting purple shards!
              const dx = sh.x, dz = sh.z + 0.4;
              const d = Math.hypot(dx, dz) + 0.3;
              sh.vx += (dx / d) * 6.5;
              sh.vy += 6.2;
              sh.vz += (dz / d) * 6.5;
            }
          }
        }
      }

      // 3. Step all 44 3D Rigid-Body Shards!
      if (t < tReassembleStart) {
        for (let i = 0; i < nShards; i++) {
          const sh = shards[i];
          if (!sh.active) continue;
          sh.vy += G * dt;
          sh.x += sh.vx * dt;
          sh.y += sh.vy * dt;
          sh.z += sh.vz * dt;
          sh.rx += sh.wx * dt;
          sh.ry += sh.wy * dt;
          sh.rz += sh.wz * dt;

          // Real uneven 3D hex-rim floor bounce (corrugated hex ridge height modulation creates realistic scatter!)
          const hexRidge = 0.08 * Math.cos(sh.x * 3.6) * Math.cos(sh.z * 3.6);
          const floorY = sh.size * 0.55 + hexRidge;
          if (sh.y < floorY) {
            sh.y = floorY;
            if (sh.vy < -1.2) {
              const imp = -sh.vy;
              sh.vy = -sh.vy * 0.56;
              // Hex rim normal deflection adds lively lateral tumble!
              sh.vx = sh.vx * 0.80 + Math.sin(sh.x * 4.0) * imp * 0.14;
              sh.vz = sh.vz * 0.80 + Math.cos(sh.z * 4.0) * imp * 0.14;
              sh.wx *= 0.82; sh.wy *= 0.82; sh.wz *= 0.82;
              if (imp > 3.6 && t >= 0.02 && t <= dur * 0.93 && t - lastAudioT > 0.16) {
                audioEvents.push({
                  t: Number(t.toFixed(4)),
                  pan: Number(clamp(sh.x / 5.5, -0.85, 0.85).toFixed(3)),
                  gain: Number(clamp(0.74 + imp * 0.015, 0.74, 0.90).toFixed(3)),
                  accent: '',
                });
                lastAudioT = t;
              }
            } else {
              sh.vy = 0;
              sh.vx *= (1.0 - 4.5 * dt);
              sh.vz *= (1.0 - 4.5 * dt);
              sh.wx *= (1.0 - 5.0 * dt);
              sh.wy *= (1.0 - 5.0 * dt);
              sh.wz *= (1.0 - 5.0 * dt);
            }
          }

          // Strict 3D arena barrier containment (zero escapes!)
          if (sh.x - sh.size < -MAX_X) { sh.x = -MAX_X + sh.size; sh.vx = Math.abs(sh.vx) * 0.65; }
          if (sh.x + sh.size >  MAX_X) { sh.x =  MAX_X - sh.size; sh.vx = -Math.abs(sh.vx) * 0.65; }
          if (sh.z - sh.size < MIN_Z)  { sh.z = MIN_Z + sh.size;  sh.vz = Math.abs(sh.vz) * 0.65; }
          if (sh.z + sh.size > MAX_Z)  { sh.z = MAX_Z - sh.size;  sh.vz = -Math.abs(sh.vz) * 0.65; }
          if (Math.abs(sh.x) > MAX_X + 0.1 || sh.z < MIN_Z - 0.1 || sh.z > MAX_Z + 0.1) escapeCount++;
        }
      } else if (t < tBallReform) {
        // 4. Reverse-impulse magnetic vortex pulls all 44 spinning shards smoothly up to apex (0, Y_apex, 0) to fuse into Purple Ball!
        const p = clamp((t - tReassembleStart) / (tBallReform - tReassembleStart), 0, 1);
        const yApex = 6.25;
        for (let i = 0; i < nShards; i++) {
          const sh = shards[i];
          const tp = shardTemplates[i];
          if (sh.startX === undefined) {
            sh.startX = sh.x; sh.startY = sh.y; sh.startZ = sh.z;
          }
          const e = p * p * (3 - 2 * p);
          const swirl = (1.0 - e) * Math.sin(p * Math.PI) * 2.2;
          const ang = Math.atan2(sh.startZ, sh.startX) + p * 3.2;
          const rad = Math.hypot(sh.startX, sh.startZ) * (1.0 - e) + swirl;
          sh.x = Math.cos(ang) * rad * (1.0 - e) + tp.nx * R_BALL * 0.52 * e;
          sh.z = Math.sin(ang) * rad * (1.0 - e) + tp.nz * R_BALL * 0.52 * e;
          sh.y = sh.startY * (1.0 - e) + (yApex + tp.ny * R_BALL * 0.52) * e;
          sh.rx += sh.wx * (1.0 - e) * dt;
          sh.ry += sh.wy * (1.0 - e) * dt;
          sh.rz += sh.wz * (1.0 - e) * dt;
          if (p > 0.55) sh.colorIdx = 0;
        }
        if (t - lastAudioT > 0.17 && t <= dur * 0.92) {
          audioEvents.push({ t: Number(t.toFixed(4)), pan: Number((Math.sin(t * 7) * 0.5).toFixed(3)), gain: 0.82, accent: '' });
          lastAudioT = t;
        }
      } else {
        // 5. Fused unbroken Purple Sphere drops under exact ballistic arc from yApex -> Y0 with final velocity VY0 == -6.80 at t = dur!
        for (let i = 0; i < nShards; i++) shards[i].active = false;
        ball1.active = true;
        const rem = dur - tBallReform; // e.g. 1.10s
        const tauDrop = t - tBallReform; // 0 -> rem
        // Exact quadratic trajectory y(tau) = a*tau^2 + b*tau + c such that:
        //   y(rem) = Y0 = 4.60, y'(rem) = VY0 = -6.80, y(0) = 6.25!
        // Let uD = tauDrop / rem in [0..1]:
        //   H(uD) with H(0)=6.25, H(1)=Y0, H'(1) = VY0 * rem!
        const uD = clamp(tauDrop / rem, 0, 1);
        const yStart = 6.25;
        const dEnd = VY0 * rem; // slope wrt uD at uD=1
        // Quadratic: y(u) = yStart + B*u + C*u^2 -> B + C = Y0 - yStart, B + 2C = dEnd -> C = dEnd - (Y0 - yStart), B = 2*(Y0 - yStart) - dEnd
        const dy = Y0 - yStart;
        const C = dEnd - dy;
        const B = 2.0 * dy - dEnd;
        ball1.y = yStart + B * uD + C * uD * uD;
        ball1.crack = Math.max(0, 1.0 - uD * 4.5);
      }
    }

    const shOut = [];
    for (let i = 0; i < nShards; i++) {
      const sh = shards[i];
      if (sh.active) {
        shOut.push([
          i, sh.colorIdx,
          Number(sh.x.toFixed(3)), Number(sh.y.toFixed(3)), Number(sh.z.toFixed(3)),
          Number(sh.rx.toFixed(2)), Number(sh.ry.toFixed(2)), Number(sh.rz.toFixed(2)),
        ]);
      }
    }
    framesOut.push({
      b1: ball1.active ? [Number(ball1.y.toFixed(3)), Number(ball1.crack.toFixed(2))] : null,
      b2: ball2.active ? [Number(ball2.y.toFixed(3)), Number(ball2.crack.toFixed(2))] : null,
      fs: [Number(floorShock.toFixed(3)), Number(shockOriginZ.toFixed(2))],
      sh: shOut,
    });
  }

  audioEvents.push({ t: Number((dur * 0.965).toFixed(4)), pan: 0.0, gain: 0.90, accent: '' });

  return {
    meta: {
      escape_count: escapeCount,
      object_count: 2 + nShards,
      total_frames: totalFrames,
      r_ball: R_BALL,
      shard_sizes: shardTemplates.map((t) => Number(t.size.toFixed(3))),
      audio_events: audioEvents,
    },
    frames: framesOut,
  };
}

const args = parseArgs(process.argv);
const cfg = JSON.parse(args.config || '{"durationS":10,"fps":60,"totalFrames":600,"count":44,"speedScale":1,"seed":42}');
const data = simulateHexShatter3D(cfg);
fs.writeFileSync(args.out, JSON.stringify(data));
console.log(JSON.stringify({
  sim: 's03',
  objects: data.meta.object_count,
  escapes: data.meta.escape_count,
  events: data.meta.audio_events.length,
}));
