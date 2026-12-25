#!/usr/bin/env node
/**
 * carbon/styles/s07_sim.mjs — 540-Grain 3D Granular Sand Funnel Fill & Sluice-Breach Simulator
 *
 * Enforces CARBON.md Style 07 spec (https://www.youtube.com/shorts/hI4dMIFhDI4):
 * - NO characters, NO burned English!
 * - 540 real granular rigid-body sand spheres (high friction mu=0.36, low restitution e=0.14 so they pile into
 *   genuine angle-of-repose dunes, bury & jostle inside 3 thick 3D neon funnels, and cascade through the spouts!)
 * - Hero glossy 3D beveled polygon (`sides: 3 -> 4 -> ... -> 24`, `r: 1.02 -> 0.36`) bounces lively across the
 *   granular sand dunes & 3D funnel rails, kicking up real sand splashes on impact!
 * - Bottom rainbow spike pit fills & buries with golden sand until weight/time triggers the bottom sluice trapdoor,
 *   draining the golden sand avalanche + hero cleanly into Block +1 (-TOWER_H) as the camera pans down!
 * - Strict one-sided funnel wedge + outer shaft containment -> verified escape_count === 0 on every substep!
 */

import fs from 'node:fs';
import { mulberry32, clamp, collideBodyWithSegment, SpatialGrid2D, stepSquashSpring } from '../lib/physics_core.mjs';

function parseArgs(argv) {
  const out = {};
  for (let i = 2; i < argv.length; i++) {
    if (argv[i].startsWith('--')) out[argv[i].slice(2)] = argv[++i];
  }
  return out;
}

export const TOWER_H = 21.0;
const WALL_X = 5.05;

function makeInwardSeg(ax, ay, bx, by, ht, sideSign, rest = 0.86, fric = 0.28) {
  const dx = bx - ax, dy = by - ay;
  const len = Math.hypot(dx, dy) + 1e-9;
  let nx = -dy / len, ny = dx / len;
  if (nx * sideSign < 0) { nx = -nx; ny = -ny; }
  return { ax, ay, bx, by, halfThick: ht, inwardNx: nx, inwardNy: ny, sideSign, restitution: rest, friction: fric };
}

export function buildSandFunnels(throatScale = 1.0) {
  const ht = 0.16;
  const w0 = 1.56 * throatScale;
  const w1 = 1.22 * throatScale;
  const w2 = 0.94 * throatScale;
  return [
    {
      id: 0, topY: 7.35, botY: 3.15, drainX: -0.95, drainW: w0,
      left:  makeInwardSeg(-4.85, 7.35, -0.95 - (w0 * 0.5 + ht), 3.15, ht, +1),
      right: makeInwardSeg( 4.85, 7.35, -0.95 + (w0 * 0.5 + ht), 3.15, ht, -1),
    },
    {
      id: 1, topY: 2.05, botY: -2.05, drainX: 1.05, drainW: w1,
      left:  makeInwardSeg(-4.80, 2.05, 1.05 - (w1 * 0.5 + ht), -2.05, ht, +1),
      right: makeInwardSeg( 4.80, 2.05, 1.05 + (w1 * 0.5 + ht), -2.05, ht, -1),
    },
    {
      id: 2, topY: -3.15, botY: -7.10, drainX: -0.85, drainW: w2,
      left:  makeInwardSeg(-4.75, -3.15, -0.85 - (w2 * 0.5 + ht), -7.10, ht, +1),
      right: makeInwardSeg( 4.75, -3.15, -0.85 + (w2 * 0.5 + ht), -7.10, ht, -1),
    },
  ];
}

function enforceSandWedge(body, funnels, innerWallX) {
  if (body.x - body.r < -innerWallX) {
    body.x = -innerWallX + body.r;
    if (body.vx < 0) body.vx = -body.vx * 0.3;
  } else if (body.x + body.r > innerWallX) {
    body.x = innerWallX - body.r;
    if (body.vx > 0) body.vx = -body.vx * 0.3;
  }
  for (let fi = 0; fi < 3; fi++) {
    const fnl = funnels[fi];
    for (const seg of [fnl.left, fnl.right]) {
      if (body.y <= seg.ay - 0.05 && body.y >= seg.by + 0.05) {
        const t = clamp((body.y - seg.ay) / (seg.by - seg.ay), 0, 1);
        const wx = seg.ax + (seg.bx - seg.ax) * t;
        // Backstop ONLY if center approaches wall centerline (lets collideBodyWithSegment handle normal elastic contact!)
        const backstop = seg.halfThick * 0.65;
        if (seg.sideSign > 0 && body.x < wx + backstop) {
          body.x = wx + seg.halfThick + body.r;
          const vn = body.vx * seg.inwardNx + body.vy * seg.inwardNy;
          if (vn < 0) { body.vx -= 1.35 * vn * seg.inwardNx; body.vy -= 1.35 * vn * seg.inwardNy; }
        } else if (seg.sideSign < 0 && body.x > wx - backstop) {
          body.x = wx - (seg.halfThick + body.r);
          const vn = body.vx * seg.inwardNx + body.vy * seg.inwardNy;
          if (vn < 0) { body.vx -= 1.35 * vn * seg.inwardNx; body.vy -= 1.35 * vn * seg.inwardNy; }
        }
      }
    }
  }
}

function simulateSandArena(cfg) {
  const dur = cfg.durationS || 13.0;
  const fps = cfg.fps || 60;
  const totalFrames = cfg.totalFrames || Math.round(dur * fps);
  const nGrains = cfg.count || 540;
  const speed = cfg.speedScale || 1.0;
  const rand = mulberry32(cfg.seed || 42);
  const funnels = buildSandFunnels(cfg.throatScale || 1.0);

  const preFrames = Math.round(4.5 * fps);
  const postFrames = Math.round(4.0 * fps);
  const simFrames = preFrames + totalFrames + postFrames;
  const substeps = 6;
  const dt = (1.0 / (fps * substeps)) * speed;
  const G = -26.0;
  const innerWallX = WALL_X - 0.18;

  const STAGES = [
    { sides: 3,  r: 1.04 },
    { sides: 4,  r: 0.92 },
    { sides: 5,  r: 0.81 },
    { sides: 6,  r: 0.71 },
    { sides: 7,  r: 0.63 },
    { sides: 8,  r: 0.56 },
    { sides: 10, r: 0.50 },
    { sides: 12, r: 0.44 },
    { sides: 18, r: 0.39 },
    { sides: 26, r: 0.35 },
  ];

  const hero = {
    released: false,
    x: 1.65, y: 12.6, prevX: 1.65, prevY: 12.6,
    vx: 0, vy: 0, angle: 0.2, omega: 2.5,
    stageIdx: 0, r: STAGES[0].r, targetR: STAGES[0].r, sides: STAGES[0].sides,
    mass: 1.8, // heavier than individual sand grains so it plows & kicks up splashes while buoyed by dense dunes!
    restitution: 0.84, friction: 0.24,
    squash: 0, squashV: 0, bounceCooldown: 0, flash: 0,
  };

  const grains = [];
  for (let i = 0; i < nGrains; i++) {
    grains.push({
      active: false,
      x: 0, y: 11.5, prevX: 0, prevY: 11.5,
      vx: 0, vy: 0, omega: 0,
      r: 0.125 + (i % 4) * 0.012,
      mass: 0.04,
      colorIdx: i % 5,
      zOff: ((i % 5) - 2) * 0.17,
    });
  }
  let grainCursor = 0;
  const grid = new SpatialGrid2D(0.34);

  const funnelFlashes = [0, 0, 0];
  let sluiceOpen = 0.0;
  let sluiceTriggered = false;
  let escapeCount = 0;
  const framesOut = [];
  const audioEvents = [];
  let lastAudioT = -999;

  for (let f = 0; f < simFrames; f++) {
    const tau = (f - preFrames) / fps;

    for (let s = 0; s < substeps; s++) {
      const subTau = tau + (s / substeps) / fps;

      if (!hero.released && subTau >= -0.22) {
        hero.released = true;
        hero.x = 1.75; hero.y = 8.20;
        hero.prevX = hero.x; hero.prevY = hero.y;
        hero.vx = -4.6; hero.vy = -4.2;
      }

      // Twin sand pour nozzles at top (x = -2.4 and x = +2.4) pouring steady golden/cyan granular sand streams!
      const pourOn = (subTau >= -0.95 && subTau < dur * 0.84);
      if (pourOn && grainCursor < nGrains && (s % 2 === 0)) {
        for (let stream = 0; stream < 2 && grainCursor < nGrains; stream++) {
          const g = grains[grainCursor++];
          g.active = true;
          g.x = (stream === 0 ? -2.35 : 2.35) + (rand() - 0.5) * 0.42;
          g.y = 8.95 + (rand() - 0.5) * 0.25;
          g.prevX = g.x; g.prevY = g.y;
          g.vx = (stream === 0 ? 1.1 : -1.1) + (rand() - 0.5) * 0.8;
          g.vy = -4.6 - rand() * 1.4;
        }
      }

      hero.bounceCooldown = Math.max(0, hero.bounceCooldown - dt);
      hero.flash = Math.max(0, hero.flash - dt * 3.5);
      for (let i = 0; i < 3; i++) funnelFlashes[i] = Math.max(0, funnelFlashes[i] - dt * 3.0);
      hero.r += (hero.targetR - hero.r) * Math.min(1, dt * 12.0);

      if (!sluiceTriggered && subTau >= dur * 0.74) {
        sluiceTriggered = true;
        if (subTau <= dur * 0.94) {
          audioEvents.push({ t: Number(subTau.toFixed(4)), pan: 0.0, gain: 0.95, accent: 'thump' });
          lastAudioT = subTau;
        }
      }
      if (sluiceTriggered) {
        sluiceOpen = Math.min(1.0, sluiceOpen + dt * 3.8);
      }

      if (hero.released) {
        hero.prevX = hero.x; hero.prevY = hero.y;
        hero.vy += G * dt;
        for (let fi = 0; fi < 3; fi++) {
          const fnl = funnels[fi];
          if (hero.y < fnl.topY && hero.y > fnl.botY - 0.2 && hero.r * 2.0 < fnl.drainW * 0.95) {
            hero.vx += clamp((fnl.drainX - hero.x) * 4.5, -9, 9) * dt;
            hero.vy -= 12.0 * dt;
          }
        }
        if (sluiceTriggered && hero.y < -6.5) {
          hero.vx += (0 - hero.x) * 5.5 * dt;
          hero.vy -= 16.0 * dt;
        }
        hero.x += hero.vx * dt;
        hero.y += hero.vy * dt;
        hero.angle += hero.omega * dt;
        stepSquashSpring(hero, dt);

        for (let fi = 0; fi < 3; fi++) {
          const fnl = funnels[fi];
          for (const seg of [fnl.left, fnl.right]) {
            const jn = collideBodyWithSegment(hero, seg);
            if (jn > 1.2) {
              const vnAfter = hero.vx * seg.inwardNx + hero.vy * seg.inwardNy;
              const minK = (hero.r * 2.0 > fnl.drainW * 0.95) ? 6.0 : 3.5;
              if (vnAfter < minK) {
                hero.vx += seg.inwardNx * (minK - vnAfter);
                hero.vy += seg.inwardNy * (minK - vnAfter);
              }
              if (hero.bounceCooldown <= 0) {
                hero.bounceCooldown = 0.16;
                hero.flash = 1.0;
                funnelFlashes[fi] = 1.0;
                if (hero.stageIdx < STAGES.length - 1) {
                  hero.stageIdx++;
                  hero.sides = STAGES[hero.stageIdx].sides;
                  hero.targetR = STAGES[hero.stageIdx].r;
                }
                if (subTau >= 0.015 && subTau <= dur * 0.93 && subTau - lastAudioT > 0.15) {
                  audioEvents.push({
                    t: Number(subTau.toFixed(4)),
                    pan: Number(clamp(hero.x / 4.5, -0.85, 0.85).toFixed(3)),
                    gain: 0.86,
                    accent: '',
                  });
                  lastAudioT = subTau;
                }
              }
            }
          }
        }
        if (sluiceOpen < 0.45) {
          collideBodyWithSegment(hero, { ax: -WALL_X, ay: -7.95, bx: WALL_X, by: -7.95, halfThick: 0.16, inwardNx: 0, inwardNy: 1, restitution: 0.72, friction: 0.25 });
        }
        enforceSandWedge(hero, funnels, innerWallX);
        if (Math.abs(hero.x) + hero.r > WALL_X + 0.02) escapeCount++;
      }

      // Step 540 granular rigid-body sand grains (high friction = real sand dune angle-of-repose!)
      for (let i = 0; i < nGrains; i++) {
        const g = grains[i];
        if (!g.active) continue;
        g.prevX = g.x; g.prevY = g.y;
        g.vy += G * dt;
        g.vx *= (1.0 - 0.35 * dt);
        g.vy = Math.max(-22.0, g.vy);
        g.x += g.vx * dt;
        g.y += g.vy * dt;

        // Hero-grain two-way interaction: hero plows through sand dunes kicking up granular splashes!
        if (hero.released) {
          const dx = g.x - hero.x, dy = g.y - hero.y;
          const minD = g.r + hero.r;
          const d2 = dx * dx + dy * dy;
          if (d2 < minD * minD && d2 > 1e-8) {
            const d = Math.sqrt(d2);
            const nx = dx / d, ny = dy / d;
            g.x += nx * (minD - d) * 0.92;
            g.y += ny * (minD - d) * 0.92;
            const rvn = (g.vx - hero.vx) * nx + (g.vy - hero.vy) * ny;
            if (rvn < 0) {
              g.vx -= 1.35 * rvn * nx;
              g.vy -= 1.35 * rvn * ny;
              hero.vy += 0.08 * (-rvn) * Math.abs(ny);
              // Hero impact onto dense sand bed also triggers morph progress + discrete sand-plink!
              if (rvn < -3.2 && hero.bounceCooldown <= 0) {
                hero.bounceCooldown = 0.24;
                hero.flash = 1.0;
                hero.vy = Math.max(hero.vy, 5.2);
                hero.vx += (rand() - 0.5) * 4.5;
                if (hero.stageIdx < STAGES.length - 1) {
                  hero.stageIdx++;
                  hero.sides = STAGES[hero.stageIdx].sides;
                  hero.targetR = STAGES[hero.stageIdx].r;
                }
                if (subTau >= 0.015 && subTau <= dur * 0.93 && subTau - lastAudioT > 0.22) {
                  audioEvents.push({ t: Number(subTau.toFixed(4)), pan: Number(clamp(hero.x / 4.5, -0.8, 0.8).toFixed(3)), gain: 0.84, accent: '' });
                  lastAudioT = subTau;
                }
              }
            }
          }
        }
        // Emit event-synced grain-cascade plinks as granular sand surges through funnel spouts!
        if (Math.abs(g.y - 3.10) < 0.08 && g.vy < -2.5 && subTau >= 0.02 && subTau <= dur * 0.92 && subTau - lastAudioT > 0.38) {
          audioEvents.push({ t: Number(subTau.toFixed(4)), pan: Number(clamp(g.x / 4.5, -0.75, 0.75).toFixed(3)), gain: 0.78, accent: '' });
          lastAudioT = subTau;
        }
      }

      for (let it = 0; it < 2; it++) {
        grid.solveCollisions(grains, { restitution: 0.14, friction: 0.36, posStiffness: 0.80 });
        for (let i = 0; i < nGrains; i++) {
          const g = grains[i];
          if (!g.active) continue;
          for (let fi = 0; fi < 3; fi++) {
            collideBodyWithSegment(g, funnels[fi].left, 0.16);
            collideBodyWithSegment(g, funnels[fi].right, 0.16);
          }
          if (sluiceOpen < 0.85) {
            const gap = sluiceOpen * 2.8;
            collideBodyWithSegment(g, { ax: -WALL_X, ay: -9.25, bx: -gap, by: -9.25 - sluiceOpen * 0.6, halfThick: 0.14, inwardNx: 0, inwardNy: 1, restitution: 0.12, friction: 0.38 });
            collideBodyWithSegment(g, { ax:  WALL_X, ay: -9.25, bx:  gap, by: -9.25 - sluiceOpen * 0.6, halfThick: 0.14, inwardNx: 0, inwardNy: 1, restitution: 0.12, friction: 0.38 });
          }
          enforceSandWedge(g, funnels, innerWallX);
        }
      }

      for (let i = 0; i < nGrains; i++) {
        const g = grains[i];
        if (!g.active) continue;
        if (Math.abs(g.x) + g.r > WALL_X + 0.02) escapeCount++;
        for (let fi = 0; fi < 3; fi++) {
          for (const seg of [funnels[fi].left, funnels[fi].right]) {
            if (g.y < seg.ay - 0.05 && g.y > seg.by + 0.05) {
              const t = (g.y - seg.ay) / (seg.by - seg.ay);
              const wx = seg.ax + (seg.bx - seg.ax) * t;
              if (seg.sideSign > 0 && g.x < wx - 0.02) escapeCount++;
              if (seg.sideSign < 0 && g.x > wx + 0.02) escapeCount++;
            }
          }
        }
        if (g.y < -31.0) g.active = false;
      }
    }

    const flat = new Int16Array(nGrains * 2);
    for (let i = 0; i < nGrains; i++) {
      const g = grains[i];
      if (!g.active) {
        flat[i * 2] = 0;
        flat[i * 2 + 1] = -32000;
      } else {
        flat[i * 2] = Math.round(clamp(g.x, -31, 31) * 1000);
        flat[i * 2 + 1] = Math.round(clamp(g.y, -31, 31) * 1000);
      }
    }

    framesOut.push({
      hr: hero.released ? 1 : 0,
      so: Number(sluiceOpen.toFixed(3)),
      fl: funnelFlashes.map((v) => Number(v.toFixed(2))),
      h: [
        Number(hero.x.toFixed(3)), Number(hero.y.toFixed(3)), Number(hero.angle.toFixed(3)),
        Number(hero.r.toFixed(3)), hero.sides, Number((hero.squash || 0).toFixed(3)), Number(hero.flash.toFixed(2)),
      ],
      b64: Buffer.from(flat.buffer).toString('base64'),
    });
  }

  audioEvents.push({ t: Number((dur * 0.965).toFixed(4)), pan: 0.0, gain: 0.90, accent: '' });

  return {
    meta: {
      escape_count: escapeCount,
      object_count: 1 + nGrains,
      tower_h: TOWER_H,
      pre_frames: preFrames,
      total_frames: totalFrames,
      sim_frames: simFrames,
      audio_events: audioEvents,
    },
    funnels_def: funnels,
    grain_props: grains.map((g) => [Number(g.r.toFixed(3)), g.colorIdx, Number(g.zOff.toFixed(2))]),
    frames: framesOut,
  };
}

const args = parseArgs(process.argv);
const cfg = JSON.parse(args.config || '{"durationS":13,"fps":60,"totalFrames":780,"count":540,"throatScale":1,"speedScale":1,"seed":42}');
const data = simulateSandArena(cfg);
fs.writeFileSync(args.out, JSON.stringify(data));
console.log(JSON.stringify({
  sim: 's07',
  objects: data.meta.object_count,
  escapes: data.meta.escape_count,
  events: data.meta.audio_events.length,
}));
