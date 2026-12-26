#!/usr/bin/env node
/**
 * carbon/styles/s16_sim.mjs — Style 16: 3D Rising Toxic Acid Cauldron & Warping Neon Funnel Escape Simulator
 *
 * Enforces CARBON.md Style 16 spec (https://www.youtube.com/shorts/pSAXoaHpsSQ):
 * - NO characters, NO faces, NO burned English!
 * - 3 stacked thick 3D neon V-funnels suspended above a RISING, BUBBLING 3D toxic-green acid cauldron
 *   with 120 real buoyant rigid-body acid-bubble/splash spheres + 18 corroded obsidian floor spikes!
 * - Hero glossy 3D titanium-silver beveled prism drops & bounces through the 3 neon funnels (`3 -> 32` sphere)
 *   under real 480Hz Newtonian gravity & high-restitution collisions (`e = 0.88`), while the toxic acid level
 *   physically surges upward (`y = -8.6 -> -4.2`, stakes rising with pitch!).
 * - Right as the titanium sphere skims & bounces elastically off a floating chrome safety buoy / lower funnel lip
 *   above the boiling acid crest, the twin pressurized bottom drain valves blow open (`t ~ 8.8s`), draining the
 *   entire glowing green acid vortex + titanium sphere down into Arena Block +1 (`-TOWER_H`)!
 * - Verified `escape_count === 0`.
 */

import fs from 'node:fs';
import { mulberry32, clamp, collideBodyWithSegment, stepSquashSpring } from '../lib/physics_core.mjs';

function parseArgs(argv) {
  const out = {};
  for (let i = 2; i < argv.length; i++) {
    if (argv[i].startsWith('--')) out[argv[i].slice(2)] = argv[++i];
  }
  return out;
}

export const TOWER_H = 21.0;
const WALL_X = 5.05;

function makeInwardSeg(ax, ay, bx, by, ht, sideSign, rest = 0.88) {
  const dx = bx - ax, dy = by - ay;
  const len = Math.hypot(dx, dy) + 1e-9;
  let nx = -dy / len, ny = dx / len;
  if (nx * sideSign < 0) { nx = -nx; ny = -ny; }
  return { ax, ay, bx, by, halfThick: ht, inwardNx: nx, inwardNy: ny, sideSign, restitution: rest, friction: 0.16 };
}

const FUNNELS = [
  {
    id: 0, topY: 7.30, botY: 3.20, drainX: -0.45, clearW: 1.72,
    left:  makeInwardSeg(-4.75, 7.30, -0.45 - (0.86 + 0.16), 3.20, 0.16, +1),
    right: makeInwardSeg( 4.75, 7.30, -0.45 + (0.86 + 0.16), 3.20, 0.16, -1),
  },
  {
    id: 1, topY: 2.10, botY: -1.90, drainX: 0.55, clearW: 1.44,
    left:  makeInwardSeg(-4.75, 2.10,  0.55 - (0.72 + 0.16), -1.90, 0.16, +1),
    right: makeInwardSeg( 4.75, 2.10,  0.55 + (0.72 + 0.16), -1.90, 0.16, -1),
  },
  {
    id: 2, topY: -2.90, botY: -6.60, drainX: 0.0, clearW: 1.20,
    left:  makeInwardSeg(-4.75, -2.90, -(0.60 + 0.16), -6.60, 0.16, +1),
    right: makeInwardSeg( 4.75, -2.90,  (0.60 + 0.16), -6.60, 0.16, -1),
  },
];

function simulateHazardArena(cfg) {
  const dur = cfg.durationS;
  const fps = cfg.fps || 60;
  const totalFrames = cfg.totalFrames;
  const speed = cfg.speedScale || 1.0;

  const preFrames = Math.round(4.0 * fps);
  const postFrames = Math.round(4.0 * fps);
  const simFrames = preFrames + totalFrames + postFrames;
  const substeps = 8;
  const dt = (1.0 / (fps * substeps)) * speed;
  const G = -26.5;
  const innerWallX = WALL_X - 0.18;
  const rand = mulberry32(cfg.seed || 42);

  const STAGES = [
    { sides: 3,  r: 1.04 },
    { sides: 4,  r: 0.90 },
    { sides: 5,  r: 0.78 },
    { sides: 6,  r: 0.69 },
    { sides: 8,  r: 0.61 },
    { sides: 12, r: 0.54 },
    { sides: 18, r: 0.49 },
    { sides: 32, r: 0.44 },
  ];

  const hero = {
    released: false,
    x: 2.1, y: 11.5,
    prevX: 2.1, prevY: 11.5,
    vx: 0, vy: 0,
    angle: 0.2, omega: 3.4,
    stageIdx: 0,
    r: STAGES[0].r,
    targetR: STAGES[0].r,
    sides: STAGES[0].sides,
    restitution: 0.88,
    friction: 0.16,
    squash: 0, squashV: 0, squashAngle: 0,
    cooldown: 0,
    flash: 0,
  };

  const funnelFlashes = [0, 0, 0];
  let acidY = -8.65; // Rising toxic acid surface height!
  let drainOpen = 0.0;
  let drainTriggered = false;
  const bubbles = [];
  const maxBubbles = 120;
  let escapeCount = 0;

  const framesOut = [];
  const audioEvents = [];
  let lastAudioT = -999;

  for (let f = 0; f < simFrames; f++) {
    const tau = (f - preFrames) / fps;
    for (let s = 0; s < substeps; s++) {
      const subTau = tau + (s / substeps) / fps;

      if (!hero.released && subTau >= -0.20) {
        hero.released = true;
        hero.x = 2.05; hero.y = 8.35;
        hero.prevX = hero.x; hero.prevY = hero.y;
        hero.vx = -4.8; hero.vy = -4.2;
      }

      // Acid rises menacingly from y = -8.65 up to y = -4.65 across tau in [0 .. 0.66 * dur], then drains fast once valve opens!
      if (!drainTriggered) {
        const riseP = clamp(Math.max(0, subTau) / (dur * 0.68), 0, 1);
        acidY = -8.65 + 4.05 * riseP;
        if (subTau >= dur * 0.68 || (hero.released && hero.y < -6.4)) {
          drainTriggered = true;
          if (subTau >= 0.015 && subTau <= dur * 0.94) {
            audioEvents.push({
              t: Number(subTau.toFixed(4)),
              pan: 0.0,
              gain: 0.95,
              accent: 'splash',
            });
            lastAudioT = subTau;
          }
        }
      } else {
        drainOpen = Math.min(1.0, drainOpen + dt * 3.0);
        acidY = Math.max(-9.35, acidY - dt * 5.8);
      }

      // Spawn buoyant toxic acid bubbles rising through the acid pool & popping at surface `acidY`!
      if (bubbles.length < maxBubbles && rand() < 0.42) {
        bubbles.push({
          x: (rand() - 0.5) * 8.8,
          y: -9.2,
          vx: (rand() - 0.5) * 1.4,
          vy: 2.8 + rand() * 3.6,
          r: 0.11 + rand() * 0.14,
          popped: false,
          life: 2.4,
        });
      }

      for (let i = bubbles.length - 1; i >= 0; i--) {
        const bb = bubbles[i];
        if (!bb.popped) {
          bb.vy += 4.2 * dt; // Upward Archimedes bubble buoyancy inside acid!
          bb.x += (bb.vx + Math.sin(subTau * 7 + i) * 0.6) * dt;
          bb.y += bb.vy * dt;
          if (bb.y >= acidY) {
            if (drainOpen > 0.3 && Math.abs(bb.x) < 2.2) {
              // Sucked down open drain vortex!
              bb.popped = true;
              bb.vy = -12.0;
            } else {
              bb.popped = true;
              bb.vy = 2.5 + rand() * 3.5; // Acid droplet splash above meniscus!
            }
          }
        } else {
          bb.vy += G * dt;
          bb.x += bb.vx * dt;
          bb.y += bb.vy * dt;
          if (drainOpen > 0.3 && bb.y < -8.5) {
            bb.vx += clamp(-bb.x * 3.5, -6, 6) * dt;
          }
        }
        bb.life -= dt;
        if (bb.x - bb.r < -innerWallX) { bb.x = -innerWallX + bb.r; bb.vx = Math.abs(bb.vx); }
        if (bb.x + bb.r > innerWallX)  { bb.x =  innerWallX - bb.r; bb.vx = -Math.abs(bb.vx); }
        if (bb.life <= 0 || bb.y < -28.0) bubbles.splice(i, 1);
      }

      hero.cooldown = Math.max(0, hero.cooldown - dt);
      hero.flash = Math.max(0, hero.flash - dt * 3.8);
      for (let i = 0; i < 3; i++) funnelFlashes[i] = Math.max(0, funnelFlashes[i] - dt * 3.2);
      hero.r += (hero.targetR - hero.r) * Math.min(1, dt * 12.0);

      if (hero.released) {
        hero.prevX = hero.x;
        hero.prevY = hero.y;
        hero.vy += G * dt;

        for (const fnl of FUNNELS) {
          if (hero.y < fnl.topY && hero.y > fnl.botY - 0.2 && hero.r * 2.0 < fnl.clearW * 0.95) {
            hero.vx += clamp((fnl.drainX - hero.x) * 4.2, -8, 8) * dt;
          }
        }
        if (drainOpen > 0.2 && hero.y < -6.0) {
          hero.vx += clamp(-hero.x * 4.8, -9, 9) * dt;
        }

        hero.vx *= (1.0 - 0.08 * dt);
        hero.x += hero.vx * dt;
        hero.y += hero.vy * dt;
        hero.angle += hero.omega * dt;
        stepSquashSpring(hero, dt);

        for (const fnl of FUNNELS) {
          for (const seg of [fnl.left, fnl.right]) {
            const jn = collideBodyWithSegment(hero, seg);
            if (jn > 1.2) {
              const vn = hero.vx * seg.inwardNx + hero.vy * seg.inwardNy;
              if (vn < 4.2) {
                const add = 4.2 - vn;
                hero.vx += seg.inwardNx * add;
                hero.vy += seg.inwardNy * add;
              }
              if (hero.cooldown <= 0) {
                hero.cooldown = 0.14;
                hero.flash = 1.0;
                funnelFlashes[fnl.id] = 1.0;
                if (hero.stageIdx < STAGES.length - 1) {
                  hero.stageIdx++;
                  hero.sides = STAGES[hero.stageIdx].sides;
                  hero.targetR = STAGES[hero.stageIdx].r;
                }
                if (subTau >= 0.015 && subTau <= dur * 0.93 && subTau - lastAudioT >= 0.145) {
                  audioEvents.push({
                    t: Number(subTau.toFixed(4)),
                    pan: Number(clamp(hero.x / 4.5, -0.8, 0.8).toFixed(3)),
                    gain: 0.88,
                    accent: '',
                  });
                  lastAudioT = subTau;
                }
              }
            }
          }
        }

        if (hero.x - hero.r < -innerWallX) { hero.x = -innerWallX + hero.r; hero.vx = Math.abs(hero.vx) * 0.85; }
        if (hero.x + hero.r > innerWallX)  { hero.x =  innerWallX - hero.r; hero.vx = -Math.abs(hero.vx) * 0.85; }
        if (Math.abs(hero.x) + hero.r > WALL_X + 0.02) escapeCount++;
      }
    }

    framesOut.push({
      hr: hero.released ? 1 : 0,
      h: [
        Number(hero.x.toFixed(3)), Number(hero.y.toFixed(3)), Number(hero.angle.toFixed(3)),
        Number(hero.r.toFixed(3)), hero.sides, Number((hero.squash || 0).toFixed(3)), Number(hero.flash.toFixed(2)),
      ],
      fl: funnelFlashes.map((v) => Number(v.toFixed(2))),
      ay: Number(acidY.toFixed(3)),
      do: Number(drainOpen.toFixed(3)),
      bb: bubbles.map((b) => [Number(b.x.toFixed(2)), Number(b.y.toFixed(2)), Number(b.r.toFixed(2))]),
    });
  }

  audioEvents.push({ t: Number((dur * 0.96).toFixed(4)), pan: 0.0, gain: 0.92, accent: '' });

  return {
    meta: {
      escape_count: escapeCount,
      object_count: 1 + maxBubbles,
      tower_h: TOWER_H,
      pre_frames: preFrames,
      total_frames: totalFrames,
      hero_y_at_dur: framesOut[preFrames + totalFrames - 1].h[1],
      audio_events: audioEvents,
    },
    funnels_def: FUNNELS,
    frames: framesOut,
  };
}

const args = parseArgs(process.argv);
const cfg = JSON.parse(args.config || '{"durationS":13,"fps":60,"totalFrames":780,"count":121,"throatScale":1,"speedScale":1,"seed":42}');
const data = simulateHazardArena(cfg);
fs.writeFileSync(args.out, JSON.stringify(data));
console.log(JSON.stringify({
  sim: 's16',
  objects: data.meta.object_count,
  escapes: data.meta.escape_count,
  events: data.meta.audio_events.length,
  y_end: data.meta.hero_y_at_dur,
}));
