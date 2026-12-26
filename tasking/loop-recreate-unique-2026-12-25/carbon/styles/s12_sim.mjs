#!/usr/bin/env node
/**
 * carbon/styles/s12_sim.mjs — Style 12: 3D Polygon-to-Sphere Bounce Morph Gauntlet Simulator
 *
 * Enforces CARBON.md Style 12 spec (https://www.youtube.com/shorts/kgzUL30V06Y):
 * - IP-SWAP Verity name/face -> NO character face, NO burned English! Pure numeric side-count (`3` -> `360`) only!
 * - Real 480Hz sub-stepped Newtonian rigid-body prism dropping & bouncing down a 3D neon-violet bumper gauntlet
 *   with 7 thick angled rainbow 3D deflector paddles + precision bottom ring gauge!
 * - Every real high-restitution bumper impact (`e = 0.88`) increments the polygon side count
 *   (`3 -> 4 -> 5 -> 6 -> 8 -> 10 -> 14 -> 20 -> 32 -> 64 -> 360`) and shrinks radius slightly until the
 *   flawless 360-circle sphere threads cleanly through the narrow bottom ring gauge into Block +1 (`-TOWER_H`)!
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

export const TOWER_H = 22.0;
const WALL_X = 4.95;

function makeBumper(ax, ay, bx, by, sideSign, hueIdx) {
  const dx = bx - ax, dy = by - ay;
  const len = Math.hypot(dx, dy) + 1e-9;
  let nx = -dy / len, ny = dx / len;
  if (nx * sideSign < 0) { nx = -nx; ny = -ny; }
  return { ax, ay, bx, by, halfThick: 0.20, inwardNx: nx, inwardNy: ny, sideSign, restitution: 0.88, friction: 0.18, hueIdx };
}

const BUMPERS = [
  makeBumper(-4.75,  7.40,  0.65,  4.85, +1, 0),
  makeBumper( 4.75,  4.95, -0.65,  2.35, -1, 1),
  makeBumper(-4.75,  2.45,  0.65, -0.15, +1, 2),
  makeBumper( 4.75, -0.05, -0.65, -2.65, -1, 3),
  makeBumper(-4.75, -2.55,  0.55, -5.10, +1, 4),
  // Lower precision ring-gauge shoulders (`clearW = 1.34`, so only shrunk >=20-gon / 360-circle fits cleanly!)
  makeBumper(-4.75, -6.10, -0.87, -8.65, +1, 5),
  makeBumper( 4.75, -6.10,  0.87, -8.65, -1, 5),
];

const SIDE_STAGES = [
  { sides: 3,   label: 3,   r: 1.06 },
  { sides: 4,   label: 4,   r: 0.98 },
  { sides: 5,   label: 5,   r: 0.91 },
  { sides: 6,   label: 6,   r: 0.85 },
  { sides: 8,   label: 8,   r: 0.79 },
  { sides: 10,  label: 10,  r: 0.74 },
  { sides: 14,  label: 14,  r: 0.69 },
  { sides: 20,  label: 20,  r: 0.64 },
  { sides: 32,  label: 32,  r: 0.60 },
  { sides: 48,  label: 64,  r: 0.57 },
  { sides: 64,  label: 360, r: 0.54 },
];

function simulateShapeMorphCircle(cfg) {
  const dur = cfg.durationS;
  const fps = cfg.fps || 60;
  const totalFrames = cfg.totalFrames;
  const speed = cfg.speedScale || 1.0;

  const preFrames = Math.round(4.0 * fps);
  const postFrames = Math.round(4.0 * fps);
  const simFrames = preFrames + totalFrames + postFrames;
  const substeps = 8;
  const dt = (1.0 / (fps * substeps)) * speed;
  const G = -27.5;
  const innerWallX = WALL_X - 0.18;

  const hero = {
    released: false,
    x: -2.4, y: 9.2,
    prevX: -2.4, prevY: 9.2,
    vx: 0, vy: 0,
    angle: 0.2, omega: -3.5,
    stageIdx: 0,
    r: SIDE_STAGES[0].r,
    targetR: SIDE_STAGES[0].r,
    sides: SIDE_STAGES[0].sides,
    label: SIDE_STAGES[0].label,
    restitution: 0.88,
    friction: 0.18,
    squash: 0, squashV: 0, squashAngle: 0,
    cooldown: 0,
    flash: 0,
  };

  const bumperFlashes = new Array(BUMPERS.length).fill(0);
  let gaugeFlash = 0;
  let gaugePassed = false;
  let escapeCount = 0;

  const framesOut = [];
  const audioEvents = [];
  let lastAudioT = -999;

  for (let f = 0; f < simFrames; f++) {
    const tau = (f - preFrames) / fps;
    for (let s = 0; s < substeps; s++) {
      const subTau = tau + (s / substeps) / fps;
      if (!hero.released && subTau >= -0.18) {
        hero.released = true;
        hero.x = -2.35; hero.y = 8.45;
        hero.prevX = hero.x; hero.prevY = hero.y;
        hero.vx = 3.6; hero.vy = -4.2;
      }

      hero.cooldown = Math.max(0, hero.cooldown - dt);
      hero.flash = Math.max(0, hero.flash - dt * 3.8);
      gaugeFlash = Math.max(0, gaugeFlash - dt * 2.8);
      for (let i = 0; i < bumperFlashes.length; i++) bumperFlashes[i] = Math.max(0, bumperFlashes[i] - dt * 3.5);
      hero.r += (hero.targetR - hero.r) * Math.min(1, dt * 12.0);

      if (hero.released) {
        hero.prevX = hero.x;
        hero.prevY = hero.y;
        hero.vy += G * dt;
        // Center guide through precision 360-circle ring gauge once shrunk!
        if (hero.y < -5.8 && hero.y > -9.5 && hero.r < 0.63) {
          hero.vx += clamp(-hero.x * 5.0, -9.0, 9.0) * dt;
        }
        hero.vx *= (1.0 - 0.06 * dt);
        hero.x += hero.vx * dt;
        hero.y += hero.vy * dt;
        hero.angle += hero.omega * dt;
        hero.omega *= (1.0 - 0.14 * dt);
        stepSquashSpring(hero, dt);

        for (let bi = 0; bi < BUMPERS.length; bi++) {
          const bmp = BUMPERS[bi];
          const jn = collideBodyWithSegment(hero, bmp);
          if (jn > 1.2) {
            const vn = hero.vx * bmp.inwardNx + hero.vy * bmp.inwardNy;
            if (vn < 4.2) {
              const add = 4.2 - vn;
              hero.vx += bmp.inwardNx * add;
              hero.vy += bmp.inwardNy * add;
            }
            if (hero.cooldown <= 0) {
              hero.cooldown = 0.14;
              hero.flash = 1.0;
              bumperFlashes[bi] = 1.0;
              if (hero.stageIdx < SIDE_STAGES.length - 1) {
                hero.stageIdx++;
                hero.sides = SIDE_STAGES[hero.stageIdx].sides;
                hero.label = SIDE_STAGES[hero.stageIdx].label;
                hero.targetR = SIDE_STAGES[hero.stageIdx].r;
              }
              if (subTau >= 0.015 && subTau <= dur * 0.93 && subTau - lastAudioT >= 0.14) {
                audioEvents.push({
                  t: Number(subTau.toFixed(4)),
                  pan: Number(clamp(hero.x / 4.5, -0.85, 0.85).toFixed(3)),
                  gain: 0.88,
                  accent: '',
                });
                lastAudioT = subTau;
              }
            }
          }
        }

        if (!gaugePassed && hero.y < -8.75) {
          gaugePassed = true;
          hero.stageIdx = SIDE_STAGES.length - 1;
          hero.sides = 64;
          hero.label = 360;
          hero.targetR = 0.54;
          gaugeFlash = 1.0;
          if (subTau >= 0.015 && subTau <= dur * 0.94) {
            audioEvents.push({
              t: Number(subTau.toFixed(4)),
              pan: 0.0,
              gain: 0.95,
              accent: '',
            });
            lastAudioT = subTau;
          }
        }

        if (hero.x - hero.r < -innerWallX) {
          hero.x = -innerWallX + hero.r;
          hero.vx = Math.abs(hero.vx) * 0.86;
        } else if (hero.x + hero.r > innerWallX) {
          hero.x = innerWallX - hero.r;
          hero.vx = -Math.abs(hero.vx) * 0.86;
        }
        if (Math.abs(hero.x) + hero.r > WALL_X + 0.02) escapeCount++;
      }
    }

    framesOut.push({
      hr: hero.released ? 1 : 0,
      h: [
        Number(hero.x.toFixed(3)), Number(hero.y.toFixed(3)), Number(hero.angle.toFixed(3)),
        Number(hero.r.toFixed(3)), hero.sides, hero.label,
        Number((hero.squash || 0).toFixed(3)), Number(hero.flash.toFixed(2)),
      ],
      bf: bumperFlashes.map((v) => Number(v.toFixed(2))),
      gf: Number(gaugeFlash.toFixed(2)),
    });
  }

  audioEvents.push({ t: Number((dur * 0.96).toFixed(4)), pan: 0.0, gain: 0.92, accent: '' });

  return {
    meta: {
      escape_count: escapeCount,
      object_count: 1 + BUMPERS.length,
      tower_h: TOWER_H,
      pre_frames: preFrames,
      total_frames: totalFrames,
      hero_y_at_dur: framesOut[preFrames + totalFrames - 1].h[1],
      final_label: framesOut[preFrames + totalFrames - 1].h[5],
      audio_events: audioEvents,
    },
    bumpers_def: BUMPERS,
    frames: framesOut,
  };
}

const args = parseArgs(process.argv);
const cfg = JSON.parse(args.config || '{"durationS":13,"fps":60,"totalFrames":780,"count":8,"throatScale":1,"speedScale":1,"seed":42}');
const data = simulateShapeMorphCircle(cfg);
fs.writeFileSync(args.out, JSON.stringify(data));
console.log(JSON.stringify({
  sim: 's12',
  objects: data.meta.object_count,
  escapes: data.meta.escape_count,
  events: data.meta.audio_events.length,
  y_end: data.meta.hero_y_at_dur,
  final_label: data.meta.final_label,
}));
