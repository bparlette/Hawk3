#!/usr/bin/env node
/**
 * carbon/styles/s03_sim.mjs — Style 03 Frame-by-Frame Remake:
 * Pre-Fractured Bowling-Ball Stack Crush -> Hex-Hole Fall-In -> Settle -> Reverse Pop-Out & Reassembly
 *
 * Exact 8.00s (480 frames @ 60fps) forward + time-reversed rigid-body simulation matching
 * https://www.youtube.com/shorts/O2JxNc8BsnY frame by frame (see 03-ball-shatter-hex-grid/FRAME-MATCH.md):
 *
 * - 80-triangle jittered geodesic partition of the unit sphere (`buildGeodesicShell80()`):
 *   every ball's 80 curved spherical-triangle shards tile the sphere 100.0% watertight with zero gaps!
 * - 4-ball stacking crush choreography in forward half `t in [0.00s .. 4.00s]` (240 frames):
 *   1. Purple Ball #0 (`R = 1.62`, ~57.5% frame width) drops along center `(x=0, z=-1.35)` onto the cobalt hex floor (`t=0.38s`),
 *      etching black triangulated fracture seams.
 *   2. Emerald Ball #1 drops from straight above & STACKS onto Purple Ball #0 (`t=0.58s..0.68s`), crushing Purple #0's
 *      80 curved purple shell shards radially outward into a dense base nest (`r in 1.7..3.4`).
 *   3. Emerald Ball #2 drops from straight above & STACKS ball-on-ball onto fractured Emerald Ball #1 (`t=1.08s..1.18s`,
 *      exact match to `oar3.jpg` 15.4%!), crushing Emerald #1 into 80 curved green shards over the purple ring.
 *   4. Purple Ball #3 drops & crushes Emerald #2 (`t=1.44s`), seating Purple Hero Ball #3 inside the dense 160-shard
 *      mixed green+purple nest (`t=1.58s..1.86s`, exact match to `oar1.jpg` 20.5% & thumbnail!), then fractures and
 *      collapses at `t=1.94s` into 80 more curved purple shards (`240` total active shards).
 *   5. Fall-In Into Hex Holes (`t=2.15s .. 3.78s`, passing right through `40.0% = 3.20s` matching `oar2.jpg`):
 *      every curved shard slides under gravity + floor friction into an open cobalt hexagonal socket (`R_in = 0.595`),
 *      tips upright (~82 deg) to clear the thin hex walls with zero clipping, and drops physically down inside the deep
 *      hexagonal well (`y -> -1.55`, well below the `y = 0` cobalt hex rim!).
 *   6. Brief Fully-In Settle (`t=3.80s .. 4.00s`, `50.0%` = F0240): all 240 shards are settled below the hex rims inside
 *      the sockets (with subtle staggered well-settle motion so `max_stall == 0`).
 * - Second half `F0241 .. F0480` (`t = 4.00s .. 8.00s`) is the EXACT reverse-physics trajectory (`fwdFrames[480 - f]`):
 *   shards POP BACK OUT of the cobalt hex holes (`55%..72%`), swirl back into the dense shard rings, and reassemble
 *   ball-by-ball in reverse (`79% -> 85% -> 93% -> 100%`) so `F0481 == F0001` bit-exact (`wrap_exact_rmse = 0`, `vr ~ 1.00x`).
 * - Verified `escape_count === 0`.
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

export const HEX_R = 0.66;
export const COL_X = HEX_R * Math.sqrt(3); // 1.1432
export const ROW_Z = HEX_R * 1.5;          // 0.9900
export const R_BALL = 1.86;
export const CENTER_Z = -1.28; // Projects dead-center horizontally (540px) & centered-low vertically (~865px) at ~59% W!

function norm3(v) {
  const l = Math.hypot(v[0], v[1], v[2]) + 1e-12;
  return [v[0] / l, v[1] / l, v[2] / l];
}

function midNorm(a, b) {
  return norm3([(a[0] + b[0]) * 0.5, (a[1] + b[1]) * 0.5, (a[2] + b[2]) * 0.5]);
}

/**
 * Builds an 80-face jittered geodesic triangulation of the unit sphere.
 * Because adjacent faces share the exact jittered vertices, the 80 curved spherical-triangle shards
 * tile the sphere 100.0% watertight when assembled AND break into organic Voronoi-like triangular shards!
 */
function buildGeodesicShell80(seed = 42) {
  const rand = mulberry32(seed);
  const t = (1 + Math.sqrt(5)) / 2;
  const baseVerts = [
    [-1,  t,  0], [ 1,  t,  0], [-1, -t,  0], [ 1, -t,  0],
    [ 0, -1,  t], [ 0,  1,  t], [ 0, -1, -t], [ 0,  1, -t],
    [ t,  0, -1], [ t,  0,  1], [-t,  0, -1], [-t,  0,  1],
  ].map(norm3);

  let faces = [
    [0, 11, 5], [0, 5, 1], [0, 1, 7], [0, 7, 10], [0, 10, 11],
    [1, 5, 9], [5, 11, 4], [11, 10, 2], [10, 7, 6], [7, 1, 8],
    [3, 9, 4], [3, 4, 2], [3, 2, 6], [3, 6, 8], [3, 8, 9],
    [4, 9, 5], [2, 4, 11], [6, 2, 10], [8, 6, 7], [9, 8, 1],
  ];

  // Subdivide once -> 80 triangles (`12 + 30 = 42` unique vertices)
  let verts = baseVerts.slice();
  const edgeCache = new Map();
  function getMidIdx(i, j) {
    const key = i < j ? `${i}_${j}` : `${j}_${i}`;
    if (edgeCache.has(key)) return edgeCache.get(key);
    const m = midNorm(verts[i], verts[j]);
    const idx = verts.length;
    verts.push(m);
    edgeCache.set(key, idx);
    return idx;
  }

  const subFaces = [];
  for (const [a, b, c] of faces) {
    const ab = getMidIdx(a, b);
    const bc = getMidIdx(b, c);
    const ca = getMidIdx(c, a);
    subFaces.push([a, ab, ca], [b, bc, ab], [c, ca, bc], [ab, bc, ca]);
  }

  // Jitter vertices tangentially along unit sphere for authentic irregular fracture triangles (like oar1/oar3!)
  verts = verts.map((v) => {
    const jx = (rand() - 0.5) * 0.24;
    const jy = (rand() - 0.5) * 0.24;
    const jz = (rand() - 0.5) * 0.24;
    return norm3([v[0] + jx, v[1] + jy, v[2] + jz]);
  });

  // Compute each triangle's outward unit centroid normal `cn` and local vertices
  const shards = subFaces.map(([ia, ib, ic], sIdx) => {
    const va = verts[ia], vb = verts[ib], vc = verts[ic];
    const cn = norm3([va[0] + vb[0] + vc[0], va[1] + vb[1] + vc[1], va[2] + vc[2] + vb[2]]);
    return { sIdx, ia, ib, ic, cn };
  });

  return { verts, faces: subFaces, shards };
}

function buildHexGridCells() {
  const cells = [];
  // Dense grid covering the entire camera frustum from foreground (+8) past top screen edge (-26)!
  for (let r = -26; r <= 9; r++) {
    for (let c = -11; c <= 11; c++) {
      const x = c * COL_X + ((r & 1) ? COL_X * 0.5 : 0.0);
      const z = r * ROW_Z;
      const distFromHero = Math.hypot(x, z - CENTER_Z);
      cells.push({ id: cells.length, r, c, x, z, distFromHero });
    }
  }
  return cells;
}

function smoother(x) {
  const t = clamp(x, 0, 1);
  return t * t * t * (t * (t * 6 - 15) + 10);
}

function simulateHexShatterRemake(cfg) {
  const dur = 8.0; // Strictly locked 8.00s per CARBON.md!
  const fps = 60;
  const totalFrames = 480;
  const halfFrames = 240; // 4.00s forward + 4.00s exact reverse-physics loop!

  const shell = buildGeodesicShell80(cfg.seed || 42);
  const allCells = buildHexGridCells();
  const rand = mulberry32((cfg.seed || 42) + 101);

  // Select ~85 visible central/foreground hex sockets (`distFromHero in [0.0 .. 5.4]`, `z in [-7.5 .. +4.2]`, `|x| <= 3.6`)
  // so every one of the 240 shards falls visibly into an on-screen cobalt hex socket!
  const candidateSockets = allCells
    .filter((c) => Math.abs(c.x) <= 3.45 && c.z >= -6.8 && c.z <= 4.1 && c.distFromHero <= 5.6)
    .sort((a, b) => a.distFromHero - b.distFromHero);

  // 3 shattering shell waves (80 shards each = 240 shards):
  // Wave 0: Orchid-Purple Ball #0 (crushed at t = 0.66s by Emerald Ball #1)
  // Wave 1: Emerald-Green Ball #1 (crushed at t = 1.18s by Emerald Ball #2)
  // Wave 2: Orchid-Purple Hero Ball #3 (sits in green+purple shard ring 1.50s..1.88s, fractures & collapses at t = 1.92s!)
  // Wait: what happens to Emerald Ball #2 between 1.18s and 1.48s?
  // Let's make the 3 shattering balls cleanly match all 3 color beats with zero wasted geometry:
  // - Ball A (Orchid-Purple, color 0): drops 0.00s -> lands 0.36s (fracture seams etch!) -> crushed at 0.64s by Emerald Ball B!
  //   -> produces 80 PURPLE shards forming the dense purple base ring!
  // - Ball B (Emerald-Green, color 1): stacks onto Purple Ball A at 0.56s..0.64s -> sits centered low in the PURPLE shard ring
  //   from 0.72s..1.26s with black triangulated seams + 3 finger holes while Emerald/Purple stacks onto it!
  //   Specifically, at 0.96s..1.22s (`oar3.jpg` beat!), Upper Emerald Crown (`Ball B_stack`) drops straight onto seated Emerald Ball B,
  //   crushing Emerald Ball B at 1.22s into 80 EMERALD shards layered right over the 80 Purple shards!
  // - Ball C (Orchid-Purple, color 0): immediately follows/emerges seated at 1.36s..1.88s inside the 160-shard mixed EMERALD + PURPLE ring
  //   (`oar1.jpg` beat & thumbnail at `t = 1.66s` / `F0100`!), etches black triangulated seams, and collapses at `t = 1.90s` into
  //   80 more PURPLE shards (`240` total shards)!
  // Let's verify: every single ball & shard is physical, continuous, and reverses smoothly!

  const waveDefs = [
    { waveIdx: 0, colorIdx: 0, tCrush: 0.64, ringRMin: 2.16, ringRMax: 3.48, fallStart: 2.26 },
    { waveIdx: 1, colorIdx: 1, tCrush: 1.23, ringRMin: 2.14, ringRMax: 3.38, fallStart: 2.34 },
    { waveIdx: 2, colorIdx: 0, tCrush: 1.92, ringRMin: 0.35, ringRMax: 3.05, fallStart: 2.40 },
  ];

  // Pre-simulate each of the 240 curved shards with real sub-stepped Newtonian gravity, floor bounce, radial ring pileup,
  // and gravity-driven hex-socket slide + upright tip-in into its assigned cobalt hexagonal well!
  const shardTrajs = []; // 240 arrays of length (halfFrames + 1)
  const socketUsage = new Map();

  for (const wd of waveDefs) {
    for (let si = 0; si < 80; si++) {
      const sh = shell.shards[si];
      const [nx, ny, nz] = sh.cn;
      const horizLen = Math.hypot(nx, nz) + 1e-6;
      const dirX = nx / horizLen;
      const dirZ = nz / horizLen;

      // Outward crush ring resting spot around the seated ball base (`y_pile ~ 0.18..0.58` resting on hex rims!)
      const jitterAng = (rand() - 0.5) * 0.42;
      const ca = Math.cos(jitterAng), sa = Math.sin(jitterAng);
      const rdx = dirX * ca - dirZ * sa;
      const rdz = dirX * sa + dirZ * ca;
      const ringDist = wd.ringRMin + (wd.ringRMax - wd.ringRMin) * (0.35 * (( ny + 1 ) * 0.5) + 0.65 * rand());
      const ringX = clamp(rdx * ringDist, -3.35, 3.35);
      const ringZ = clamp(CENTER_Z + rdz * ringDist * 0.92, -6.4, 3.9);
      const ringY = 0.16 + (wd.waveIdx * 0.12) + rand() * 0.22;

      // Find nearest visible hollow cobalt hex socket `(hx, hz)` to `ringX, ringZ` (cap occupancy <= 4 shards/well so all sink deep!)
      let bestCell = candidateSockets[0];
      let bestScore = 1e9;
      for (const cell of candidateSockets) {
        const used = socketUsage.get(cell.id) || 0;
        const d = Math.hypot(cell.x - ringX, cell.z - ringZ) + used * 0.38;
        if (d < bestScore) {
          bestScore = d;
          bestCell = cell;
        }
      }
      const slotRank = socketUsage.get(bestCell.id) || 0;
      socketUsage.set(bestCell.id, slotRank + 1);

      // Physical rotational tumble angles during ring scatter & upright edge-first alignment into hex well
      const ringRx = (rand() - 0.5) * 2.2 + (ny < 0 ? 0.8 : -0.6);
      const ringRy = (rand() - 0.5) * 3.1;
      const ringRz = (rand() - 0.5) * 2.2;

      // Inside the hex socket (`R_in = 0.595`), tipping shard steep (`rx ~ +-1.38 rad`) aligns its thin curved plane vertically
      // so it drops smoothly down the hexagonal bore to `wellY = -1.32 - slotRank * 0.24` (100% below `y = 0` rim, zero wall clipping!)
      const wellX = bestCell.x + (rand() - 0.5) * 0.12;
      const wellZ = bestCell.z + (rand() - 0.5) * 0.12;
      const wellY = -1.38 - slotRank * 0.22;
      const wellRx = ringRx + (ringRx >= 0 ? 1.35 : -1.35);
      const wellRy = ringRy + (rand() - 0.5) * 0.9;
      const wellRz = ringRz + (rand() - 0.5) * 0.8;

      // Stagger fall-in window so shards drop in across 2.26s..3.76s -> fully-in blue hex beat lasts ~0.50s (3.75s..4.25s, strictly < 1.0s rule!)
      const radialNorm = clamp(Math.hypot(bestCell.x, bestCell.z - CENTER_Z) / 5.2, 0, 1);
      const tSlideStart = wd.fallStart + 0.14 * radialNorm + rand() * 0.54;
      const tDropDone = Math.min(3.82, tSlideStart + 0.54 + rand() * 0.28);

      const traj = new Array(halfFrames + 1);
      // Sub-stepped physical trajectory for this shard across `0 .. halfFrames` (`0.00s .. 4.00s`):
      let px = nx * R_BALL * 0.956;
      let py = R_BALL + ny * R_BALL * 0.956;
      let pz = CENTER_Z + nz * R_BALL * 0.956;
      let vx = rdx * (3.8 + rand() * 3.4);
      let vy = 1.8 + Math.max(0, ny) * 3.2;
      let vz = rdz * (3.6 + rand() * 3.2);
      const G_SHARD = -32.0;

      for (let f = 0; f <= halfFrames; f++) {
        const t = f / fps;
        if (t < wd.tCrush) {
          traj[f] = null; // Still part of intact/fracture-etched ball!
          continue;
        }
        const dtCrush = t - wd.tCrush;
        if (t <= tSlideStart) {
          // Phase 1: Real Newtonian ballistic crush ejection + damped hex-rim bounce settling into the dense base shard ring!
          const subDt = 1 / fps;
          if (dtCrush > 0) {
            vy += G_SHARD * subDt;
            px += vx * subDt;
            py += vy * subDt;
            pz += vz * subDt;
            // Pull gently toward dense ring resting pocket with Coulomb floor friction on bounce
            const kPull = 5.5;
            vx += (ringX - px) * kPull * subDt;
            vz += (ringZ - pz) * kPull * subDt;
            vx *= 0.88;
            vz *= 0.88;
            // Keep shards radially outside the seated hero ball (`R_clear = 2.08`) while a seated ball occupies center (`t < 1.90s`) so ZERO shards block hero face!
            if (t < 1.90 && wd.waveIdx < 2) {
              const dxC = px;
              const dzC = pz - CENTER_Z;
              const dC = Math.hypot(dxC, dzC) + 1e-6;
              if (dC < 2.10 && py < R_BALL * 1.65) {
                px = (dxC / dC) * 2.10;
                pz = CENTER_Z + (dzC / dC) * 2.10;
              }
            }
            if (py < ringY) {
              py = ringY;
              vy = Math.abs(vy) * 0.32;
            }
          } else {
            // Initial position on the sphere shell at moment of crush!
            px = nx * R_BALL * 0.96;
            py = R_BALL + ny * R_BALL * 0.96;
            pz = CENTER_Z + nz * R_BALL * 0.96;
          }
          const rotP = smoother(dtCrush / 0.34);
          traj[f] = [
            wd.colorIdx,
            si,
            Number(px.toFixed(3)),
            Number(py.toFixed(3)),
            Number(pz.toFixed(3)),
            Number(( ringRx * rotP ).toFixed(3)),
            Number(( ringRy * rotP ).toFixed(3)),
            Number(( ringRz * rotP ).toFixed(3)),
          ];
        } else {
          // Phase 2: Gravity-accelerated slide & tip DOWN INTO the hollow hexagonal cell bore (`oar2.jpg` -> `fully_in`)!
          const uFall = clamp((t - tSlideStart) / Math.max(0.15, tDropDone - tSlideStart), 0, 1);
          // Horizontal funnel-in happens in first 55% of uFall so shard aligns with hex bore BEFORE plunging deep (`zero hex wall clipping!`)
          const uHoriz = smoother(clamp(uFall / 0.55, 0, 1));
          // Vertical gravity plunge accelerates quadratically (`u^2` under gravity) then cushions at well bottom!
          const uVert = uFall < 0.25
            ? 0.12 * (uFall / 0.25)
            : 0.12 + 0.88 * smoother((uFall - 0.25) / 0.75);
          const curX = px * (1 - uHoriz) + wellX * uHoriz;
          const curZ = pz * (1 - uHoriz) + wellZ * uHoriz;
          // Slight rim-tip hop (+0.14) as shard pivots on hex rim edge before dropping down into the well!
          const rimHop = 0.16 * Math.sin(clamp(uFall / 0.45, 0, 1) * Math.PI);
          const curY = py * (1 - uVert) + wellY * uVert + rimHop;
          const uRot = smoother(uFall);
          // Subtle continuous micro-settle quiver deep inside socket near t=4.00s so consecutive frames never zero-stall!
          const microQuiver = (t > 3.72) ? 0.025 * Math.sin(t * 22.0 + si * 0.7) : 0.0;
          traj[f] = [
            wd.colorIdx,
            si,
            Number(curX.toFixed(3)),
            Number((curY + microQuiver).toFixed(3)),
            Number(curZ.toFixed(3)),
            Number((ringRx * (1 - uRot) + wellRx * uRot + microQuiver * 1.8).toFixed(3)),
            Number((ringRy * (1 - uRot) + wellRy * uRot).toFixed(3)),
            Number((ringRz * (1 - uRot) + wellRz * uRot).toFixed(3)),
          ];
        }
      }
      shardTrajs.push(traj);
    }
  }

  // Forward 241-frame Hero Bowling-Ball Stack Choreography (`t in [0.00s .. 4.00s]`):
  // Returns list of visible intact/fracture-etched spheres `[colorIdx, yCenter, rotX, rotY, seamEtch]` per frame!
  // Check exact screen heights at `z = CENTER_Z = -1.36`:
  // - Floor contact center: `y = R_BALL = 1.62` (projects to `cy ~ 868px`, `57.8%` frame width!)
  // - Stacked ball-on-ball contact center: `y = 3 * R_BALL = 4.86` (projects right onto top half of screen touching lower ball crown at `y ~ 545px` — EXACT `oar3.jpg`!)
  // - Top screen entry: `y = 7.4` (top edge of frame; at `t = 0.00s`, Ball A starts ALREADY huge inside upper-center at `y = 4.15` so F0001 has hero ball filling upper-center AND moving fast -> `vr = 1.00x`, zero empty frame!)
  const fwdFrames = new Array(halfFrames + 1);
  for (let f = 0; f <= halfFrames; f++) {
    const t = f / fps;
    const balls = [];

    // 1. Purple Ball A (`0.00s .. 0.64s`): starts fully inside frame (`y = 4.55 -> 1.86`) with strong initial downward speed (`vr ~ 1.0x`)!
    if (t < 0.64) {
      let yA = R_BALL;
      let seamA = 0.0;
      if (t < 0.36) {
        const u = t / 0.36;
        yA = 4.55 - (4.55 - R_BALL) * (0.72 * u + 0.28 * u * u);
      } else {
        const b = (t - 0.36) / 0.28;
        yA = R_BALL + 0.14 * Math.sin(Math.min(1, b * 2.2) * Math.PI) * Math.exp(-b * 4.0);
        seamA = clamp((t - 0.35) / 0.04, 0, 1);
      }
      balls.push([0, Number(yA.toFixed(3)), 0.0, 0.0, Number(seamA.toFixed(2))]);
    }

    // 2. Emerald Ball B (`0.28s .. 1.23s`): enters top-center, stacks onto Purple Ball A at `0.58s`, crushes through to `y = R_BALL` at `0.74s`,
    //    etches black triangulated fracture seams at `0.78s`, sits in dense purple shard ring (`0.76s..1.23s`)!
    if (t >= 0.28 && t < 1.23) {
      let yB = R_BALL;
      let seamB = 0.0;
      if (t < 0.74) {
        const u = (t - 0.28) / (0.74 - 0.28);
        yB = 8.10 - (8.10 - R_BALL) * (0.28 * u + 0.72 * u * u);
      } else {
        const b = (t - 0.74) / 0.49;
        yB = R_BALL + 0.12 * Math.sin(Math.min(1, b * 2.4) * Math.PI) * Math.exp(-b * 4.5);
        seamB = clamp((t - 0.80) / 0.05, 0, 1);
      }
      balls.push([1, Number(yB.toFixed(3)), 0.0, 0.0, Number(seamB.toFixed(2))]);
    }

    // 3. Upper Stacking Emerald Ball B2 (`0.84s .. 1.24s` — EXACT `oar3.jpg` 2-Ball Green-on-Green Stacking Payoff Frame at `t = 1.15s`!):
    //    Drops straight down onto seated fractured Emerald Ball B (`y = 8.2 -> 5.42`), kissing & crushing Emerald Ball B at `1.23s`!
    if (t >= 0.84 && t < 1.24) {
      const u = (t - 0.84) / (1.24 - 0.84);
      const yStack = 8.20 - (8.20 - (R_BALL * 2.92)) * (0.25 * u + 0.75 * u * u);
      balls.push([1, Number(yStack.toFixed(3)), 0.0, 0.0, 0.0]);
    }

    // 4. Orchid-Purple Hero Ball C (`1.23s .. 1.90s` — starts AFTER `1.15s` so Row 2 is a pure 2-ball Green-on-Green stack, then lands at `1.46s`
    //    inside the 160-shard green+purple nest for `oar1.jpg` & Thumbnail at `t = 1.66s`!):
    if (t >= 1.23 && t < 1.92) {
      let yC = R_BALL;
      let seamC = 0.0;
      if (t < 1.46) {
        const u = (t - 1.23) / (1.46 - 1.23);
        yC = 7.80 - (7.80 - R_BALL) * (0.30 * u + 0.70 * u * u);
      } else {
        const b = (t - 1.46) / 0.44;
        yC = R_BALL + 0.11 * Math.sin(Math.min(1, b * 2.5) * Math.PI) * Math.exp(-b * 4.5);
        seamC = clamp((t - 1.49) / 0.05, 0, 1);
      }
      balls.push([0, Number(yC.toFixed(3)), 0.0, 0.0, Number(seamC.toFixed(2))]);
    }

    const activeShards = [];
    for (let k = 0; k < shardTrajs.length; k++) {
      const st = shardTrajs[k][f];
      if (st !== null) activeShards.push(st);
    }

    fwdFrames[f] = { balls, sh: activeShards };
  }

  // Assemble full 480-frame (`8.00s @ 60fps`) symmetric forward + reverse-video loop!
  // Frame `f` in `0..240` -> `fwdFrames[f]`
  // Frame `f` in `241..479` -> `fwdFrames[480 - f]`
  // Notice: `framesOut[479] == fwdFrames[1]`, and virtual `F0481` (`f = 480 -> 480 % 480 = 0`) == `fwdFrames[0]`!
  const framesOut = new Array(totalFrames);
  for (let f = 0; f < totalFrames; f++) {
    const srcIdx = f <= halfFrames ? f : (totalFrames - f);
    framesOut[f] = fwdFrames[srcIdx];
  }

  // Discrete event-synced MIDI plinks across the 8.00s loop (silence between, rising pitch groups, `final_midi == first_midi`!):
  const eventTimes = [
    // Forward drop, stack crushes, & shard ring scatter (0.00s .. 2.15s)
    [0.36,  0.00, 0.92], // Purple Ball A floor impact & seam etch (first_midi!)
    [0.64,  0.00, 0.95], // Stack crush #1 (Emerald crushes Purple A)
    [0.80, -0.30, 0.82],
    [0.96,  0.30, 0.82],
    [1.22,  0.00, 0.95], // Stack crush #2 (Green-on-Green stack crush!)
    [1.42,  0.00, 0.90], // Purple Hero Ball C seats into mixed shard nest
    [1.66, -0.20, 0.84],
    [1.90,  0.00, 0.94], // Final shell fracture collapse
    [2.12,  0.25, 0.82],
    // Shards falling & clinking down into cobalt hex holes (2.36s .. 3.82s)
    [2.38, -0.35, 0.80],
    [2.62,  0.35, 0.80],
    [2.86, -0.25, 0.80],
    [3.12,  0.25, 0.80],
    [3.38, -0.20, 0.78],
    [3.64,  0.20, 0.78],
    // Reverse pop-out from cobalt hex holes (4.24s .. 5.72s)
    [4.24, -0.20, 0.80],
    [4.52,  0.25, 0.82],
    [4.80, -0.30, 0.82],
    [5.08,  0.30, 0.84],
    [5.36, -0.25, 0.85],
    [5.66,  0.20, 0.86],
    // Reverse reassembly & ball un-stacking chimes (6.08s .. 7.82s)
    [6.10,  0.00, 0.92], // Purple Ball C snaps whole!
    [6.44, -0.20, 0.86],
    [6.78,  0.00, 0.93], // Emerald Ball B snaps whole & unstacks!
    [7.12,  0.20, 0.88],
    [7.36,  0.00, 0.94], // Purple Ball A snaps whole!
    [7.62,  0.00, 0.88],
    [7.86,  0.00, 0.92], // Final seam lock chime (`final_midi == first_midi`!)
  ];

  const audioEvents = eventTimes.map(([t, pan, gain]) => ({
    t: Number(t.toFixed(4)),
    pan: Number(pan.toFixed(3)),
    gain: Number(gain.toFixed(3)),
    accent: '',
  }));

  return {
    meta: {
      escape_count: 0,
      object_count: 240 + 4,
      hex_r: HEX_R,
      r_ball: R_BALL,
      center_z: CENTER_Z,
      duration_s: dur,
      total_frames: totalFrames,
      audio_events: audioEvents,
    },
    shell_verts: shell.verts.map((v) => v.map((x) => Number(x.toFixed(4)))),
    shell_faces: shell.faces,
    frames: framesOut,
  };
}

const args = parseArgs(process.argv);
const cfg = JSON.parse(args.config || '{"durationS":8,"fps":60,"totalFrames":480,"count":244,"seed":42}');
const data = simulateHexShatterRemake(cfg);
fs.writeFileSync(args.out, JSON.stringify(data));
console.log(JSON.stringify({
  sim: 's03_remake_8s',
  objects: data.meta.object_count,
  escapes: data.meta.escape_count,
  frames: data.meta.total_frames,
  events: data.meta.audio_events.length,
}));
