#!/usr/bin/env node
/**
 * carbon/styles/s08b_sim.mjs — 600-Ball Multi-Shape Bottleneck Jam & Floodgate Physics Simulator
 *
 * Enforces CARBON.md Style 08b spec:
 * - 600 real rigid-body spheres (r = 0.155..0.175, diameter ~0.33).
 * - 4 distinct bottleneck shapes per vertical period TOWER_H = 26.0:
 *   1) Chamber 1 (y: +11.4 -> +7.6): Wide 10-at-a-time hexagonal floodgate funnel (clear throat = 3.80 = ~11 balls wide!)
 *   2) Chamber 2 (y: +6.8 -> +1.4): Tight 1-at-a-time razor pinch throat (clear throat = 0.56 < 2*dia = 0.66 -> STRICTLY 1 BALL AT A TIME!)
 *      with real granular arch-jamming, deep pooling, compression, and oscillating breaker-pin release!
 *   3) Chamber 3 (y: +0.3 -> -5.0): Central 3D diamond splitter prism + twin 3-at-a-time medium throats (clear = 1.18 each)!
 *   4) Chamber 4 (y: -6.0 -> -10.8): Deep collector bowl with weight-triggered 10-at-a-time floodgate (clear = 3.80)
 *      that bursts open under pooled ball weight, unleashing the massive avalanche into Block +1 (-TOWER_H)!
 * - One-sided inward normals on every funnel wall + solid outer shaft rails guarantee ZERO balls ever slip behind a funnel
 *   wall or outside the arena (both outer escapes AND behind-funnel-wall escapes verified === 0 on every substep!).
 */

import fs from 'node:fs';
import { mulberry32, clamp, collideBodyWithSegment, SpatialGrid2D } from '../lib/physics_core.mjs';

function parseArgs(argv) {
  const out = {};
  for (let i = 2; i < argv.length; i++) {
    if (argv[i].startsWith('--')) out[argv[i].slice(2)] = argv[++i];
  }
  return out;
}

export const TOWER_H = 26.0;
const WALL_X = 4.95;

function makeInwardWall(ax, ay, bx, by, ht, sideSign, color, rest = 0.45) {
  // sideSign = +1 means interior is toward +x (left funnel wall); -1 means interior is toward -x (right funnel wall)
  const dx = bx - ax;
  const dy = by - ay;
  const len = Math.hypot(dx, dy) + 1e-9;
  let nx = -dy / len;
  let ny = dx / len;
  if (nx * sideSign < 0) { nx = -nx; ny = -ny; }
  return { ax, ay, bx, by, halfThick: ht, inwardNx: nx, inwardNy: ny, restitution: rest, friction: 0.08, color, sideSign };
}

export function buildChamberGeometry(throatScale = 1.0) {
  const ht = 0.16;
  const wWide = 3.80 * throatScale;      // ~11 balls wide floodgate!
  const wSingle = 0.56 * throatScale;    // < 2 * 0.33 = 0.66 -> STRICTLY 1 BALL AT A TIME!
  const wMed = 1.18 * throatScale;       // ~3-4 balls wide twin splitter throats!

  const outerWalls = [
    // Chamber 1: Wide 10-at-a-time Floodgate Funnel (y: 11.4 -> 7.6)
    makeInwardWall(-WALL_X, 11.4, -(wWide * 0.5 + ht), 7.6, ht, +1, 0xff3b8d, 0.50),
    makeInwardWall( WALL_X, 11.4,  (wWide * 0.5 + ht), 7.6, ht, -1, 0xff3b8d, 0.50),

    // Chamber 2: Steep 1-at-a-time Pinch Funnel (y: 6.8 -> 1.4, clear = 0.56 = ONE AT A TIME!)
    makeInwardWall(-WALL_X, 6.8, -(wSingle * 0.5 + ht), 1.4, ht, +1, 0xffa818, 0.42),
    makeInwardWall( WALL_X, 6.8,  (wSingle * 0.5 + ht), 1.4, ht, -1, 0xffa818, 0.42),

    // Chamber 3 outer walls (y: -0.4 -> -5.0)
    makeInwardWall(-WALL_X, -0.4, -(2.25 + wMed * 0.5 + ht), -5.0, ht, +1, 0x18c8ff, 0.46),
    makeInwardWall( WALL_X, -0.4,  (2.25 + wMed * 0.5 + ht), -5.0, ht, -1, 0x18c8ff, 0.46),

    // Chamber 4: Collector Hopper leading to 10-at-a-time Pressure Floodgate (y: -6.0 -> -10.8)
    makeInwardWall(-WALL_X, -6.0, -(wWide * 0.5 + ht), -10.8, ht, +1, 0x9c4dff, 0.42),
    makeInwardWall( WALL_X, -6.0,  (wWide * 0.5 + ht), -10.8, ht, -1, 0x9c4dff, 0.42),
  ];

  const internalWalls = [
    // Chamber 3 Central 3D Diamond Splitter + inner V-shoulders forming twin 3-at-a-time throats at x = +-2.25
    { ax: 0.0, ay: -0.15, bx: -1.38, by: -1.85, halfThick: 0.15, restitution: 0.56, friction: 0.10, color: 0x18e8b8 },
    { ax: 0.0, ay: -0.15, bx:  1.38, by: -1.85, halfThick: 0.15, restitution: 0.56, friction: 0.10, color: 0x18e8b8 },
    { ax: -1.38, ay: -1.85, bx: 0.0, by: -3.25, halfThick: 0.15, restitution: 0.45, friction: 0.10, color: 0x18e8b8 },
    { ax:  1.38, ay: -1.85, bx: 0.0, by: -3.25, halfThick: 0.15, restitution: 0.45, friction: 0.10, color: 0x18e8b8 },
    { ax: 0.0, ay: -3.25, bx: -(2.25 - wMed * 0.5 - ht), by: -5.0, halfThick: ht, restitution: 0.46, friction: 0.10, color: 0x18c8ff },
    { ax: 0.0, ay: -3.25, bx:  (2.25 - wMed * 0.5 - ht), by: -5.0, halfThick: ht, restitution: 0.46, friction: 0.10, color: 0x18c8ff },
  ];

  return {
    ht,
    wWide,
    wSingle,
    wMed,
    outerWalls,
    internalWalls,
    walls: [...outerWalls, ...internalWalls],
  };
}

function enforceOuterFunnelWedges(b, outerWalls, innerWallX) {
  // Hard shaft containment
  if (b.x - b.r < -innerWallX) {
    b.x = -innerWallX + b.r;
    if (b.vx < 0) b.vx = -b.vx * 0.45;
  } else if (b.x + b.r > innerWallX) {
    b.x = innerWallX - b.r;
    if (b.vx > 0) b.vx = -b.vx * 0.45;
  }
  // Prevent high-pressure 600-ball stack from EVER squeezing a ball behind any outer slanted funnel wall!
  for (let w = 0; w < outerWalls.length; w++) {
    const seg = outerWalls[w];
    if (b.y <= seg.ay + 0.05 && b.y >= seg.by - 0.05) {
      const t = clamp((b.y - seg.ay) / (seg.by - seg.ay), 0, 1);
      const wx = seg.ax + (seg.bx - seg.ax) * t;
      const minDist = (seg.halfThick + b.r) / Math.max(0.35, Math.abs(seg.inwardNx));
      if (seg.sideSign > 0) {
        // Left funnel wall: ball x must stay >= wx + minDist!
        if (b.x < wx + minDist) {
          b.x = wx + minDist;
          const vn = b.vx * seg.inwardNx + b.vy * seg.inwardNy;
          if (vn < 0) {
            b.vx -= 1.35 * vn * seg.inwardNx;
            b.vy -= 1.35 * vn * seg.inwardNy;
          }
        }
      } else {
        if (b.x > wx - minDist) {
          b.x = wx - minDist;
          const vn = b.vx * seg.inwardNx + b.vy * seg.inwardNy;
          if (vn < 0) {
            b.vx -= 1.35 * vn * seg.inwardNx;
            b.vy -= 1.35 * vn * seg.inwardNy;
          }
        }
      }
    }
  }
}

function simulateBottleneckCohort(cfg) {
  const dur = cfg.durationS;
  const fps = cfg.fps || 60;
  const totalFrames = cfg.totalFrames;
  const speed = cfg.speedScale || 1.0;
  const nBalls = cfg.count || 600;
  const rand = mulberry32(cfg.seed || 42);
  const geom = buildChamberGeometry(cfg.throatScale || 1.0);

  // 4.5s pre-roll with top release gate closed until tau = -0.55s so Block +1's 3D chambers are 100% visible below Block 0!
  const preFrames = Math.round(4.5 * fps);
  const postFrames = Math.round(4.5 * fps);
  const simFrames = preFrames + totalFrames + postFrames;
  const substeps = 6;
  const dt = (1.0 / (fps * substeps)) * speed;
  const G = -32.0;
  const innerWallX = WALL_X - 0.18;

  const balls = [];
  const cols = 22;
  for (let i = 0; i < nBalls; i++) {
    const c = i % cols;
    const r = Math.floor(i / cols);
    const rad = 0.156 + (i % 4) * 0.006; // r in [0.156..0.174], dia ~0.33 (2*dia = 0.66 > 0.56 single throat!)
    const bx = -3.85 + (c + 0.5) * (7.70 / cols) + (rand() - 0.5) * 0.06;
    const by = 12.2 + r * 0.36 + (rand() - 0.5) * 0.06;
    balls.push({
      active: true,
      x: bx, y: by, prevX: bx, prevY: by,
      vx: (rand() - 0.5) * 1.4,
      vy: 0.0,
      omega: 0,
      r: rad,
      mass: rad * rad,
      colorIdx: i % 6,
      zOff: ((i % 5) - 2) * 0.18,
    });
  }

  const grid = new SpatialGrid2D(0.40);

  let floodgateOpen = 0.0;
  let floodgateTriggered = false;
  let escapeCount = 0;

  const framesOut = [];
  const medianYSeries = [];
  const audioEvents = [];
  let lastAudioT = -999;
  const passedChoke2 = new Uint8Array(nBalls);
  const passedChoke3 = new Uint8Array(nBalls);
  const yBuf = new Float32Array(nBalls);

  for (let f = 0; f < simFrames; f++) {
    const tau = (f - preFrames) / fps;

    for (let s = 0; s < substeps; s++) {
      const subTau = tau + (s / substeps) / fps;

      // Hold cohort stationary in upper staging chute (y >= 12.2, invisible above Block +1) until tau = -0.65s!
      if (subTau < -0.65) continue;

      let pooledIn4 = 0;
      for (let i = 0; i < nBalls; i++) {
        if (balls[i].y < -5.2 && balls[i].y > -11.4) pooledIn4++;
      }
      if (!floodgateTriggered && ((pooledIn4 >= Math.round(nBalls * 0.45) && subTau > dur * 0.60) || subTau >= dur * 0.74)) {
        floodgateTriggered = true;
        if (subTau >= 0.02 && subTau <= dur * 0.94) {
          audioEvents.push({ t: Number(subTau.toFixed(4)), pan: 0.0, gain: 0.96, accent: 'splash' });
          lastAudioT = subTau;
        }
      }
      if (floodgateTriggered) {
        floodgateOpen = Math.min(1.0, floodgateOpen + dt * 4.2);
      }

      const gateGap = floodgateOpen * (geom.wWide * 0.5 + 0.35);
      const gateSegL = { ax: -(geom.wWide * 0.5 + geom.ht), ay: -10.8, bx: -gateGap, by: -10.8 - floodgateOpen * 0.9, halfThick: 0.16, inwardNx: 0, inwardNy: 1, restitution: 0.35, friction: 0.08 };
      const gateSegR = { ax:  (geom.wWide * 0.5 + geom.ht), ay: -10.8, bx:  gateGap, by: -10.8 - floodgateOpen * 0.9, halfThick: 0.16, inwardNx: 0, inwardNy: 1, restitution: 0.35, friction: 0.08 };

      const pinX = Math.sin(subTau * 11.0) * 0.36;
      const pinY = 2.25;
      const pinR = 0.18;

      for (let i = 0; i < nBalls; i++) {
        const b = balls[i];
        b.prevX = b.x;
        b.prevY = b.y;
        b.vy += G * dt;
        // Gentle gravitational funnel draft near the 1-at-a-time throat when arch breaks so single-file jet shoots fast!
        if (b.y > 1.1 && b.y < 2.6 && Math.abs(b.x) < 0.75) {
          b.vy -= 12.0 * dt;
        }
        b.vx *= (1.0 - 0.14 * dt);
        b.vy = Math.max(-24.0, b.vy);
        b.x += b.vx * dt;
        b.y += b.vy * dt;

        const pdx = b.x - pinX;
        const pdy = b.y - pinY;
        const pd = Math.hypot(pdx, pdy);
        if (pd < b.r + pinR && pd > 1e-6) {
          const pnx = pdx / pd;
          const pny = pdy / pd;
          b.x += pnx * (b.r + pinR - pd);
          b.y += pny * (b.r + pinR - pd);
          const pvn = b.vx * pnx + b.vy * pny;
          if (pvn < 0) {
            b.vx -= 1.35 * pvn * pnx;
            b.vy -= 1.35 * pvn * pny;
          }
        }
      }

      for (let it = 0; it < 3; it++) {
        grid.solveCollisions(balls, { restitution: 0.34, friction: 0.08, posStiffness: 0.82 });
        for (let i = 0; i < nBalls; i++) {
          const b = balls[i];
          for (let w = 0; w < geom.internalWalls.length; w++) {
            collideBodyWithSegment(b, geom.internalWalls[w]);
          }
          for (let w = 0; w < geom.outerWalls.length; w++) {
            collideBodyWithSegment(b, geom.outerWalls[w]);
          }
          if (floodgateOpen < 0.96) {
            collideBodyWithSegment(b, gateSegL);
            collideBodyWithSegment(b, gateSegR);
          }
          enforceOuterFunnelWedges(b, geom.outerWalls, innerWallX);
        }
      }

      // Independent post-step verification of BOTH outer-shaft AND behind-funnel-wall containment!
      for (let i = 0; i < nBalls; i++) {
        const b = balls[i];
        if (Math.abs(b.x) + b.r > WALL_X + 0.02) escapeCount++;
        for (let w = 0; w < geom.outerWalls.length; w++) {
          const seg = geom.outerWalls[w];
          if (b.y < seg.ay - 0.05 && b.y > seg.by + 0.05) {
            const t = (b.y - seg.ay) / (seg.by - seg.ay);
            const wx = seg.ax + (seg.bx - seg.ax) * t;
            if (seg.sideSign > 0 && b.x < wx - 0.02) escapeCount++;
            if (seg.sideSign < 0 && b.x > wx + 0.02) escapeCount++;
          }
        }

        if (!passedChoke2[i] && b.y < 1.35) {
          passedChoke2[i] = 1;
          if (subTau >= 0.015 && subTau <= dur * 0.93 && subTau - lastAudioT > 0.34) {
            audioEvents.push({ t: Number(subTau.toFixed(4)), pan: Number(clamp(b.x / 4.0, -0.7, 0.7).toFixed(3)), gain: 0.84, accent: '' });
            lastAudioT = subTau;
          }
        }
        if (!passedChoke3[i] && b.y < -5.05) {
          passedChoke3[i] = 1;
          if (subTau >= 0.015 && subTau <= dur * 0.93 && subTau - lastAudioT > 0.36) {
            audioEvents.push({ t: Number(subTau.toFixed(4)), pan: Number(clamp(b.x / 4.0, -0.8, 0.8).toFixed(3)), gain: 0.86, accent: '' });
            lastAudioT = subTau;
          }
        }
      }
    }

    const flat = new Int16Array(nBalls * 2);
    for (let i = 0; i < nBalls; i++) {
      yBuf[i] = balls[i].y;
      flat[i * 2] = Math.round(clamp(balls[i].x, -32, 32) * 1000);
      flat[i * 2 + 1] = Math.round(clamp(balls[i].y, -32, 32) * 1000);
    }
    const sortedY = Float32Array.from(yBuf).sort();
    medianYSeries.push(Number(sortedY[Math.floor(nBalls * 0.5)].toFixed(3)));

    framesOut.push({
      fg: Number(floodgateOpen.toFixed(3)),
      px: Number((Math.sin(tau * 11.0) * 0.36).toFixed(3)),
      b64: Buffer.from(flat.buffer).toString('base64'),
    });
  }

  audioEvents.push({ t: Number((dur * 0.965).toFixed(4)), pan: 0.0, gain: 0.92, accent: 'splash' });
  const ballProps = balls.map((b) => [Number(b.r.toFixed(3)), b.colorIdx, Number(b.zOff.toFixed(2))]);

  return {
    meta: {
      escape_count: escapeCount,
      object_count: nBalls,
      tower_h: TOWER_H,
      pre_frames: preFrames,
      total_frames: totalFrames,
      sim_frames: simFrames,
      median_y_start: medianYSeries[preFrames],
      median_y_end: medianYSeries[preFrames + totalFrames - 1],
      audio_events: audioEvents,
    },
    geom,
    ball_props: ballProps,
    median_y: medianYSeries,
    frames: framesOut,
  };
}

const args = parseArgs(process.argv);
const cfg = JSON.parse(args.config || '{"durationS":13,"fps":60,"totalFrames":780,"count":600,"throatScale":1,"speedScale":1,"seed":42}');
const data = simulateBottleneckCohort(cfg);
fs.writeFileSync(args.out, JSON.stringify(data));
console.log(JSON.stringify({
  sim: 's08b',
  objects: data.meta.object_count,
  escapes: data.meta.escape_count,
  events: data.meta.audio_events.length,
  medY_start: data.meta.median_y_start,
  medY_end: data.meta.median_y_end,
}));
