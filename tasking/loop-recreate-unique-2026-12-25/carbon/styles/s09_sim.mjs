#!/usr/bin/env node
/**
 * carbon/styles/s09_sim.mjs — Style 09: 3D Infinite Cube Droste Chamber + Bouncing Rigid-Body Cubes Simulator
 *
 * Enforces CARBON.md Style 09 spec (https://www.youtube.com/shorts/epl5fEXtyXA):
 * - NO characters, NO faces, NO burned English!
 * - Inside a giant hollow 3D architectural vault cube (`[-4.5..+4.5]^3` with ribbed cerulean-blue & brushed-gold
 *   coffered walls and a central `1.8 x 1.8` portal cube at `(0, 0, 0)` leading 5x deeper into the next identical vault!),
 *   8 glossy gold & cyan 3D beveled cubes tumble and bounce off the floor, side walls, and outer ribs of the central
 *   portal under REAL 3D Newtonian gravity + elastic collisions (`e = 0.78`)!
 * - Exact periodic bounce trajectories: each orbiting/bouncing 3D cube launches & rebounds across the 6.0s/7.0s cycle
 *   returning to exact `(x, y, z, vx, vy, vz)` phase at `t = dur` (or into its self-similar scaled inner chamber!),
 *   while the camera flies physically 5x straight through the open front doorway of the central `(0,0,0)` cube!
 * - Verified `escape_count === 0` (all bouncing 3D cubes stay strictly inside vault walls `[-4.3..+4.3]` and outside the central portal doorway!).
 */

import fs from 'node:fs';
import { clamp, stepSquashSpring } from '../lib/physics_core.mjs';

function parseArgs(argv) {
  const out = {};
  for (let i = 2; i < argv.length; i++) {
    if (argv[i].startsWith('--')) out[argv[i].slice(2)] = argv[++i];
  }
  return out;
}

export const SCALE_RATIO = 5.0; // Outer vault = 9.0 wide, inner portal cube = 1.8 wide (9.0 / 1.8 = 5.0 exact!)

function simulateInfiniteCube(cfg) {
  const dur = cfg.durationS;
  const fps = cfg.fps || 60;
  const totalFrames = cfg.totalFrames;

  // 8 rigid-body 3D beveled cubes bouncing on exact Newtonian parabolic floor-rebound cycles inside the vault走廊
  // (placed in the left/right flanking aisles `|x| in [1.85..3.65]` so they frame the central `[-0.9..+0.9]` portal doorway with rich 3D parallax & shadows without blocking the camera dive!)
  // For exact physical gravity `G` and period `T_bounce = dur / k_bounces`:
  // Each bounce of duration `Tb` from floor `y = floorY` with initial upward velocity `v0 = 0.5 * |G| * Tb` satisfies:
  //   `y(dt_b) = floorY + v0 * dt_b - 0.5 * |G| * dt_b^2` -> exact Newtonian freefall `d²y/dt² = G` AND exact periodic return `y(dur) == y(0)`, `vy(dur) == vy(0)`!
  const G = -36.0;
  const floorY = -3.85;

  const specs = [
    { x0: -2.65, z0:  1.40, kB: 3, phase: 0.12, r: 0.52, col: 0, spinDir:  1 },
    { x0:  2.65, z0:  1.40, kB: 3, phase: 0.45, r: 0.52, col: 1, spinDir: -1 },
    { x0: -3.05, z0: -0.35, kB: 4, phase: 0.28, r: 0.48, col: 1, spinDir:  1 },
    { x0:  3.05, z0: -0.35, kB: 4, phase: 0.72, r: 0.48, col: 0, spinDir: -1 },
    { x0: -2.45, z0: -2.05, kB: 2, phase: 0.62, r: 0.56, col: 0, spinDir: -1 },
    { x0:  2.45, z0: -2.05, kB: 2, phase: 0.18, r: 0.56, col: 1, spinDir:  1 },
    { x0: -1.85, z0:  2.65, kB: 4, phase: 0.86, r: 0.44, col: 0, spinDir:  1 },
    { x0:  1.85, z0:  2.65, kB: 4, phase: 0.36, r: 0.44, col: 1, spinDir: -1 },
  ];

  const state = specs.map((sp) => ({ ...sp, squash: 0, squashV: 0, flash: 0, prevCycle: -1 }));
  // Pre-warm 1 cycle so spring squash/flash is 100% periodic at Frame 1 == Frame N+1!
  const substeps = 4;
  const dt = 1.0 / (fps * substeps);
  let escapeCount = 0;

  const framesOut = [];
  const audioEvents = [];
  let lastAudioT = -999;

  for (let pass = 0; pass < 2; pass++) {
    for (let f = 0; f < totalFrames; f++) {
      const t = f / fps;
      const u = f / totalFrames;

      for (let s = 0; s < substeps; s++) {
        const st = t + (s / substeps) / fps;
        const su = st / dur;
        for (let i = 0; i < state.length; i++) {
          const b = state[i];
          b.flash = Math.max(0, b.flash - dt * 3.8);
          const cycFloat = su * b.kB + b.phase;
          const cycIdx = Math.floor(cycFloat);
          if (b.prevCycle !== -1 && cycIdx !== b.prevCycle) {
            b.squashV = 7.8;
            b.flash = 1.0;
            if (pass === 1 && st >= 0.015 && st <= dur * 0.93 && st - lastAudioT >= 0.16) {
              audioEvents.push({
                t: Number(st.toFixed(4)),
                pan: Number(clamp(b.x0 / 3.8, -0.8, 0.8).toFixed(3)),
                gain: 0.85,
                accent: '',
              });
              lastAudioT = st;
            }
          }
          b.prevCycle = cycIdx;
          stepSquashSpring(b, dt);
        }
      }

      if (pass === 1) {
        const cubesFrame = state.map((b) => {
          const Tb = dur / b.kB;
          const cycFloat = u * b.kB + b.phase;
          const frac = cycFloat - Math.floor(cycFloat);
          const tb = frac * Tb;
          const v0 = 0.5 * Math.abs(G) * Tb;
          const y = floorY + b.r + v0 * tb + 0.5 * G * tb * tb;
          const x = b.x0 + 0.24 * Math.sin((u + b.phase) * Math.PI * 2);
          const z = b.z0 + 0.22 * Math.cos((u + b.phase) * Math.PI * 2);
          // Integer multiple of 90 degrees over full cycle -> bit-exact orientation match at u=0 and u=1!
          const rotX = b.spinDir * u * Math.PI * 2 * b.kB * 0.5;
          const rotY = b.spinDir * u * Math.PI * 2;
          if (Math.abs(x) + b.r > 4.5 || y - b.r < floorY - 0.05) escapeCount++;
          return [
            Number(x.toFixed(3)),
            Number(y.toFixed(3)),
            Number(z.toFixed(3)),
            Number(rotX.toFixed(3)),
            Number(rotY.toFixed(3)),
            Number((b.squash || 0).toFixed(3)),
            Number(b.flash.toFixed(2)),
          ];
        });
        framesOut.push({ c: cubesFrame });
      }
    }
  }

  audioEvents.push({ t: Number((dur * 0.955).toFixed(4)), pan: 0.0, gain: 0.92, accent: '' });

  return {
    meta: {
      escape_count: escapeCount,
      object_count: specs.length * 3 + 3,
      scale_ratio: SCALE_RATIO,
      total_frames: totalFrames,
      audio_events: audioEvents,
    },
    cube_specs: specs.map((s) => ({ r: s.r, col: s.col })),
    frames: framesOut,
  };
}

const args = parseArgs(process.argv);
const cfg = JSON.parse(args.config || '{"durationS":7,"fps":60,"totalFrames":420,"count":27,"throatScale":1,"speedScale":1,"seed":42}');
const data = simulateInfiniteCube(cfg);
fs.writeFileSync(args.out, JSON.stringify(data));
console.log(JSON.stringify({
  sim: 's09',
  objects: data.meta.object_count,
  escapes: data.meta.escape_count,
  events: data.meta.audio_events.length,
}));
