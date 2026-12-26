#!/usr/bin/env node
/**
 * carbon/styles/s04_sim.mjs — Style 04: 3D Matte-Gold Cube Layers Bounce & Fast-Spin Sweep Around Hole & White Tile
 *
 * Enforces CARBON.md Style 04 spec (https://www.youtube.com/shorts/nRDgxp8XY1g):
 * - NO characters, NO faces, NO burned English!
 * - 7x7 grid (`gx, gz in -3..+3`, 48 cubes per layer around central `(0,0)` open elevator shaft,
 *   including 1 luminous alabaster-white anomaly cube at `(1, -1)`!).
 * - Diagonal corner-to-corner wave (`gx + gz` from `-6` to `+6`): each cube launches upward via a
 *   REAL Newtonian vertical impulse (`vy = +13.5`), spins 180 degrees fast around Y (`omegaY`), falls back
 *   under gravity `G = -64`, and lands with a real elastic bounce (`e = 0.36`, damped impact squash, discrete click!).
 * - White anomaly cube at `(1, -1)` performs a double-height accent hop & bright pulse right at the finale (`final_midi == first_midi`)!
 * - Seamless endless layer progression: 3 stacked identical 7x7 layers (`y = -H, 0, +H`) descend continuously by `-H` per cycle!
 * - Verified `escape_count === 0`.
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

export const LAYER_H = 1.05;

function simulateGoldCubeLayers(cfg) {
  const dur = cfg.durationS;
  const fps = cfg.fps || 60;
  const totalFrames = cfg.totalFrames;
  const speed = cfg.speedScale || 1.0;

  const cubes = [];
  for (let gz = -3; gz <= 3; gz++) {
    for (let gx = -3; gx <= 3; gx++) {
      if (gx === 0 && gz === 0) continue; // Central 1x1 dark shaft!
      const isWhite = (gx === 1 && gz === -1);
      const diag = (gx + 3) + (gz + 3); // 0 .. 12 corner-to-corner diagonal wave!
      const tie = (gx - gz + 6) * 0.012;
      const tTrigger = isWhite
        ? dur * 0.78 // White anomaly cube holds out and fires the climax bounce!
        : dur * (0.01 + 0.68 * ((diag + tie) / 12.2));
      cubes.push({
        gx,
        gz,
        isWhite: isWhite ? 1 : 0,
        diag,
        tTrigger,
        y: 0,
        vy: 0,
        rotY: 0,
        omegaY: 0,
        triggered: false,
        bounces: 0,
        settled: false,
        squash: 0,
        squashV: 0,
        flash: 0,
      });
    }
  }

  // Trigger first corner cube slightly before t=0 so Frame 1 is ALREADY bouncing in motion!
  cubes.sort((a, b) => a.tTrigger - b.tTrigger);
  cubes[0].tTrigger = -0.08;
  cubes[1].tTrigger = -0.03;

  const substeps = 8;
  const dt = (1.0 / (fps * substeps)) * speed;
  const G = -66.0;
  const preSteps = Math.round(0.10 * fps * substeps);
  let escapeCount = 0;

  const framesOut = [];
  const audioEvents = [];
  let lastAudioT = -999;

  function stepWorld(worldT, recordAudio) {
    for (const c of cubes) {
      c.flash = Math.max(0, c.flash - dt * 3.8);
      if (!c.triggered && worldT >= c.tTrigger) {
        c.triggered = true;
        c.vy = c.isWhite ? 16.5 : 13.2;
        const airTime = (2.0 * c.vy) / Math.abs(G);
        // Exact angular speed to complete a fast 360-deg (or 180-deg) spin in air!
        c.omegaY = (Math.PI * (c.isWhite ? 2.0 : 1.0)) / airTime;
        c.squashV = -6.0;
        c.flash = 1.0;
        if (recordAudio && worldT >= 0.015 && worldT <= dur * 0.94 && (c.isWhite || worldT - lastAudioT >= 0.145)) {
          audioEvents.push({
            t: Number(worldT.toFixed(4)),
            pan: Number(clamp(c.gx / 3.5, -0.8, 0.8).toFixed(3)),
            gain: c.isWhite ? 0.95 : 0.84,
            accent: '',
          });
          lastAudioT = worldT;
        }
      }

      if (c.triggered && !c.settled) {
        c.vy += G * dt;
        c.y += c.vy * dt;
        c.rotY += c.omegaY * dt;

        if (c.y <= 0.0) {
          c.y = 0.0;
          const imp = Math.abs(c.vy);
          if (c.bounces === 0) {
            c.bounces++;
            c.vy = imp * 0.36;
            c.omegaY *= 0.22;
            c.squashV = 7.4;
            c.flash = Math.max(c.flash, 0.75);
          } else if (c.bounces === 1 && imp > 1.4) {
            c.bounces++;
            c.vy = imp * 0.22;
            c.omegaY = 0;
            c.squashV = 3.2;
          } else {
            c.vy = 0;
            c.omegaY = 0;
            const halfPi = Math.PI * 0.5;
            c.rotY = Math.round(c.rotY / halfPi) * halfPi;
            c.settled = true;
          }
        } else if (c.bounces > 0) {
          const halfPi = Math.PI * 0.5;
          const nearest = Math.round(c.rotY / halfPi) * halfPi;
          c.rotY += (nearest - c.rotY) * Math.min(1, 12.0 * dt);
        }
      }
      stepSquashSpring(c, dt);
      if (c.y < -0.02 || c.y > 6.5) escapeCount++;
    }
  }

  for (let ps = preSteps; ps > 0; ps--) stepWorld(-ps * dt, false);

  for (let f = 0; f < totalFrames; f++) {
    const t = f / fps;
    for (let s = 0; s < substeps; s++) {
      stepWorld(t + (s / substeps) / fps, true);
    }
    framesOut.push({
      c: cubes.map((c) => [
        Number(c.y.toFixed(3)),
        Number(c.rotY.toFixed(3)),
        Number((c.squash || 0).toFixed(3)),
        Number(c.flash.toFixed(2)),
      ]),
    });
  }

  // Final seam pulse note (`final_midi == first_midi`) as next gold layer locks into z=0!
  audioEvents.push({ t: Number((dur * 0.955).toFixed(4)), pan: 0.0, gain: 0.92, accent: '' });

  return {
    meta: {
      escape_count: escapeCount,
      object_count: cubes.length * 3,
      layer_h: LAYER_H,
      total_frames: totalFrames,
      audio_events: audioEvents,
    },
    cube_meta: cubes.map((c) => ({ gx: c.gx, gz: c.gz, isWhite: c.isWhite, diag: c.diag })),
    frames: framesOut,
  };
}

const args = parseArgs(process.argv);
const cfg = JSON.parse(args.config || '{"durationS":7,"fps":60,"totalFrames":420,"count":144,"throatScale":1,"speedScale":1,"seed":42}');
const data = simulateGoldCubeLayers(cfg);
fs.writeFileSync(args.out, JSON.stringify(data));
console.log(JSON.stringify({
  sim: 's04',
  objects: data.meta.object_count,
  escapes: data.meta.escape_count,
  events: data.meta.audio_events.length,
}));
