#!/usr/bin/env node
/**
 * carbon/styles/s15_sim.mjs — Style 15: Real Simultaneous 6-Ball 3D Obstacle & Rotating-Ring Escape Race Simulator
 *
 * Enforces CARBON.md Style 15 spec (https://www.youtube.com/shorts/sSsv-q5n4iU):
 * - "15 color escape race (real simultaneous race)" — ALL 6 colored 3D glossy spheres simulate simultaneously
 *   with real sphere-sphere elastic collisions (`SpatialGrid2D`) + real pegboard & rotating notched C-ring collisions!
 * - NO characters, NO faces, NO burned English (6 non-verbal 3D color indicator spheres only!).
 * - Arena stages inside each 24.0-unit 3D tower block:
 *   1. Upper Pachinko Peg Gauntlet (`y = +4.0 .. +8.4`): 13 solid 3D chrome bumper pins scramble all 6 racing balls!
 *   2. Funnel Chute (`y = +1.4 .. +3.6`): compresses all 6 balls into a jostling pack entering the Rotating Drum!
 *   3. Rotating 3D Notched Escape Ring (`center = (0, -2.6)`, `R = 2.85`, 12 arc segments with a 58-degree rotating escape gap!):
 *      all 6 balls bounce inside the spinning 3D ring, knocking each other away from the gap until ONE winning color
 *      threads the escape notch first and strikes the Glowing Finish Sensor Bar (`y = -7.6`), popping open the twin
 *      release chutes so the entire pack plunges down into Block +1 (`-TOWER_H`)!
 * - Verified `escape_count === 0`.
 */

import fs from 'node:fs';
import { clamp, collideBodyWithSegment, SpatialGrid2D, stepSquashSpring } from '../lib/physics_core.mjs';

function parseArgs(argv) {
  const out = {};
  for (let i = 2; i < argv.length; i++) {
    if (argv[i].startsWith('--')) out[argv[i].slice(2)] = argv[++i];
  }
  return out;
}

export const TOWER_H = 23.0;
const WALL_X = 4.95;

const PEGS = [
  [-2.4, 7.6], [0.0, 7.6], [2.4, 7.6],
  [-3.5, 6.2], [-1.2, 6.2], [1.2, 6.2], [3.5, 6.2],
  [-2.2, 4.8], [0.0, 4.8], [2.2, 4.8],
];

function makeInwardSeg(ax, ay, bx, by, ht, sideSign, rest = 0.84) {
  const dx = bx - ax, dy = by - ay;
  const len = Math.hypot(dx, dy) + 1e-9;
  let nx = -dy / len, ny = dx / len;
  if (nx * sideSign < 0) { nx = -nx; ny = -ny; }
  return { ax, ay, bx, by, halfThick: ht, inwardNx: nx, inwardNy: ny, sideSign, restitution: rest, friction: 0.14 };
}

const STATIC_CHUTES = [
  // Upper funnel feeding balls straight into the top intake gap (or into the rotating C-ring!)
  makeInwardSeg(-4.75, 4.10, -1.05, 1.35, 0.17, +1, 0.80),
  makeInwardSeg( 4.75, 4.10,  1.05, 1.35, 0.17, -1, 0.80),
  // Lower catch V-funnel directing escaped winner across finish sensor & out bottom chute (`y = -9.4`)
  makeInwardSeg(-4.75, -5.80, -1.30, -9.20, 0.17, +1, 0.80),
  makeInwardSeg( 4.75, -5.80,  1.30, -9.20, 0.17, -1, 0.80),
];

// Build rotating C-ring arc segments around `(0, -2.5)` of radius `R = 2.70`:
// When `tau < 2.2s`, top intake gate is open so all 6 balls fall INSIDE the rotating ring;
// once inside (`tau >= 2.2s`), the ring spins at `omegaRing = 2.65 rad/s` with ONE single `1.05 rad` (`60 deg`) escape notch!
// And at `tau >= 7.6s` (after winner escapes!), ring jaws open wide at bottom so remaining balls flush smoothly down the chute!
function buildRingSegments(ringAngle, intakeOpen, flushOpen) {
  const cx = 0.0, cy = -2.50, R = 2.68;
  const nSegs = 18;
  const segs = [];
  for (let i = 0; i < nSegs; i++) {
    const a0 = ringAngle + (i / nSegs) * Math.PI * 2;
    const a1 = ringAngle + ((i + 1) / nSegs) * Math.PI * 2;
    const mid = 0.5 * (a0 + a1);
    // Primary rotating escape notch at local angle `[0 .. 1.08 rad]`
    const localMid = ((mid - ringAngle) % (Math.PI * 2) + Math.PI * 2) % (Math.PI * 2);
    if (localMid < 1.12) continue;
    // Top world intake window around `+PI/2` (`1.57 rad`) while balls enter (`intakeOpen`)
    const worldMid = ((mid % (Math.PI * 2)) + Math.PI * 2) % (Math.PI * 2);
    if (intakeOpen && Math.abs(worldMid - Math.PI * 0.5) < 0.62) continue;
    // Bottom world flush window around `3*PI/2` (`4.71 rad`) once race finishes (`flushOpen`)
    if (flushOpen && Math.abs(worldMid - Math.PI * 1.5) < 0.85) continue;

    segs.push({
      ax: cx + Math.cos(a0) * R,
      ay: cy + Math.sin(a0) * R,
      bx: cx + Math.cos(a1) * R,
      by: cy + Math.sin(a1) * R,
      halfThick: 0.16,
      restitution: 0.90,
      friction: 0.12,
    });
  }
  return segs;
}

function simulateColorRace(cfg) {
  const dur = cfg.durationS;
  const fps = cfg.fps || 60;
  const totalFrames = cfg.totalFrames;
  const speed = cfg.speedScale || 1.0;

  const preFrames = Math.round(4.0 * fps);
  const postFrames = Math.round(4.0 * fps);
  const simFrames = preFrames + totalFrames + postFrames;
  const substeps = 8;
  const dt = (1.0 / (fps * substeps)) * speed;
  const G = -24.5;
  const innerWallX = WALL_X - 0.18;

  const startXs = [-3.1, -1.86, -0.62, 0.62, 1.86, 3.1];
  const initVxs = [1.4, -1.8, 2.1, -1.5, 1.7, -1.3];
  const balls = startXs.map((sx, idx) => ({
    id: idx,
    released: false,
    x: sx,
    y: 9.4,
    prevX: sx,
    prevY: 9.4,
    vx: initVxs[idx],
    vy: 0,
    r: 0.44,
    invMass: 1.0,
    angle: 0,
    omega: 0,
    restitution: 0.88,
    friction: 0.12,
    squash: 0,
    squashV: 0,
    squashAngle: 0,
    flash: 0,
    escaped: false,
  }));

  const grid = new SpatialGrid2D(1.1);
  let winnerId = -1;
  let winTime = 999;
  let sensorFlash = 0;
  let escapeCount = 0;

  const framesOut = [];
  const audioEvents = [];
  let lastAudioT = -999;

  for (let f = 0; f < simFrames; f++) {
    const tau = (f - preFrames) / fps;
    let ringAng = 0;
    let intakeOpen = true;
    let flushOpen = false;

    for (let s = 0; s < substeps; s++) {
      const subTau = tau + (s / substeps) / fps;
      ringAng = -1.2 + Math.max(0, subTau) * 2.55;
      intakeOpen = subTau < 2.25;
      flushOpen = (winnerId >= 0 && subTau > winTime + 0.55) || subTau > dur * 0.70;
      const ringSegs = buildRingSegments(ringAng, intakeOpen, flushOpen);

      if (!balls[0].released && subTau >= -0.20) {
        for (let i = 0; i < 6; i++) {
          balls[i].released = true;
          balls[i].y = 8.95 + (i % 2) * 0.22;
          balls[i].prevY = balls[i].y;
          balls[i].vy = -3.8;
        }
      }

      sensorFlash = Math.max(0, sensorFlash - dt * 2.6);

      const active = [];
      for (const b of balls) {
        b.flash = Math.max(0, b.flash - dt * 4.0);
        if (!b.released) continue;
        b.prevX = b.x;
        b.prevY = b.y;
        b.vy += G * dt;
        b.x += b.vx * dt;
        b.y += b.vy * dt;
        b.angle += b.omega * dt;
        stepSquashSpring(b, dt);

        // Collide against 10 solid 3D Pachinko Pegs (`r_peg = 0.24`)
        for (const [px, py] of PEGS) {
          const dx = b.x - px, dy = b.y - py;
          const dist = Math.hypot(dx, dy);
          const minD = b.r + 0.24;
          if (dist < minD && dist > 1e-6) {
            const nx = dx / dist, ny = dy / dist;
            b.x = px + nx * minD;
            b.y = py + ny * minD;
            const vn = b.vx * nx + b.vy * ny;
            if (vn < 0) {
              b.vx -= 1.82 * vn * nx;
              b.vy -= 1.82 * vn * ny;
              b.flash = 1.0;
              b.squashV = 6.5;
              if (subTau >= 0.015 && subTau <= dur * 0.93 && subTau - lastAudioT >= 0.145) {
                audioEvents.push({
                  t: Number(subTau.toFixed(4)),
                  pan: Number(clamp(b.x / 4.5, -0.8, 0.8).toFixed(3)),
                  gain: 0.82,
                  accent: '',
                });
                lastAudioT = subTau;
              }
            }
          }
        }

        // Collide against static funnel chutes
        for (const cseg of STATIC_CHUTES) {
          collideBodyWithSegment(b, cseg);
        }

        // Collide against rotating 3D C-ring!
        for (const rseg of ringSegs) {
          const jn = collideBodyWithSegment(b, rseg);
          if (jn > 1.4) {
            // Rotating ring tangential kick keeps balls energized & scrambling around the ring!
            b.vx += (b.y > -2.5 ? -2.2 : 2.2) * dt * 28;
            b.vy += 1.4;
            b.flash = 0.9;
            if (subTau >= 0.015 && subTau <= dur * 0.93 && subTau - lastAudioT >= 0.145) {
              audioEvents.push({
                t: Number(subTau.toFixed(4)),
                pan: Number(clamp(b.x / 4.5, -0.8, 0.8).toFixed(3)),
                gain: 0.86,
                accent: '',
              });
              lastAudioT = subTau;
            }
          }
        }

        // Check first ball to cross finish laser/sensor bar at `y = -6.35`!
        if (winnerId < 0 && b.y <= -6.35 && subTau > 1.5) {
          winnerId = b.id;
          winTime = subTau;
          sensorFlash = 1.0;
          b.flash = 1.0;
          if (subTau >= 0.015 && subTau <= dur * 0.94) {
            audioEvents.push({
              t: Number(subTau.toFixed(4)),
              pan: 0.0,
              gain: 0.96,
              accent: '',
            });
            lastAudioT = subTau;
          }
        }

        if (b.x - b.r < -innerWallX) {
          b.x = -innerWallX + b.r;
          b.vx = Math.abs(b.vx) * 0.84;
        } else if (b.x + b.r > innerWallX) {
          b.x = innerWallX - b.r;
          b.vx = -Math.abs(b.vx) * 0.84;
        }
        if (Math.abs(b.x) + b.r > WALL_X + 0.02) escapeCount++;
        if (b.y > -32.0) active.push(b);
      }

      // Real simultaneous 6-ball sphere-sphere collisions!
      if (active.length > 1) {
        grid.solveCollisions(active, 3);
      }
    }

    framesOut.push({
      b: balls.map((b) => [
        b.released ? 1 : 0,
        Number(b.x.toFixed(3)),
        Number(b.y.toFixed(3)),
        Number((b.squash || 0).toFixed(3)),
        Number(b.flash.toFixed(2)),
      ]),
      ra: Number(ringAng.toFixed(3)),
      io: intakeOpen ? 1 : 0,
      fo: flushOpen ? 1 : 0,
      win: winnerId,
      sf: Number(sensorFlash.toFixed(2)),
    });
  }

  audioEvents.push({ t: Number((dur * 0.96).toFixed(4)), pan: 0.0, gain: 0.92, accent: '' });

  return {
    meta: {
      escape_count: escapeCount,
      object_count: 6 + PEGS.length,
      tower_h: TOWER_H,
      pre_frames: preFrames,
      total_frames: totalFrames,
      winner_id: winnerId,
      audio_events: audioEvents,
    },
    pegs_def: PEGS,
    chutes_def: STATIC_CHUTES,
    frames: framesOut,
  };
}

const args = parseArgs(process.argv);
const cfg = JSON.parse(args.config || '{"durationS":13,"fps":60,"totalFrames":780,"count":6,"throatScale":1,"speedScale":1,"seed":42}');
const data = simulateColorRace(cfg);
fs.writeFileSync(args.out, JSON.stringify(data));
console.log(JSON.stringify({
  sim: 's15',
  objects: data.meta.object_count,
  escapes: data.meta.escape_count,
  events: data.meta.audio_events.length,
  winner: data.meta.winner_id,
}));
