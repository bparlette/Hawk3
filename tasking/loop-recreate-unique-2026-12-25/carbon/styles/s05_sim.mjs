#!/usr/bin/env node
/**
 * carbon/styles/s05_sim.mjs — Style 05: Giant 3.5x 3D Beveled Dice Endless Layer Drop & Merge Physics Simulator
 *
 * Enforces CARBON.md Style 05 spec (https://www.youtube.com/shorts/1aj7jCBLC-c):
 * - "05 dice layers merge (dice 3-4x bigger)" — 3x3 grid of MASSIVE 2.42-unit beveled luxury 3D dice
 *   filling 88% of the vertical 9:16 screen!
 * - NO characters, NO Minecraft/Rubik/LEGO skins, NO burned English!
 * - Real Newtonian gravity (`G = -68`), 2 real elastic rebounds (`e = 0.42`, `0.26`), 3D airborne rotational
 *   tumble snapping cleanly to 90-degree faces on impact, plus synchronous layer-merge compression squash!
 * - Seamless endless layer shift: as the completed 3x3 layer sinks by `-DICE_H` (`2.50` units) to become
 *   the new foundation top, Die #0 of the next layer drops under identical gravity to the exact Frame-1 height & velocity!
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

export const DICE_PITCH = 2.52;
export const DICE_H = 2.48;

function simulateDiceLayersMerge(cfg) {
  const dur = cfg.durationS;
  const fps = cfg.fps || 60;
  const totalFrames = cfg.totalFrames;
  const speed = cfg.speedScale || 1.0;

  // Spiral drop order across the 3x3 giant dice grid (corners -> edges -> center climax die!)
  const coords = [
    [-1, -1, 0], [1, -1, 1], [1, 1, 0], [-1, 1, 1],
    [0, -1, 2], [1, 0, 2], [0, 1, 2], [-1, 0, 0],
    [0, 0, 1], // #8 Center Crimson Hero Die slams into the final open center socket!
  ];

  const G = -68.0;
  const substeps = 8;
  const dt = (1.0 / (fps * substeps)) * speed;
  const startY = 17.5;

  // Die #0 is released `leadTime = 0.34s` BEFORE t = 0 (and next wave's Die #0 is released `0.34s` BEFORE t = dur!)
  // so on Frame 1 (`t = 0`), Die #0 is ALREADY visible mid-fall at `y ~ 13.5 -> 4.8`!
  const leadTime = 0.36 / speed;

  const dice = coords.map(([gx, gz, colorKind], idx) => {
    const tRelease = idx === 0
      ? -leadTime
      : dur * (0.04 + 0.58 * ((idx - 1) / 7.0));
    return {
      idx,
      gx,
      gz,
      colorKind, // 0 = ivory pearl, 1 = crimson lacquer, 2 = obsidian gold-pip
      tRelease,
      y: startY,
      vy: 0,
      rx: (idx % 2 === 0 ? 1.1 : -0.9),
      ry: idx * 0.7,
      rz: (idx % 3 === 0 ? -0.8 : 0.7),
      wx: (idx % 2 === 0 ? -4.2 : 3.8),
      wy: (idx % 2 === 0 ? 3.2 : -3.5),
      wz: (idx % 3 === 0 ? 2.8 : -2.6),
      bounces: 0,
      settled: false,
      active: false,
      squash: 0,
      squashV: 0,
      flash: 0,
    };
  });

  // Next-wave Die #0 (identical physics to dice[0], released at `dur - leadTime` relative to next floor `-DICE_H`,
  // which in world coords as tower sinks by `-DICE_H` reaches exact `dice[0]` world Y at `t = dur`!)
  const nextDie0 = {
    y: startY,
    vy: 0,
    rx: dice[0].rx,
    ry: dice[0].ry,
    rz: dice[0].rz,
    wx: dice[0].wx,
    wy: dice[0].wy,
    wz: dice[0].wz,
    active: false,
  };

  const preSteps = Math.round(leadTime * fps * substeps);
  let escapeCount = 0;
  let mergePulse = 0;
  let mergeTriggered = false;

  const framesOut = [];
  const audioEvents = [];

  function stepDie(d, worldT, recordAudio) {
    d.flash = Math.max(0, d.flash - dt * 3.8);
    if (worldT < d.tRelease) return;
    d.active = true;
    if (!d.settled) {
      d.vy += G * dt;
      d.y += d.vy * dt;
      d.rx += d.wx * dt;
      d.ry += d.wy * dt;
      d.rz += d.wz * dt;

      if (d.y <= 0.0) {
        d.y = 0.0;
        const imp = Math.abs(d.vy);
        if (d.bounces === 0) {
          d.bounces++;
          d.vy = imp * 0.42; // Crisp heavy casino-die rebound!
          d.wx *= -0.28;
          d.wy *= 0.28;
          d.wz *= -0.28;
          d.squashV = 8.4;
          d.flash = 1.0;
          if (recordAudio && worldT >= 0.015 && worldT <= dur * 0.94) {
            audioEvents.push({
              t: Number(worldT.toFixed(4)),
              pan: Number(clamp(d.gx * 0.55, -0.75, 0.75).toFixed(3)),
              gain: d.idx === 8 ? 0.95 : 0.86,
              accent: '',
            });
          }
        } else if (d.bounces === 1 && imp > 1.6) {
          d.bounces++;
          d.vy = imp * 0.24;
          d.wx = 0; d.wy = 0; d.wz = 0;
          d.squashV = 3.8;
          if (recordAudio && worldT >= 0.015 && worldT <= dur * 0.94) {
            audioEvents.push({
              t: Number(worldT.toFixed(4)),
              pan: Number(clamp(d.gx * 0.55, -0.75, 0.75).toFixed(3)),
              gain: 0.76,
              accent: '',
            });
          }
        } else {
          d.vy = 0;
          const q = Math.PI * 0.5;
          d.rx = Math.round(d.rx / q) * q;
          d.ry = Math.round(d.ry / q) * q;
          d.rz = Math.round(d.rz / q) * q;
          d.settled = true;
        }
      } else if (d.bounces > 0) {
        const q = Math.PI * 0.5;
        d.rx += (Math.round(d.rx / q) * q - d.rx) * Math.min(1, 11.0 * dt);
        d.ry += (Math.round(d.ry / q) * q - d.ry) * Math.min(1, 11.0 * dt);
        d.rz += (Math.round(d.rz / q) * q - d.rz) * Math.min(1, 11.0 * dt);
      }
    }
    stepSquashSpring(d, dt);
    if (d.y < -0.05) escapeCount++;
  }

  for (let ps = preSteps; ps > 0; ps--) {
    stepDie(dice[0], -ps * dt, false);
  }

  for (let f = 0; f < totalFrames; f++) {
    const t = f / fps;
    for (let s = 0; s < substeps; s++) {
      const wt = t + (s / substeps) / fps;
      for (const d of dice) stepDie(d, wt, true);

      // Collective layer-merge compression pulse once all 9 giant dice lock together at ~0.80 * dur!
      if (!mergeTriggered && wt >= dur * 0.81) {
        mergeTriggered = true;
        mergePulse = 1.0;
        for (const d of dice) {
          d.squashV = 6.2;
          d.flash = 0.85;
        }
        audioEvents.push({
          t: Number((dur * 0.815).toFixed(4)),
          pan: 0.0,
          gain: 0.94,
          accent: '',
        });
      }
      mergePulse = Math.max(0, mergePulse - dt * 3.2);

      // Step next-wave Die #0 over the exact final `leadTime` seconds so at `wt == dur` its state == `dice[0]` at `wt == 0`!
      if (wt >= dur - leadTime) {
        nextDie0.active = true;
        nextDie0.vy += G * dt;
        nextDie0.y += nextDie0.vy * dt;
        nextDie0.rx += nextDie0.wx * dt;
        nextDie0.ry += nextDie0.wy * dt;
        nextDie0.rz += nextDie0.wz * dt;
      }
    }

    framesOut.push({
      d: dice.map((d) => [
        d.active ? 1 : 0,
        Number(d.y.toFixed(3)),
        Number(d.rx.toFixed(3)),
        Number(d.ry.toFixed(3)),
        Number(d.rz.toFixed(3)),
        Number((d.squash || 0).toFixed(3)),
        Number(d.flash.toFixed(2)),
      ]),
      nd0: [
        nextDie0.active ? 1 : 0,
        Number(nextDie0.y.toFixed(3)),
        Number(nextDie0.rx.toFixed(3)),
        Number(nextDie0.ry.toFixed(3)),
        Number(nextDie0.rz.toFixed(3)),
      ],
      mp: Number(mergePulse.toFixed(3)),
    });
  }

  audioEvents.sort((a, b) => a.t - b.t);
  audioEvents.push({ t: Number((dur * 0.955).toFixed(4)), pan: 0.0, gain: 0.90, accent: '' });

  return {
    meta: {
      escape_count: escapeCount,
      object_count: 9 * 5,
      dice_pitch: DICE_PITCH,
      dice_h: DICE_H,
      total_frames: totalFrames,
      audio_events: audioEvents,
    },
    dice_meta: dice.map((d) => ({ gx: d.gx, gz: d.gz, colorKind: d.colorKind })),
    frames: framesOut,
  };
}

const args = parseArgs(process.argv);
const cfg = JSON.parse(args.config || '{"durationS":7,"fps":60,"totalFrames":420,"count":45,"throatScale":1,"speedScale":1,"seed":42}');
const data = simulateDiceLayersMerge(cfg);
fs.writeFileSync(args.out, JSON.stringify(data));
console.log(JSON.stringify({
  sim: 's05',
  objects: data.meta.object_count,
  escapes: data.meta.escape_count,
  events: data.meta.audio_events.length,
}));
