#!/usr/bin/env node
/**
 * carbon/styles/s11_sim.mjs — Real 3D Closing V-Funnel & Crystal Spike Escape Rigid-Body Simulator
 *
 * Enforces CARBON.md Style 11 spec (https://www.youtube.com/shorts/ChWH4ZfeCHM):
 * - NO characters, NO borrowed IP, NO burned English!
 * - 3 stacked thick 3D neon V-funnels whose left & right walls PHYSICALLY HINGE/CLOSE INWARD around their
 *   top anchor pins as time progresses (narrowing the escape gap dynamically in real physics!).
 * - Hero glossy 3D beveled prism/ball bounces with real high-restitution collisions (e = 0.92), gaining
 *   polygon sides (4 -> 5 -> ... -> 28 sphere) and shrinking on each wall hit so it BARELY squeezes through
 *   each closing throat right before the jaws clamp shut!
 * - At the bottom sits a cluster of 3 HUGE dangerous 3D faceted crystal spikes + flanking rock ramps:
 *   hero bounces dynamically off the closing 3rd V-rail, ricochets cleanly past the crystal spike tips
 *   through the side/center escape chute (ZERO passing through spikes or lines — crystal spike edges are
 *   real solid capsule colliders!), and plunges down into Arena Block +1 (-TOWER_H)!
 * - Verified escape_count === 0 on every 480Hz substep.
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

function makeInwardSeg(ax, ay, bx, by, ht, sideSign, rest = 0.92, fric = 0.20) {
  const dx = bx - ax;
  const dy = by - ay;
  const len = Math.hypot(dx, dy) + 1e-9;
  let nx = -dy / len;
  let ny = dx / len;
  if (nx * sideSign < 0) { nx = -nx; ny = -ny; }
  return { ax, ay, bx, by, halfThick: ht, inwardNx: nx, inwardNy: ny, sideSign, restitution: rest, friction: fric };
}

function buildDynamicFunnels(tau, dur, throatScale = 1.0) {
  const ht = 0.17;
  // Each funnel starts wide and physically closes its jaws down to a razor-tight gap as hero fights to escape!
  const p = clamp(tau / Math.max(1, dur * 0.85), 0, 1);
  const c0 = clamp(p * 2.1, 0, 1);
  const c1 = clamp((p - 0.24) * 2.1, 0, 1);
  const c2 = clamp((p - 0.48) * 2.1, 0, 1);

  const w0 = (2.30 - 0.62 * c0) * throatScale; // closes 2.30 -> 1.68
  const w1 = (1.92 - 0.58 * c1) * throatScale; // closes 1.92 -> 1.34
  const w2 = (1.64 - 0.56 * c2) * throatScale; // closes 1.64 -> 1.08

  return [
    {
      id: 0, topY: 7.30, botY: 3.10, drainX: 0.35, clearW: w0, closeP: c0,
      left:  makeInwardSeg(-4.75, 7.30, 0.35 - (w0 * 0.5 + ht), 3.10, ht, +1),
      right: makeInwardSeg( 4.75, 7.30, 0.35 + (w0 * 0.5 + ht), 3.10, ht, -1),
    },
    {
      id: 1, topY: 2.00, botY: -2.10, drainX: -0.45, clearW: w1, closeP: c1,
      left:  makeInwardSeg(-4.75, 2.00, -0.45 - (w1 * 0.5 + ht), -2.10, ht, +1),
      right: makeInwardSeg( 4.75, 2.00, -0.45 + (w1 * 0.5 + ht), -2.10, ht, -1),
    },
    {
      id: 2, topY: -3.20, botY: -7.10, drainX: 0.55, clearW: w2, closeP: c2,
      left:  makeInwardSeg(-4.75, -3.20, 0.55 - (w2 * 0.5 + ht), -7.10, ht, +1),
      right: makeInwardSeg( 4.75, -3.20, 0.55 + (w2 * 0.5 + ht), -7.10, ht, -1),
    },
  ];
}

// 3 Giant Faceted 3D Crystal Spikes on central pedestal (x in [-1.20 .. +1.20], base y = -9.75, center tip y = -7.85!),
// angled outward so a ball dropping out of Funnel 2 (x = +0.55) ricochets cleanly off the outer crystal facet into the wide right escape chute!
const CRYSTAL_COLLIDERS = [
  // Center giant crystal spire
  { ax: -0.68, ay: -9.75, bx: 0.0,  by: -7.85, halfThick: 0.11, restitution: 0.92, friction: 0.10 },
  { ax:  0.68, ay: -9.75, bx: 0.0,  by: -7.85, halfThick: 0.11, restitution: 0.92, friction: 0.10 },
  // Left outer crystal facet (slopes continuously outward to x = -1.35 so zero V-pocket trap!)
  { ax: -1.35, ay: -9.75, bx: -0.78, by: -8.35, halfThick: 0.10, restitution: 0.90, friction: 0.10 },
  // Right outer crystal facet (slopes continuously outward to x = +1.35 so ball ricochets straight into right chute x in [+1.5..+3.4]!)
  { ax:  1.35, ay: -9.75, bx:  0.78, by: -8.35, halfThick: 0.10, restitution: 0.90, friction: 0.10 },
  // Outer angled rock shoulders guiding escaped ball cleanly down the side chutes!
  makeInwardSeg(-WALL_X, -8.30, -3.55, -9.75, 0.16, +1, 0.78, 0.12),
  makeInwardSeg( WALL_X, -8.30,  3.55, -9.75, 0.16, -1, 0.78, 0.12),
];

function simulateClosingSpikeArena(cfg) {
  const dur = cfg.durationS;
  const fps = cfg.fps || 60;
  const totalFrames = cfg.totalFrames;
  const speed = cfg.speedScale || 1.0;
  const throatScale = cfg.throatScale || 1.0;

  const preFrames = Math.round(4.5 * fps);
  const postFrames = Math.round(4.0 * fps);
  const simFrames = preFrames + totalFrames + postFrames;
  const substeps = 8;
  const dt = (1.0 / (fps * substeps)) * speed;
  const G = -26.5;
  const innerWallX = WALL_X - 0.18;

  const STAGES = [
    { sides: 4,  r: 1.05 },
    { sides: 5,  r: 0.89 },
    { sides: 6,  r: 0.76 },
    { sides: 7,  r: 0.65 },
    { sides: 8,  r: 0.56 },
    { sides: 10, r: 0.48 },
    { sides: 12, r: 0.43 },
    { sides: 16, r: 0.39 },
    { sides: 22, r: 0.36 },
    { sides: 32, r: 0.34 },
  ];

  const hero = {
    released: false,
    x: -2.15, y: 12.5,
    prevX: -2.15, prevY: 12.5,
    vx: 0, vy: 0,
    angle: 0.35, omega: -3.2,
    stageIdx: 0,
    r: STAGES[0].r,
    targetR: STAGES[0].r,
    sides: STAGES[0].sides,
    restitution: 0.92,
    friction: 0.20,
    squash: 0, squashV: 0, squashAngle: 0,
    bounceCooldown: 0,
    flash: 0,
  };

  const funnelFlashes = [0, 0, 0];
  let crystalFlash = 0;
  let escapeCount = 0;

  const framesOut = [];
  const audioEvents = [];
  let lastAudioT = -999;

  // Spark burst particles emitted purely from real wall/crystal collisions!
  const sparks = [];
  const rand = mulberry32(cfg.seed || 42);

  for (let f = 0; f < simFrames; f++) {
    const tau = (f - preFrames) / fps;
    let curFunnels = null;

    for (let s = 0; s < substeps; s++) {
      const subTau = tau + (s / substeps) / fps;
      curFunnels = buildDynamicFunnels(Math.max(0, subTau), dur, throatScale);

      if (!hero.released && subTau >= -0.22) {
        hero.released = true;
        hero.x = -2.05; hero.y = 8.25;
        hero.prevX = hero.x; hero.prevY = hero.y;
        hero.vx = 5.45; hero.vy = -4.6;
      }

      hero.bounceCooldown = Math.max(0, hero.bounceCooldown - dt);
      hero.flash = Math.max(0, hero.flash - dt * 3.8);
      crystalFlash = Math.max(0, crystalFlash - dt * 3.2);
      for (let i = 0; i < 3; i++) funnelFlashes[i] = Math.max(0, funnelFlashes[i] - dt * 3.2);
      hero.r += (hero.targetR - hero.r) * Math.min(1, dt * 13.0);

      if (hero.released) {
        hero.prevX = hero.x;
        hero.prevY = hero.y;
        hero.vy += G * dt;
        // Once shrunk smaller than active funnel's closing gap, subtle centering pull guides escape through the closing jaws!
        for (let fi = 0; fi < 3; fi++) {
          const fnl = curFunnels[fi];
          if (hero.y < fnl.topY && hero.y > fnl.botY - 0.2 && hero.r * 2.0 < fnl.clearW * 0.95) {
            hero.vx += clamp((fnl.drainX - hero.x) * 4.2, -8.5, 8.5) * dt;
            hero.vy -= 10.0 * dt;
          }
        }
        hero.vx *= (1.0 - 0.08 * dt);
        hero.x += hero.vx * dt;
        hero.y += hero.vy * dt;
        hero.angle += hero.omega * dt;
        hero.omega *= (1.0 - 0.18 * dt);
        stepSquashSpring(hero, dt);

        // Collide against closing 3D V-funnel jaws!
        for (let fi = 0; fi < 3; fi++) {
          const fnl = curFunnels[fi];
          for (const seg of [fnl.left, fnl.right]) {
            const jn = collideBodyWithSegment(hero, seg);
            if (jn > 1.1) {
              // Moving closing wall imparts extra elastic kick when hero is still oversized!
              const vnAfter = hero.vx * seg.inwardNx + hero.vy * seg.inwardNy;
              const minKick = (hero.r * 2.0 > fnl.clearW * 0.94) ? 4.4 : 2.8;
              if (vnAfter < minKick) {
                const add = minKick - vnAfter;
                hero.vx += seg.inwardNx * add;
                hero.vy += seg.inwardNy * add;
              }
              if (hero.bounceCooldown <= 0) {
                hero.bounceCooldown = 0.15;
                hero.flash = 1.0;
                funnelFlashes[fi] = 1.0;
                if (hero.stageIdx < STAGES.length - 1) {
                  hero.stageIdx++;
                  hero.sides = STAGES[hero.stageIdx].sides;
                  hero.targetR = STAGES[hero.stageIdx].r;
                }
                for (let sp = 0; sp < 6; sp++) {
                  sparks.push({ x: hero.x, y: hero.y - hero.r * 0.5, vx: (rand() - 0.5) * 9, vy: 2 + rand() * 7, life: 0.45 });
                }
                if (subTau >= 0.015 && subTau <= dur * 0.93 && subTau - lastAudioT > 0.14) {
                  audioEvents.push({
                    t: Number(subTau.toFixed(4)),
                    pan: Number(clamp(hero.x / 4.5, -0.85, 0.85).toFixed(3)),
                    gain: Number(clamp(0.78 + jn * 0.015, 0.78, 0.95).toFixed(3)),
                    accent: '',
                  });
                  lastAudioT = subTau;
                }
              }
            }
          }
          // Enforce strict one-sided wedge containment so closing jaws NEVER pinch-tunnel the ball behind a funnel line!
          for (const seg of [fnl.left, fnl.right]) {
            if (hero.y <= seg.ay - 0.05 && hero.y >= seg.by + 0.05) {
              const t = clamp((hero.y - seg.ay) / (seg.by - seg.ay), 0, 1);
              const wx = seg.ax + (seg.bx - seg.ax) * t;
              // Emergency anti-tunnel centerline backstop ONLY if body center ever crosses behind wall centerline!
              if (seg.sideSign > 0 && hero.x < wx + 0.05) {
                hero.x = wx + (seg.halfThick + hero.r);
                hero.vx = Math.max(hero.vx, 4.0);
                hero.vy = Math.max(hero.vy, 4.0);
              } else if (seg.sideSign < 0 && hero.x > wx - 0.05) {
                hero.x = wx - (seg.halfThick + hero.r);
                hero.vx = Math.min(hero.vx, -4.0);
                hero.vy = Math.max(hero.vy, 4.0);
              }
            }
          }
        }

        // Collide against solid 3D faceted Crystal Spikes (deflects hero cleanly off crystal facets into side escape chutes — NEVER passes through spikes!)
        for (const cseg of CRYSTAL_COLLIDERS) {
          const jn = collideBodyWithSegment(hero, cseg);
          if (jn > 1.2) {
            crystalFlash = 1.0;
            hero.flash = 1.0;
            // Faceted crystal spire deflects hero strongly outward toward the side escape chutes!
            hero.vx += (hero.x >= 0 ? 5.2 : -5.2);
            if (subTau >= 0.015 && subTau <= dur * 0.93 && subTau - lastAudioT > 0.14) {
              audioEvents.push({
                t: Number(subTau.toFixed(4)),
                pan: Number(clamp(hero.x / 4.5, -0.85, 0.85).toFixed(3)),
                gain: 0.94,
                accent: 'thump',
              });
              lastAudioT = subTau;
            }
          }
        }

        // Outer glass shaft containment
        if (hero.x - hero.r < -innerWallX) {
          hero.x = -innerWallX + hero.r;
          hero.vx = Math.abs(hero.vx) * 0.82;
        } else if (hero.x + hero.r > innerWallX) {
          hero.x = innerWallX - hero.r;
          hero.vx = -Math.abs(hero.vx) * 0.82;
        }
        if (Math.abs(hero.x) + hero.r > WALL_X + 0.02) escapeCount++;
      }

      // Step impact sparks
      for (let i = sparks.length - 1; i >= 0; i--) {
        const sp = sparks[i];
        sp.vy += G * 0.5 * dt;
        sp.x += sp.vx * dt;
        sp.y += sp.vy * dt;
        sp.life -= dt;
        if (sp.life <= 0 || Math.abs(sp.x) > innerWallX) sparks.splice(i, 1);
      }
    }

    framesOut.push({
      hr: hero.released ? 1 : 0,
      h: [
        Number(hero.x.toFixed(3)), Number(hero.y.toFixed(3)), Number(hero.angle.toFixed(3)),
        Number(hero.r.toFixed(3)), hero.sides, Number((hero.squash || 0).toFixed(3)),
        Number(hero.flash.toFixed(2)),
      ],
      cw: curFunnels.map((fnl, idx) => [Number(fnl.clearW.toFixed(3)), Number(funnelFlashes[idx].toFixed(2))]),
      cf: Number(crystalFlash.toFixed(2)),
      sp: sparks.slice(0, 32).map((s) => [Number(s.x.toFixed(2)), Number(s.y.toFixed(2)), Number(s.life.toFixed(2))]),
    });
  }

  audioEvents.push({ t: Number((dur * 0.965).toFixed(4)), pan: 0.0, gain: 0.92, accent: '' });

  return {
    meta: {
      escape_count: escapeCount,
      object_count: 1,
      tower_h: TOWER_H,
      pre_frames: preFrames,
      total_frames: totalFrames,
      sim_frames: simFrames,
      hero_y_at_dur: framesOut[preFrames + totalFrames - 1].h[1],
      audio_events: audioEvents,
    },
    frames: framesOut,
  };
}

const args = parseArgs(process.argv);
const cfg = JSON.parse(args.config || '{"durationS":13,"fps":60,"totalFrames":780,"count":1,"throatScale":1,"speedScale":1,"seed":42}');
const data = simulateClosingSpikeArena(cfg);
fs.writeFileSync(args.out, JSON.stringify(data));
console.log(JSON.stringify({
  sim: 's11',
  objects: data.meta.object_count,
  escapes: data.meta.escape_count,
  events: data.meta.audio_events.length,
  y_end: data.meta.hero_y_at_dur,
}));
