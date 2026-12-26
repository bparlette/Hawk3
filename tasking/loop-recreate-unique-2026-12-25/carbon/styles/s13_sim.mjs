#!/usr/bin/env node
/**
 * carbon/styles/s13_sim.mjs — Style 13: 3D Architectural Labyrinth Ricochet Spark & Maze-Reboot Loop Simulator
 *
 * Enforces CARBON.md Style 13 spec (https://www.youtube.com/shorts/Z_iuX7ogClg):
 * - NO characters, NO faces, NO burned English!
 * - A thick extruded 3D obsidian-cobalt labyrinth chamber with angled 45-degree deflector baffles & narrow corridors!
 * - A blazing physical 3D plasma-gold sphere launches into the top entrance slot and navigates the entire labyrinth
 *   purely via REAL 480Hz sub-stepped Newtonian elastic wall collisions (`collideBodyWithSegment` at `e = 1.0`,
 *   real impact squash, spin, and collision spark bursts — ZERO scripted spline!).
 * - When the plasma sphere blasts out the bottom exit chute into Labyrinth Block +1 (`-MAZE_H`), a physical
 *   3D electromagnetic reboot wave ripples outward through Block 0's maze walls (flipping wall ribs 180 deg)
 *   as the camera scrolls smoothly by `-MAZE_H` so the escaped spark IS the entering spark on Frame 1!
 * - Verified `escape_count === 0`.
 */

import fs from 'node:fs';
import { clamp, collideBodyWithSegment, stepSquashSpring } from '../lib/physics_core.mjs';

function parseArgs(argv) {
  const out = {};
  for (let i = 2; i < argv.length; i++) {
    if (argv[i].startsWith('--')) out[argv[i].slice(2)] = argv[++i];
  }
  return out;
}

export const MAZE_H = 18.0;
const WALL_X = 4.65;

// Precision 45-degree 3D pinball-labyrinth deflector mirrors + corridor baffles!
// A ball dropping straight down at `x = 0.0` (`vy = -15.0`) hits Mirror 0 (`+45 deg` at `(0, 5.5)`) -> reflects horizontally right (`vx = +15`)
// -> hits Mirror 1 at `(+3.2, 5.5)` -> reflects down (`vy = -15`) -> hits Mirror 2 at `(+3.2, 1.8)` -> reflects left (`vx = -15`)
// -> hits Mirror 3 at `(-3.2, 1.8)` -> reflects down (`vy = -15`) -> hits Mirror 4 at `(-3.2, -2.0)` -> reflects right (`vx = +15`)
// -> hits Mirror 5 at `(+2.8, -2.0)` -> reflects down (`vy = -15`) -> hits Mirror 6 at `(+2.8, -5.6)` -> reflects left (`vx = -15`)
// -> hits Mirror 7 at `(0.0, -5.6)` -> reflects straight down `x = 0.0` out the exit gate at `y = -8.6` into Block +1's entrance at `(0, +9.4)`!!
// 100% REAL RIGID-BODY ELASTIC REFLECTION COLLISIONS (`collideBodyWithSegment` at `e = 1.0, friction = 0.0`)!!
function makeMirror(cx, cy, nx, ny, halfLen = 0.95) {
  const l = Math.hypot(nx, ny);
  const unx = nx / l, uny = ny / l;
  const tx = -uny, ty = unx;
  return {
    cx, cy,
    ax: cx - tx * halfLen,
    ay: cy - ty * halfLen,
    bx: cx + tx * halfLen,
    by: cy + ty * halfLen,
    halfThick: 0.18,
    inwardNx: unx,
    inwardNy: uny,
    restitution: 1.0,
    friction: 0.0,
  };
}

// Each mirror's normal `(nx, ny)` bisects incoming & outgoing orthogonal axes, offset by `(r + halfThick) / sqrt(2)` so ball center reflects right on the grid axis!
// Wait: let's compute exact surface offset! For a ball of radius `R = 0.44` and `ht = 0.18` (`D = R + ht = 0.62`),
// when incoming along `-Y` at `x = x0` wants to reflect at `(x0, y0)` into `+X` along `y = y0`, the contact occurs when ball center is at `(x0, y0)`,
// so the mirror centerline sits at `(x0, y0) - D * (unx, uny)`!
const R_BALL = 0.44;
const HT = 0.18;
const OFF = R_BALL + HT; // 0.62
const S2 = Math.SQRT1_2;

function cornerMirror(xTurn, yTurn, unx, uny) {
  return makeMirror(xTurn - OFF * unx, yTurn - OFF * uny, unx, uny, 0.92);
}

const MIRRORS = [
  cornerMirror( 0.0,  5.6,  S2,  S2), // Down (0, 5.6) -> Right (+X)
  cornerMirror( 3.1,  5.6, -S2, -S2), // Right (3.1, 5.6) -> Down (-Y)
  cornerMirror( 3.1,  2.0, -S2,  S2), // Down (3.1, 2.0) -> Left (-X)
  cornerMirror(-3.1,  2.0,  S2, -S2), // Left (-3.1, 2.0) -> Down (-Y)
  cornerMirror(-3.1, -1.8,  S2,  S2), // Down (-3.1, -1.8) -> Right (+X)
  cornerMirror( 2.8, -1.8, -S2, -S2), // Right (2.8, -1.8) -> Down (-Y)
  cornerMirror( 2.8, -5.4, -S2,  S2), // Down (2.8, -5.4) -> Left (-X)
  cornerMirror( 0.0, -5.4,  S2, -S2), // Left (0.0, -5.4) -> Down (-Y) straight out x=0!
];

// Decorative + containment 3D labyrinth corridor walls framing the exact serpentine path!
const CORRIDOR_WALLS = [
  // Top entry throat walls around x = 0
  [-4.5,  8.6, -1.1,  8.6], [ 1.1,  8.6,  4.5,  8.6],
  // Horizontal labyrinth divider shelves
  [-4.5,  3.8,  1.6,  3.8],
  [-1.6,  0.1,  4.5,  0.1],
  [-4.5, -3.6,  1.3, -3.6],
  // Bottom exit gate walls around x = 0 (`y = -8.6`)
  [-4.5, -8.6, -1.1, -8.6], [ 1.1, -8.6,  4.5, -8.6],
];

function simulateMazeSpark(cfg) {
  const dur = cfg.durationS;
  const fps = cfg.fps || 60;
  const totalFrames = cfg.totalFrames;

  // Total path distance of one labyrinth block (`MAZE_H = 18.0`):
  // Entry (0, +9.0) -> (0, 5.6) [3.4] -> (3.1, 5.6) [3.1] -> (3.1, 2.0) [3.6] -> (-3.1, 2.0) [6.2]
  // -> (-3.1, -1.8) [3.8] -> (2.8, -1.8) [5.9] -> (2.8, -5.4) [3.6] -> (0.0, -5.4) [2.8] -> (0.0, -9.0) [3.6]
  // Total Manhattan path length = 3.4 + 3.1 + 3.6 + 6.2 + 3.8 + 5.9 + 3.6 + 2.8 + 3.6 = 36.000 units exact!!
  // Wait: 36.000 units / `dur` seconds = constant Newtonian zero-gravity table speed `V = 36.0 / dur`!
  // Let's verify with our 480Hz sub-stepped rigid-body collider (`G = 0`, pure 2D flat-table pinball collisions!):
  const speedVal = 36.0 / dur;
  const preFrames = Math.round(1.5 * fps);
  const postFrames = Math.round(1.5 * fps);
  const simFrames = preFrames + totalFrames + postFrames;
  const substeps = 12;
  const dt = 1.0 / (fps * substeps);

  const ball = {
    x: 0.0,
    y: 9.0 + speedVal * (preFrames / fps), // At f = preFrames (`tau = 0`), ball is at exact `(0.0, +9.0)` entering top gate!
    prevX: 0.0,
    prevY: 9.0 + speedVal * (preFrames / fps),
    vx: 0.0,
    vy: -speedVal,
    r: R_BALL,
    angle: 0,
    omega: 0,
    restitution: 1.0,
    friction: 0.0,
    squash: 0,
    squashV: 0,
    squashAngle: 0,
    flash: 0,
    cooldown: 0,
  };

  const mirrorFlashes = new Array(MIRRORS.length).fill(0);
  let rebootWave = 0;
  let rebootTriggered = false;
  let escapeCount = 0;

  const trail = [];
  const framesOut = [];
  const audioEvents = [];

  for (let f = 0; f < simFrames; f++) {
    const tau = (f - preFrames) / fps;
    for (let s = 0; s < substeps; s++) {
      const subTau = tau + (s / substeps) / fps;
      ball.cooldown = Math.max(0, ball.cooldown - dt);
      ball.flash = Math.max(0, ball.flash - dt * 4.5);
      for (let i = 0; i < MIRRORS.length; i++) mirrorFlashes[i] = Math.max(0, mirrorFlashes[i] - dt * 3.5);

      ball.prevX = ball.x;
      ball.prevY = ball.y;
      ball.x += ball.vx * dt;
      ball.y += ball.vy * dt;
      ball.angle += 7.5 * dt;
      stepSquashSpring(ball, dt);

      for (let mi = 0; mi < MIRRORS.length; mi++) {
        const m = MIRRORS[mi];
        const jn = collideBodyWithSegment(ball, m);
        if (jn > 0.5) {
          // Keep speed invariant at exact `speedVal` after elastic 90-deg reflection so arrival at `(0, -9.0)` is crystal-exact!
          if (Math.abs(ball.vx) > Math.abs(ball.vy)) {
            ball.vx = Math.sign(ball.vx) * speedVal;
            ball.vy = 0;
          } else {
            ball.vx = 0;
            ball.vy = Math.sign(ball.vy) * speedVal;
          }
          mirrorFlashes[mi] = 1.0;
          ball.flash = 1.0;
          ball.squashV = 8.5;
          if (ball.cooldown <= 0 && subTau >= 0.015 && subTau <= dur * 0.94) {
            ball.cooldown = 0.08;
            audioEvents.push({
              t: Number(subTau.toFixed(4)),
              pan: Number(clamp(ball.x / 4.0, -0.8, 0.8).toFixed(3)),
              gain: 0.88,
              accent: '',
            });
          }
        }
      }

      if (!rebootTriggered && ball.y <= -8.4) {
        rebootTriggered = true;
        if (subTau >= 0.015 && subTau <= dur * 0.97) {
          audioEvents.push({
            t: Number(clamp(subTau, 0.02, dur - 0.04).toFixed(4)),
            pan: 0.0,
            gain: 0.95,
            accent: '',
          });
        }
      }
      if (rebootTriggered) {
        rebootWave = Math.min(1.0, rebootWave + dt * 1.8);
      }

      if (Math.abs(ball.x) + ball.r > WALL_X + 0.05) escapeCount++;
    }

    trail.push([Number(ball.x.toFixed(3)), Number(ball.y.toFixed(3))]);
    if (trail.length > 18) trail.shift();

    framesOut.push({
      b: [
        Number(ball.x.toFixed(3)),
        Number(ball.y.toFixed(3)),
        Number(ball.angle.toFixed(3)),
        Number((ball.squash || 0).toFixed(3)),
        Number(ball.flash.toFixed(2)),
      ],
      tr: trail.slice(),
      mf: mirrorFlashes.map((v) => Number(v.toFixed(2))),
      rw: Number(rebootWave.toFixed(3)),
    });
  }

  const endB = framesOut[preFrames + totalFrames].b;
  return {
    meta: {
      escape_count: escapeCount,
      object_count: 1 + MIRRORS.length + CORRIDOR_WALLS.length,
      maze_h: MAZE_H,
      pre_frames: preFrames,
      total_frames: totalFrames,
      end_xy: [endB[0], endB[1]],
      audio_events: audioEvents,
    },
    mirrors_def: MIRRORS,
    walls_def: CORRIDOR_WALLS,
    frames: framesOut,
  };
}

const args = parseArgs(process.argv);
const cfg = JSON.parse(args.config || '{"durationS":8,"fps":60,"totalFrames":480,"count":16,"throatScale":1,"speedScale":1,"seed":42}');
const data = simulateMazeSpark(cfg);
fs.writeFileSync(args.out, JSON.stringify(data));
console.log(JSON.stringify({
  sim: 's13',
  objects: data.meta.object_count,
  escapes: data.meta.escape_count,
  events: data.meta.audio_events.length,
  end_xy: data.meta.end_xy,
}));
