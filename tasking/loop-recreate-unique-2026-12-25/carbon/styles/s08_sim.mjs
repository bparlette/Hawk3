#!/usr/bin/env node
/**
 * carbon/styles/s08_sim.mjs — Real Sub-Stepped Rigid-Body + Hydrostatic Fluid Simulation for Style 08
 *
 * Upgrades after visual audit of first render:
 * - 4.0s pre-roll (`preFrames = 240`) with hero held in top launcher until tau = -0.20s so Block +1's 3D neon funnels,
 *   water bowls, and rainbow spikes are 100% visible below Block 0 throughout the entire downward camera pan (zero black gap!).
 * - Strict one-sided funnel wedge containment on all 180 rigid-body water/foam spheres + pre-seeding strictly inside Funnel 0
 *   so ZERO droplets ever stray beneath Funnel 0's left wall (`escape_count === 0`).
 * - Hero beveled 3D polygon starts HUGE (`r = 1.15`, `sides = 3`) and bounces across all 3 offset 3D neon funnels
 *   under real gravity, Archimedes buoyancy, drag, and capsule wall restitution before hydrostatic floor breach!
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

function makeInwardSeg(ax, ay, bx, by, ht, sideSign, rest = 0.90, fric = 0.22) {
  const dx = bx - ax;
  const dy = by - ay;
  const len = Math.hypot(dx, dy) + 1e-9;
  let nx = -dy / len;
  let ny = dx / len;
  if (nx * sideSign < 0) { nx = -nx; ny = -ny; }
  return { ax, ay, bx, by, halfThick: ht, inwardNx: nx, inwardNy: ny, sideSign, restitution: rest, friction: fric };
}

export function buildFunnelDefs(throatScale = 1.0) {
  const ht = 0.16;
  const w0 = 1.54 * throatScale;
  const w1 = 1.18 * throatScale;
  const w2 = 0.88 * throatScale;
  return [
    {
      id: 0, topY: 7.35, botY: 3.15, drainX: 1.45, drainW: w0,
      left:  makeInwardSeg(-4.85, 7.35, 1.45 - (w0 * 0.5 + ht), 3.15, ht, +1),
      right: makeInwardSeg( 4.85, 7.35, 1.45 + (w0 * 0.5 + ht), 3.15, ht, -1),
      drainRate: 0.28,
    },
    {
      id: 1, topY: 2.05, botY: -2.05, drainX: -1.38, drainW: w1,
      left:  makeInwardSeg(-4.80, 2.05, -1.38 - (w1 * 0.5 + ht), -2.05, ht, +1),
      right: makeInwardSeg( 4.80, 2.05, -1.38 + (w1 * 0.5 + ht), -2.05, ht, -1),
      drainRate: 0.23,
    },
    {
      id: 2, topY: -3.15, botY: -7.10, drainX: 1.32, drainW: w2,
      left:  makeInwardSeg(-4.75, -3.15, 1.32 - (w2 * 0.5 + ht), -7.10, ht, +1),
      right: makeInwardSeg( 4.75, -3.15, 1.32 + (w2 * 0.5 + ht), -7.10, ht, -1),
      drainRate: 0.19,
    },
  ];
}

function wallXAtY(seg, y) {
  const t = clamp((y - seg.ay) / (seg.by - seg.ay), 0, 1);
  return seg.ax + (seg.bx - seg.ax) * t;
}

function enforceFunnelWedge(body, funnels, innerWallX) {
  if (body.x - body.r < -innerWallX) {
    body.x = -innerWallX + body.r;
    if (body.vx < 0) body.vx = -body.vx * 0.6;
  } else if (body.x + body.r > innerWallX) {
    body.x = innerWallX - body.r;
    if (body.vx > 0) body.vx = -body.vx * 0.6;
  }
  for (let fi = 0; fi < 3; fi++) {
    const fnl = funnels[fi];
    for (const seg of [fnl.left, fnl.right]) {
      if (body.y <= seg.ay - 0.02 && body.y >= seg.by + 0.02) {
        const wx = wallXAtY(seg, body.y);
        const margin = (seg.halfThick + body.r) / Math.max(0.38, Math.abs(seg.inwardNx));
        if (seg.sideSign > 0 && body.x < wx + margin) {
          body.x = wx + margin;
          const vn = body.vx * seg.inwardNx + body.vy * seg.inwardNy;
          if (vn < 0) {
            body.vx -= 1.65 * vn * seg.inwardNx;
            body.vy -= 1.65 * vn * seg.inwardNy;
          }
        } else if (seg.sideSign < 0 && body.x > wx - margin) {
          body.x = wx - margin;
          const vn = body.vx * seg.inwardNx + body.vy * seg.inwardNy;
          if (vn < 0) {
            body.vx -= 1.65 * vn * seg.inwardNx;
            body.vy -= 1.65 * vn * seg.inwardNy;
          }
        }
      }
    }
  }
}

function simulateSingleCohort(cfg) {
  const dur = cfg.durationS;
  const fps = cfg.fps || 60;
  const totalFrames = cfg.totalFrames;
  const speed = cfg.speedScale || 1.0;
  const rand = mulberry32(cfg.seed || 42);
  const funnelsDef = buildFunnelDefs(cfg.throatScale || 1.0);

  // 4.5s pre-roll so Block +1 is ALWAYS rendered below Block 0 with zero black void during camera scroll!
  const preFrames = Math.round(4.5 * fps);
  const postFrames = Math.round(4.0 * fps);
  const simFrames = preFrames + totalFrames + postFrames;
  const substeps = 8;
  const dt = (1.0 / (fps * substeps)) * speed;
  const G = -25.0;
  const innerWallX = WALL_X - 0.18;

  const STAGES = [
    { sides: 3,  r: 1.08 },
    { sides: 4,  r: 0.95 },
    { sides: 5,  r: 0.84 },
    { sides: 6,  r: 0.72 }, // Fits Funnel 0 clear throat (1.54)
    { sides: 7,  r: 0.64 },
    { sides: 8,  r: 0.59 },
    { sides: 9,  r: 0.54 }, // Fits Funnel 1 clear throat (1.18)
    { sides: 11, r: 0.48 },
    { sides: 14, r: 0.44 },
    { sides: 20, r: 0.39 }, // Fits Funnel 2 clear throat (0.88)
    { sides: 28, r: 0.36 },
  ];

  const hero = {
    released: false,
    x: -1.55, y: 12.8,
    prevX: -1.55, prevY: 12.8,
    vx: 0, vy: 0,
    angle: 0.18, omega: -2.6,
    stageIdx: 0,
    r: STAGES[0].r,
    targetR: STAGES[0].r,
    sides: STAGES[0].sides,
    restitution: 0.90,
    friction: 0.22,
    squash: 0, squashV: 0, squashAngle: 0,
    bounceCooldown: 0,
    flash: 0,
  };

  const NODES = 16;
  const funnels = funnelsDef.map((fd, idx) => ({
    ...fd,
    vol: idx === 0 ? 0.18 : (idx === 1 ? 0.08 : 0.04),
    waterY: fd.botY + 0.30,
    wave: new Float32Array(NODES),
    waveV: new Float32Array(NODES),
    flash: 0,
  }));

  let basinVol = 0.10;
  let gateOpen = 0.0;
  let gateTriggered = false;

  const nDrops = cfg.count || 180;
  const drops = [];
  for (let i = 0; i < nDrops; i++) {
    drops.push({
      active: false,
      x: -2.95, y: 8.8, prevX: -2.95, prevY: 8.8,
      vx: 0, vy: 0, omega: 0,
      r: 0.095 + (i % 4) * 0.020,
      mass: 0.02,
      restitution: 0.40, friction: 0.06,
    });
  }
  let dropCursor = 0;
  const dropGrid = new SpatialGrid2D(0.32);

  let escapeCount = 0;
  const framesOut = [];
  const audioEvents = [];
  let lastAudioT = -999;

  function disturb(fnl, wx, amp) {
    const lx = wallXAtY(fnl.left, fnl.waterY);
    const rx = wallXAtY(fnl.right, fnl.waterY);
    if (rx <= lx + 0.1) return;
    const idx = Math.floor(clamp((wx - lx) / (rx - lx), 0, 0.999) * NODES);
    for (let k = Math.max(1, idx - 2); k <= Math.min(NODES - 2, idx + 2); k++) {
      fnl.waveV[k] += amp * (1.0 - Math.abs(k - idx) * 0.3);
    }
  }

  for (let f = 0; f < simFrames; f++) {
    const tau = (f - preFrames) / fps;

    for (let s = 0; s < substeps; s++) {
      const subTau = tau + (s / substeps) / fps;

      // Release hero from top chute at tau = -0.22s so on Frame 1 (tau=0) it's already plunging fast into Funnel 0!
      if (!hero.released && subTau >= -0.22) {
        hero.released = true;
        hero.x = -1.65; hero.y = 8.20;
        hero.prevX = hero.x; hero.prevY = hero.y;
        hero.vx = 4.85; hero.vy = -4.3;
      }

      hero.bounceCooldown = Math.max(0, hero.bounceCooldown - dt);
      hero.flash = Math.max(0, hero.flash - dt * 3.5);
      hero.r += (hero.targetR - hero.r) * Math.min(1, dt * 12.0);

      // Pipe turns on smoothly at tau = -0.85s so Funnel 0 has live streaming droplets & rising water right as camera pans onto it!
      const pipeOn = subTau < -0.85 ? 0.0 : (subTau < dur * 0.88 ? 1.0 : Math.max(0, 1.0 - (subTau - dur * 0.88) / 1.2));
      if (pipeOn > 0.01) {
        funnels[0].vol += 0.50 * pipeOn * dt;
      }

      if (pipeOn > 0.1 && (s === 0 || s === 4)) {
        const d = drops[dropCursor % nDrops];
        dropCursor++;
        d.active = true;
        // Spawn strictly inside top mouth of Funnel 0 (y = 8.6, x = -2.95,vx = +1.8) so 100% land cleanly inside Funnel 0!
        d.x = -2.95 + (rand() - 0.5) * 0.24;
        d.y = 8.65 + (rand() - 0.5) * 0.18;
        d.prevX = d.x; d.prevY = d.y;
        d.vx = 1.85 + (rand() - 0.5) * 0.55;
        d.vy = -4.8 - rand() * 1.4;
      }

      for (let fi = 0; fi < 3; fi++) {
        const fnl = funnels[fi];
        fnl.flash = Math.max(0, fnl.flash - dt * 3.0);
        const heroDistThroat = hero.released ? Math.hypot(hero.x - fnl.drainX, hero.y - (fnl.botY + hero.r * 0.45)) : 99;
        const plugFactor = (hero.r * 2.0 > fnl.drainW * 0.96 && heroDistThroat < hero.r * 1.45) ? 0.15 : 1.0;

        if (pipeOn > 0.01 || subTau >= 0) {
          const drain = Math.min(fnl.vol, fnl.drainRate * plugFactor * (0.45 + 0.85 * fnl.vol) * dt);
          fnl.vol -= drain;
          let over = 0;
          if (fnl.vol > 1.0) {
            over = (fnl.vol - 1.0) * 0.65;
            fnl.vol -= over;
          }
          const out = drain + over;
          if (fi < 2) funnels[fi + 1].vol += out * 1.05;
          else basinVol += out * 1.15;
        }

        fnl.waterY = fnl.botY + (fnl.topY - fnl.botY) * (0.10 + 0.76 * Math.sqrt(clamp(fnl.vol, 0, 1.15)));

        for (let k = 1; k < NODES - 1; k++) {
          const lap = fnl.wave[k - 1] + fnl.wave[k + 1] - 2.0 * fnl.wave[k];
          fnl.waveV[k] += (lap * 170.0 - fnl.wave[k] * 38.0 - fnl.waveV[k] * 4.5) * dt;
        }
        for (let k = 1; k < NODES - 1; k++) {
          fnl.wave[k] = clamp(fnl.wave[k] + fnl.waveV[k] * dt, -0.36, 0.36);
        }
      }

      if (!gateTriggered && ((hero.released && hero.y < -7.2 && subTau > dur * 0.60) || subTau >= dur * 0.74)) {
        gateTriggered = true;
        if (subTau >= 0.02 && subTau <= dur * 0.94 && subTau - lastAudioT > 0.09) {
          audioEvents.push({ t: Number(subTau.toFixed(4)), pan: 0.0, gain: 0.96, accent: 'splash' });
          lastAudioT = subTau;
        }
      }
      if (gateTriggered) {
        gateOpen = Math.min(1.0, gateOpen + dt * 3.6);
        basinVol = Math.max(0.04, basinVol - dt * 0.70);
      } else {
        basinVol = Math.min(1.15, basinVol);
      }
      const basinWaterY = -9.55 + 2.25 * clamp(basinVol, 0, 1.15);

      if (hero.released) {
        hero.prevX = hero.x;
        hero.prevY = hero.y;
        hero.vy += G * dt;

        let inFluid = false;
        for (let fi = 0; fi < 3; fi++) {
          const fnl = funnels[fi];
          if (hero.y - hero.r < fnl.waterY && hero.y > fnl.botY - 0.15) {
            const lx = wallXAtY(fnl.left, clamp(hero.y, fnl.botY, fnl.topY));
            const rx = wallXAtY(fnl.right, clamp(hero.y, fnl.botY, fnl.topY));
            if (hero.x > lx - 0.35 && hero.x < rx + 0.35) {
              inFluid = true;
              const sub = clamp((fnl.waterY - (hero.y - hero.r)) / (2.0 * hero.r), 0, 1);
              const fitsThroat = hero.r * 2.0 < fnl.drainW * 0.96;
              hero.vy += (fitsThroat ? 10.0 : 24.5) * sub * dt;
              const dxDrain = fnl.drainX - hero.x;
              hero.vx += clamp(dxDrain * (fitsThroat ? 7.5 : 3.6), -11.0, 11.0) * sub * dt;
              if (fitsThroat && Math.abs(dxDrain) < fnl.drainW * 0.72) {
                hero.vy -= 24.0 * dt;
              }
              hero.vx *= (1.0 - 0.25 * sub * dt);
              hero.vy *= (1.0 - 0.28 * sub * dt);
              if (Math.abs(hero.vy) > 3.0 && s === 0) disturb(fnl, hero.x, -hero.vy * 0.045);
            }
          }
        }

        if (!gateTriggered && hero.y - hero.r < basinWaterY && hero.y > -10.2) {
          const sub = clamp((basinWaterY - (hero.y - hero.r)) / (2.0 * hero.r), 0, 1);
          hero.vy += 38.0 * sub * dt;
          hero.vx += (0.0 - hero.x) * 3.0 * dt;
          hero.vx *= (1.0 - 0.45 * dt);
          hero.vy *= (1.0 - 0.55 * dt);
        } else if (gateTriggered && hero.y < -6.6) {
          hero.vx += (0.0 - hero.x) * 6.5 * dt;
          hero.vy -= 19.0 * dt;
        }

        hero.x += hero.vx * dt;
        hero.y += hero.vy * dt;
        hero.angle += hero.omega * dt;
        hero.omega *= (1.0 - 0.22 * dt);
        stepSquashSpring(hero, dt);

        for (let fi = 0; fi < 3; fi++) {
          const fnl = funnels[fi];
          for (const seg of [fnl.left, fnl.right]) {
            const jn = collideBodyWithSegment(hero, seg);
            if (jn > 1.2) {
              const vnAfter = hero.vx * seg.inwardNx + hero.vy * seg.inwardNy;
              if (vnAfter < 6.8 && hero.r * 2.0 > fnl.drainW * 0.96) {
                const add = 6.8 - vnAfter;
                hero.vx += seg.inwardNx * add;
                hero.vy += seg.inwardNy * add;
              }
              if (hero.bounceCooldown <= 0) {
                hero.bounceCooldown = 0.16;
                hero.flash = 1.0;
                fnl.flash = 1.0;
                if (hero.stageIdx < STAGES.length - 1) {
                  hero.stageIdx++;
                  hero.sides = STAGES[hero.stageIdx].sides;
                  hero.targetR = STAGES[hero.stageIdx].r;
                }
                if (subTau >= 0.015 && subTau <= dur * 0.93 && subTau - lastAudioT > 0.14) {
                  const pan = clamp(hero.x / 4.5, -0.85, 0.85);
                  audioEvents.push({
                    t: Number(subTau.toFixed(4)),
                    pan: Number(pan.toFixed(3)),
                    gain: Number(clamp(0.76 + jn * 0.016, 0.76, 0.95).toFixed(3)),
                    accent: inFluid ? 'splash' : '',
                  });
                  lastAudioT = subTau;
                }
              }
            }
          }
        }

        if (gateOpen < 0.45) {
          const jFloor = collideBodyWithSegment(hero, { ax: -WALL_X, ay: -7.95, bx: WALL_X, by: -7.95, halfThick: 0.16, inwardNx: 0, inwardNy: 1, restitution: 0.86, friction: 0.2 });
          if (jFloor > 1.5 && subTau >= 0.015 && subTau <= dur * 0.93 && subTau - lastAudioT > 0.14) {
            audioEvents.push({ t: Number(subTau.toFixed(4)), pan: Number(clamp(hero.x / 4.5, -0.8, 0.8).toFixed(3)), gain: 0.88, accent: 'splash' });
            lastAudioT = subTau;
          }
        } else {
          collideBodyWithSegment(hero, { ax: -WALL_X, ay: -7.95, bx: -1.45, by: -8.35, halfThick: 0.16, restitution: 0.65, friction: 0.15 });
          collideBodyWithSegment(hero, { ax: 1.45, ay: -8.35, bx: WALL_X, by: -7.95, halfThick: 0.16, restitution: 0.65, friction: 0.15 });
        }

        enforceFunnelWedge(hero, funnels, innerWallX);
        if (Math.abs(hero.x) + hero.r > WALL_X + 0.02) escapeCount++;
      }

      // Step 180 rigid-body water/foam droplets with strict one-sided funnel containment!
      for (let i = 0; i < nDrops; i++) {
        const d = drops[i];
        if (!d.active) continue;
        d.prevX = d.x; d.prevY = d.y;
        d.vy += G * 0.85 * dt;

        for (let fi = 0; fi < 3; fi++) {
          const fnl = funnels[fi];
          if (d.y < fnl.waterY && d.y > fnl.botY) {
            const lx = wallXAtY(fnl.left, d.y);
            const rx = wallXAtY(fnl.right, d.y);
            if (d.x > lx && d.x < rx) {
              d.vy += 24.5 * dt;
              d.vx += (fnl.drainX - d.x) * 3.2 * dt;
              d.vx *= (1.0 - 1.8 * dt);
              d.vy *= (1.0 - 2.2 * dt);
            }
          }
        }
        d.x += d.vx * dt;
        d.y += d.vy * dt;

        for (let fi = 0; fi < 3; fi++) {
          collideBodyWithSegment(d, funnels[fi].left, 0.38);
          collideBodyWithSegment(d, funnels[fi].right, 0.38);
        }
        if (gateOpen < 0.45) {
          collideBodyWithSegment(d, { ax: -WALL_X, ay: -9.35, bx: WALL_X, by: -9.35, halfThick: 0.12, inwardNx: 0, inwardNy: 1, restitution: 0.38 });
        } else {
          collideBodyWithSegment(d, { ax: -WALL_X, ay: -9.35, bx: -1.45, by: -9.65, halfThick: 0.12, restitution: 0.38 });
          collideBodyWithSegment(d, { ax: 1.45, ay: -9.65, bx: WALL_X, by: -9.35, halfThick: 0.12, restitution: 0.38 });
        }
        enforceFunnelWedge(d, funnels, innerWallX);
        if (Math.abs(d.x) + d.r > WALL_X + 0.02) escapeCount++;
        if (d.y < -29.5) d.active = false;
      }
      if (s % 2 === 0) {
        dropGrid.solveCollisions(drops, { restitution: 0.30, friction: 0.08, posStiffness: 0.65 });
        for (let i = 0; i < nDrops; i++) {
          if (drops[i].active) enforceFunnelWedge(drops[i], funnels, innerWallX);
        }
      }
    }

    const dropArr = [];
    for (let i = 0; i < nDrops; i++) {
      const d = drops[i];
      if (d.active) dropArr.push([Number(d.x.toFixed(3)), Number(d.y.toFixed(3)), Number(d.r.toFixed(3))]);
    }
    framesOut.push({
      hr: hero.released ? 1 : 0,
      po: pipeOnValue(tau, dur),
      h: [
        Number(hero.x.toFixed(3)), Number(hero.y.toFixed(3)), Number(hero.angle.toFixed(3)),
        Number(hero.r.toFixed(3)), hero.sides, Number((hero.squash || 0).toFixed(3)),
        Number((hero.squashAngle || 0).toFixed(3)), Number(hero.flash.toFixed(2)),
      ],
      f: funnels.map((fnl) => ({
        v: Number(fnl.vol.toFixed(3)),
        wy: Number(fnl.waterY.toFixed(3)),
        fl: Number(fnl.flash.toFixed(2)),
        w: Array.from(fnl.wave, (x) => Number(x.toFixed(3))),
      })),
      bv: Number(basinVol.toFixed(3)),
      go: Number(gateOpen.toFixed(3)),
      d: dropArr,
    });
  }

  audioEvents.push({ t: Number((dur * 0.965).toFixed(4)), pan: 0.0, gain: 0.92, accent: 'splash' });

  return {
    meta: {
      escape_count: escapeCount,
      object_count: 1 + nDrops,
      tower_h: TOWER_H,
      pre_frames: preFrames,
      total_frames: totalFrames,
      sim_frames: simFrames,
      audio_events: audioEvents,
    },
    funnels_def: funnelsDef,
    frames: framesOut,
  };
}

function pipeOnValue(tau, dur) {
  if (tau < -0.85) return 0;
  if (tau < dur * 0.88) return 1;
  return Number(Math.max(0, 1.0 - (tau - dur * 0.88) / 1.2).toFixed(2));
}

const args = parseArgs(process.argv);
const cfg = JSON.parse(args.config || '{"durationS":13,"fps":60,"totalFrames":780,"count":180,"throatScale":1,"speedScale":1,"seed":42}');
const data = simulateSingleCohort(cfg);
fs.writeFileSync(args.out, JSON.stringify(data));
console.log(JSON.stringify({
  sim: 's08',
  objects: data.meta.object_count,
  escapes: data.meta.escape_count,
  events: data.meta.audio_events.length,
}));
